from fastapi import APIRouter, Query

from app.api.deps import CurrentUserDep, ScenarioServiceDep
from app.schemas.scenario import (
    QuizQuestionOut,
    QuizSubmitRequest,
    QuizSubmitResult,
    ScenarioDetail,
    ScenarioListItem,
    TaskCompleteResult,
    TaskSlideOut,
    TheoryCompleteResult,
    TheorySlideOut,
)

router = APIRouter(prefix="/scenarios", tags=["scenarios"])


@router.get("", response_model=list[ScenarioListItem], summary="List all scenarios with user progress")
async def list_scenarios(
    current_user: CurrentUserDep,
    service: ScenarioServiceDep,
) -> list[ScenarioListItem]:
    return await service.list_scenarios(current_user.id)


@router.get("/{slug}", response_model=ScenarioDetail, summary="Get scenario detail with user progress")
async def get_scenario(
    slug: str,
    current_user: CurrentUserDep,
    service: ScenarioServiceDep,
) -> ScenarioDetail:
    return await service.get_scenario(slug, current_user.id)


@router.get("/{slug}/theory", response_model=list[TheorySlideOut], summary="Get theory slides for a scenario")
async def get_theory(
    slug: str,
    current_user: CurrentUserDep,
    service: ScenarioServiceDep,
) -> list[TheorySlideOut]:
    slides = await service.get_theory(slug)
    return [TheorySlideOut.model_validate(s) for s in slides]


@router.post("/{slug}/theory/complete", response_model=TheoryCompleteResult, summary="Mark theory as read")
async def complete_theory(
    slug: str,
    current_user: CurrentUserDep,
    service: ScenarioServiceDep,
) -> TheoryCompleteResult:
    await service.complete_theory(slug, current_user.id)
    return TheoryCompleteResult(message="Theory marked as completed")


@router.get("/{slug}/quiz", response_model=list[QuizQuestionOut], summary="Get quiz questions (answers shuffled, correct hidden)")
async def get_quiz(
    slug: str,
    current_user: CurrentUserDep,
    service: ScenarioServiceDep,
) -> list[QuizQuestionOut]:
    questions = await service.get_quiz(slug)
    return [QuizQuestionOut.model_validate(q) for q in questions]


@router.post("/{slug}/quiz/submit", response_model=QuizSubmitResult, summary="Submit quiz answers")
async def submit_quiz(
    slug: str,
    body: QuizSubmitRequest,
    current_user: CurrentUserDep,
    service: ScenarioServiceDep,
) -> QuizSubmitResult:
    return await service.submit_quiz(slug, current_user.id, body)


@router.get("/{slug}/task", response_model=list[TaskSlideOut], summary="Get task slides for a scenario")
async def get_task(
    slug: str,
    current_user: CurrentUserDep,
    service: ScenarioServiceDep,
) -> list[TaskSlideOut]:
    slides = await service.get_task(slug)
    return [TaskSlideOut.model_validate(s) for s in slides]


@router.post("/{slug}/task/complete", response_model=TaskCompleteResult, summary="Mark task as completed")
async def complete_task(
    slug: str,
    current_user: CurrentUserDep,
    service: ScenarioServiceDep,
) -> TaskCompleteResult:
    return await service.complete_task(slug, current_user)
