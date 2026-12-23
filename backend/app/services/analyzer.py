import httpx
from pydantic import ValidationError

from app.core.config import Settings
from app.core.errors import AppError
from app.llm.factory import get_analyzer
from app.schemas.analysis import ResumeAnalysis

MAX_RESUME_CHARS = 30_000
MAX_JD_CHARS = 15_000
MAX_ATTEMPTS = 2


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


def _map_provider_error(exc: Exception, settings: Settings) -> AppError:
    if isinstance(exc, AppError):
        return exc
    if isinstance(exc, ValidationError):
        return AppError(
            502,
            "invalid_model_output",
            "The model returned data that did not match the expected report schema.",
        )
    if isinstance(exc, (httpx.TimeoutException, TimeoutError)):
        return AppError(
            504,
            "llm_timeout",
            "The analysis request timed out. Please try again.",
        )
    if isinstance(exc, (httpx.ConnectError, ConnectionError)):
        return AppError(
            503,
            "ollama_unavailable",
            "Could not connect to Ollama. Make sure Ollama is running locally.",
        )

    message = str(exc).lower()
    if "rate limit" in message or "429" in message or "rate_limit" in message:
        return AppError(
            429,
            "groq_rate_limit",
            "The AI service rate limit was reached. Please wait a moment and try again.",
        )
    if (
        "api key" in message
        or "api_key" in message
        or "unauthorized" in message
        or "401" in message
    ):
        return AppError(
            503,
            "missing_api_key",
            "GROQ_API_KEY is missing or invalid on the server.",
        )
    if "not found" in message and "model" in message:
        return AppError(
            503,
            "model_not_pulled",
            f"Ollama model '{settings.ollama_model}' is not available. "
            f"Run: ollama pull {settings.ollama_model}",
        )
    if "connect" in message or "connection refused" in message:
        return AppError(
            503,
            "ollama_unavailable",
            "Could not connect to Ollama. Make sure Ollama is running locally.",
        )
    return AppError(
        502,
        "analysis_failed",
        "Failed to generate the resume analysis. Please try again.",
    )


def run_analysis(
    resume_text: str,
    job_description: str | None,
    settings: Settings,
) -> ResumeAnalysis:
    """Validate text bounds, invoke the configured provider, and retry once on failure."""
    cleaned_resume, cleaned_jd = _validate_text_inputs(resume_text, job_description)
    analyze_fn = get_analyzer(settings)

    last_error: Exception | None = None
    for _attempt in range(MAX_ATTEMPTS):
        try:
            return analyze_fn(cleaned_resume, cleaned_jd, settings)
        except AppError:
            # Configuration errors like missing_api_key should fail immediately without retrying.
            raise
        except (ValidationError, Exception) as exc:
            last_error = exc

    assert last_error is not None
    raise _map_provider_error(last_error, settings) from last_error
