"""Data models shared by every stage of the pipeline."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class Seniority(str, Enum):
    INTERNSHIP = "internship"
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"
    UNKNOWN = "unknown"


class WorkMode(str, Enum):
    ONSITE = "onsite"
    HYBRID = "hybrid"
    REMOTE = "remote"
    UNKNOWN = "unknown"


class Skill(BaseModel):
    """A skill the candidate has, with an honest level."""

    name: str
    level: str = "working"  # basic | working | strong
    aliases: list[str] = Field(default_factory=list)

    def terms(self) -> set[str]:
        return {t.lower() for t in [self.name, *self.aliases]}


class Profile(BaseModel):
    """Everything the pipeline may say about the candidate. Nothing else is used."""

    name: str
    email: str
    location: str
    headline: str
    target_roles: list[str]
    preferred_modes: list[WorkMode] = Field(default_factory=lambda: list(WorkMode))
    accepted_seniority: list[Seniority] = Field(
        default_factory=lambda: [Seniority.INTERNSHIP, Seniority.JUNIOR]
    )
    languages: dict[str, str] = Field(default_factory=dict)
    skills: list[Skill]
    highlights: list[str] = Field(
        default_factory=list, description="Real achievements that letters may quote."
    )
    forbidden_phrases: list[str] = Field(
        default_factory=list, description="Text that must never appear in generated documents."
    )

    def skill_index(self) -> dict[str, Skill]:
        index: dict[str, Skill] = {}
        for skill in self.skills:
            for term in skill.terms():
                index[term] = skill
        return index


class Offer(BaseModel):
    """A job offer as collected from a source, before extraction."""

    id: str
    title: str
    company: str
    location: str = ""
    source: str = "manual"
    url: str = ""
    description: str


class Requirements(BaseModel):
    """Structured information extracted from an offer's text."""

    skills: set[str] = Field(default_factory=set)
    seniority: Seniority = Seniority.UNKNOWN
    mode: WorkMode = WorkMode.UNKNOWN
    languages: set[str] = Field(default_factory=set)


class Match(BaseModel):
    """Score of an offer against the profile, with the reasons behind it."""

    offer_id: str
    score: float = Field(ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    notes: list[str]

    @property
    def verdict(self) -> str:
        if self.score >= 70:
            return "strong"
        if self.score >= 45:
            return "possible"
        return "weak"
