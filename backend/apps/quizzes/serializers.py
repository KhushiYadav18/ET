from rest_framework import serializers

from .models import Chapter, Question, QuizSession, QuestionAttempt


class ChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chapter
        fields = ["id", "slug", "name", "description", "is_active"]


class QuizQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id", "text", "options", "difficulty"]


class QuizSessionSerializer(serializers.ModelSerializer):
    chapter = ChapterSerializer()

    class Meta:
        model = QuizSession
        fields = [
            "id",
            "chapter",
            "started_at",
            "ended_at",
            "max_questions",
            "current_question_index",
            "total_questions",
            "num_correct",
            "overall_accuracy",
            "overall_attention_ratio",
            "overall_avg_response_time_ms",
            "webgazer_enabled",
            "calibration_quality",
        ]


class QuestionAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionAttempt
        fields = "__all__"


