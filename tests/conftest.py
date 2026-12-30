import pytest


@pytest.fixture(autouse=True)
def temporary_database(monkeypatch, tmp_path):
    monkeypatch.setenv("BANK_DB", str(tmp_path / "test.db"))