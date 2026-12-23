from unittest.mock import MagicMock, patch

from app.core.config import Settings
from app.llm.ollama_provider import analyze_with_ollama
from app.schemas.analysis import PrioritizedSuggestion, ResumeAnalysis


def _sample_report() -> ResumeAnalysis:
    return ResumeAnalysis(
        summary="Solid full-stack profile.",
        ats_score=78,
        ats_score_note="Clear project list but lacks quantified metrics.",
        strengths=["Clear project list"],
        gaps=["Missing quantified impact"],
        suggestions=[
            PrioritizedSuggestion(
                priority="high",
                title="Add metrics",
                detail="Include latency or user counts.",
            )
        ],
        matched_skills=["Python"],
        missing_skills=["CI/CD"],
    )


def test_analyze_with_ollama_passes_num_ctx_and_returns_model() -> None:
    settings = Settings(_env_file=None, ollama_num_ctx=8192, ollama_model="llama3:latest")
    expected = _sample_report()

    mock_chain = MagicMock()
    mock_chain.invoke.return_value = expected

    with patch("app.llm.ollama_provider.create_ollama_chain", return_value=mock_chain):
        result = analyze_with_ollama("Resume text", "Job description", settings)

    assert result == expected
    mock_chain.invoke.assert_called_once()
    call_args = mock_chain.invoke.call_args[0][0]
    assert call_args["resume_text"] == "Resume text"
    assert call_args["job_description"] == "Job description"


def test_analyze_with_ollama_without_jd() -> None:
    settings = Settings(_env_file=None)
    expected = _sample_report()

    mock_chain = MagicMock()
    mock_chain.invoke.return_value = expected

    with patch("app.llm.ollama_provider.create_ollama_chain", return_value=mock_chain):
        analyze_with_ollama("Resume text", None, settings)

    call_args = mock_chain.invoke.call_args[0][0]
    assert call_args["job_description"] == "None provided."
    assert call_args["jd_clause"] == ""
