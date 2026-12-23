import json
import re
from pathlib import Path
from typing import Any

from app.schemas.analysis import ClassifiedSkill, ExtractedSkill, ResumeAnalysis, SkillStatus

DEFAULT_SKILL_MAP_PATH = Path(__file__).resolve().parent.parent / "data" / "skill_map.json"


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def load_skill_map(path: Path = DEFAULT_SKILL_MAP_PATH) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def normalize_skill(name: str, skill_map: dict[str, Any]) -> str:
    cleaned = _normalize_whitespace(name)
    aliases: dict[str, str] = skill_map.get("aliases", {})
    return aliases.get(cleaned, cleaned)


def verify_extracted_skills(
    extracted: list[ExtractedSkill],
    resume_text: str,
    skill_map: dict[str, Any],
) -> set[str]:
    """Drop any skill whose evidence quote is not present in the resume text."""
    normalized_resume = _normalize_whitespace(resume_text)
    verified: set[str] = set()

    for item in extracted:
        quote = _normalize_whitespace(item.evidence_quote)
        if not quote or quote not in normalized_resume:
            continue
        canonical = normalize_skill(item.name, skill_map)
        if canonical:
            verified.add(canonical)

    return verified


def expand_implied_skills(stated: set[str], skill_map: dict[str, Any]) -> set[str]:
    """Apply `implies` rules transitively (never backwards) until fixed point."""
    implies: dict[str, list[str]] = skill_map.get("implies", {})
    implied: set[str] = set()
    frontier = list(stated)

    while frontier:
        current = frontier.pop()
        for target in implies.get(current, []):
            canonical_target = normalize_skill(target, skill_map)
            if canonical_target not in stated and canonical_target not in implied:
                implied.add(canonical_target)
                frontier.append(canonical_target)

    return implied


def compute_verify_skills(
    known: set[str],
    skill_map: dict[str, Any],
) -> set[str]:
    """Apply `likely` rules once without chaining."""
    verify: set[str] = set()
    for rule in skill_map.get("likely", []):
        requires = {normalize_skill(r, skill_map) for r in rule.get("requires", [])}
        if requires and requires.issubset(known):
            for suggested in rule.get("suggests", []):
                canonical = normalize_skill(suggested, skill_map)
                if canonical not in known:
                    verify.add(canonical)
    return verify


def _note_for_status(skill: str, status: SkillStatus) -> str:
    if status == "stated":
        return "Explicitly stated in the resume."
    if status == "implied":
        return (
            f"Implied by another stated skill; consider listing '{skill}' explicitly "
            "since keyword filters may not infer it."
        )
    if status == "verify":
        return "If you have built this, mention it."
    return "Not found or implied in the resume."


def classify_skills(
    extracted: list[ExtractedSkill],
    required_skills: list[str],
    resume_text: str,
    skill_map: dict[str, Any] | None = None,
) -> list[ClassifiedSkill]:
    """Classify every required or rule-suggested skill as stated, implied, verify, or missing."""
    data = skill_map if skill_map is not None else load_skill_map()

    stated = verify_extracted_skills(extracted, resume_text, data)
    implied = expand_implied_skills(stated, data)
    known = stated | implied
    verify = compute_verify_skills(known, data)

    ordered_targets: list[str] = []
    seen: set[str] = set()

    for raw in required_skills:
        canonical = normalize_skill(raw, data)
        if canonical and canonical not in seen:
            seen.add(canonical)
            ordered_targets.append(canonical)

    for canonical in sorted(stated | implied | verify):
        if canonical not in seen:
            seen.add(canonical)
            ordered_targets.append(canonical)

    classified: list[ClassifiedSkill] = []
    for canonical in ordered_targets:
        if canonical in stated:
            status: SkillStatus = "stated"
        elif canonical in implied:
            status = "implied"
        elif canonical in verify:
            status = "verify"
        else:
            status = "missing"
        classified.append(
            ClassifiedSkill(
                name=canonical,
                status=status,
                note=_note_for_status(canonical, status),
            )
        )

    return classified


def filter_report_with_classification(
    report: ResumeAnalysis,
    classified: list[ClassifiedSkill],
    skill_map: dict[str, Any] | None = None,
) -> ResumeAnalysis:
    """Ensure stated, implied, and verify skills never appear as gaps or missing_skills."""
    data = skill_map if skill_map is not None else load_skill_map()
    non_missing = {
        item.name for item in classified if item.status in {"stated", "implied", "verify"}
    }

    def _mentions_non_missing(text: str) -> bool:
        norm = _normalize_whitespace(text)
        for skill in non_missing:
            # Word-boundary match so "java" never matches "javascript".
            pattern = rf"(?<![a-z0-9]){re.escape(skill)}(?![a-z0-9])"
            if re.search(pattern, norm):
                return True
        return False

    cleaned_missing = [
        skill
        for skill in report.missing_skills
        if normalize_skill(skill, data) not in non_missing
    ]
    cleaned_gaps = [gap for gap in report.gaps if not _mentions_non_missing(gap)]
    cleaned_matched = sorted(
        {
            normalize_skill(s, data)
            for s in report.matched_skills
            if normalize_skill(s, data) in non_missing
        }
        | {item.name for item in classified if item.status in {"stated", "implied"}}
    )

    return report.model_copy(
        update={
            "gaps": cleaned_gaps,
            "missing_skills": cleaned_missing,
            "matched_skills": cleaned_matched,
            "classified_skills": classified,
        }
    )
