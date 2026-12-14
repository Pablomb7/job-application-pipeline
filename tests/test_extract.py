from jobpipe.extract import detect_mode, detect_seniority, find_skills
from jobpipe.models import Seniority, WorkMode


def test_finds_multiword_and_symbol_skills():
    text = "We use Power BI, C++ and A/B testing, plus SQL."
    assert {"power bi", "c++", "a/b testing", "sql"} <= find_skills(text)


def test_single_letter_skill_needs_word_boundary():
    assert "r" not in find_skills("Strong reporting and dashboards")
    assert "r" in find_skills("Python or R for statistics")


def test_seniority_spanish_and_english():
    assert detect_seniority("Oferta de prácticas en datos") is Seniority.INTERNSHIP
    assert detect_seniority("Senior engineer, 5+ years") is Seniority.SENIOR
    assert detect_seniority("Entry-level analyst") is Seniority.JUNIOR
    assert detect_seniority("Data analyst") is Seniority.UNKNOWN


def test_work_mode():
    assert detect_mode("Puesto híbrido en Madrid") is WorkMode.HYBRID
    assert detect_mode("100% remote") is WorkMode.REMOTE
    assert detect_mode("Trabajo presencial") is WorkMode.ONSITE
