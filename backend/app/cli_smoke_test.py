"""Quick manual smoke test for Phase 2 against a running local Ollama instance."""

import json

from app.core.config import get_settings
from app.llm.ollama_provider import analyze_with_ollama

SAMPLE_RESUME = """
Anirban Das - Software Engineer
Skills: Python, FastAPI, Angular, TypeScript, PostgreSQL, Docker
Experience:
- Built a REST API with FastAPI and PostgreSQL handling user authentication and CRUD workflows.
- Developed responsive frontend views in Angular with standalone components and signals.
Education: B.Tech in Computer Science and Engineering (2027)
"""

SAMPLE_JD = """
Junior Backend Engineer
Requirements: Python, FastAPI, PostgreSQL, Docker, automated testing with pytest, CI/CD pipelines.
"""


def main() -> None:
    settings = get_settings()
    report = analyze_with_ollama(SAMPLE_RESUME, SAMPLE_JD, settings)
    print(json.dumps(report.model_dump(), indent=2))


if __name__ == "__main__":
    main()
