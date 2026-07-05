from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, Text
from sqlalchemy.orm import relationship

from app.database.db import Base


class ATSAnalysis(Base):
    __tablename__ = "ats_analyses"

    id = Column(Integer, primary_key=True, index=True)

    cv_file_id = Column(Integer, ForeignKey("cv_files.id", ondelete="CASCADE"), nullable=False)
    cv_file = relationship("CVFile", back_populates="ats_analyses")

    ats_score = Column(Integer, nullable=False)

    summary = Column(Text, nullable=True)

    missing_sections = Column(JSON, nullable=True)
    formatting_issues = Column(JSON, nullable=True)
    keyword_issues = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )