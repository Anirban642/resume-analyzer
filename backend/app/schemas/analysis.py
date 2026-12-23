from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SkillStatus = Literal["stated", "implied", "verify", "missing"]


class ExtractedSkill(BaseModel):
    """A skill extracted verbatim from the resume with an evidence quote."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(description="Skill name as written in the resume.")
    evidence_quote: str = Field(
        description="Short exact quote from the resume proving this skill appears."
    )


class SkillExtraction(BaseModel):
    """Raw skill extraction returned by the LLM before deterministic verification."""

    model_config = ConfigDict(extra="forbid")

    resume_skills: list[ExtractedSkill] = Field(
        description="Skills written in the resume, including project and experience text."
    )
    required_skills: list[str] = Field(
        description="Skills required or preferred in the job description; empty list if none."
    )


class ClassifiedSkill(BaseModel):
    """A skill classified deterministically by code."""

    model_config = ConfigDict(extra="forbid")

    name: str
    status: SkillStatus
    note: str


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
        description="Concise 2-4 sentence editorial overview of the candidate's fit and clarity."
    )
    ats_score: int = Field(
        ge=0,
        le=100,
        description=(
            "Estimated ATS readiness score from 0 to 100 based on formatting clarity, "
            "keyword alignment, and concrete evidence."
        ),
    )
    ats_score_note: str = Field(
        description="One-sentence rationale explaining the estimated ATS score."
    )
    strengths: list[str] = Field(
        description="Concrete, evidence-backed strengths found in the resume."
    )
    gaps: list[str] = Field(description="Missing evidence, weak phrasing, or role-alignment gaps.")
    suggestions: list[PrioritizedSuggestion] = Field(
        description="Prioritized, actionable improvements ordered from highest to lowest impact."
    )
    matched_skills: list[str] = Field(
        description=(
            "Skills explicitly present in both the resume and job description; "
            "empty list if no job description was given."
        )
    )
    missing_skills: list[str] = Field(
        description=(
            "Important skills from the job description absent from the resume; "
            "empty list if no job description was given."
        )
    )
    classified_skills: list[ClassifiedSkill] = Field(
        default_factory=list,
        description="Deterministic classification of required/suggested skills.",
    )
