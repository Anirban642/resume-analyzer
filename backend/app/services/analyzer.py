import re

import httpx

from app.core.config import Settings, get_settings
from app.core.errors import AppError
from app.llm.factory import get_analyzer
from app.schemas.analysis import (
    ExtractedRequirement,
    ExtractedSkill,
    ResumeAnalysis,
)
from app.services.skill_matcher import (
    check_experience,
    classify_requirements,
    detect_contradictions,
    filter_report_with_classification,
    load_skill_map,
)

MAX_RESUME_CHARS = get_settings().max_resume_chars


def _build_requirements_from_report(
    report: ResumeAnalysis,
) -> list[ExtractedRequirement]:
    """Build a deduplicated requirement list from the report's matched/missing skills."""
    seen: set[str] = set()
    requirements: list[ExtractedRequirement] = []
    for name in [*report.matched_skills, *report.missing_skills]:
        cleaned = name.strip()
        key = cleaned.lower()
        if not cleaned or key in seen:
            continue
        seen.add(key)
        requirements.append(
            ExtractedRequirement(label=cleaned, tier="must", alternatives=[cleaned])
        )
    return requirements


def _expand_requirement(
    label: str,
    tier: str,
    alternatives: list[str] | None = None,
) -> list[ExtractedRequirement]:
    """Split compound 'A with B' into separate requirements and 'A or B' into alternatives."""
    if alternatives and len(alternatives) > 1:
        return [ExtractedRequirement(label=label, tier=tier, alternatives=alternatives)]

    parts = [part.strip() for part in re.split(r"\s+with\s+|\s+and\s+|/", label) if part.strip()]
    out: list[ExtractedRequirement] = []
    for part in parts:
        if " or " in part:
            alts = [a.strip() for a in part.split(" or ") if a.strip()]
            out.append(ExtractedRequirement(label=part, tier=tier, alternatives=alts))
        else:
            out.append(ExtractedRequirement(label=part, tier=tier, alternatives=[part]))
    return out


def _apply_deterministic_post_processing(
    report: ResumeAnalysis,
    resume_text: str,
    job_description: str | None,
) -> ResumeAnalysis:
    """Enforce deterministic classification, experience check, and JD contradictions."""
    skill_map = load_skill_map()

    if report.classified_skills:
        requirements = []
        for item in report.classified_skills:
            requirements.extend(_expand_requirement(item.name, item.tier, item.alternatives))
    else:
        requirements = _build_requirements_from_report(report)

    extracted = [
        ExtractedSkill(name=s, evidence_quote=s) for s in report.matched_skills if s.strip()
    ]
    classified = classify_requirements(extracted, requirements, resume_text, skill_map)
    filtered = filter_report_with_classification(report, classified, skill_map)

    exp_check = check_experience(resume_text, job_description)
    contradictions = detect_contradictions(job_description)

    return filtered.model_copy(
        update={
            "experience_check": exp_check,
            "contradictions": contradictions,
        }
    )


def _map_provider_error(exc: Exception) -> AppError:
    message = str(exc)
    if isinstance(exc, httpx.ConnectError):
        return AppError(503, "ollama_unavailable", "LLM provider is unavailable.")
    if "429" in message or "rate_limit" in message.lower():
        return AppError(429, "groq_rate_limit", "Rate limit exceeded. Please try again shortly.")
    return AppError(502, "analysis_failed", f"Analysis failed: {message}")


def run_analysis(
    resume_text: str,
    job_description: str | None,
    settings: Settings,
) -> ResumeAnalysis:
    """Validate input, run the configured LLM provider with 1 retry, and apply code rules."""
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

    cleaned_jd = job_description.strip() if job_description else None
    provider = get_analyzer(settings)

    last_exc: Exception | None = None
    for _ in range(2):
        try:
            report = provider(cleaned_resume, cleaned_jd, settings)
            return _apply_deterministic_post_processing(report, cleaned_resume, cleaned_jd)
        except AppError:
            raise
        except Exception as exc:
            last_exc = exc

    assert last_exc is not None
    raise _map_provider_error(last_exc)
