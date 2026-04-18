# Import all models here so SQLAlchemy mapper can resolve relationships
from app.models.base import Base  # noqa: F401
from app.models.oauth_account import OAuthAccount  # noqa: F401
from app.models.token import RefreshToken  # noqa: F401
from app.models.user import User  # noqa: F401

# New domain models — order matters for FK resolution
from app.models.actor import Actor, ActorCoinBalance, Exchange  # noqa: F401
from app.models.coin import Coin, LiquidityPool  # noqa: F401
from app.models.scenario import (  # noqa: F401
    QuizAnswer,
    QuizQuestion,
    Scenario,
    TaskSlide,
    TheorySlide,
    UserLearningState,
)
from app.models.badge import Badge, UserBadge  # noqa: F401
from app.models.event import Event  # noqa: F401
from app.models.agent import Agent, AgentAction  # noqa: F401
from app.models.season import Season, SeasonUserSnapshot  # noqa: F401

__all__ = [
    "Base",
    "User",
    "RefreshToken",
    "OAuthAccount",
    "Actor",
    "ActorCoinBalance",
    "Exchange",
    "Coin",
    "LiquidityPool",
    "Scenario",
    "TheorySlide",
    "QuizQuestion",
    "QuizAnswer",
    "TaskSlide",
    "UserLearningState",
    "Badge",
    "UserBadge",
    "Event",
    "Agent",
    "AgentAction",
]
