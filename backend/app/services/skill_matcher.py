import json
import re
from pathlib import Path
from typing import Any

from app.schemas.analysis import (
    ClassifiedSkill,
    Contradiction,
    ExperienceCheck,
    ExtractedRequirement,
    ExtractedSkill,
    ResumeAnalysis,
    SkillStatus,
)

DEFAULT_SKILL_MAP_PATH = Path(__file__).resolve().parent.parent / "data" / "skill_map.json"


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _has_whole_word(text: str, phrase: str) -> bool:
    if not phrase:
        return False
    pattern = rf"(?<![a-z0-9.]){re.escape(phrase)}(?![a-z0-9])"
    return re.search(pattern, text) is not None


def load_skill_map(path: Path = DEFAULT_SKILL_MAP_PATH) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def normalize_skill(name: str, skill_map: dict[str, Any]) -> str:
    cleaned = _normalize_whitespace(name)
    aliases: dict[str, str] = skill_map.get("aliases", {})
    return aliases.get(cleaned, cleaned)


def _aliases_for(canonical: str, skill_map: dict[str, Any]) -> set[str]:
    aliases: dict[str, str] = skill_map.get("aliases", {})
    names = {canonical}
    for alias, target in aliases.items():
        if target == canonical:
            names.add(alias)
    return names


def find_stated_in_raw_text(resume_text: str, skill_map: dict[str, Any]) -> set[str]:
    """Whole-word scan of raw resume text for every known canonical skill and alias."""
    norm_resume = _normalize_whitespace(resume_text)
    found: set[str] = set()

    candidates: set[str] = set(skill_map.get("aliases", {}).values())
    for key, targets in skill_map.get("implies", {}).items():
        candidates.add(normalize_skill(key, skill_map))
        for t in targets:
            candidates.add(normalize_skill(t, skill_map))
    for rule in skill_map.get("likely", []):
        for r in rule.get("requires", []):
            candidates.add(normalize_skill(r, skill_map))
        for s in rule.get("suggests", []):
            candidates.add(normalize_skill(s, skill_map))

    for canonical in candidates:
        for surface in _aliases_for(canonical, skill_map):
            if _has_whole_word(norm_resume, surface):
                found.add(canonical)
                break

    return found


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


def compute_verify_skills(known: set[str], skill_map: dict[str, Any]) -> set[str]:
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


def _split_with_requirement(req: ExtractedRequirement) -> list[ExtractedRequirement]:
    """Split 'A with B' into two separate requirements."""
    if req.alternatives:
        return [req]
    parts = re.split(r"\s+with\s+", req.label, flags=re.IGNORECASE)
    if len(parts) <= 1:
        return [req]
    return [
        ExtractedRequirement(label=part.strip(), tier=req.tier, alternatives=[part.strip()])
        for part in parts
        if part.strip()
    ]


def classify_requirements(
    extracted: list[ExtractedSkill],
    requirements: list[ExtractedRequirement],
    resume_text: str,
    skill_map: dict[str, Any] | None = None,
) -> list[ClassifiedSkill]:
    """Classify every requirement as stated, implied, verify, or missing."""
    data = skill_map if skill_map is not None else load_skill_map()
    norm_resume = _normalize_whitespace(resume_text)

    stated = verify_extracted_skills(extracted, resume_text, data) | find_stated_in_raw_text(
        resume_text, data
    )
    implied = expand_implied_skills(stated, data)
    known = stated | implied
    verify = compute_verify_skills(known, data)

    expanded_reqs: list[ExtractedRequirement] = []
    for req in requirements:
        expanded_reqs.extend(_split_with_requirement(req))

    classified: list[ClassifiedSkill] = []
    for req in expanded_reqs:
        raw_alts = req.alternatives if req.alternatives else [req.label]
        alts = [normalize_skill(a, data) for a in raw_alts if a.strip()]

        # Whole-word fallback on raw resume text before anything can be marked missing.
        for alt in alts:
            if alt not in stated:
                for surface in _aliases_for(alt, data):
                    if _has_whole_word(norm_resume, surface):
                        stated.add(alt)
                        break

        if any(a in stated for a in alts):
            status: SkillStatus = "stated"
        elif any(a in implied for a in alts):
            status = "implied"
        elif any(a in verify for a in alts):
            status = "verify"
        else:
            status = "missing"

        classified.append(
            ClassifiedSkill(
                name=req.label.strip(),
                status=status,
                tier=req.tier,
                alternatives=alts,
                note=_note_for_status(req.label.strip(), status),
            )
        )

    return classified


def classify_skills(
    extracted: list[ExtractedSkill],
    required_skills: list[str],
    resume_text: str,
    skill_map: dict[str, Any] | None = None,
) -> list[ClassifiedSkill]:
    """Legacy wrapper converting flat required_skills into must-have requirements."""
    reqs = [
        ExtractedRequirement(label=s, tier="must", alternatives=[s]) for s in required_skills if s
    ]
    return classify_requirements(extracted, reqs, resume_text, skill_map)


