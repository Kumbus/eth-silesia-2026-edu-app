from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDPrimaryKey


class Scenario(UUIDPrimaryKey, Base):
    __tablename__ = "scenarios"

    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    xp_reward: Mapped[float] = mapped_column(Float, nullable=False, default=150.0)
    badge_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("badges.id", ondelete="SET NULL"), nullable=True
    )
    token_reward_coin_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("coins.id", ondelete="SET NULL"), nullable=True
    )
    token_reward_amount: Mapped[Decimal | None] = mapped_column(Numeric(precision=36, scale=18), nullable=True)

    theory_slides: Mapped[list[TheorySlide]] = relationship(
        "TheorySlide", back_populates="scenario", cascade="all, delete-orphan", order_by="TheorySlide.order"
    )
    quiz_questions: Mapped[list[QuizQuestion]] = relationship(
        "QuizQuestion", back_populates="scenario", cascade="all, delete-orphan", order_by="QuizQuestion.order"
    )
    task_slides: Mapped[list[TaskSlide]] = relationship(
        "TaskSlide", back_populates="scenario", cascade="all, delete-orphan", order_by="TaskSlide.order"
    )
    user_states: Mapped[list[UserLearningState]] = relationship(
        "UserLearningState", back_populates="scenario", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Scenario slug={self.slug}>"


class TheorySlide(UUIDPrimaryKey, Base):
    __tablename__ = "theory_slides"

    scenario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    scenario: Mapped[Scenario] = relationship("Scenario", back_populates="theory_slides")


class QuizQuestion(UUIDPrimaryKey, Base):
    __tablename__ = "quiz_questions"

    scenario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    scenario: Mapped[Scenario] = relationship("Scenario", back_populates="quiz_questions")
    answers: Mapped[list[QuizAnswer]] = relationship(
        "QuizAnswer", back_populates="question", cascade="all, delete-orphan"
    )


class QuizAnswer(UUIDPrimaryKey, Base):
    __tablename__ = "quiz_answers"

    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quiz_questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)

    question: Mapped[QuizQuestion] = relationship("QuizQuestion", back_populates="answers")


class TaskSlide(UUIDPrimaryKey, Base):
    __tablename__ = "task_slides"

    scenario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    scenario: Mapped[Scenario] = relationship("Scenario", back_populates="task_slides")


class UserLearningState(Base):
    __tablename__ = "user_learning_states"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    scenario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scenarios.id", ondelete="CASCADE"), primary_key=True
    )
    theory_passed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    quiz_passed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    task_passed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    best_quiz_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    scenario: Mapped[Scenario] = relationship("Scenario", back_populates="user_states")
