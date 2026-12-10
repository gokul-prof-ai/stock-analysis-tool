from contextlib import closing
from pathlib import Path
import sqlite3

import pytest

from main import run_cli
from src.reports.paths import export_stem


def test_import_replaces_company_atomically(tmp_path, capsys):
    config = tmp_path / "config.toml"
    config.write_text('[database]\npath = "test.db"')
    sample = Path(__file__).parent / "fixtures" / "full_sample.json"
    args = ["--config", str(config), "--file", str(sample)]
    assert run_cli(args) == 0
    with closing(sqlite3.connect(tmp_path / "test.db")) as conn:
        original = conn.execute("SELECT id, name FROM companies").fetchone()
        conn.execute("UPDATE companies SET name = 'Keep on failure'")
        conn.execute("CREATE TRIGGER reject BEFORE INSERT ON uploaded_files BEGIN SELECT RAISE(ABORT, 'test'); END")
        conn.commit()
        assert run_cli(args) == 1
        assert conn.execute("SELECT name FROM companies").fetchone() == ("Keep on failure",)
        conn.execute("DROP TRIGGER reject")
        assert run_cli(args) == 0
        assert conn.execute("SELECT id, name FROM companies").fetchall() == [original]
        assert conn.execute("SELECT count(*) FROM uploaded_files").fetchone() == (2,)
    assert "ERROR:" in capsys.readouterr().err


@pytest.mark.parametrize("setting, message", [
    ("max_file_mb = 0", "exceeds"),
    ('allowed_extensions = [".pdf"]', "Unsupported file type"),
])
def test_configured_file_limits(tmp_path, capsys, setting, message):
    config = tmp_path / "config.toml"
    config.write_text("[ingestion]\n" + setting)
    sample = Path(__file__).parent / "fixtures" / "full_sample.json"
    assert run_cli(["--config", str(config), "--file", str(sample)]) == 1
    assert message in capsys.readouterr().err
    assert not (tmp_path / "data").exists()


def test_export_filenames():
    assert export_stem("M&M") == "M&M"
    assert export_stem("../outside").startswith("symbol~")
    assert export_stem("CON") != "CON"
