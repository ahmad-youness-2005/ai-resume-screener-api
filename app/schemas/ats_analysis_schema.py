from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AnalyzeCVRequest(BaseModel):
    job_description: str | None = Field(default=None, max_length=10000)


class ATSAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cv_file_id: int
    ats_score: int
    summary: str | None = None
    missing_sections: Any | None = None
    formatting_issues: Any | None = None
    keyword_issues: Any | None = None
    recommendations: Any | None = None
    created_at: datetime
