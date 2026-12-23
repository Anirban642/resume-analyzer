from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SkillStatus = Literal["stated", "implied", "verify", "missing"]
RequirementTier = Literal["must", "good"]
ExperienceStatus = Literal["met", "not met", "unclear"]


class ExtractedSkill(BaseModel):
    """A skill extracted verbatim from the resume with an evidence quote."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(description="Skill name as written in the resume.")
    evidence_quote: str = Field(
        description="Short exact quote from the resume proving this skill appears."
    )


class ExtractedRequirement(BaseModel):
    """A single job-description requirement. Use alternatives for 'A or B'."""

    model_config = ConfigDict(extra="forbid")

    label: str = Field(description="Display label, e.g. 'Django or FastAPI' or 'TypeScript'.")
    tier: RequirementTier = Field(description="'must' for must-have, 'good' for good-to-have.")
    alternatives: list[str] = Field(
        default_factory=list,
        description="Acceptable skill options; more than one means OR (met if any is present).",
    )


class SkillExtraction(BaseModel):
    """Raw skill and requirement extraction returned by the LLM."""

    model_config = ConfigDict(extra="forbid")

    resume_skills: list[ExtractedSkill] = Field(
        description="Skills written in the resume, including project and experience text."
    )
    requirements: list[ExtractedRequirement] = Field(
        default_factory=list,
        description="Every requirement from the job description with its must/good tier.",
    )
    required_skills: list[str] = Field(
        default_factory=list,
        description="Legacy flat list of required skills (used if requirements is empty).",
    )


class ClassifiedSkill(BaseModel):
    """A skill or requirement classified deterministically by code."""

    model_config = ConfigDict(extra="forbid")

    name: str
    status: SkillStatus
    note: str
    tier: RequirementTier = "must"
    alternatives: list[str] = Field(default_factory=list)


class ExperienceCheck(BaseModel):
    """Deterministic comparison of required vs candidate years of experience."""

    model_config = ConfigDict(extra="forbid")

    required_years: float | None = None
    candidate_years: float | None = None
    status: ExperienceStatus = "unclear"
    note: str = ""


class Contradiction(BaseModel):
    """A conflict detected inside the job description."""

    model_config = ConfigDict(extra="forbid")

    topic: str
    detail: str


class PrioritizedSuggestion(BaseModel):
    """A single actionable edit ordered by priority."""

    model_config = ConfigDict(extra="forbid")

    priority: Literal["high", "medium", "low"] = Field(description="Urgency of the improvement.")
    title: str = Field(description="Short action-oriented headline for the edit.")
    detail: str = Field(description="Specific change the candidate should make and why.")


class ResumeAnalysis(BaseModel):
    """Structured resume review returned by both Ollama and Groq providers."""

    model_config = ConfigDict(extra="forbid")

    summary: str = Field(
        description="Concise 2-3 sentence editorial overview shown once."
    )
    ats_score: int = Field(
        default=0,
        ge=0,
        le=100,
        description="Computed readiness percentage based on must-have requirements met.",
    )
    ats_score_note: str = Field(
        default="",
        description="One-sentence summary of must-have coverage.",
    )
    must_have_met: int = 0
    must_have_total: int = 0
    verify_count: int = 0
    experience_check: ExperienceCheck | None = None
    contradictions: list[Contradiction] = Field(default_factory=list)
    strengths: list[str] = Field(
        description="Concrete, evidence-backed strengths found in the resume."
    )
    gaps: list[str] = Field(description="Missing evidence, weak phrasing, or role-alignment gaps.")
    suggestions: list[PrioritizedSuggestion] = Field(
        description="Prioritized, actionable improvements tied to specific gaps or resume lines."
    )
    matched_skills: list[str] = Field(
        description="Skills present in both the resume and job description."
    )
    missing_skills: list[str] = Field(
        description="Skills from the job description absent from the resume."
    )
    classified_skills: list[ClassifiedSkill] = Field(
        default_factory=list,
        description="Deterministic classification of every requirement.",
    )
