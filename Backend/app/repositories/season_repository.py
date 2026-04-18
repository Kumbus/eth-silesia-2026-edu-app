import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import desc, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.season import Season, SeasonUserSnapshot
from app.repositories.base import BaseRepository


class SeasonRepository(BaseRepository[Season]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Season, db)

    async def get_current(self) -> Season | None:
        result = await self.db.execute(
            select(Season)
            .options(selectinload(Season.badge))
            .where(Season.is_current == True)  # noqa: E712
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_by_week(self, week_start: datetime) -> Season | None:
        result = await self.db.execute(
            select(Season).where(Season.starts_at == week_start)
        )
        return result.scalar_one_or_none()

    async def deactivate_all_current(self) -> None:
        await self.db.execute(
            update(Season).where(Season.is_current == True).values(is_current=False)  # noqa: E712
        )

    async def get_past(self, offset: int = 0, limit: int = 20) -> list[Season]:
        result = await self.db.execute(
            select(Season)
            .options(selectinload(Season.badge))
            .where(Season.is_current == False, Season.finalized_at != None)  # noqa: E712
            .order_by(Season.ends_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_all(self, offset: int = 0, limit: int = 20) -> list[Season]:
        result = await self.db.execute(
            select(Season)
            .options(selectinload(Season.badge))
            .order_by(Season.starts_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_id(self, id: uuid.UUID) -> Season | None:  # type: ignore[override]
        result = await self.db.execute(
            select(Season)
            .options(selectinload(Season.badge))
            .where(Season.id == id)
        )
        return result.scalar_one_or_none()

    async def get_snapshots(self, season_id: uuid.UUID, snapshot_type: str) -> dict[uuid.UUID, Decimal]:
        result = await self.db.execute(
            select(SeasonUserSnapshot).where(
                SeasonUserSnapshot.season_id == season_id,
                SeasonUserSnapshot.snapshot_type == snapshot_type,
            )
        )
        return {row.user_id: row.portfolio_usdc for row in result.scalars().all()}

    async def bulk_create_snapshots(
        self, season_id: uuid.UUID, snapshots: dict[uuid.UUID, Decimal], snapshot_type: str
    ) -> None:
        if not snapshots:
            return
        await self.db.execute(
            insert(SeasonUserSnapshot)
            .values([
                {"season_id": season_id, "user_id": uid, "snapshot_type": snapshot_type, "portfolio_usdc": val}
                for uid, val in snapshots.items()
            ])
            .on_conflict_do_nothing()
        )

    async def get_ranked_snapshots(self, season_id: uuid.UUID, offset: int = 0, limit: int = 50) -> list:
        """Returns rows (id, full_name, avatar_url, start_usdc, end_usdc) sorted by gain desc, paginated."""
        from app.models.user import User

        start_subq = (
            select(SeasonUserSnapshot.user_id, SeasonUserSnapshot.portfolio_usdc.label("start_usdc"))
            .where(
                SeasonUserSnapshot.season_id == season_id,
                SeasonUserSnapshot.snapshot_type == "start",
            )
            .subquery()
        )
        end_subq = (
            select(SeasonUserSnapshot.user_id, SeasonUserSnapshot.portfolio_usdc.label("end_usdc"))
            .where(
                SeasonUserSnapshot.season_id == season_id,
                SeasonUserSnapshot.snapshot_type == "end",
            )
            .subquery()
        )
        result = await self.db.execute(
            select(
                User.id,
                User.full_name,
                User.avatar_url,
                func.coalesce(start_subq.c.start_usdc, 0).label("start_usdc"),
                end_subq.c.end_usdc,
            )
            .join(end_subq, User.id == end_subq.c.user_id)
            .outerjoin(start_subq, User.id == start_subq.c.user_id)
            .order_by(desc(end_subq.c.end_usdc - func.coalesce(start_subq.c.start_usdc, 0)))
            .offset(offset)
            .limit(limit)
        )
        return list(result.all())
