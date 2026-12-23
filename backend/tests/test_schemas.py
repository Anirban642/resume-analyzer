import pytest
from pydantic import ValidationError

from app.schemas.analysis import PrioritizedSuggestion, ResumeAnalysis


def test_resume_analysis_valid() -> None:
    report = ResumeAnalysis(
        summary="Strong Python backend foundation.",
        ats_score=82,
        ats_score_note="Clear section structure with most core backend keywords present.",
        strengths=["FastAPI experience"],
        gaps=["No testing metrics"],
        suggestions=[
            PrioritizedSuggestion(
                priority="high",
                title="Add pytest coverage",
                detail="Quantify automated tests for your FastAPI endpoints.",
            )
        ],
        matched_skills=["Python", "FastAPI"],
        missing_skills=["pytest"],
    )
    assert report.ats_score == 82
    assert report.suggestions[0].priority == "high"
    assert report.matched_skills == ["Python", "FastAPI"]


def test_resume_analysis_forbids_extra_fields() -> None:
    with pytest.raises(ValidationError):
        ResumeAnalysis(
            summary="Summary",
            ats_score=70,
            ats_score_note="Baseline estimate.",
            strengths=[],
            gaps=[],
            suggestions=[],
            matched_skills=[],
            missing_skills=[],
            unexpected_field="nope",  # type: ignore[call-arg]
        )


def test_resume_analysis_rejects_out_of_range_ats_score() -> None:
    with pytest.raises(ValidationError):
        ResumeAnalysis(
            summary="Summary",
            ats_score=105,
            ats_score_note="Invalid score.",
            strengths=[],
            gaps=[],
            suggestions=[],
            matched_skills=[],
            missing_skills=[],
        )


def test_prioritized_suggestion_rejects_invalid_priority() -> None:
    with pytest.raises(ValidationError):
        PrioritizedSuggestion(
            priority="urgent",  # type: ignore[arg-type]
            title="Fix",
            detail="Details",
        )
