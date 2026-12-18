import json

from apps.users.ai_assistant import client


def get_profile_data(user):
    from apps.users.models import UserProfile

    profile, _ = UserProfile.objects.get_or_create(user=user)

    return {
        "target_role": profile.target_role,
        "experience_level": profile.experience_level,
        "skills": profile.skills,
        "education": profile.education,
        "bio": profile.bio,
    }


def generate_personalization(user):
    profile_data = get_profile_data(user)

    prompt = f"""
You are the career personalization engine for CareerPilot AI.

Analyze this user's profile:

Target Role: {profile_data["target_role"]}
Experience Level: {profile_data["experience_level"]}
Skills: {profile_data["skills"]}
Education: {profile_data["education"]}
Bio: {profile_data["bio"]}

Determine the user's current career level and what they should focus on next.

Return ONLY valid JSON in exactly this format:

{{
    "career_level": "Beginner / Intermediate / Advanced",
    "strengths": [],
    "skill_gaps": [],
    "learning_focus": [],
    "interview_focus": []
}}

Rules:
- Personalize the result using the profile.
- Do not assume that every user is a beginner.
- A user with strong skills and experience should receive advanced recommendations.
- Keep recommendations relevant to the target role.
- Do not invent information that is not supported by the profile.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    text = response.text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "career_level": "Unknown",
            "strengths": [],
            "skill_gaps": [],
            "learning_focus": [],
            "interview_focus": []
        }