from pathlib import Path

from jobpipe.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_rank_cli(capsys, tmp_path):
    db = tmp_path / "apps.db"
    rc = main(
        [
            "rank",
            "--profile",
            str(EX / "profile.example.yaml"),
            "--offers",
            str(EX / "offers"),
            "--explain",
            "--db",
            str(db),
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0 and "Acme Insurance" in out and "missing:" in out
    assert db.exists()


def test_letter_cli_writes_file(tmp_path):
    rc = main(
        [
            "letter",
            "--profile",
            str(EX / "profile.example.yaml"),
            "--offers",
            str(EX / "offers"),
            "--id",
            "nova-ds-02",
            "--out",
            str(tmp_path),
        ]
    )
    assert rc == 0 and (tmp_path / "nova-ds-02.md").exists()
