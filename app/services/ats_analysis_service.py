from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.ats_analysis_model import ATSAnalysis
from app.models.cv_file_model import CVFile
from app.models.users_model import User
from app.services.ai_analysis_service import AIAnalysisService
from app.utils.cv_text_extractor import extract_text_from_cv


class ATSAnalysisService:
    @staticmethod
    def analyze_cv(
        cv_id: int,
        current_user: User,
        db: Session,
        job_description: str | None = None,
    ):
        cv_file = (
            db.query(CVFile)
            .filter(
                CVFile.id == cv_id,
                CVFile.user_id == current_user.id,
            )
            .first()
        )

        if not cv_file:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="CV file not found",
            )

        try:
            cv_text = extract_text_from_cv(cv_file.file_path)
        except (ValueError, OSError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to extract text from CV",
            )

        if not cv_text or len(cv_text.strip()) < 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Could not extract enough text from this CV. "
                    "Please upload a text-based PDF or DOCX file."
                ),
            )

        ai_result = AIAnalysisService.analyze_cv_text(
            cv_text=cv_text,
            job_description=job_description,
        )

        analysis = ATSAnalysis(
            cv_file_id=cv_file.id,
            ats_score=ai_result["ats_score"],
            summary=ai_result["summary"],
            missing_sections=ai_result["missing_sections"],
            formatting_issues=ai_result["formatting_issues"],
            keyword_issues=ai_result["keyword_issues"],
            recommendations=ai_result["recommendations"],
        )

        try:
            db.add(analysis)
            db.commit()
            db.refresh(analysis)
        except SQLAlchemyError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save ATS analysis",
            )

        return analysis

    @staticmethod
    def get_analysis_by_id(
        analysis_id: int,
        current_user: User,
        db: Session,
    ):
        analysis = (
            db.query(ATSAnalysis)
            .join(CVFile, ATSAnalysis.cv_file_id == CVFile.id)
            .filter(
                ATSAnalysis.id == analysis_id,
                CVFile.user_id == current_user.id,
            )
            .first()
        )

        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ATS analysis result not found",
            )

        return analysis

    @staticmethod
    def get_cv_analysis_results(
        cv_id: int,
        current_user: User,
        db: Session,
    ):
        cv_file = (
            db.query(CVFile)
            .filter(
                CVFile.id == cv_id,
                CVFile.user_id == current_user.id,
            )
            .first()
        )

        if not cv_file:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="CV file not found",
            )

        return (
            db.query(ATSAnalysis)
            .filter(ATSAnalysis.cv_file_id == cv_id)
            .order_by(ATSAnalysis.created_at.desc())
            .all()
        )
