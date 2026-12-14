from jobpipe.matching import rank, score


def test_ranking_puts_good_fit_first_and_senior_last(offers, profile):
    ranked = [o.id for o, _ in rank(offers, profile)]
    assert ranked[-1] == "orbit-de-03"
    assert ranked[0] in {"acme-da-01", "nova-ds-02"}


def test_missing_skills_are_always_reported(offers, profile):
    match = score(next(o for o in offers if o.id == "pixel-bi-04"), profile)
    assert {"tableau", "looker", "bigquery"} <= set(match.missing_skills)


def test_basic_skill_is_flagged(offers, profile):
    match = score(next(o for o in offers if o.id == "acme-da-01"), profile)
    assert any("power bi" in note for note in match.notes)


def test_language_gap_lowers_score(offers, profile):
    match = score(next(o for o in offers if o.id == "orbit-de-03"), profile)
    assert any("german" in note for note in match.notes)
    assert match.verdict == "weak"


def test_score_is_bounded(offers, profile):
    for offer in offers:
        assert 0 <= score(offer, profile).score <= 100
