# AI Resume Screener API

[![Tests](https://github.com/ahmad-youness-2005/ai-resume-screener-api/actions/workflows/tests.yml/badge.svg)](https://github.com/ahmad-youness-2005/ai-resume-screener-api/actions/workflows/tests.yml)

AI Resume Screener API is a backend built with **FastAPI** that lets users upload their resume and get an AI-powered ATS review: a score from 0 to 100, a short summary, missing sections, formatting problems, weak or missing keywords, and clear recommendations. Users can also paste a job description to see how well the resume matches that role.

I built it as a portfolio project to practice clean API design, authentication, file handling, database modeling, a service layer, testing, and AI integration.

---

## Features

- Signup and login with JWT authentication (passwords hashed with bcrypt)
- Protected routes: users only see their own CVs and analyses
- CV upload for PDF and DOCX files, with type, size (5 MB max) and content validation
- Text extraction from PDF and DOCX files
- AI ATS analysis with OpenAI, optionally against a job description
- Analysis history for every uploaded CV
- Rate limiting on the AI analysis endpoint (5 requests per minute per user by default)
- Paginated CV list, CV download and CV delete (its analyses are deleted with it)
- PostgreSQL with SQLAlchemy models and Alembic migrations
- Automated tests with pytest (no database server or OpenAI key needed)
- Docker Compose setup for the API and PostgreSQL

---

## Tech Stack

- **Python 3.13**
- **FastAPI**
- **PostgreSQL**
- **SQLAlchemy**
- **Alembic**
- **Pydantic**
- **JWT** (python-jose)
- **Passlib / bcrypt**
- **OpenAI API**
- **SlowAPI** (rate limiting)
- **Pytest**
- **Docker & Docker Compose**

---

## Getting Started

### Option 1: Run with Docker (recommended)

**Requirements:** Docker Desktop (or Docker Engine + Docker Compose) and an OpenAI API key.

1. Copy the settings template:

   ```bash
   cp .env.example .env
   ```

2. Open `.env` and set at least:

   - `OPENAI_API_KEY`: your OpenAI API key
   - `JWT_SECRET_KEY`: a random secret of at least 32 characters (for example the output of `openssl rand -hex 32`)

   You don't need to change `DATABASE_URL`: Docker Compose points the API at its own PostgreSQL container.

3. Start the API and the database:

   ```bash
   docker compose up --build
   ```

   The container applies the database migrations (`alembic upgrade head`) before it starts the API.

4. Open the interactive docs at http://localhost:8000/docs.
   Click **Authorize** and log in with your email and password to try the protected endpoints.

Stop it with `docker compose down` (add `-v` to also delete the database volume).

### Option 2: Run locally

**Requirements:** Python 3.13, PostgreSQL 14+ and an OpenAI API key.

1. Create the database:

   ```sql
   CREATE DATABASE ats_cv_scanner;
   ```

2. Create a virtual environment and install the dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and fill in `DATABASE_URL`, `JWT_SECRET_KEY` and `OPENAI_API_KEY`.

4. Apply the migrations and start the API:

   ```bash
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

The API runs at http://localhost:8000 and the docs at http://localhost:8000/docs.

---

## Environment Variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `DATABASE_URL` | Yes | none | PostgreSQL connection URL (SQLAlchemy format) |
| `JWT_SECRET_KEY` | Yes | none | Secret used to sign JWTs; at least 32 characters, or the app refuses to start |
| `OPENAI_API_KEY` | Yes | none | OpenAI API key used for the analysis |
| `JWT_ALGORITHM` | No | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `60` | How long a login token is valid |
| `UPLOAD_DIR` | No | `uploads/cvs` | Where uploaded CV files are stored |
| `OPENAI_MODEL` | No | `gpt-4o-mini` | OpenAI model used for the analysis |
| `CORS_ORIGINS` | No | `http://localhost:3000,http://localhost:5173` | Comma-separated list of allowed frontend origins |
| `ATS_RATE_LIMIT` | No | `5/minute` | Rate limit for `POST /ats/analyze/{cv_id}`, per user |

Never commit a real `.env` file. `.env.example` is only a template.

---

## API Endpoints

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/health` | No | Health check |
| `POST` | `/auth/signup` | No | Create an account and receive a token |
| `POST` | `/auth/login` | No | Log in with email and password (JSON) and receive a token |
| `POST` | `/auth/token` | No | Same as login, as a form (used by the **Authorize** button in `/docs`) |
| `GET` | `/auth/me` | Yes | The logged-in user |
| `POST` | `/cv/upload` | Yes | Upload a PDF or DOCX CV (`multipart/form-data`, field `file`) |
| `GET` | `/cv/my-cvs?skip=0&limit=20` | Yes | Your uploaded CVs, paginated |
| `GET` | `/cv/{cv_id}/download` | Yes | Download one of your CVs |
| `DELETE` | `/cv/{cv_id}` | Yes | Delete a CV and its analyses |
| `POST` | `/ats/analyze/{cv_id}` | Yes | Run an AI ATS analysis; optional body `{ "job_description": "..." }` |
| `GET` | `/ats/results/{analysis_id}` | Yes | One analysis |
| `GET` | `/ats/cv/{cv_id}/results` | Yes | All analyses of a CV |

### Example

```bash
# 1. Sign up and keep the token
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"first_name": "Ahmad", "last_name": "Younes", "email": "ahmad@example.com", "password": "Ahmad123abc"}'

export TOKEN="paste-access_token-here"

# 2. Upload a CV
curl -X POST http://localhost:8000/cv/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@my-cv.pdf;type=application/pdf"

# 3. Analyze it (the job description is optional)
curl -X POST http://localhost:8000/ats/analyze/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"job_description": "Junior backend developer, Python, FastAPI, PostgreSQL"}'
```

Example analysis response:

```json
{
  "id": 1,
  "cv_file_id": 1,
  "ats_score": 78,
  "summary": "Clear backend-focused CV with relevant projects; a few keywords and sections are missing.",
  "missing_sections": ["Certifications"],
  "formatting_issues": ["Dates are formatted inconsistently"],
  "keyword_issues": ["Docker", "CI/CD"],
  "recommendations": ["Add measurable results to each project", "Mention Docker in the skills section"],
  "created_at": "2026-07-05T10:00:00Z"
}
```

---

## Running Tests

```bash
pytest
```

The tests use an in-memory SQLite database and mock the OpenAI call, so they need neither PostgreSQL nor an API key.
They cover signup, login and protected routes, CV upload validation (type, size and content), pagination, delete, and the analysis flow.

---

## Project Structure

```txt
ai-resume-screener-api/
├── alembic/                     # Database migrations
├── app/
│   ├── core/                    # Settings, exception handlers, rate limiter
│   ├── database/                # Database connection and session setup
│   ├── dependencies/            # FastAPI dependencies (current user)
│   ├── models/                  # SQLAlchemy models
│   ├── routers/                 # API route handlers
│   ├── schemas/                 # Pydantic request and response schemas
│   ├── services/                # Business logic, including the OpenAI analysis
│   ├── utils/                   # File, text extraction, JWT and password helpers
│   └── main.py                  # FastAPI app entry point
├── tests/                       # Automated tests
├── uploads/                     # Uploaded CV files (ignored by Git)
├── .env.example
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```
