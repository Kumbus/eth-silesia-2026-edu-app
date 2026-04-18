import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from app.models.badge import Badge, UserBadge
from app.repositories.badge_repository import BadgeRepository

if TYPE_CHECKING:
    from app.models.user import User

XP_MILESTONES = {
    100: "xp100",
    500: "xp500",
    1000: "xp1000",
    2500: "xp2500",
    5000: "xp5000",
    10000: "xp10000",
}

USD_MILESTONES = [
    (1000000, "usd1000000"),
    (500000, "usd500000"),
    (250000, "usd250000"),
    (100000, "usd100000"),
    (50000, "usd50000"),
    (10000, "usd10000"),
    (5000, "usd5000"),
    (2500, "usd2500"),
    (1000, "usd1000"),
    (500, "usd500"),
]

TX_MILESTONES = {
    1: "tx1",
    5: "tx5",
    10: "tx10",
    50: "tx50",
    100: "tx100",
    500: "tx500",
}


class BadgeService:
    def __init__(self, repo: BadgeRepository) -> None:
        self._repo = repo

    async def list_all(self) -> list[Badge]:
        return await self._repo.get_all()

    async def get_user_badges(self, user_id: uuid.UUID) -> list[UserBadge]:
        return await self._repo.get_user_badges(user_id)

    async def trigger_milestones_check(
        self,
        user: "User",
        *,
        total_usd: Decimal | None = None,
        tx_count: int | None = None,
        quiz_score: float | None = None,
        owned_coin_count: int | None = None,
        total_coin_count: int | None = None,
    ) -> list[str]:
        """
        Check and award any milestone badges the user has unlocked.
        Returns a list of badge_keys that were newly awarded.
        """
        newly_awarded_keys: list[str] = []
        user_id = user.id

        # 1. Fetch current badges once to avoid redundant checks
        current_badges = await self.get_user_badges(user_id)
        owned_keys = {ub.badge.badge_key for ub in current_badges}

        async def award_if_missing(key: str) -> bool:
            if key not in owned_keys:
                badge = await self._repo.get_by_key(key)
                if badge:
                    await self._repo.award_badge(user_id, badge.id)
                    newly_awarded_keys.append(key)
                    # Note: We don't add XP here because milestone badges are 0 XP
                    owned_keys.add(key)
                    return True
            return False

        # --- XP Milestones ---
        for threshold, key in XP_MILESTONES.items():
            if user.xp >= threshold:
                await award_if_missing(key)

        # --- USD Milestones ---
        if total_usd is not None:
            # Check REKT specifically
            if total_usd < 1.0 and tx_count is not None and tx_count > 0:
                await award_if_missing("usd0")
            
            # Check other balance thresholds (highest first)
            for threshold, key in USD_MILESTONES:
                if threshold > 0 and total_usd >= threshold:
                    await award_if_missing(key)

        # --- Transaction Milestones ---
        if tx_count is not None:
            for threshold, key in TX_MILESTONES.items():
                if tx_count >= threshold:
                    await award_if_missing(key)

        # --- Special: All Coins ---
        if owned_coin_count is not None and total_coin_count is not None:
            if owned_coin_count >= total_coin_count:
                await award_if_missing("all-coins")

        # --- Special: Quiz Zero (NFA) ---
        if quiz_score is not None and quiz_score == 0.0:
            await award_if_missing("quiz-zero")

        return newly_awarded_keys
