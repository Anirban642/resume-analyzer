from app.services.analyzer import _expand_requirement
from app.services.skill_matcher import check_experience, detect_contradictions


def test_check_experience_no_jd_returns_none() -> None:
    assert check_experience("3 years Python experience", None) is None


def test_check_experience_no_years_in_jd_returns_none() -> None:
    assert check_experience("3 years Python experience", "Must know Python and FastAPI.") is None


def test_check_experience_months_not_met() -> None:
    result = check_experience(
        "13 months internship experience building APIs.",
        "Must have 3+ years of software development experience.",
    )
    assert result is not None
    assert result.required_years == 3.0
    assert result.candidate_years == 1.08
    assert result.status == "not met"


def test_check_experience_years_met() -> None:
    result = check_experience(
        "4 yrs building backend services in Python.",
        "Requires 3+ years of experience.",
    )
    assert result is not None
    assert result.required_years == 3.0
    assert result.candidate_years == 4.0
    assert result.status == "met"


def test_check_experience_unclear_when_resume_omits_duration() -> None:
    result = check_experience(
        "Built REST APIs with FastAPI and PostgreSQL.",
        "Requires 2+ years of experience.",
    )
    assert result is not None
    assert result.required_years == 2.0
    assert result.candidate_years is None
    assert result.status == "unclear"


def test_detect_contradictions_none_when_jd_empty() -> None:
    assert detect_contradictions(None) == []


def test_detect_contradictions_returns_list() -> None:
    contradictions = detect_contradictions(
        "Entry level developer role. Must have 3+ years of production experience."
    )
    assert isinstance(contradictions, list)


def test_expand_requirement_preserves_explicit_alternatives() -> None:
    expanded = _expand_requirement("Database", "must", ["PostgreSQL", "MySQL"])
    assert len(expanded) == 1
    assert expanded[0].label == "Database"
    assert expanded[0].tier == "must"
    assert expanded[0].alternatives == ["PostgreSQL", "MySQL"]


def test_expand_requirement_splits_with_and_or() -> None:
    expanded = _expand_requirement("Python with Django or FastAPI", "must")
    assert [r.label for r in expanded] == ["Python", "Django or FastAPI"]
    assert expanded[0].alternatives == ["Python"]
    assert expanded[1].alternatives == ["Django", "FastAPI"]


def test_expand_requirement_splits_and_and_slash() -> None:
    expanded = _expand_requirement("HTML5/CSS3 and responsive design", "must")
    assert [r.label for r in expanded] == ["HTML5", "CSS3", "responsive design"]
    assert all(len(r.alternatives) == 1 for r in expanded)
