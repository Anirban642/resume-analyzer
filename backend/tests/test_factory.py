from app.core.config import Settings
from app.llm.factory import get_analyzer
from app.llm.groq_provider import analyze_with_groq
from app.llm.ollama_provider import analyze_with_ollama


def test_get_analyzer_returns_ollama() -> None:
    settings = Settings(_env_file=None, llm_provider="ollama")
    assert get_analyzer(settings) is analyze_with_ollama


def test_get_analyzer_returns_groq() -> None:
    settings = Settings(_env_file=None, llm_provider="groq")
    assert get_analyzer(settings) is analyze_with_groq
