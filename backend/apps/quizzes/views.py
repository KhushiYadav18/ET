from __future__ import annotations

from typing import Any, Dict

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Chapter, Question, QuizSession, QuestionAttempt
from .serializers import ChapterSerializer, QuizQuestionSerializer
from .services.question_selector import get_first_question_for_session, select_next_question
from .services.summary_builder import build_summary
from .services.llm_client import generate_quiz_summary, save_summary


class ChapterViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ChapterSerializer
    queryset = Chapter.objects.filter(is_active=True).order_by("name")


class StartSessionView(APIView):
    def post(self, request):
        data = request.data or {}
        chapter_slug = data.get("chapter_slug")
        chapter = get_object_or_404(Chapter, slug=chapter_slug, is_active=True)
        max_questions = int(data.get("max_questions", 15))
        webgazer_enabled = bool(data.get("webgazer_enabled", True))
        calibration_quality = data.get("calibration_quality")
        device_info = data.get("device_info", "")

        session = QuizSession.objects.create(
            user=request.user,
            chapter=chapter,
            max_questions=max_questions,
            webgazer_enabled=webgazer_enabled,
            calibration_quality=calibration_quality,
            device_info=device_info,
            current_ability=0,
            current_question_index=0,
        )

        question = get_first_question_for_session(session)
        if not question:
            return Response({"detail": "No questions available"}, status=status.HTTP_400_BAD_REQUEST)

        session.current_question_index = 1
        session.save(update_fields=["current_question_index"])

        return Response(
            {
                "quiz_session_id": str(session.id),
                "chapter": {"slug": chapter.slug, "name": chapter.name},
                "max_questions": session.max_questions,
                "current_question_index": session.current_question_index,
                "question": QuizQuestionSerializer(question).data,
            },
            status=status.HTTP_201_CREATED,
        )


class SubmitAnswerView(APIView):
    def post(self, request, quiz_session_id: str):
        session = get_object_or_404(QuizSession, id=quiz_session_id, user=request.user)
        data = request.data or {}

        question_id = data.get("question_id")
        question_index = int(data.get("question_index"))
        question = get_object_or_404(Question, id=question_id, chapter=session.chapter)

        if session.attempts.filter(question_id=question.id).exists():
            return Response({"detail": "Question already attempted"}, status=status.HTTP_400_BAD_REQUEST)

        started_at = data.get("started_at")
        submitted_at = data.get("submitted_at")
        response_time_ms = int(data.get("response_time_ms"))
        selected_option_index = data.get("selected_option_index")
        was_skipped = bool(data.get("was_skipped", False))

        att = data.get("attention_metrics", {})
        attention_ratio = att.get("attention_ratio")
        off_screen_ratio = att.get("off_screen_ratio")
        off_screen_duration_ms = att.get("off_screen_duration_ms")
        num_gaze_samples = att.get("num_gaze_samples", 0)
        num_on_task_samples = att.get("num_on_task_samples", 0)
        num_off_task_samples = att.get("num_off_task_samples", 0)
        option_changes = att.get("option_changes", 0)
        raw_attention_trace = att.get("raw_attention_trace")

        is_correct = (
            selected_option_index is not None and selected_option_index == question.correct_option_index
        )
        flagged_low_attention = bool(attention_ratio is not None and attention_ratio < 0.4)

        ability_before = session.current_ability

        attempt = QuestionAttempt.objects.create(
            quiz_session=session,
            question=question,
            question_index=question_index,
            difficulty_at_attempt=question.difficulty,
            ability_before=ability_before,
            ability_after=ability_before,  # temp, will revise after ITS
            started_at=started_at,
            submitted_at=submitted_at,
            response_time_ms=response_time_ms,
            selected_option_index=selected_option_index,
            is_correct=is_correct,
            was_skipped=was_skipped,
            attention_ratio=attention_ratio,
            off_screen_ratio=off_screen_ratio,
            off_screen_duration_ms=off_screen_duration_ms,
            num_gaze_samples=num_gaze_samples,
            num_on_task_samples=num_on_task_samples,
            num_off_task_samples=num_off_task_samples,
            option_changes=option_changes,
            flagged_low_attention=flagged_low_attention,
            raw_attention_trace=raw_attention_trace,
        )

        # Compute ability_after and next question
        next_q = select_next_question(session, attempt)
        # Update session aggregates
        session.current_question_index = question_index
        session.total_questions = session.total_questions + 1
        if is_correct:
            session.num_correct = session.num_correct + 1

        # Update attempt ability_after and session current_ability
        # Reuse selector private mapping by recomputing via same function
        # (For clarity, mirror logic inline: compute ability_after)
        # We'll use the same computation path by calling again
        # but we already have `next_q` based on internal computation
        # To avoid re-implementing, recalc quickly here:
        att_val = attention_ratio or 0.0
        off_val = off_screen_ratio or 0.0
        rt = response_time_ms or 0
        ability_after = ability_before
        if is_correct and att_val >= 0.6 and rt <= 45000:
            ability_after = ability_before + 1
        elif is_correct and att_val < 0.6:
            ability_after = ability_before
        elif (not is_correct) and att_val >= 0.6:
            ability_after = ability_before - 1
        elif (not is_correct) and (att_val < 0.3 or off_val >= 0.5):
            ability_after = ability_before

        attempt.ability_after = ability_after
        attempt.save(update_fields=["ability_after"])
        session.current_ability = ability_after

        has_more = True
        if session.total_questions >= session.max_questions or next_q is None:
            session.ended_at = timezone.now()
            has_more = False

        session.save(update_fields=[
            "current_question_index",
            "total_questions",
            "num_correct",
            "current_ability",
            "ended_at",
        ])

        if not has_more:
            return Response({"has_more": False})

        return Response(
            {
                "has_more": True,
                "next_question_index": session.current_question_index + 1,
                "question": QuizQuestionSerializer(next_q).data,
            }
        )


class SessionSummaryView(APIView):
    def get(self, request, quiz_session_id: str):
        session = get_object_or_404(QuizSession, id=quiz_session_id, user=request.user)
        if not session.summary_text:
            if not session.ended_at:
                session.ended_at = timezone.now()
                session.save(update_fields=["ended_at"])
            base_summary = build_summary(session)
            text = generate_quiz_summary(session, base_summary)
            save_summary(session, text)
        # Refresh computed summary data to return
        base_summary = build_summary(session)
        return Response({**base_summary, "llm_summary": session.summary_text})


class SessionListView(APIView):
    def get(self, request):
        sessions = QuizSession.objects.filter(user=request.user).select_related("chapter").order_by("-started_at")
        data = [
            {
                "id": str(s.id),
                "chapter": {"slug": s.chapter.slug, "name": s.chapter.name},
                "started_at": s.started_at.isoformat(),
                "ended_at": s.ended_at.isoformat() if s.ended_at else None,
                "total_questions": s.total_questions,
                "num_correct": s.num_correct,
                "overall_accuracy": s.overall_accuracy,
            }
            for s in sessions
        ]
        return Response(data)


