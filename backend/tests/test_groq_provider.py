from unittest.mock import MagicMock, patch

import pytest

from app.core.config import Settings
from app.core.errors import AppError
from app.llm.groq_provider import analyze_with_groq, create_groq_chain
from app.schemas.analysis import PrioritizedSuggestion, ResumeAnalysis


def _sample_report() -> ResumeAnalysis:
    return ResumeAnalysis(
        summary="Strong Groq test profile.",
        ats_score=84,
        ats_score_note="Good alignment with core backend requirements.",
        strengths=["Clean API design"],
        gaps=["Needs more metrics"],
        suggestions=[
            PrioritizedSuggestion(
                priority="medium",
                title="Add metrics",
                detail="Quantify throughput improvements.",
            )
        ],
        matched_skills=["Python"],
        missing_skills=["Docker"],
    )


def test_create_groq_chain_missing_key_raises_app_error() -> None:
    settings = Settings(_env_file=None, llm_provider="groq", groq_api_key="   ")
    with pytest.raises(AppError) as exc_info:
        create_groq_chain(settings)
    assert exc_info.value.status_code == 503
    assert exc_info.value.code == "missing_api_key"


def test_analyze_with_groq_returns_structured_report() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        groq_api_key="gsk_test_key",
        groq_model="openai/gpt-oss-20b",
    )
    expected = _sample_report()

    mock_chain = MagicMock()
    mock_chain.invoke.return_value = expected

    with patch("app.llm.groq_provider.create_groq_chain", return_value=mock_chain):
        result = analyze_with_groq("Resume text", "Job description", settings)

    assert result == expected
    mock_chain.invoke.assert_called_once()
