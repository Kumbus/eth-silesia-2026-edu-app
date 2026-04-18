import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.config import settings
from app.core.exceptions import NotFoundError
from app.core.game import xp_to_level
from app.models.season import Season
from app.repositories.badge_repository import BadgeRepository
from app.repositories.leaderboard_repository import LeaderboardRepository
from app.repositories.season_repository import SeasonRepository
from app.schemas.season import SeasonDetailOut, SeasonRankItem, SeasonSummary

_MAX_RANKING_SIZE = 1000

# Fixed epoch (2024-01-01 is a Monday) — all seasons are counted from here.
_SEASON_EPOCH = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)


def _current_period_start() -> datetime:
    """Return the start of the current season period based on SEASON_DURATION_HOURS."""
    now = datetime.now(timezone.utc)
    duration_secs = settings.SEASON_DURATION_HOURS * 3600
    elapsed = (now - _SEASON_EPOCH).total_seconds()
    period_num = int(elapsed // duration_secs)
    return _SEASON_EPOCH + timedelta(seconds=period_num * duration_secs)


class SeasonService:
    def __init__(
        self,
        season_repo: SeasonRepository,
        leaderboard_repo: LeaderboardRepository,
        badge_repo: BadgeRepository,
    ) -> None:
        self._season_repo = season_repo
        self._leaderboard_repo = leaderboard_repo
        self._badge_repo = badge_repo

    async def ensure_current_season(self) -> None:
        """Create a new season when the current one is missing or expired."""
        current = await self._season_repo.get_current()
        period_start = _current_period_start()
        period_end = period_start + timedelta(hours=settings.SEASON_DURATION_HOURS)

        if current is not None:
            if current.starts_at == period_start:
                return
            await self._finalize_season(current)

        await self._season_repo.deactivate_all_current()

        existing = await self._season_repo.get_by_week(period_start)
        if existing is not None:
            existing.is_current = True
            await self._season_repo.db.flush()
            new_season = existing
        else:
            new_season = await self._season_repo.create(
                Season(starts_at=period_start, ends_at=period_end, is_current=True)
            )
            await self._season_repo.db.flush()

        portfolio_map = await self._leaderboard_repo.get_all_user_portfolio_values()
        await self._season_repo.bulk_create_snapshots(new_season.id, portfolio_map, "start")
        await self._season_repo.db.flush()

    async def _finalize_season(self, season: Season) -> None:
        """Snapshot end portfolios, rank by gain, award XP and badges to top-3."""
        if season.finalized_at is not None:
            return

        # Save end-of-season portfolio for every active user
        end_portfolios = await self._leaderboard_repo.get_all_user_portfolio_values()
        await self._season_repo.bulk_create_snapshots(season.id, end_portfolios, "end")
        await self._season_repo.db.flush()

        start_snapshots = await self._season_repo.get_snapshots(season.id, "start")

        # Rank via leaderboard rows (gives us User ORM objects for XP/badge awarding)
        rows = await self._leaderboard_repo.get_trading_ranking(offset=0, limit=_MAX_RANKING_SIZE)
        ranked = sorted(
            rows,
            key=lambda r: end_portfolios.get(r.User.id, Decimal("0"))
            - start_snapshots.get(r.User.id, Decimal("0")),
            reverse=True,
        )

        xp_rewards = [season.xp_reward_1st, season.xp_reward_2nd, season.xp_reward_3rd]
        for i, row in enumerate(ranked[:3]):
            user = row.User
            user.xp += xp_rewards[i]
            user.level = xp_to_level(user.xp)

            if i == 0 and season.badge_id:
                already_has = await self._badge_repo.user_has_badge(user.id, season.badge_id)
                if not already_has:
                    await self._badge_repo.award_badge(user.id, season.badge_id)

        season.finalized_at = datetime.now(timezone.utc)
        await self._season_repo.db.flush()

    async def get_all_seasons(self, page: int, page_size: int) -> list[SeasonSummary]:
        offset = (page - 1) * page_size
        seasons = await self._season_repo.get_all(offset=offset, limit=page_size)
        return [SeasonSummary.model_validate(s) for s in seasons]

    async def get_current_season(self, page: int = 1, page_size: int = 50) -> SeasonDetailOut:
        season = await self._season_repo.get_current()
        if not season:
            raise NotFoundError("No active season")
        return await self._build_current_detail(season, page, page_size)

    async def get_season_by_id(
        self, season_id: uuid.UUID, page: int = 1, page_size: int = 50
    ) -> SeasonDetailOut:
        season = await self._season_repo.get_by_id(season_id)
        if not season:
            raise NotFoundError("Season not found")
        if season.is_current:
            return await self._build_current_detail(season, page, page_size)
        return await self._build_past_detail(season, page, page_size)

    async def _build_current_detail(
        self, season: Season, page: int, page_size: int
    ) -> SeasonDetailOut:
        start_snapshots = await self._season_repo.get_snapshots(season.id, "start")
        rows = await self._leaderboard_repo.get_trading_ranking(offset=0, limit=_MAX_RANKING_SIZE)

        all_items = sorted(
            [
                SeasonRankItem(
                    rank=0,
                    user_id=row.User.id,
                    full_name=row.User.full_name,
                    avatar_url=row.User.avatar_url,
                    portfolio_value_usdc=Decimal(str(row.portfolio_value)),
                    portfolio_snapshot_usdc=start_snapshots.get(row.User.id, Decimal("0")),
                    portfolio_gain_usdc=(
                        Decimal(str(row.portfolio_value))
                        - start_snapshots.get(row.User.id, Decimal("0"))
                    ),
                )
                for row in rows
            ],
            key=lambda x: x.portfolio_gain_usdc,
            reverse=True,
        )
        offset = (page - 1) * page_size
        page_items = all_items[offset : offset + page_size]
        for i, item in enumerate(page_items):
            item.rank = offset + i + 1

        return SeasonDetailOut(
            id=season.id,
            starts_at=season.starts_at,
            ends_at=season.ends_at,
            is_current=season.is_current,
            xp_reward_1st=season.xp_reward_1st,
            xp_reward_2nd=season.xp_reward_2nd,
            xp_reward_3rd=season.xp_reward_3rd,
            badge_id=season.badge_id,
            finalized_at=season.finalized_at,
            ranking=page_items,
        )

    async def _build_past_detail(
        self, season: Season, page: int, page_size: int
    ) -> SeasonDetailOut:
        offset = (page - 1) * page_size
        ranked_rows = await self._season_repo.get_ranked_snapshots(
            season.id, offset=offset, limit=page_size
        )
        ranking = [
            SeasonRankItem(
                rank=offset + i + 1,
                user_id=row.id,
                full_name=row.full_name,
                avatar_url=row.avatar_url,
                portfolio_value_usdc=Decimal(str(row.end_usdc)),
                portfolio_snapshot_usdc=Decimal(str(row.start_usdc)),
                portfolio_gain_usdc=Decimal(str(row.end_usdc)) - Decimal(str(row.start_usdc)),
            )
            for i, row in enumerate(ranked_rows)
        ]
        return SeasonDetailOut(
            id=season.id,
            starts_at=season.starts_at,
            ends_at=season.ends_at,
            is_current=season.is_current,
            xp_reward_1st=season.xp_reward_1st,
            xp_reward_2nd=season.xp_reward_2nd,
            xp_reward_3rd=season.xp_reward_3rd,
            badge_id=season.badge_id,
            finalized_at=season.finalized_at,
            ranking=ranking,
        )
