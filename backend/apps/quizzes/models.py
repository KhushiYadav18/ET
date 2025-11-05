import uuid
from django.conf import settings
from django.db import models


class Chapter(models.Model):
    id = models.BigAutoField(primary_key=True)
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:  # pragma: no cover
        return self.name


class Question(models.Model):
    DIFF_CHOICES = (
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    chapter = models.ForeignKey(Chapter, related_name="questions", on_delete=models.CASCADE)
    external_id = models.CharField(max_length=100, blank=True, null=True)
    text = models.TextField()
    options = models.JSONField()
    correct_option_index = models.IntegerField()
    explanation = models.TextField(blank=True)
    difficulty = models.CharField(max_length=10, choices=DIFF_CHOICES)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):  # pragma: no cover
        if not isinstance(self.options, list) or len(self.options) != 4:
            raise ValueError("options must be a list of exactly 4 strings")
        if self.correct_option_index not in [0, 1, 2, 3]:
            raise ValueError("correct_option_index must be 0..3")


class QuizSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="quiz_sessions", on_delete=models.CASCADE)
    chapter = models.ForeignKey(Chapter, related_name="quiz_sessions", on_delete=models.PROTECT)

    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    max_questions = models.IntegerField(default=15)
    current_ability = models.IntegerField(default=0)
    current_question_index = models.IntegerField(default=0)

    total_questions = models.IntegerField(default=0)
    num_correct = models.IntegerField(default=0)
    overall_accuracy = models.FloatField(null=True, blank=True)
    overall_attention_ratio = models.FloatField(null=True, blank=True)
    overall_avg_response_time_ms = models.IntegerField(null=True, blank=True)

    webgazer_enabled = models.BooleanField(default=True)
    calibration_quality = models.FloatField(null=True, blank=True)
    device_info = models.TextField(blank=True)

    summary_text = models.TextField(blank=True)
    summary_generated_at = models.DateTimeField(null=True, blank=True)

    settings = models.JSONField(default=dict)


class QuestionAttempt(models.Model):
    DIFF_CHOICES = Question.DIFF_CHOICES

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz_session = models.ForeignKey(QuizSession, related_name="attempts", on_delete=models.CASCADE)
    question = models.ForeignKey(Question, related_name="attempts", on_delete=models.PROTECT)
    question_index = models.IntegerField()

    difficulty_at_attempt = models.CharField(max_length=10, choices=DIFF_CHOICES)
    ability_before = models.IntegerField()
    ability_after = models.IntegerField()

    started_at = models.DateTimeField()
    submitted_at = models.DateTimeField()
    response_time_ms = models.IntegerField()

    selected_option_index = models.IntegerField(null=True, blank=True)
    is_correct = models.BooleanField()
    was_skipped = models.BooleanField(default=False)

    attention_ratio = models.FloatField(null=True, blank=True)
    off_screen_ratio = models.FloatField(null=True, blank=True)
    off_screen_duration_ms = models.IntegerField(null=True, blank=True)
    num_gaze_samples = models.IntegerField(default=0)
    num_on_task_samples = models.IntegerField(default=0)
    num_off_task_samples = models.IntegerField(default=0)
    option_changes = models.IntegerField(default=0)
    flagged_low_attention = models.BooleanField(default=False)

    raw_attention_trace = models.JSONField(null=True, blank=True)


