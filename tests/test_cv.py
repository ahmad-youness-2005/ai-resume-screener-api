from io import BytesIO
from unittest.mock import patch


MINIMAL_PDF = b"""%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >> endobj
4 0 obj << /Length 44 >> stream
BT /F1 12 Tf 100 700 Td (Hello World) Tj ET
endstream endobj
xref
0 5
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000214 00000 n
trailer << /Size 5 /Root 1 0 R >>
startxref
308
%%EOF
"""

SAMPLE_CV_TEXT = "Software Engineer with ten years of experience building scalable APIs. " * 3


def test_upload_cv(client, auth_headers, tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.cv_file_service.settings.UPLOAD_DIR", str(tmp_path))

    response = client.post(
        "/cv/upload",
        headers=auth_headers,
        files={"file": ("resume.pdf", BytesIO(MINIMAL_PDF), "application/pdf")},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["original_filename"] == "resume.pdf"
    assert "file_path" not in data


def test_upload_rejects_invalid_type(client, auth_headers):
    response = client.post(
        "/cv/upload",
        headers=auth_headers,
        files={"file": ("resume.txt", BytesIO(b"hello"), "text/plain")},
    )
    assert response.status_code == 400


def test_upload_rejects_oversized_file(client, auth_headers, tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.cv_file_service.settings.UPLOAD_DIR", str(tmp_path))

    oversized = MINIMAL_PDF + (b"x" * (5 * 1024 * 1024))
    response = client.post(
        "/cv/upload",
        headers=auth_headers,
        files={"file": ("resume.pdf", BytesIO(oversized), "application/pdf")},
    )

    assert response.status_code == 400
    assert list(tmp_path.iterdir()) == []


def test_upload_rejects_invalid_content_and_cleans_up(client, auth_headers, tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.cv_file_service.settings.UPLOAD_DIR", str(tmp_path))

    response = client.post(
        "/cv/upload",
        headers=auth_headers,
        files={"file": ("resume.pdf", BytesIO(b"not-a-pdf"), "application/pdf")},
    )

    assert response.status_code == 400
    assert list(tmp_path.iterdir()) == []


def test_list_cvs_paginated(client, auth_headers, tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.cv_file_service.settings.UPLOAD_DIR", str(tmp_path))

    client.post(
        "/cv/upload",
        headers=auth_headers,
        files={"file": ("resume.pdf", BytesIO(MINIMAL_PDF), "application/pdf")},
    )

    response = client.get("/cv/my-cvs", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1


def test_delete_cv(client, auth_headers, tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.cv_file_service.settings.UPLOAD_DIR", str(tmp_path))

    upload_response = client.post(
        "/cv/upload",
        headers=auth_headers,
        files={"file": ("resume.pdf", BytesIO(MINIMAL_PDF), "application/pdf")},
    )
    cv_id = upload_response.json()["id"]

    delete_response = client.delete(f"/cv/{cv_id}", headers=auth_headers)
    assert delete_response.status_code == 200

    list_response = client.get("/cv/my-cvs", headers=auth_headers)
    assert list_response.json()["total"] == 0


@patch("app.services.ats_analysis_service.extract_text_from_cv")
@patch("app.services.ai_analysis_service.AIAnalysisService.analyze_cv_text")
def test_analyze_cv(mock_analyze, mock_extract, client, auth_headers, tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.cv_file_service.settings.UPLOAD_DIR", str(tmp_path))

    mock_extract.return_value = SAMPLE_CV_TEXT
    mock_analyze.return_value = {
        "ats_score": 82,
        "summary": "Strong CV with good structure.",
        "missing_sections": [],
        "formatting_issues": [],
        "keyword_issues": ["Python"],
        "recommendations": ["Add more metrics."],
    }

    upload_response = client.post(
        "/cv/upload",
        headers=auth_headers,
        files={"file": ("resume.pdf", BytesIO(MINIMAL_PDF), "application/pdf")},
    )
    cv_id = upload_response.json()["id"]

    analyze_response = client.post(
        f"/ats/analyze/{cv_id}",
        headers=auth_headers,
        json={"job_description": "Looking for a Python developer."},
    )

    assert analyze_response.status_code == 200
    data = analyze_response.json()
    assert data["ats_score"] == 82
    mock_analyze.assert_called_once()
