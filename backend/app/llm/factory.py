from collections.abc import Callable

from app.core.config import Settings
from app.core.errors import AppError
from app.llm.groq_provider import analyze_with_groq
from app.llm.ollama_provider import analyze_with_ollama
from app.schemas.analysis import ResumeAnalysis

AnalyzerFn = Callable[[str, str | None, Settings], ResumeAnalysis]


def get_analyzer(settings: Settings) -> AnalyzerFn:
    """Return the analysis function matching settings.llm_provider."""
    if settings.llm_provider == "ollama":
        return analyze_with_ollama
    if settings.llm_provider == "groq":
        return analyze_with_groq
    raise AppError(
        500,
        "invalid_provider",
        f"Unsupported LLM_PROVIDER: '{settings.llm_provider}'. Use 'ollama' or 'groq'.",
    )
