import uuid
from typing import TYPE_CHECKING

from app.core.exceptions import BadRequestError, NotFoundError
from app.core.game import xp_to_level
from app.models.scenario import QuizQuestion, UserLearningState
from app.models.user import User
from app.repositories.badge_repository import BadgeRepository
from app.repositories.scenario_repository import ScenarioRepository
from app.schemas.scenario import (
    QuizSubmitRequest,
    QuizSubmitResult,
    ScenarioDetail,
    ScenarioListItem,
    TaskCompleteResult,
    UserProgressOut,
)

if TYPE_CHECKING:
    from app.services.market_service import MarketService
    from app.services.badge_service import BadgeService

_QUIZ_PASS_THRESHOLD = 60.0  # percent


class ScenarioService:
    def __init__(
        self,
        scenario_repo: ScenarioRepository,
        badge_repo: BadgeRepository,
        market_service: "MarketService | None" = None,
        badge_service: "BadgeService | None" = None,
    ) -> None:
        self._scenario_repo = scenario_repo
        self._badge_repo = badge_repo
        self._market_service = market_service
        self._badge_service = badge_service

    async def list_scenarios(self, user_id: uuid.UUID) -> list[ScenarioListItem]:
        scenarios = await self._scenario_repo.get_all_ordered()
        states = {
            s.scenario_id: s
            for s in await self._scenario_repo.get_all_user_states(user_id)
        }

        items: list[ScenarioListItem] = []
        previous_completed = True

        for scenario in scenarios:
            state = states.get(scenario.id)
            progress = (
                UserProgressOut(
                    theory_passed=state.theory_passed,
                    quiz_passed=state.quiz_passed,
                    task_passed=state.task_passed,
                    best_quiz_score=state.best_quiz_score,
                )
                if state
                else UserProgressOut(
                    theory_passed=False, quiz_passed=False, task_passed=False, best_quiz_score=0.0
                )
            )
            items.append(
                ScenarioListItem(
                    id=scenario.id,
                    slug=scenario.slug,
                    title=scenario.title,
                    order=scenario.order,
                    is_locked=not previous_completed,
                    progress=progress,
                )
            )
            previous_completed = bool(state and state.task_passed)

        return items

    async def get_scenario(self, slug: str, user_id: uuid.UUID) -> ScenarioDetail:
        scenario = await self._scenario_repo.get_by_slug(slug)
        if not scenario:
            raise NotFoundError(f"Scenario '{slug}' not found")

        state = await self._scenario_repo.get_user_state(user_id, scenario.id)
        progress = (
            UserProgressOut(
                theory_passed=state.theory_passed,
                quiz_passed=state.quiz_passed,
                task_passed=state.task_passed,
                best_quiz_score=state.best_quiz_score,
            )
            if state
            else UserProgressOut(
                theory_passed=False, quiz_passed=False, task_passed=False, best_quiz_score=0.0
            )
        )
        return ScenarioDetail(
            id=scenario.id,
            slug=scenario.slug,
            title=scenario.title,
            order=scenario.order,
            is_locked=False,
            progress=progress,
        )

    async def get_theory(self, slug: str):
        scenario = await self._scenario_repo.get_by_slug_with_theory(slug)
        if not scenario:
            raise NotFoundError(f"Scenario '{slug}' not found")
        return sorted(scenario.theory_slides, key=lambda s: s.order)

    async def get_quiz(self, slug: str):
        scenario = await self._scenario_repo.get_by_slug_with_quiz(slug)
        if not scenario:
            raise NotFoundError(f"Scenario '{slug}' not found")
        return sorted(scenario.quiz_questions, key=lambda q: q.order)

    async def submit_quiz(
        self, slug: str, user_id: uuid.UUID, request: QuizSubmitRequest
    ) -> QuizSubmitResult:
        scenario = await self._scenario_repo.get_by_slug_with_quiz(slug)
        if not scenario:
            raise NotFoundError(f"Scenario '{slug}' not found")

        # Build correct answer map: question_id -> correct answer_id
        correct_map: dict[uuid.UUID, uuid.UUID] = {}
        for question in scenario.quiz_questions:
            for answer in question.answers:
                if answer.is_correct:
                    correct_map[question.id] = answer.id
                    break

        if not correct_map:
            raise BadRequestError("Quiz has no questions")

        # Grade submission
        submitted = {a.question_id: a.answer_id for a in request.answers}
        correct_count = sum(
            1 for qid, aid in submitted.items() if correct_map.get(qid) == aid
        )
        score = round(correct_count / len(correct_map) * 100, 2)
        passed = score >= _QUIZ_PASS_THRESHOLD

        # Upsert state
        state = await self._scenario_repo.get_user_state(user_id, scenario.id) or UserLearningState(
            user_id=user_id, scenario_id=scenario.id,
            theory_passed=False, quiz_passed=False, task_passed=False, best_quiz_score=0.0,
        )
        state.quiz_passed = passed or bool(state.quiz_passed)
        state.best_quiz_score = max(state.best_quiz_score, score)
        await self._scenario_repo.upsert_user_state(state)

        # Trigger milestone checks (e.g., XP milestones, Quiz Zero)
        if self._badge_service:
            user = await self._scenario_repo.db.get(User, user_id)
            if user:
                await self._badge_service.trigger_milestones_check(user, quiz_score=score)

        return QuizSubmitResult(
            score=score,
            passed=passed,
            best_score=state.best_quiz_score,
            correct_answers={str(k): str(v) for k, v in correct_map.items()},
        )

    async def get_task(self, slug: str):
        scenario = await self._scenario_repo.get_by_slug_with_task(slug)
        if not scenario:
            raise NotFoundError(f"Scenario '{slug}' not found")
        return sorted(scenario.task_slides, key=lambda s: s.order)

    async def complete_theory(
        self, slug: str, user_id: uuid.UUID
    ) -> None:
        scenario = await self._scenario_repo.get_by_slug(slug)
        if not scenario:
            raise NotFoundError(f"Scenario '{slug}' not found")

        state = await self._scenario_repo.get_user_state(user_id, scenario.id) or UserLearningState(
            user_id=user_id, scenario_id=scenario.id,
            theory_passed=False, quiz_passed=False, task_passed=False, best_quiz_score=0.0,
        )
        state.theory_passed = True
        await self._scenario_repo.upsert_user_state(state)

    async def complete_task(
        self, slug: str, user: User
    ) -> TaskCompleteResult:
        scenario = await self._scenario_repo.get_by_slug(slug)
        if not scenario:
            raise NotFoundError(f"Scenario '{slug}' not found")

        state = await self._scenario_repo.get_user_state(user.id, scenario.id) or UserLearningState(
            user_id=user.id, scenario_id=scenario.id,
            theory_passed=False, quiz_passed=False, task_passed=False, best_quiz_score=0.0,
        )

        badges_earned: list[str] = []
        xp_gained = 0.0

        if not state.task_passed:
            state.task_passed = True
            xp_gained = scenario.xp_reward
            user.xp += xp_gained

            # Award the scenario's associated badge if it exists
            if scenario.badge_id:
                scenario_badge = await self._badge_repo.get_by_id(scenario.badge_id)
                if scenario_badge:
                    already_has = await self._badge_repo.user_has_badge(user.id, scenario_badge.id)
                    if not already_has:
                        await self._badge_repo.award_badge(user.id, scenario_badge.id)
                        badges_earned.append(scenario_badge.badge_key)
                        user.xp += scenario_badge.xp

            user.level = xp_to_level(user.xp)

            if self._market_service and scenario.token_reward_coin_id and scenario.token_reward_amount:
                await self._market_service.reward_tokens(
                    user, scenario.token_reward_coin_id, scenario.token_reward_amount
                )

        await self._scenario_repo.upsert_user_state(state)

        # Trigger milestone checks (XP milestones etc.)
        if self._badge_service:
            await self._badge_service.trigger_milestones_check(user)

        return TaskCompleteResult(
            message="Task completed",
            xp_gained=xp_gained,
            badges_earned=badges_earned,
        )
