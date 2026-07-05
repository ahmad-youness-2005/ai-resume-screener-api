# AI Resume Screener API

AI Resume Screener API is a backend application built with **FastAPI** that allows users to upload resumes, analyze them using AI, and receive ATS-focused feedback such as resume score, strengths, weaknesses, and improvement suggestions.

This project was built as a portfolio backend project to demonstrate clean API design, authentication, file handling, database modeling, service-layer architecture, testing, and AI integration.

---

## Features

- User signup and login
- JWT-based authentication
- Password hashing with bcrypt
- Protected API routes
- CV upload endpoint
- PDF and DOCX file validation
- Resume text extraction
- AI-powered ATS resume analysis
- ATS score generation
- Resume strengths and weaknesses
- Improvement suggestions
- Analysis history per uploaded CV
- PostgreSQL database integration
- SQLAlchemy ORM models
- Alembic database migrations
- Clean service-layer structure
- Automated tests with pytest
- Environment-based configuration

---

## Docker

The app can be run with Docker Compose. It starts PostgreSQL and the API together. Make sure `.env` exists with your OpenAI key and JWT secret before starting.

The API will be available on port 8000.

---

- **Python**
- **FastAPI**
- **PostgreSQL**
- **SQLAlchemy**
- **Alembic**
- **Pydantic**
- **JWT**
- **Passlib / bcrypt**
- **OpenAI API**
- **Pytest**

---

## Project Structure

```txt
AI-Resume/
│
├── alembic/                     # Database migrations
├── app/
│   ├── core/                    # App configuration and security settings
│   ├── database/                # Database connection and session setup
│   ├── dependencies/            # FastAPI dependencies
│   ├── models/                  # SQLAlchemy database models
│   ├── routers/                 # API route handlers
│   ├── schemas/                 # Pydantic request and response schemas
│   ├── services/                # Business logic layer
│   ├── utils/                   # Helper functions
│   └── main.py                  # FastAPI app entry point
│
├── tests/                       # Automated tests
├── uploads/                     # Uploaded CV files, ignored by Git
├── .env.example                 
├── .gitignore
├── alembic.ini
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md