import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.agent import Agent, AgentAction
from app.models.event import Event
from app.repositories.base import BaseRepository


class EventRepository(BaseRepository[Event]):
    def __init__(self, db) -> None:
        super().__init__(Event, db)

    async def get_latest(self) -> Event | None:
        result = await self.db.execute(select(Event).order_by(Event.created_at.desc()).limit(1))
        return result.scalar_one_or_none()

    async def get_recent(self, limit: int = 5) -> list[Event]:
        result = await self.db.execute(
            select(Event).order_by(Event.created_at.desc()).limit(limit)
        )
        return list(result.scalars().all())

    async def get_all(self, page: int = 1, page_size: int = 20) -> list[Event]:
        offset = (page - 1) * page_size
        result = await self.db.execute(
            select(Event).order_by(Event.created_at.desc()).limit(page_size).offset(offset)
        )
        return list(result.scalars().all())


class AgentRepository(BaseRepository[Agent]):
    def __init__(self, db) -> None:
        super().__init__(Agent, db)

    async def get_all_with_actor(self) -> list[Agent]:
        result = await self.db.execute(
            select(Agent)
            .options(selectinload(Agent.actor))
            .order_by(Agent.agent_key.asc())
        )
        return list(result.scalars().all())


class AgentActionRepository(BaseRepository[AgentAction]):
    def __init__(self, db) -> None:
        super().__init__(AgentAction, db)

    async def get_recent_for_agent(
        self, agent_id: uuid.UUID, limit: int = 5
    ) -> list[AgentAction]:
        result = await self.db.execute(
            select(AgentAction)
            .where(AgentAction.agent_id == agent_id)
            .order_by(AgentAction.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_recent_executed_for_agent(
        self, agent_id: uuid.UUID, limit: int = 5
    ) -> list[AgentAction]:
        result = await self.db.execute(
            select(AgentAction)
            .where(
                AgentAction.agent_id == agent_id,
                AgentAction.status == "executed",
                AgentAction.decision_type.in_(("hold", "swap")),
            )
            .order_by(AgentAction.created_at.desc(), AgentAction.id.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
