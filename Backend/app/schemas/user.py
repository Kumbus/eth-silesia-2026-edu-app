import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    email: EmailStr
    full_name: str | None = None


class UserUpdate(BaseModel):
    full_name: str | None = Field(None, max_length=255)
    avatar_url: str | None = Field(None, max_length=2048)
    wallet_address: str | None = Field(None, max_length=255)


class UserPublic(UserBase):
    id: uuid.UUID
    avatar_url: str | None = None
    is_active: bool
    is_verified: bool
    wallet_address: str | None = None
    xp: float = 0.0
    level: int = 1
    login_streak: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class UserPrivate(UserPublic):
    is_superuser: bool
    accepted_terms_at: datetime | None = None
