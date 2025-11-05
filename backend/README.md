# ITS-aware JEE Chemistry Quiz – Backend

Python 3.11+, Django 5, DRF, SimpleJWT, CORS. SQLite for dev (Postgres-ready).

## Setup

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt

# Django init
python manage.py makemigrations
python manage.py migrate

# Seed chapters + questions
python manage.py load_questions

# Run server
python manage.py runserver
```

## Environment

Create a `.env` next to `manage.py` with:

```
SECRET_KEY=change-me
DEBUG=true
ALLOWED_HOSTS=*

# For Postgres (optional)
# DB_ENGINE=django.db.backends.postgresql
# DB_NAME=quizdb
# DB_USER=postgres
# DB_PASSWORD=postgres
# DB_HOST=127.0.0.1
# DB_PORT=5432

ACCESS_TOKEN_MIN=60
REFRESH_TOKEN_DAYS=7
CORS_ALLOW_ALL_ORIGINS=true

OPENROUTER_API_KEY=
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-4o-mini
```

## Endpoints

- Auth (no auth required):
  - POST `/api/auth/register/`
  - POST `/api/auth/login/`
  - POST `/api/auth/token/refresh/`
- Authenticated:
  - GET `/api/auth/me/`
  - GET `/api/quizzes/chapters/`
  - POST `/api/quizzes/sessions/start/`
  - POST `/api/quizzes/sessions/{id}/answer/`
  - GET `/api/quizzes/sessions/{id}/summary/`
  - GET `/api/quizzes/sessions/`

## Notes
- First question is always easy. ITS adjusts ability based on attention + correctness.
- Summary is generated post-session; falls back if no LLM key provided.


