# 🚀 CareerPilot AI

CareerPilotAI is a Django career-planning web application. Users can create a career profile, explore jobs, track applications, analyze resumes, identify skill gaps, generate learning roadmaps, and prepare for interviews with AI assistance.

## Backend structure

```text
backend/
├── apps/
│   └── users/              # User accounts, profiles, jobs, applications, and auth API
│       ├── migrations/     # Database schema migrations
│       ├── models.py       # User, UserProfile, Job, and Application models
│       ├── views.py        # Account API and AI assistant endpoint
│       ├── urls.py         # /api/users/ routes
│       └── tests.py        # User API and page tests
├── backend/                # Django project configuration
│   ├── settings.py         # Settings, installed apps, database, templates, static/media
│   ├── urls.py             # Main web routes and URL includes
│   ├── asgi.py
│   └── wsgi.py
├── career_ai/              # Career roadmap and interview preparation
│   ├── migrations/
│   ├── roadmap_ai.py
│   ├── interview_ai.py
│   ├── views.py
│   └── urls.py
├── templates/              # Django HTML templates for the web interface
├── media/                  # Uploaded files, including resumes
├── staticfiles/             # Collected static assets
├── .env.example             # Safe environment-variable template
├── manage.py                # Django management commands
└── requirements.txt         # Python dependencies
```

The local SQLite database is stored in `db.sqlite3`.

## Features

| Area | Description |
| --- | --- |
| Accounts | Email-based registration and login; new users are signed in and taken to their profile |
| Career profile | Set target role, experience, education, skills, bio, and resume |
| Dashboard | Review profile readiness and career activity |
| Jobs | Explore job listings, view details, and apply |
| Skill gap | Review skill gaps for career goals |
| Resume tools | Upload/remove a resume and use resume analysis |
| AI career tools | Generate learning roadmaps, interview questions, and assistant responses |

## Routes

### Web pages

| Method | URL | Purpose | Sign-in required |
| --- | --- | --- | --- |
| GET | `/` | Home | No |
| GET | `/register/` | Registration page | No |
| GET | `/login/` | Login page | No |
| GET | `/dashboard/` | Career dashboard | Yes |
| GET, POST | `/profile/` | View or update career profile | Yes |
| GET | `/jobs/` | Explore jobs | Yes |
| GET | `/jobs/<job_id>/` | View job details | Yes |
| GET, POST | `/jobs/<job_id>/apply/` | Apply for a job | Yes |
| GET | `/skill-gap/` | Skill-gap tools | Yes |
| GET | `/applications/` | View applications | Yes |
| GET, POST | `/resume/` | Resume page/upload | Yes |
| POST | `/resume/remove/` | Remove uploaded resume | Yes |
| GET | `/resume-analyzer/` | Resume analysis | Yes |
| GET | `/learning-roadmap/` | AI learning roadmap | Yes |
| GET | `/interview-prep/` | Interview preparation | Yes |
| GET | `/interview-session/` | Interview session | Yes |
| GET | `/settings/` | User settings | Yes |
| POST | `/ai-assistant/` | AI assistant endpoint | Yes |
| GET | `/admin/` | Django administration | Staff |

### Account API

| Method | URL | Purpose |
| --- | --- | --- |
| POST | `/api/users/register/` | Create an account and initialize its profile |
| POST | `/api/users/login/` | Authenticate an account |

## Dependencies

Dependencies are listed in `requirements.txt`.

| Package | Use |
| --- | --- |
| Django | Web framework, authentication, ORM, templates, and admin |
| google-genai | Gemini-powered career AI features |
| python-dotenv | Load local environment variables from `.env` |
| pypdf | Read PDF resume content |
| gunicorn | WSGI server |
| whitenoise | Serve static files in deployment |

## Requirements

- Python
- pip

## Setup on Windows

Run these commands from the directory containing `manage.py`:

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a local environment file:

```cmd
copy .env.example .env
```

Set these values in `.env`:

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Private Django signing key |
| `DJANGO_DEBUG` | Enable/disable Django debug mode; defaults to `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed host names |
| `GEMINI_API_KEY` | Gemini API key for AI features |

Keep `.env` private and never commit or share its contents. `.env.example` is the safe template; replace placeholder values only in your local `.env`.

Apply database migrations and start the development server:

```cmd
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

## Tests

Run the Django test suite with:

```cmd
python manage.py test
```
