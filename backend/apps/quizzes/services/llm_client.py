from __future__ import annotations

import os
from typing import Any, Dict

from django.utils import timezone

from ..models import QuizSession


def generate_quiz_summary(session: QuizSession, summary_data: Dict[str, Any]) -> str:
    # Prefer OpenRouter via openai client
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

    chapter = session.chapter.name
    s = summary_data["session"]
    breakdown = summary_data["difficulty_breakdown"]
    prompt = (
        f"The student completed a quiz in {chapter}. "
        f"Total questions: {s['total_questions']}. Accuracy: {round(s['overall_accuracy']*100)}%. "
        f"Average attention: {round((s['overall_attention_ratio'] or 0.0)*100)}%. "
        f"Average response time: {int((s['overall_avg_response_time_ms'] or 0)/1000)}s.\n"
        f"Difficulty performance: easy={breakdown['easy']['accuracy']:.2f}, "
        f"medium={breakdown['medium']['accuracy']:.2f}, hard={breakdown['hard']['accuracy']:.2f}.\n"
        "Please write a short, encouraging, personalized feedback summary with next steps."
    )

    fallback = (
        "Summary: Great job completing the session. Focus on consolidating medium and hard concepts. "
        "Maintain attention and pace; review mistakes and retry the chapter."
    )

    try:
        if not api_key:
            return fallback

        from openai import OpenAI

        client = OpenAI(base_url=base_url, api_key=api_key)
        completion = client.chat.completions.create(
            extra_headers={
                "HTTP-Referer": "http://localhost:3000",
                "X-Title": "ITS-Quiz",
            },
            extra_body={},
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        text = completion.choices[0].message.content or fallback
        return text
    except Exception:
        return fallback


def save_summary(session: QuizSession, text: str) -> None:
    session.summary_text = text
    session.summary_generated_at = timezone.now()
    session.save(update_fields=["summary_text", "summary_generated_at"])


