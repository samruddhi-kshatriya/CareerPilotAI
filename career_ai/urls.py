from django.urls import path

from .views import (
    learning_roadmap_page,
    interview_prep_page,
    interview_session_page,
)


urlpatterns = [
    path(
        "learning-roadmap/",
        learning_roadmap_page,
        name="learning_roadmap",
    ),

    path(
        "interview-prep/",
        interview_prep_page,
        name="interview_prep",
    ),

    path(
        "interview-session/",
        interview_session_page,
        name="interview_session",
    ),
]