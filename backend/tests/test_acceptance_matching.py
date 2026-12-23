from app.schemas.analysis import ExtractedRequirement, ExtractedSkill
from app.services.skill_matcher import (
    check_experience,
    classify_requirements,
    compute_must_have_counts,
    detect_contradictions,
    load_skill_map,
)


def test_acceptance_full_resume_and_jd_matrix() -> None:
    resume = (
        "Software Engineer with under 1 year of work experience. "
        "Skills: Python, SQL, TypeScript, JavaScript, FastAPI, React, REST APIs, "
        "PostgreSQL, Docker, RAG, LLM APIs, LangGraph."
    )
    jd = (
        "Entry level developer needed (on-site and remote-first). "
        "3+ years experience required. "
        "Must have: TypeScript, Python, REST API, LLM APIs, RAG, Docker, "
        "Django or FastAPI, PostgreSQL or MySQL, HTML5, CSS3, "
        "Responsive design, Authentication, Authorization, "
        "Angular with TypeScript, Java with Spring Boot. "
        "Good to have: Kubernetes, AWS, CI/CD, Redis, LangChain, pytest."
    )

    # Deliberately omit TypeScript from LLM extraction to verify raw-text fallback.
    extracted = [
        ExtractedSkill(name="Python", evidence_quote="Skills: Python"),
        ExtractedSkill(name="React", evidence_quote="React, REST APIs"),
        ExtractedSkill(name="FastAPI", evidence_quote="FastAPI, React"),
        ExtractedSkill(name="PostgreSQL", evidence_quote="PostgreSQL, Docker"),
    ]
    requirements = [
        ExtractedRequirement(label="TypeScript", tier="must", alternatives=["TypeScript"]),
        ExtractedRequirement(label="Python", tier="must", alternatives=["Python"]),
        ExtractedRequirement(label="REST API", tier="must", alternatives=["REST API"]),
        ExtractedRequirement(label="LLM APIs", tier="must", alternatives=["LLM APIs"]),
        ExtractedRequirement(label="RAG", tier="must", alternatives=["RAG"]),
        ExtractedRequirement(label="Docker", tier="must", alternatives=["Docker"]),
        ExtractedRequirement(
            label="Django or FastAPI", tier="must", alternatives=["Django", "FastAPI"]
        ),
        ExtractedRequirement(
            label="PostgreSQL or MySQL", tier="must", alternatives=["PostgreSQL", "MySQL"]
        ),
        ExtractedRequirement(label="HTML5", tier="must", alternatives=["HTML5"]),
        ExtractedRequirement(label="CSS3", tier="must", alternatives=["CSS3"]),
        ExtractedRequirement(
            label="Responsive design", tier="must", alternatives=["Responsive design"]
        ),
        ExtractedRequirement(
            label="Authentication", tier="must", alternatives=["Authentication"]
        ),
        ExtractedRequirement(label="Authorization", tier="must", alternatives=["Authorization"]),
        ExtractedRequirement(label="Angular with TypeScript", tier="must"),
        ExtractedRequirement(label="Java with Spring Boot", tier="must"),
        ExtractedRequirement(label="Kubernetes", tier="good", alternatives=["Kubernetes"]),
        ExtractedRequirement(label="AWS", tier="good", alternatives=["AWS"]),
        ExtractedRequirement(label="CI/CD", tier="good", alternatives=["CI/CD"]),
        ExtractedRequirement(label="Redis", tier="good", alternatives=["Redis"]),
        ExtractedRequirement(label="LangChain", tier="good", alternatives=["LangChain"]),
        ExtractedRequirement(label="pytest", tier="good", alternatives=["pytest"]),
    ]

    classified = classify_requirements(extracted, requirements, resume, load_skill_map())
    status = {item.name: item.status for item in classified}

    # Stated
    for name in [
        "TypeScript",
        "Python",
        "REST API",
        "LLM APIs",
        "RAG",
        "Docker",
        "Django or FastAPI",
        "PostgreSQL or MySQL",
    ]:
        assert status[name] == "stated", f"Expected {name} stated, got {status[name]}"

    # Implied
    assert status["HTML5"] == "implied"
    assert status["CSS3"] == "implied"

    # Verify
    assert status["Responsive design"] == "verify"
    assert status["Authentication"] == "verify"
    assert status["Authorization"] == "verify"

    # Split "A with B" checks
    assert status["Angular"] == "missing"
    assert status["Java"] == "missing"
    assert status["Spring Boot"] == "missing"

    # Good-to-have missing
    for name in ["Kubernetes", "AWS", "CI/CD", "Redis", "LangChain", "pytest"]:
        assert status[name] == "missing", f"Expected {name} missing, got {status[name]}"

    met, total, verify_count = compute_must_have_counts(classified)
    assert total > 0
    assert met >= 10
    assert verify_count == 3

    exp = check_experience(resume, jd)
    assert exp.status == "not met"

    contradictions = detect_contradictions(jd)
    topics = {c.topic for c in contradictions}
    assert "Experience level conflict" in topics
    assert "Work location conflict" in topics
