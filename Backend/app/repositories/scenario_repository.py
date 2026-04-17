import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.scenario import QuizQuestion, Scenario, UserLearningState
from app.repositories.base import BaseRepository


class ScenarioRepository(BaseRepository[Scenario]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Scenario, db)

    async def get_all_ordered(self) -> list[Scenario]:
        result = await self.db.execute(
            select(Scenario).order_by(Scenario.order)
        )
        return list(result.scalars().all())

    async def get_by_slug(self, slug: str) -> Scenario | None:
        result = await self.db.execute(
            select(Scenario).where(Scenario.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_by_slug_with_theory(self, slug: str) -> Scenario | None:
        result = await self.db.execute(
            select(Scenario)
            .where(Scenario.slug == slug)
            .options(selectinload(Scenario.theory_slides))
        )
        return result.scalar_one_or_none()

    async def get_by_slug_with_quiz(self, slug: str) -> Scenario | None:
        result = await self.db.execute(
            select(Scenario)
            .where(Scenario.slug == slug)
            .options(
                selectinload(Scenario.quiz_questions).selectinload(QuizQuestion.answers)
            )
        )
        return result.scalar_one_or_none()

    async def get_by_slug_with_task(self, slug: str) -> Scenario | None:
        result = await self.db.execute(
            select(Scenario)
            .where(Scenario.slug == slug)
            .options(selectinload(Scenario.task_slides))
        )
        return result.scalar_one_or_none()

    async def get_user_state(self, user_id: uuid.UUID, scenario_id: uuid.UUID) -> UserLearningState | None:
        result = await self.db.execute(
            select(UserLearningState).where(
                UserLearningState.user_id == user_id,
                UserLearningState.scenario_id == scenario_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_all_user_states(self, user_id: uuid.UUID) -> list[UserLearningState]:
        result = await self.db.execute(
            select(UserLearningState).where(UserLearningState.user_id == user_id)
        )
        return list(result.scalars().all())

    async def upsert_user_state(self, state: UserLearningState) -> UserLearningState:
        self.db.add(state)
        await self.db.flush()
        await self.db.refresh(state)
        return state
