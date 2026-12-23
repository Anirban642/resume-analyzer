from unittest.mock import MagicMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient

from app.core.errors import AppError
from app.core.rate_limit import reset_rate_limits
from app.main import app
from app.schemas.analysis import PrioritizedSuggestion, ResumeAnalysis
from app.services.analyzer import MAX_RESUME_CHARS

client = TestClient(app)


@pytest.fixture(autouse=True)
def _clear_limits() -> None:
    reset_rate_limits()


def _sample_report() -> ResumeAnalysis:
    return ResumeAnalysis(
        summary="Strong backend engineering foundation.",
        ats_score=80,
        ats_score_note="Clear structure with core backend keywords present.",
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
    mock_fn = MagicMock(return_value=_sample_report())
    with patch("app.services.analyzer.get_analyzer", return_value=mock_fn):
        response = client.post(
            "/api/analyze",
            data={
                "resume_text": "Python FastAPI engineer",
                "job_description": "Need Python, FastAPI, pytest",
            },
        )
    assert response.status_code == 200
    assert response.json()["summary"] == "Strong backend engineering foundation."


def test_analyze_retries_once_and_succeeds() -> None:
    mock_fn = MagicMock(side_effect=[RuntimeError("transient error"), _sample_report()])
    with patch("app.services.analyzer.get_analyzer", return_value=mock_fn):
        response = client.post("/api/analyze", data={"resume_text": "Valid resume"})
    assert response.status_code == 200
    assert mock_fn.call_count == 2


def test_analyze_pdf_upload_success() -> None:
    mock_fn = MagicMock(return_value=_sample_report())
    with (
        patch("app.api.routes.analyze.extract_text_from_pdf", return_value="PDF resume text"),
        patch("app.services.analyzer.get_analyzer", return_value=mock_fn),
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
    mock_fn = MagicMock(side_effect=httpx.ConnectError("Connection refused"))
    with patch("app.services.analyzer.get_analyzer", return_value=mock_fn):
        response = client.post("/api/analyze", data={"resume_text": "Valid resume"})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "ollama_unavailable"


def test_analyze_groq_rate_limit_returns_429() -> None:
    mock_fn = MagicMock(side_effect=RuntimeError("Error code: 429 - rate_limit_exceeded"))
    with patch("app.services.analyzer.get_analyzer", return_value=mock_fn):
        response = client.post("/api/analyze", data={"resume_text": "Valid resume"})
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "groq_rate_limit"


def test_analyze_missing_api_key_fails_without_retry() -> None:
    mock_fn = MagicMock(
        side_effect=AppError(503, "missing_api_key", "GROQ_API_KEY is not configured.")
    )
    with patch("app.services.analyzer.get_analyzer", return_value=mock_fn):
        response = client.post("/api/analyze", data={"resume_text": "Valid resume"})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "missing_api_key"
    assert mock_fn.call_count == 1
