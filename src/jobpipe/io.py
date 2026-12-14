"""Stage 1: load the profile and the offers from plain files.

Personal data lives outside the code, in a YAML profile, so anyone can plug in their
own. Offers are JSON files (one offer or a list per file), which any scraper,
API client or copy-paste can produce.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from .models import Offer, Profile


def load_profile(path: str | Path) -> Profile:
    with open(path, encoding="utf-8") as fh:
        return Profile.model_validate(yaml.safe_load(fh))


def load_offers(folder: str | Path) -> list[Offer]:
    offers: list[Offer] = []
    for file in sorted(Path(folder).glob("*.json")):
        data = json.loads(file.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else [data]
        offers.extend(Offer.model_validate(item) for item in items)
    ids = [o.id for o in offers]
    duplicates = {i for i in ids if ids.count(i) > 1}
    if duplicates:
        raise ValueError(f"Duplicate offer ids: {sorted(duplicates)}")
    return offers
