from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.analysis import PrioritizedSuggestion, ResumeAnalysis
from app.services.analyzer import MAX_RESUME_CHARS

client = TestClient(app)


def _sample_report() -> ResumeAnalysis:
    return ResumeAnalysis(
        summary="Strong backend engineering foundation.",
        strengths=["FastAPI REST API design"],
        gaps=["No quantified testing metrics"],
        suggestions=[
            PrioritizedSuggestion(
                priority="high",
                title="Add test metrics",
                detail="Mention pytest coverage and CI checks.",
            )
        ],
        matched_skills=["Python", "FastAPI"],
        missing_skills=["pytest"],
    )


def test_analyze_pasted_text_success() -> None:
    with patch("app.services.analyzer.analyze_with_ollama", return_value=_sample_report()):
        response = client.post(
            "/api/analyze",
            data={
                "resume_text": "Python FastAPI engineer",
                "job_description": "Need Python, FastAPI, pytest",
            },
        )
    assert response.status_code == 200
    body = response.json()
    assert body["summary"] == "Strong backend engineering foundation."
    assert body["matched_skills"] == ["Python", "FastAPI"]


def test_analyze_pdf_upload_success() -> None:
    with (
        patch("app.api.routes.analyze.extract_text_from_pdf", return_value="PDF resume text"),
        patch("app.services.analyzer.analyze_with_ollama", return_value=_sample_report()),
    ):
        response = client.post(
            "/api/analyze",
            files={"file": ("resume.pdf", b"%PDF-1.4 content", "application/pdf")},
        )
    assert response.status_code == 200
    assert response.json()["gaps"] == ["No quantified testing metrics"]


def test_analyze_empty_input_returns_400() -> None:
    response = client.post("/api/analyze", data={"resume_text": "   "})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "empty_input"


def test_analyze_overlong_text_returns_400() -> None:
    response = client.post(
        "/api/analyze",
        data={"resume_text": "a" * (MAX_RESUME_CHARS + 1)},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "resume_too_long"


def test_analyze_ollama_unavailable_returns_503() -> None:
    with patch(
        "app.services.analyzer.analyze_with_ollama",
        side_effect=httpx.ConnectError("Connection refused"),
    ):
        response = client.post("/api/analyze", data={"resume_text": "Valid resume"})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "ollama_unavailable"


def test_analyze_model_not_pulled_returns_503() -> None:
    with patch(
        "app.services.analyzer.analyze_with_ollama",
        side_effect=RuntimeError("model 'llama3:latest' not found"),
    ):
        response = client.post("/api/analyze", data={"resume_text": "Valid resume"})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "model_not_pulled"
