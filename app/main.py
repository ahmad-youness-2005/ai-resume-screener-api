import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.middleware import SlowAPIMiddleware

from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.rate_limiter import limiter
from app.routers import auth_router
from app.routers import cv_file_router
from app.routers import ats_analysis_router


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

app = FastAPI(
    title="AI Resume ATS Scanner API",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(auth_router.router)
app.include_router(cv_file_router.router)
app.include_router(ats_analysis_router.router)


@app.get("/")
def root():
    return {"message": "AI Resume ATS Scanner API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
