import json

from apps.users.ai_assistant import client
from .profile_ai import get_profile_data, generate_personalization


def add_trusted_urls(roadmap):
    """
    Add trusted learning and practice URLs to AI-generated stages.
    Gemini generates the content, but the backend controls the URLs.
    """

    for stage in roadmap.get("stages", []):
        title = stage.get("title", "").lower()
        skills = " ".join(stage.get("skills", [])).lower()

        stage_text = f"{title} {skills}"

        # Interview stages
        if stage.get("interview"):
            stage["learn_url"] = "/interview-prep/"
            stage["practice_url"] = ""
            continue

        # Django
        if "django" in stage_text:
            stage["learn_url"] = (
                "https://docs.djangoproject.com/en/stable/"
            )
            stage["practice_url"] = (
                "https://docs.djangoproject.com/en/stable/intro/tutorial01/"
            )

        # Database / SQL / PostgreSQL
        elif (
            "database" in stage_text
            or "sql" in stage_text
            or "postgres" in stage_text
        ):
            stage["learn_url"] = (
                "https://www.postgresql.org/docs/"
            )
            stage["practice_url"] = (
                "https://www.hackerrank.com/domains/sql"
            )

        # Async Python
        elif (
            "async" in stage_text
            or "asyncio" in stage_text
            or "concurrency" in stage_text
        ):
            stage["learn_url"] = (
                "https://docs.python.org/3/library/asyncio.html"
            )
            stage["practice_url"] = (
                "https://docs.python.org/3/library/asyncio.html"
            )

        # Testing
        elif (
            "test" in stage_text
            or "pytest" in stage_text
            or "tdd" in stage_text
        ):
            stage["learn_url"] = (
                "https://docs.pytest.org/"
            )
            stage["practice_url"] = (
                "https://docs.pytest.org/en/stable/getting-started.html"
            )

        # Docker
        elif (
            "docker" in stage_text
            or "container" in stage_text
        ):
            stage["learn_url"] = (
                "https://docs.docker.com/"
            )
            stage["practice_url"] = (
                "https://labs.play-with-docker.com/"
            )

        # CI/CD / GitHub Actions
        elif (
            "ci/cd" in stage_text
            or "github actions" in stage_text
            or "pipeline" in stage_text
        ):
            stage["learn_url"] = (
                "https://docs.github.com/en/actions"
            )
            stage["practice_url"] = (
                "https://docs.github.com/en/actions/tutorials"
            )

        # Security
        elif (
            "security" in stage_text
            or "owasp" in stage_text
            or "jwt" in stage_text
        ):
            stage["learn_url"] = (
                "https://owasp.org/www-project-api-security/"
            )
            stage["practice_url"] = (
                "https://owasp.org/www-project-api-security/"
            )

        # General Python fallback
        else:
            stage["learn_url"] = (
                "https://docs.python.org/3/"
            )
            stage["practice_url"] = (
                "https://www.hackerrank.com/domains/python"
            )

    return roadmap


def generate_ai_roadmap(user):

    profile_data = get_profile_data(user)

    prompt = f"""
You are the AI Career Engine for CareerPilot AI.

Analyze the user's profile and create a personalized career roadmap.

USER PROFILE:

Target Role:
{profile_data["target_role"]}

Experience Level:
{profile_data["experience_level"]}

Skills:
{profile_data["skills"]}

Education:
{profile_data["education"]}

Bio:
{profile_data["bio"]}


TASK:

First determine:

1. The user's current career level.
2. Their strongest relevant skills.
3. Their important skill gaps.
4. Their learning priorities.
5. Their interview priorities.

Then create a practical job-oriented roadmap based on that analysis.

IMPORTANT RULES:

- Do NOT assume the user is a beginner.
- Respect the user's actual experience level.
- Use the user's existing skills.
- Avoid repeating skills they already know unless advanced mastery is needed.
- Focus on genuine skill gaps.
- Keep everything relevant to the target role.
- Include practical projects appropriate for the user's level.
- Do not invent certifications.
- Do not invent company-specific requirements.
- Create 5 to 7 learning stages.
- Each stage should contain 3 to 5 skills.
- Do not generate URLs. The backend will add trusted URLs.

Return ONLY valid JSON in exactly this structure:

{{
    "career_level": "",
    "strengths": [],
    "skill_gaps": [],
    "learning_focus": [],
    "interview_focus": [],

    "role_name": "",
    "role_icon": "🧭",
    "description": "",
    "skills": [],

    "stages": [
        {{
            "number": "01",
            "title": "",
            "description": "",
            "skills": [],
            "learn_url": "",
            "practice_url": "",
            "interview": false
        }}
    ],

    "resources": [
        {{
            "name": "",
            "description": "",
            "url": "",
            "icon": "📚"
        }}
    ],

    "projects": [
        ["Project Name", "Project Description", "💻"]
    ]
}}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    text = response.text.strip()

    try:
        roadmap = json.loads(text)

        return add_trusted_urls(roadmap)

    except json.JSONDecodeError:
        return None