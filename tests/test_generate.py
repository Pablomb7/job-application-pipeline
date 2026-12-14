from datetime import date

import pytest

from jobpipe.generate import check_document, draft_letter
from jobpipe.matching import score


def test_letter_uses_profile_and_offer(offers, profile):
    offer = next(o for o in offers if o.id == "nova-ds-02")
    text = draft_letter(offer, score(offer, profile), profile, today=date(2026, 12, 14))
    assert "Nova Energy" in text and profile.name in text
    assert "2026-12-14" in text


def test_check_blocks_forbidden_phrase(profile):
    result = check_document("I am available until June 2027.", profile)
    assert not result.ok and "Forbidden phrase" in result.problems[0]


def test_check_blocks_unowned_skill(profile):
    result = check_document("I have years of experience with Kubernetes.", profile)
    assert not result.ok and "kubernetes" in result.problems[0]


def test_gaps_are_named_honestly_and_pass_the_check(offers, profile):
    offer = next(o for o in offers if o.id == "pixel-bi-04")
    text = draft_letter(offer, score(offer, profile), profile)
    assert "I have not yet worked with BigQuery, Looker and Tableau" in text
    assert "learn them" in text


def test_tampered_claim_is_caught(offers, profile, monkeypatch):
    offer = next(o for o in offers if o.id == "pixel-bi-04")
    match = score(offer, profile)
    monkeypatch.setattr("jobpipe.generate.gap_sentence", lambda m: "")
    match.matched_skills.append("tableau")  # pretend the candidate has it
    with pytest.raises(ValueError, match="tableau"):
        draft_letter(offer, match, profile)
