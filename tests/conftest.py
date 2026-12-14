from pathlib import Path

import pytest

from jobpipe.io import load_offers, load_profile

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@pytest.fixture
def profile():
    return load_profile(EXAMPLES / "profile.example.yaml")


@pytest.fixture
def offers():
    return load_offers(EXAMPLES / "offers")
