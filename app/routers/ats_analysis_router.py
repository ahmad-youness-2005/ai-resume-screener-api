from typing import List

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.rate_limiter import limiter
from app.database.db import get_db
from app.dependencies.auth_dependency import get_current_user
from app.models.users_model import User
from app.schemas.ats_analysis_schema import AnalyzeCVRequest, ATSAnalysisResponse
from app.services.ats_analysis_service import ATSAnalysisService


router = APIRouter(
    prefix="/ats",
    tags=["ATS Analysis"],
)


@router.post("/analyze/{cv_id}", response_model=ATSAnalysisResponse)
@limiter.limit(settings.ATS_RATE_LIMIT)
def analyze_cv(
    request: Request,
    cv_id: int,
    body: AnalyzeCVRequest = AnalyzeCVRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return ATSAnalysisService.analyze_cv(
        cv_id=cv_id,
        current_user=current_user,
        db=db,
        job_description=body.job_description,
    )


@router.get("/results/{analysis_id}", response_model=ATSAnalysisResponse)
def get_analysis_result(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return ATSAnalysisService.get_analysis_by_id(
        analysis_id=analysis_id,
        current_user=current_user,
        db=db,
    )


@router.get("/cv/{cv_id}/results", response_model=List[ATSAnalysisResponse])
def get_cv_analysis_results(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return ATSAnalysisService.get_cv_analysis_results(
        cv_id=cv_id,
        current_user=current_user,
        db=db,
    )
