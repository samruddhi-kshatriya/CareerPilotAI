import json

from apps.users.ai_assistant import client
from .profile_ai import get_profile_data


def clean_json_response(text):
    text = text.strip()

    if text.startswith("```"):
        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

    return text


def generate_interview_questions(user, selected_role):

    profile_data = get_profile_data(user)

    prompt = f"""
You are the AI Interview Preparation Engine for CareerPilot AI.

Generate interview questions specifically for the role selected
by the user.

SELECTED INTERVIEW ROLE:
{selected_role}

USER PROFILE:

Profile Target Role:
{profile_data["target_role"]}

Experience Level:
{profile_data["experience_level"]}

Skills:
{profile_data["skills"]}

Education:
{profile_data["education"]}

Bio:
{profile_data["bio"]}


IMPORTANT:

The SELECTED INTERVIEW ROLE is the primary role.

Even if the user's profile target role is different,
generate questions ONLY for the selected interview role.

For example:

Python Developer:
Focus on Python, OOP, Django, REST APIs, SQL,
backend development, debugging and testing.

Frontend Developer:
Focus on JavaScript, React, HTML, CSS,
browser concepts, state management and API integration.

Data Analyst:
Focus on SQL, Python, statistics, data cleaning,
visualization and analytical reasoning.

DevOps Engineer:
Focus on Linux, Git, Docker, CI/CD, cloud,
deployment, networking and monitoring.

AI/ML Engineer:
Focus on Python, machine learning, statistics,
model evaluation, data preprocessing and deployment.

Full Stack Developer:
Focus on frontend, backend, APIs, databases,
authentication and deployment.

These are examples only.
Always adapt to the actual selected role.


EXPERIENCE LEVEL:

Respect the user's actual experience level.

Beginner:
Focus on fundamentals and practical basics.

Intermediate:
Focus on deeper concepts, projects and problem solving.

Advanced:
Focus on architecture, optimization, scalability
and advanced real-world scenarios.


TASK:

Generate exactly:

5 technical questions
5 HR questions
5 mixed questions


TECHNICAL QUESTIONS:

Questions must test technical knowledge relevant
to the SELECTED INTERVIEW ROLE.

Use the user's listed skills where relevant.


HR QUESTIONS:

Include questions about:
- motivation
- communication
- teamwork
- career goals
- strengths and weaknesses
- handling challenges

Keep them relevant to the selected role.


MIXED QUESTIONS:

Combine technical knowledge with:
- projects
- real-world scenarios
- problem solving
- debugging
- decision making


IMPORTANT RULES:

- Do not use a generic question bank.
- Do not repeat questions.
- Do not create questions for another role.
- Do not assume technologies unrelated to the selected role.
- Questions must be different when the selected role changes.
- Do not invent the user's experience.
- Return ONLY valid JSON.


JSON FORMAT:

{{
    "technical": [],
    "hr": [],
    "mixed": []
}}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    text = clean_json_response(response.text)

    try:
        questions = json.loads(text)

        return {
            "technical": questions.get("technical", [])[:5],
            "hr": questions.get("hr", [])[:5],
            "mixed": questions.get("mixed", [])[:5],
        }

    except json.JSONDecodeError:
        return {
            "technical": [],
            "hr": [],
            "mixed": [],
        }