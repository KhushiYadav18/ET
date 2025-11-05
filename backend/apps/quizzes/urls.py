from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import ChapterViewSet, StartSessionView, SubmitAnswerView, SessionSummaryView, SessionListView

router = DefaultRouter()
router.register(r"chapters", ChapterViewSet, basename="chapters")

urlpatterns = [
    path("", include(router.urls)),
    path("sessions/start/", StartSessionView.as_view(), name="sessions-start"),
    path("sessions/<uuid:quiz_session_id>/answer/", SubmitAnswerView.as_view(), name="sessions-answer"),
    path("sessions/<uuid:quiz_session_id>/summary/", SessionSummaryView.as_view(), name="sessions-summary"),
    path("sessions/", SessionListView.as_view(), name="sessions-list"),
]


