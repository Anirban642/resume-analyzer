import json
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.schemas.analysis import ResumeAnalysis


def test_analyze_stream_emits_real_stages_and_complete() -> None:
    fake_result = ResumeAnalysis(
        summary="Matched Python and FastAPI.",
        ats_score=80,
        ats_score_note="Test note",
        strengths=["Python"],
        gaps=[],
        suggestions=[],
        matched_skills=["Python", "FastAPI"],
        missing_skills=[],
        classified_skills=[],
    )

    client = TestClient(app)
    with patch("app.api.routes.analyze.run_analysis", return_value=fake_result):
        response = client.post(
            "/api/analyze/stream",
            data={
                "resume_text": "Skills: Python, FastAPI",
                "job_description": "Must have: Python, FastAPI",
            },
        )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")

    events = [
        json.loads(line.removeprefix("data: "))
        for line in response.text.splitlines()
        if line.startswith("data: ")
    ]
    stages = [e["stage"] for e in events]
    assert "reading_file" in stages
    assert "extracting_skills" in stages
    assert "reading_job" in stages
    assert "matching" in stages
    assert "writing_report" in stages
    assert stages[-1] == "complete"
    assert events[-1]["result"]["ats_score"] == 80


def test_analyze_stream_emits_error_on_empty_input() -> None:
    client = TestClient(app)
    response = client.post("/api/analyze/stream", data={})
    assert response.status_code == 200
    events = [
        json.loads(line.removeprefix("data: "))
        for line in response.text.splitlines()
        if line.startswith("data: ")
    ]
    assert events[-1]["stage"] == "error"
    assert events[-1]["code"] == "empty_input"
