from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CVUploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    file_type: str
    file_size: int
    upload_status: str
    created_at: datetime


CVListResponse = CVUploadResponse


class PaginatedCVListResponse(BaseModel):
    items: list[CVListResponse]
    total: int
    skip: int
    limit: int
