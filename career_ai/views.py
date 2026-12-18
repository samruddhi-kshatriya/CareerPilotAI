from django.shortcuts import render, redirect

from apps.users.models import UserProfile

from .roadmap_ai import generate_ai_roadmap
from .interview_ai import generate_interview_questions


def learning_roadmap_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    try:
        roadmap = generate_ai_roadmap(request.user)
    except Exception:
        roadmap = None

    if not roadmap:
        roadmap = {
            "role_name": "Career Roadmap",
            "role_icon": "🧭",
            "description": (
                "Your personalized career roadmap "
                "could not be generated right now."
            ),
            "skills": [],
            "stages": [],
            "resources": [],
            "projects": [],
        }

    return render(
        request,
        "learning_roadmap.html",
        {
            "user": request.user,
            "target_role": roadmap["role_name"],
            "roadmap": roadmap,
        }
    )


def interview_prep_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    target_role = (
        profile.target_role.strip()
        if profile.target_role
        else "Software Engineer"
    )

    try:
        question_bank = generate_interview_questions(
            request.user,
            target_role
        )
    except Exception:
        question_bank = {
            "technical": [],
            "hr": [],
            "mixed": [],
        }

    return render(
        request,
        "interview_prep.html",
        {
            "user": request.user,
            "target_role": target_role,
            "question_bank": question_bank,
        }
    )


def interview_session_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    role_slug = request.GET.get(
        "role",
        "software-engineer"
    )

    interview_type = request.GET.get(
        "type",
        "technical"
    )

    # Convert the role selected in the UI
    # into a clean role name for the AI.
    role_map = {
        "software-engineer": "Software Engineer",
        "python-developer": "Python Developer",
        "frontend-developer": "Frontend Developer",
        "backend-developer": "Backend Developer",
        "full-stack-developer": "Full Stack Developer",
        "data-analyst": "Data Analyst",
        "data-scientist": "Data Scientist",
        "ai-ml-engineer": "AI/ML Engineer",
        "devops-engineer": "DevOps Engineer",
        "cloud-engineer": "Cloud Engineer",
        "cybersecurity-engineer": "Cybersecurity Engineer",
        "java-developer": "Java Developer",
        "mobile-developer": "Mobile Developer",
    }

    selected_role = role_map.get(
        role_slug,
        role_slug.replace("-", " ").title()
    )

    try:
        question_bank = generate_interview_questions(
            request.user,
            selected_role
        )
    except Exception:
        question_bank = {
            "technical": [],
            "hr": [],
            "mixed": [],
        }

    if interview_type not in question_bank:
        interview_type = "technical"

    questions = question_bank.get(
        interview_type,
        []
    )

    return render(
        request,
        "interview_session.html",
        {
            "user": request.user,
            "role": selected_role,
            "interview_type": interview_type,
            "questions": questions,
        }
    )