def check_experience(resume_text: str, job_description: str | None) -> ExperienceCheck:
    """Compare required years of experience in JD against resume."""
    if not job_description:
        return ExperienceCheck(status="unclear", note="No job description provided.")

    jd_match = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*years?", job_description, flags=re.IGNORECASE)
    if not jd_match:
        return ExperienceCheck(status="unclear", note="No years-of-experience requirement stated.")

    required_years = float(jd_match.group(1))
    resume_norm = _normalize_whitespace(resume_text)

    if re.search(r"under\s+1\s+year|less\s+than\s+1\s+year|<\s*1\s*year", resume_norm):
        candidate_years: float | None = 0.5
    else:
        res_match = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*years?", resume_norm)
        candidate_years = float(res_match.group(1)) if res_match else None

    if candidate_years is None:
        return ExperienceCheck(
            required_years=required_years,
            candidate_years=None,
            status="unclear",
            note=f"JD asks for {required_years:g}+ years; resume does not state total years.",
        )

    if candidate_years >= required_years:
        return ExperienceCheck(
            required_years=required_years,
            candidate_years=candidate_years,
            status="met",
            note=f"Resume indicates ~{candidate_years:g} years vs {required_years:g}+ required.",
        )

    return ExperienceCheck(
        required_years=required_years,
        candidate_years=candidate_years,
        status="not met",
        note=f"JD asks for {required_years:g}+ years; resume shows under {required_years:g} years.",
    )


def detect_contradictions(job_description: str | None) -> list[Contradiction]:
    """Detect common contradictions inside a job description."""
    if not job_description:
        return []
    text = _normalize_whitespace(job_description)
    found: list[Contradiction] = []

    has_entry = bool(re.search(r"entry[\s-]level|fresher|junior|0[\s-]1\s+year", text))
    years_match = re.search(r"([3-9]|\d{2})\s*\+?\s*years?", text)
    if has_entry and years_match:
        found.append(
            Contradiction(
                topic="Experience level conflict",
                detail=(
                    f"JD mentions entry-level/junior while asking for "
                    f"{years_match.group(1)}+ years of experience."
                ),
            )
        )

    has_onsite = bool(re.search(r"\bon[\s-]?site\b|\bin[\s-]?office\b", text))
    has_remote = bool(re.search(r"\bremote[\s-]?first\b|\bfully remote\b|\b100% remote\b", text))
    if has_onsite and has_remote:
        found.append(
            Contradiction(
                topic="Work location conflict",
                detail="JD mentions both on-site/in-office and remote-first expectations.",
            )
        )

    return found


def compute_must_have_counts(classified: list[ClassifiedSkill]) -> tuple[int, int, int]:
    """Return (must_have_met, must_have_total, verify_count). stated + implied count as met."""
    must_items = [c for c in classified if c.tier == "must"]
    met = sum(1 for c in must_items if c.status in {"stated", "implied"})
    verify_count = sum(1 for c in classified if c.status == "verify")
    return met, len(must_items), verify_count


def filter_report_with_classification(
    report: ResumeAnalysis,
    classified: list[ClassifiedSkill],
    skill_map: dict[str, Any] | None = None,
) -> ResumeAnalysis:
    """Lock classifications, counts, and filter stated/implied/verify out of gaps/missing."""
    data = skill_map if skill_map is not None else load_skill_map()
    non_missing_tokens: set[str] = set()
    for item in classified:
        if item.status in {"stated", "implied", "verify"}:
            non_missing_tokens.add(normalize_skill(item.name, data))
            for alt in item.alternatives:
                non_missing_tokens.add(normalize_skill(alt, data))

    def _mentions_non_missing(text: str) -> bool:
        norm = _normalize_whitespace(text)
        return any(_has_whole_word(norm, token) for token in non_missing_tokens)

    cleaned_missing = [
        item.name for item in classified if item.status == "missing"
    ]
    cleaned_matched = [
        item.name for item in classified if item.status in {"stated", "implied"}
    ]
    cleaned_gaps = [gap for gap in report.gaps if not _mentions_non_missing(gap)]

    met, total, verify_count = compute_must_have_counts(classified)
    score = round((met / total) * 100) if total > 0 else 0
    score_note = f"{met} of {total} must-have requirements met"
    if verify_count > 0:
        score_note += f" ({verify_count} to verify)"

    return report.model_copy(
        update={
            "ats_score": score,
            "ats_score_note": score_note,
            "must_have_met": met,
            "must_have_total": total,
            "verify_count": verify_count,
            "gaps": cleaned_gaps,
            "missing_skills": cleaned_missing,
            "matched_skills": cleaned_matched,
            "classified_skills": classified,
        }
    )
