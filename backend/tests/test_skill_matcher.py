from app.schemas.analysis import ExtractedSkill, PrioritizedSuggestion, ResumeAnalysis
from app.services.skill_matcher import (
    classify_skills,
    filter_report_with_classification,
    load_skill_map,
)


def _status_map(classified) -> dict[str, str]:
    return {item.name.lower(): item.status for item in classified}


def test_react_only_implies_html_css_javascript() -> None:
    resume = "Built dashboards with React.js for internal teams."
    extracted = [ExtractedSkill(name="React.js", evidence_quote="Built dashboards with React.js")]
    required = ["React", "HTML", "CSS", "JavaScript"]

    result = _status_map(classify_skills(extracted, required, resume, load_skill_map()))

    assert result["react"] == "stated"
    assert result["html"] == "implied"
    assert result["css"] == "implied"
    assert result["javascript"] == "implied"


def test_rest_api_and_database_marks_auth_as_verify() -> None:
    resume = "Designed RESTful API endpoints backed by PostgreSQL database tables."
    extracted = [
        ExtractedSkill(name="RESTful API", evidence_quote="Designed RESTful API endpoints"),
        ExtractedSkill(name="PostgreSQL", evidence_quote="backed by PostgreSQL database"),
    ]
    required = ["REST API", "Database", "Authentication", "Authorization"]

    result = _status_map(classify_skills(extracted, required, resume, load_skill_map()))

    assert result["rest api"] == "stated"
    assert result["database"] == "stated"
    assert result["authentication"] == "verify"
    assert result["authorization"] == "verify"


def test_rest_api_without_database_keeps_auth_missing() -> None:
    resume = "Built a stateless RESTful API for unit conversions."
    extracted = [ExtractedSkill(name="RESTful API", evidence_quote="stateless RESTful API")]
    required = ["REST API", "Authentication", "Authorization"]

    result = _status_map(classify_skills(extracted, required, resume, load_skill_map()))

    assert result["rest api"] == "stated"
    assert result["authentication"] == "missing"
    assert result["authorization"] == "missing"


def test_html_only_never_implies_react() -> None:
    resume = "Maintained static HTML pages for a school club website."
    extracted = [ExtractedSkill(name="HTML", evidence_quote="static HTML pages")]
    required = ["HTML", "React"]

    result = _status_map(classify_skills(extracted, required, resume, load_skill_map()))

    assert result["html"] == "stated"
    assert result["react"] == "missing"


def test_java_is_never_treated_as_javascript() -> None:
    resume = "Developed backend utilities in Java."
    extracted = [ExtractedSkill(name="Java", evidence_quote="backend utilities in Java")]
    required = ["Java", "JavaScript"]

    classified = classify_skills(extracted, required, resume, load_skill_map())
    result = _status_map(classified)

    assert result["java"] == "stated"
    assert result["javascript"] == "missing"

    raw_report = ResumeAnalysis(
        summary="Solid Java backend experience.",
        ats_score=70,
        ats_score_note="Good alignment on Java fundamentals.",
        strengths=["Java backend utilities"],
        gaps=["Missing Java experience", "No JavaScript listed"],
        suggestions=[
            PrioritizedSuggestion(
                priority="medium",
                title="Add JavaScript projects",
                detail="Include frontend work if applicable.",
            )
        ],
        matched_skills=["Java"],
        missing_skills=["Java", "JavaScript"],
    )
    filtered = filter_report_with_classification(raw_report, classified, load_skill_map())

    assert "Java" not in filtered.missing_skills
    assert "JavaScript" in filtered.missing_skills
    assert all("java experience" not in gap.lower() for gap in filtered.gaps)
    assert any("javascript" in gap.lower() for gap in filtered.gaps)


def test_invented_skill_with_fake_quote_is_dropped() -> None:
    resume = "Worked with Python and FastAPI to serve JSON responses."
    extracted = [
        ExtractedSkill(name="Python", evidence_quote="Worked with Python and FastAPI"),
        ExtractedSkill(name="Kubernetes", evidence_quote="Deployed clusters on Kubernetes"),
    ]
    required = ["Python", "Kubernetes"]

    result = _status_map(classify_skills(extracted, required, resume, load_skill_map()))

    assert result["python"] == "stated"
    assert result["kubernetes"] == "missing"
