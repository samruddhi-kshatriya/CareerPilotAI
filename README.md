# CareerPilotAI

CareerPilotAI is a Django web application for career planning. It includes user accounts and profiles, job exploration and applications, skill-gap tools, resume analysis, AI career roadmaps, and an AI assistant.

## Requirements

- Python
- pip

## Setup on Windows

From this directory, create and activate a virtual environment, then install the dependencies:

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a local environment file from the example:

```cmd
copy .env.example .env
```

Set `DJANGO_SECRET_KEY` to a private value in `.env`. Add a `GEMINI_API_KEY` if you want to use the AI features. Never commit `.env` or share its contents.

Apply database migrations and start the development server:

```cmd
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

## Main areas

- Account registration, login, and career profiles
- Job exploration and applications
- Skill-gap tools and resume analysis
- AI-generated career roadmaps and an AI assistant
