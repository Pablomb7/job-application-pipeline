"""Stage 4: draft a tailored cover letter, using only facts from the profile.

The draft is then checked by :func:`check_document`, which blocks any forbidden
phrase (for example an end date of availability) and any skill the candidate does
not have. A draft that fails the check is never returned silently.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

from jinja2 import Environment, PackageLoader, StrictUndefined

from .extract import DEFAULT_SKILL_VOCABULARY, display_name, find_skills
from .models import Match, Offer, Profile

_env = Environment(
    loader=PackageLoader("jobpipe", "templates"),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)
_env.filters["display"] = lambda terms: [display_name(t) for t in terms]


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


@dataclass
class CheckResult:
    ok: bool
    problems: list[str] = field(default_factory=list)


def check_document(text: str, profile: Profile) -> CheckResult:
    """Reject forbidden phrases and skills the candidate does not have."""
    problems = [
        f"Forbidden phrase: '{phrase}'"
        for phrase in profile.forbidden_phrases
        if re.search(re.escape(phrase), text, re.IGNORECASE)
    ]
    owned = set(profile.skill_index())
    claimed = find_skills(text, DEFAULT_SKILL_VOCABULARY)
    problems += [f"Claims a skill not in the profile: '{s}'" for s in sorted(claimed - owned)]
    return CheckResult(ok=not problems, problems=problems)


def gap_sentence(match: Match) -> str:
    """The one place where skills the candidate lacks may be named: as gaps."""
    if not match.missing_skills:
        return ""
    names = [display_name(s) for s in match.missing_skills]
    pronoun = "it" if len(names) == 1 else "them"
    return (
        f"I have not yet worked with {_join(names)}, "
        f"and I would be glad to learn {pronoun} quickly on the job."
    )


def draft_letter(offer: Offer, match: Match, profile: Profile, today: date | None = None) -> str:
    template = _env.get_template("cover_letter.md.j2")
    gaps = gap_sentence(match)
    text = template.render(
        offer=offer,
        profile=profile,
        skills=match.matched_skills[:5],
        highlights=profile.highlights[:2],
        gaps=gaps,
        today=(today or date.today()).isoformat(),
    )
    # Check only what the candidate claims: the offer's own title and the explicit
    # gap sentence may name skills the candidate does not have.
    claims = text.replace(gaps, "").replace(offer.title, "")
    result = check_document(claims, profile)
    if not result.ok:
        raise ValueError("Draft failed the honesty check: " + "; ".join(result.problems))
    return text
