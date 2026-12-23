import httpx
from pydantic import ValidationError

from app.core.config import Settings
from app.core.errors import AppError
from app.llm.ollama_provider import analyze_with_ollama
from app.schemas.analysis import ResumeAnalysis

MAX_RESUME_CHARS = 30_000
MAX_JD_CHARS = 15_000


def _validate_text_inputs(resume_text: str, job_description: str | None) -> tuple[str, str | None]:
    cleaned_resume = resume_text.strip()
    if not cleaned_resume:
        raise AppError(
            400,
            "empty_input",
            "Please upload a PDF resume or paste your resume text.",
        )

    if len(cleaned_resume) > MAX_RESUME_CHARS:
        raise AppError(
            400,
            "resume_too_long",
            f"Resume text exceeds the {MAX_RESUME_CHARS:,}-character limit.",
        )

    cleaned_jd = (job_description or "").strip() or None
    if cleaned_jd and len(cleaned_jd) > MAX_JD_CHARS:
        raise AppError(
            400,
            "job_description_too_long",
            f"Job description exceeds the {MAX_JD_CHARS:,}-character limit.",
        )

    return cleaned_resume, cleaned_jd


def run_analysis(
    resume_text: str,
    job_description: str | None,
    settings: Settings,
) -> ResumeAnalysis:
    """Validate text bounds and run structured analysis against the configured provider."""
    cleaned_resume, cleaned_jd = _validate_text_inputs(resume_text, job_description)

    try:
        return analyze_with_ollama(cleaned_resume, cleaned_jd, settings)
    except ValidationError as exc:
        raise AppError(
            502,
            "invalid_model_output",
            "The model returned data that did not match the expected report schema.",
        ) from exc
    except (httpx.ConnectError, ConnectionError) as exc:
        raise AppError(
            503,
            "ollama_unavailable",
            "Could not connect to Ollama. Make sure Ollama is running locally.",
        ) from exc
    except (httpx.TimeoutException, TimeoutError) as exc:
        raise AppError(
            504,
            "llm_timeout",
            "The analysis request timed out. Please try again.",
        ) from exc
    except Exception as exc:
        message = str(exc).lower()
        if "not found" in message and "model" in message:
            raise AppError(
                503,
                "model_not_pulled",
                f"Ollama model '{settings.ollama_model}' is not available. Run: ollama pull {settings.ollama_model}",
            ) from exc
        if "connect" in message or "connection refused" in message:
            raise AppError(
                503,
                "ollama_unavailable",
                "Could not connect to Ollama. Make sure Ollama is running locally.",
            ) from exc
        raise AppError(
            502,
            "analysis_failed",
            "Failed to generate the resume analysis. Please try again.",
        ) from exc
