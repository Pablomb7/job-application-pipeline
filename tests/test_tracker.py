import pytest

from jobpipe.tracker import Tracker


def test_propose_and_update(tmp_path):
    t = Tracker(tmp_path / "apps.db")
    t.propose("a1", "Acme", "Data Analyst", 80.0)
    t.propose("a1", "Acme", "Data Analyst", 10.0)  # ignored: already tracked
    t.set_status("a1", "sent")
    assert t.summary() == {"sent": 1}
    assert t.list()[0][3] == 80.0


def test_rejects_unknown_status_and_id(tmp_path):
    t = Tracker(tmp_path / "apps.db")
    t.propose("a1", "Acme", "Data Analyst", 80.0)
    with pytest.raises(ValueError):
        t.set_status("a1", "maybe")
    with pytest.raises(KeyError):
        t.set_status("zzz", "sent")
