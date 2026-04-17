import uuid
from datetime import datetime

from pydantic import BaseModel


class BadgeOut(BaseModel):
    id: uuid.UUID
    badge_key: str
    name: str
    content: str
    xp: float
    icon_url: str | None

    model_config = {"from_attributes": True}


class UserBadgeOut(BadgeOut):
    earned_at: datetime
