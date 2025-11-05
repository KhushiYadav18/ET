from __future__ import annotations

from typing import Optional

from django.db.models import Q

from ..models import QuizSession, QuestionAttempt, Question


def get_first_question_for_session(session: QuizSession) -> Optional[Question]:
    # Always start with easy
    return (
        Question.objects.filter(
            chapter=session.chapter,
            difficulty="easy",
            is_active=True,
        )
        .order_by("?")
        .first()
    )


def _adjust_ability(last_attempt: QuestionAttempt) -> int:
    ability = last_attempt.ability_before
    att = last_attempt.attention_ratio or 0.0
    off = last_attempt.off_screen_ratio or 0.0
    rt = last_attempt.response_time_ms or 0

    if last_attempt.is_correct and att >= 0.6 and rt <= 45000:
        return ability + 1
    if last_attempt.is_correct and att < 0.6:
        return ability
    if (not last_attempt.is_correct) and att >= 0.6:
        return ability - 1
    if (not last_attempt.is_correct) and (att < 0.3 or off >= 0.5):
        return ability
    return ability


def _map_ability_to_difficulty(ability: int) -> str:
    if ability <= -1:
        return "easy"
    if ability == 0:
        return "medium"
    return "hard"


def _select_question(session: QuizSession, difficulty: str) -> Optional[Question]:
    attempted_ids = session.attempts.values_list("question_id", flat=True)
    qs = (
        Question.objects.filter(
            chapter=session.chapter, difficulty=difficulty, is_active=True
        )
        .exclude(id__in=attempted_ids)
        .order_by("?")
    )
    return qs.first()


def select_next_question(session: QuizSession, last_attempt: QuestionAttempt) -> Optional[Question]:
    target_ability = _adjust_ability(last_attempt)
    target_diff = _map_ability_to_difficulty(target_ability)

    # Persist ability and question index updates are handled by caller (view)
    q = _select_question(session, target_diff)
    if q:
        return q

    # fallback order medium -> easy -> hard
    for diff in ["medium", "easy", "hard"]:
        if diff == target_diff:
            continue
        q = _select_question(session, diff)
        if q:
            return q
    return None


