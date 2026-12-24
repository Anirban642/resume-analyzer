"""Run 5 sample resumes through local Ollama and print deterministic skill classifications."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_ollama import ChatOllama

from app.core.config import get_settings
from app.schemas.analysis import SkillExtraction
from app.services.skill_matcher import classify_skills, load_skill_map

SAMPLES = [
    {
        "label": "1. React.js frontend developer",
        "resume": (
            "Frontend Developer. Built responsive dashboards and reusable components using "
            "React.js and Tailwind CSS. Integrated frontend state with RESTful API endpoints."
        ),
        "jd": (
            "Looking for a Frontend Engineer skilled in React, JavaScript, HTML, CSS, TypeScript."
        ),
    },
    {
        "label": "2. FastAPI + PostgreSQL backend",
        "resume": (
            "Backend Intern. Built FastAPI microservices backed by PostgreSQL database tables "
            "and wrote automated unit tests using pytest."
        ),
        "jd": (
            "Backend Engineer: Python, FastAPI, REST API, Database, Authentication, Authorization."
        ),
    },
    {
        "label": "3. REST API without database",
        "resume": (
            "Software Engineer. Developed stateless REST API endpoints in Express.js for PDF "
            "parsing and JSON formatting."
        ),
        "jd": "Need Express, Node.js, REST API, Authentication, Authorization.",
    },
    {
        "label": "4. Static HTML only",
        "resume": (
            "Student Volunteer. Maintained static HTML pages and updated event schedules on the "
            "college club website."
        ),
        "jd": "Junior Web Developer: HTML, CSS, JavaScript, React.",
    },
    {
        "label": "5. Java backend (no JavaScript)",
        "resume": (
            "Java Developer. Built CLI tools and object-oriented backend services in Java with "
            "MySQL database persistence."
        ),
        "jd": "Looking for Java, SQL, Database, JavaScript, React.",
    },
]


def main() -> None:
    settings = get_settings()
    llm = ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0,
    ).with_structured_output(SkillExtraction)

    skill_map = load_skill_map()

    for sample in SAMPLES:
        prompt = (
            "Extract every skill written in the resume with a short exact quote copied verbatim "
            "from the resume, and list every required skill from the job description.\n\n"
            f"Resume:\n{sample['resume']}\n\n"
            f"Job description:\n{sample['jd']}"
        )
        extraction: SkillExtraction = llm.invoke(prompt)
        classified = classify_skills(
            extraction.resume_skills,
            extraction.required_skills,
            sample["resume"],
            skill_map,
        )
        print(f"\n=== {sample['label']} ===")
        print(json.dumps([c.model_dump() for c in classified], indent=2))


if __name__ == "__main__":
    main()
