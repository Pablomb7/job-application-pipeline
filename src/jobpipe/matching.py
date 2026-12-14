"""Stage 3: score an offer against the profile and explain the score.

The score is a weighted sum of four components, each in [0, 1]:

* skills      (60 %): share of the offer's skills the candidate really has,
                      weighted by the candidate's honest level.
* seniority   (20 %): whether the level asked for is one the candidate accepts.
* work mode   (10 %): whether the mode matches the candidate's preferences.
* languages   (10 %): whether the languages asked for are ones the candidate speaks.

Missing skills are always reported: the pipeline never hides a gap.
"""

from __future__ import annotations

from dataclasses import dataclass

from .extract import extract
from .models import Match, Offer, Profile, Requirements, Seniority, WorkMode

LEVEL_WEIGHT = {"basic": 0.4, "working": 0.8, "strong": 1.0}


@dataclass(frozen=True)
class Weights:
    skills: float = 0.6
    seniority: float = 0.2
    mode: float = 0.1
    languages: float = 0.1


DEFAULT_WEIGHTS = Weights()


def _skills_component(
    profile: Profile, req: Requirements
) -> tuple[float, list[str], list[str], list[str]]:
    if not req.skills:
        return (
            0.5,
            [],
            [],
            ["No recognisable skills in the offer: skills component set to neutral."],
        )
    index = profile.skill_index()
    matched, missing, notes = [], [], []
    total = 0.0
    for skill in sorted(req.skills):
        owned = index.get(skill)
        if owned is None:
            missing.append(skill)
            continue
        weight = LEVEL_WEIGHT.get(owned.level, 0.8)
        total += weight
        matched.append(skill)
        if owned.level == "basic":
            notes.append(f"'{skill}' is only at a basic level: say so honestly if asked.")
    return total / len(req.skills), matched, missing, notes


def _seniority_component(profile: Profile, req: Requirements) -> tuple[float, list[str]]:
    if req.seniority is Seniority.UNKNOWN:
        return 0.6, ["Seniority not stated in the offer."]
    if req.seniority in profile.accepted_seniority:
        return 1.0, []
    return 0.0, [f"Offer asks for a {req.seniority.value} profile."]


def _mode_component(profile: Profile, req: Requirements) -> tuple[float, list[str]]:
    if req.mode is WorkMode.UNKNOWN:
        return 0.6, []
    if req.mode in profile.preferred_modes:
        return 1.0, []
    return 0.0, [f"Work mode is {req.mode.value}, outside your preferences."]


def _languages_component(profile: Profile, req: Requirements) -> tuple[float, list[str]]:
    if not req.languages:
        return 1.0, []
    spoken = {lang.lower() for lang in profile.languages}
    missing = sorted(req.languages - spoken)
    if missing:
        return 1 - len(missing) / len(req.languages), [
            f"Language not in profile: {', '.join(missing)}."
        ]
    return 1.0, []


def score(offer: Offer, profile: Profile, weights: Weights = DEFAULT_WEIGHTS) -> Match:
    req = extract(offer)
    s_skills, matched, missing, notes = _skills_component(profile, req)
    s_sen, n_sen = _seniority_component(profile, req)
    s_mode, n_mode = _mode_component(profile, req)
    s_lang, n_lang = _languages_component(profile, req)

    total = (
        weights.skills * s_skills
        + weights.seniority * s_sen
        + weights.mode * s_mode
        + weights.languages * s_lang
    )
    return Match(
        offer_id=offer.id,
        score=round(100 * total, 1),
        matched_skills=matched,
        missing_skills=missing,
        notes=[*notes, *n_sen, *n_mode, *n_lang],
    )


def rank(offers: list[Offer], profile: Profile) -> list[tuple[Offer, Match]]:
    """Score every offer and return them best first."""
    results = [(offer, score(offer, profile)) for offer in offers]
    return sorted(results, key=lambda pair: pair[1].score, reverse=True)
