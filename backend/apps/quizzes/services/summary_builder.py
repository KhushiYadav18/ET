from __future__ import annotations

from collections import defaultdict
from statistics import mean
from typing import Any, Dict

from django.utils import timezone

from ..models import QuizSession


def build_summary(session: QuizSession) -> Dict[str, Any]:
    attempts = list(session.attempts.select_related("question").order_by("question_index"))
    per_question_stats = []
    diff_buckets: dict[str, list] = defaultdict(list)

    for a in attempts:
        per_question_stats.append(
            {
                "question_index": a.question_index,
                "question_id": str(a.question_id),
                "difficulty": a.difficulty_at_attempt,
                "is_correct": a.is_correct,
                "response_time_ms": a.response_time_ms,
                "attention_ratio": a.attention_ratio or 0.0,
                "off_screen_ratio": a.off_screen_ratio or 0.0,
            }
        )
        diff_buckets[a.difficulty_at_attempt].append(a)

    total_questions = len(attempts)
    num_correct = sum(1 for a in attempts if a.is_correct)
    overall_accuracy = (num_correct / total_questions) if total_questions else 0.0
    overall_attention_ratio = mean([
        (a.attention_ratio or 0.0) for a in attempts
    ]) if attempts else 0.0
    overall_avg_response_time_ms = int(mean([a.response_time_ms for a in attempts])) if attempts else 0

    difficulty_breakdown: dict[str, dict] = {}
    for diff in ["easy", "medium", "hard"]:
        bucket = diff_buckets.get(diff, [])
        if bucket:
            qn = len(bucket)
            corr = sum(1 for a in bucket if a.is_correct)
            acc = corr / qn if qn else 0.0
            avg_att = mean([(a.attention_ratio or 0.0) for a in bucket]) if qn else 0.0
            avg_rt = int(mean([a.response_time_ms for a in bucket])) if qn else 0
        else:
            qn = corr = 0
            acc = avg_att = 0.0
            avg_rt = 0
        difficulty_breakdown[diff] = {
            "questions": qn,
            "correct": corr,
            "accuracy": acc,
            "avg_attention_ratio": avg_att,
            "avg_response_time_ms": avg_rt,
        }

    # persist aggregates
    session.total_questions = total_questions
    session.num_correct = num_correct
    session.overall_accuracy = overall_accuracy
    session.overall_attention_ratio = overall_attention_ratio
    session.overall_avg_response_time_ms = overall_avg_response_time_ms
    session.save(update_fields=[
        "total_questions",
        "num_correct",
        "overall_accuracy",
        "overall_attention_ratio",
        "overall_avg_response_time_ms",
    ])

    return {
        "session": {
            "id": str(session.id),
            "chapter": {"slug": session.chapter.slug, "name": session.chapter.name},
            "started_at": session.started_at.isoformat(),
            "ended_at": session.ended_at.isoformat() if session.ended_at else None,
            "total_questions": total_questions,
            "num_correct": num_correct,
            "overall_accuracy": overall_accuracy,
            "overall_attention_ratio": overall_attention_ratio,
            "overall_avg_response_time_ms": overall_avg_response_time_ms,
            "webgazer_enabled": session.webgazer_enabled,
            "calibration_quality": session.calibration_quality,
        },
        "per_question_stats": per_question_stats,
        "difficulty_breakdown": difficulty_breakdown,
    }


