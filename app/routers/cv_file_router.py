from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.dependencies.auth_dependency import get_current_user
from app.models.users_model import User
from app.schemas.cv_file_schema import CVUploadResponse, PaginatedCVListResponse
from app.services.cv_file_service import CVFileService


router = APIRouter(
    prefix="/cv",
    tags=["CV Files"],
)


@router.post("/upload", response_model=CVUploadResponse, status_code=201)
def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CVFileService.upload_cv(
        file=file,
        current_user=current_user,
        db=db,
    )


@router.get("/my-cvs", response_model=PaginatedCVListResponse)
def get_my_cvs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cv_files, total = CVFileService.get_user_cvs(
        current_user=current_user,
        db=db,
        skip=skip,
        limit=limit,
    )

    return PaginatedCVListResponse(
        items=cv_files,
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/{cv_id}/download")
def download_cv(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CVFileService.download_cv(
        cv_id=cv_id,
        current_user=current_user,
        db=db,
    )


@router.delete("/{cv_id}")
def delete_cv(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CVFileService.delete_cv(
        cv_id=cv_id,
        current_user=current_user,
        db=db,
    )
