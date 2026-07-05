from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.cv_file_model import CVFile
from app.models.users_model import User
from app.utils.file_utils import (
    ensure_upload_directory,
    generate_unique_filename,
    remove_file_if_exists,
    save_upload_stream,
    validate_cv_file,
    validate_file_content,
)


class CVFileService:
    @staticmethod
    def upload_cv(file: UploadFile, current_user: User, db: Session):
        validate_cv_file(file)

        ensure_upload_directory(settings.UPLOAD_DIR)

        unique_filename = generate_unique_filename(file)
        file_path = Path(settings.UPLOAD_DIR) / unique_filename

        try:
            file_size = save_upload_stream(file.file, file_path)
            validate_file_content(file_path, file.content_type)
        except HTTPException:
            remove_file_if_exists(file_path)
            raise
        except OSError:
            remove_file_if_exists(file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save uploaded CV file",
            )

        cv_file = CVFile(
            user_id=current_user.id,
            original_filename=file.filename or unique_filename,
            file_path=str(file_path),
            file_type=file.content_type,
            file_size=file_size,
            upload_status="uploaded",
        )

        try:
            db.add(cv_file)
            db.commit()
            db.refresh(cv_file)
        except SQLAlchemyError:
            db.rollback()
            remove_file_if_exists(file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save CV metadata",
            )

        return cv_file

    @staticmethod
    def get_user_cvs(
        current_user: User,
        db: Session,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[CVFile], int]:
        query = db.query(CVFile).filter(CVFile.user_id == current_user.id)
        total = query.count()

        cv_files = (
            query.order_by(CVFile.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        return cv_files, total

    @staticmethod
    def get_cv_file(cv_id: int, current_user: User, db: Session) -> CVFile:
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

        return cv_file

    @staticmethod
    def download_cv(cv_id: int, current_user: User, db: Session) -> FileResponse:
        cv_file = CVFileService.get_cv_file(cv_id, current_user, db)
        file_path = Path(cv_file.file_path)

        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="CV file not found",
            )

        return FileResponse(
            path=file_path,
            filename=cv_file.original_filename,
            media_type=cv_file.file_type,
        )

    @staticmethod
    def delete_cv(cv_id: int, current_user: User, db: Session) -> dict:
        cv_file = CVFileService.get_cv_file(cv_id, current_user, db)
        file_path = Path(cv_file.file_path)

        try:
            db.delete(cv_file)
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete CV file",
            )

        remove_file_if_exists(file_path)

        return {"message": "CV file deleted successfully"}
