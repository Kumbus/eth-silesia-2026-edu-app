import uuid
from datetime import datetime

from pydantic import BaseModel


class TheorySlideOut(BaseModel):
    id: uuid.UUID
    order: int
    title: str
    content: str

    model_config = {"from_attributes": True}


class QuizAnswerOut(BaseModel):
    id: uuid.UUID
    content: str
    order: int

    model_config = {"from_attributes": True}


class QuizQuestionOut(BaseModel):
    id: uuid.UUID
    content: str
    order: int
    answers: list[QuizAnswerOut]

    model_config = {"from_attributes": True}


class TaskSlideOut(BaseModel):
    id: uuid.UUID
    order: int
    title: str
    content: str

    model_config = {"from_attributes": True}


class UserProgressOut(BaseModel):
    theory_passed: bool
    quiz_passed: bool
    task_passed: bool
    best_quiz_score: float

    model_config = {"from_attributes": True}


class ScenarioListItem(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    order: int
    is_locked: bool
    progress: UserProgressOut | None

    model_config = {"from_attributes": True}


class ScenarioDetail(ScenarioListItem):
    pass


class QuizAnswerSubmit(BaseModel):
    question_id: uuid.UUID
    answer_id: uuid.UUID


class QuizSubmitRequest(BaseModel):
    answers: list[QuizAnswerSubmit]


class QuizSubmitResult(BaseModel):
    score: float
    passed: bool
    best_score: float
    correct_answers: dict[str, str]


class TaskCompleteResult(BaseModel):
    message: str
    xp_gained: float
    badges_earned: list[str]


class TheoryCompleteResult(BaseModel):
    message: str
