import json
import logging
import re

from fastapi import HTTPException, status
from openai import OpenAI

from app.core.config import settings


logger = logging.getLogger(__name__)

client = OpenAI(api_key=settings.OPENAI_API_KEY)


class AIAnalysisService:
    @staticmethod
    def analyze_cv_text(cv_text: str, job_description: str | None = None) -> dict:
        job_section = ""
        if job_description and job_description.strip():
            job_section = f"""
JOB DESCRIPTION:
\"\"\"
{job_description.strip()}
\"\"\"

When a job description is provided:
- Score how well the CV matches the role.
- keyword_issues should focus on missing keywords from the job description.
- recommendations should include job-specific improvements.
"""

        prompt = f"""
You are an expert ATS resume analyzer.

Analyze the following CV text and return ONLY valid JSON.

The JSON must have this exact structure:
{{
  "ats_score": 0,
  "summary": "",
  "missing_sections": [],
  "formatting_issues": [],
  "keyword_issues": [],
  "recommendations": []
}}

Rules:
- ats_score must be an integer between 0 and 100.
- summary must be short and professional.
- missing_sections must be a list of missing important CV sections.
- formatting_issues must be a list of formatting or readability problems.
- keyword_issues must be a list of missing or weak ATS keywords.
- recommendations must be a list of clear improvement steps.
- Do not include markdown.
- Do not include explanations outside JSON.
{job_section}
CV TEXT:
\"\"\"
{cv_text}
\"\"\"
"""

        try:
            response = client.responses.create(
                model=settings.OPENAI_MODEL,
                input=prompt,
            )
            result_text = response.output_text.strip()

            if result_text.startswith("```"):
                result_text = re.sub(r"^```(?:json)?\s*", "", result_text)
                result_text = re.sub(r"\s*```$", "", result_text)

            result = json.loads(result_text)

        except json.JSONDecodeError:
            logger.exception("AI response was not valid JSON")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="AI response was not valid JSON",
            )
        except Exception:
            logger.exception("Failed to analyze CV using OpenAI")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to analyze CV using AI",
            )

        return AIAnalysisService._validate_ai_result(result)

    @staticmethod
    def _validate_ai_result(result: dict) -> dict:
        required_fields = [
            "ats_score",
            "summary",
            "missing_sections",
            "formatting_issues",
            "keyword_issues",
            "recommendations",
        ]

        for field in required_fields:
            if field not in result:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"AI response missing field: {field}",
                )

        ats_score = result["ats_score"]

        if not isinstance(ats_score, int):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="AI ats_score must be an integer",
            )

        if ats_score < 0:
            result["ats_score"] = 0

        if ats_score > 100:
            result["ats_score"] = 100

        for field in [
            "missing_sections",
            "formatting_issues",
            "keyword_issues",
            "recommendations",
        ]:
            if not isinstance(result[field], list):
                result[field] = []

        if not isinstance(result["summary"], str):
            result["summary"] = "CV analysis completed."

        return result
