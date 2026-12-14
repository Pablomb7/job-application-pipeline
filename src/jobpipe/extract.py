"""Stage 2: turn free-text offers into structured requirements.

Rule-based on purpose: transparent, fast, testable and free to run. A vocabulary of
known skills is matched on word boundaries so that "R" does not match every word and
"Power BI" is found as one term.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from .models import Offer, Requirements, Seniority, WorkMode

DEFAULT_SKILL_VOCABULARY: tuple[str, ...] = (
    "python",
    "sql",
    "r",
    "spark",
    "kafka",
    "airflow",
    "dbt",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "machine learning",
    "deep learning",
    "statistics",
    "power bi",
    "tableau",
    "looker",
    "excel",
    "aws",
    "azure",
    "gcp",
    "google cloud",
    "docker",
    "kubernetes",
    "git",
    "linux",
    "postgresql",
    "mongodb",
    "bigquery",
    "snowflake",
    "databricks",
    "etl",
    "a/b testing",
    "time series",
    "java",
    "scala",
    "c++",
    "matlab",
    "nlp",
    "llm",
    "forecasting",
    "data visualization",
)

_DISPLAY_NAMES = {
    "sql": "SQL",
    "r": "R",
    "aws": "AWS",
    "gcp": "GCP",
    "etl": "ETL",
    "nlp": "NLP",
    "llm": "LLMs",
    "dbt": "dbt",
    "numpy": "NumPy",
    "pytorch": "PyTorch",
    "c++": "C++",
    "power bi": "Power BI",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "bigquery": "BigQuery",
    "tensorflow": "TensorFlow",
    "scikit-learn": "scikit-learn",
    "a/b testing": "A/B testing",
    "git": "Git",
    "matlab": "MATLAB",
}


def display_name(term: str) -> str:
    """Human-readable spelling of a vocabulary term, for generated documents."""
    if term in _DISPLAY_NAMES:
        return _DISPLAY_NAMES[term]
    return term if " " in term else term.capitalize()


_SENIORITY_PATTERNS: list[tuple[Seniority, str]] = [
    (Seniority.INTERNSHIP, r"\b(intern(ship)?|pr[aá]cticas|becari[oa]|trainee|graduate program)\b"),
    (Seniority.SENIOR, r"\b(senior|sr\.?|lead|principal|5\+? (years|años))\b"),
    (Seniority.JUNIOR, r"\b(junior|jr\.?|entry[- ]level|recién titulad[oa]|0-2 (years|años))\b"),
    (Seniority.MID, r"\b(mid[- ]level|3\+? (years|años)|semi[- ]?senior)\b"),
]

_MODE_PATTERNS: list[tuple[WorkMode, str]] = [
    (WorkMode.HYBRID, r"\b(hybrid|h[ií]brido)\b"),
    (WorkMode.REMOTE, r"\b(remote|remoto|teletrabajo|100% remote)\b"),
    (WorkMode.ONSITE, r"\b(on[- ]site|presencial|in[- ]office)\b"),
]

_LANGUAGE_PATTERNS: dict[str, str] = {
    "english": r"\b(english|ingl[eé]s)\b",
    "spanish": r"\b(spanish|espa[nñ]ol|castellano)\b",
    "french": r"\b(french|franc[eé]s)\b",
    "german": r"\b(german|alem[aá]n)\b",
}


def _term_pattern(term: str) -> re.Pattern[str]:
    # Word boundaries that also work for terms with symbols such as "c++" or "a/b testing".
    return re.compile(rf"(?<![\w+#]){re.escape(term)}(?![\w+#])", re.IGNORECASE)


def find_skills(text: str, vocabulary: Iterable[str] = DEFAULT_SKILL_VOCABULARY) -> set[str]:
    """Return every vocabulary term present in ``text`` (lower-case)."""
    return {term.lower() for term in vocabulary if _term_pattern(term).search(text)}


def detect_seniority(text: str) -> Seniority:
    for level, pattern in _SENIORITY_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return level
    return Seniority.UNKNOWN


def detect_mode(text: str) -> WorkMode:
    for mode, pattern in _MODE_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return mode
    return WorkMode.UNKNOWN


def detect_languages(text: str) -> set[str]:
    return {lang for lang, pattern in _LANGUAGE_PATTERNS.items() if re.search(pattern, text, re.I)}


def extract(offer: Offer, vocabulary: Iterable[str] = DEFAULT_SKILL_VOCABULARY) -> Requirements:
    text = f"{offer.title}\n{offer.location}\n{offer.description}"
    return Requirements(
        skills=find_skills(text, vocabulary),
        seniority=detect_seniority(text),
        mode=detect_mode(text),
        languages=detect_languages(offer.description),
    )
