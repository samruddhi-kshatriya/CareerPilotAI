from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from apps.users.views import ai_assistant

from .views import (
    home,
    register_page,
    login_page,
    dashboard_page,
    profile_page,
    job_explorer_page,
    job_details_page,
    skill_gap_page,
    apply_job,
    applications_page,
    resume_page,
    remove_resume,
    resume_analyzer_page,
    settings_page
)


urlpatterns = [
    path("", home, name="home"),
    path("register/", register_page, name="register"),
    path("login/", login_page, name="login"),
    path("dashboard/", dashboard_page, name="dashboard"),
    path("profile/", profile_page, name="profile"),

    path("jobs/", job_explorer_page, name="job_explorer"),
    path("jobs/<int:job_id>/", job_details_page, name="job_details"),
    path("jobs/<int:job_id>/apply/", apply_job, name="apply_job"),

    path("skill-gap/", skill_gap_page, name="skill_gap"),
    path("applications/", applications_page, name="applications"),

    path("resume/", resume_page, name="resume"),
    path("resume/remove/", remove_resume, name="remove_resume"),
    path("resume-analyzer/", resume_analyzer_page, name="resume_analyzer"),

   path("settings/",settings_page, name="settings"),
   path("ai-assistant/", ai_assistant, name="ai_assistant"),

    path("admin/", admin.site.urls),

    path("", include("career_ai.urls")),

    path("api/users/", include("apps.users.urls")),
]


urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)