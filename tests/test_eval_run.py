import sys

from eval import run


def test_stops_when_daily_quota_is_used_up(monkeypatch, capsys):
    def quota_error(*args, **kwargs):
        raise RuntimeError("GenerateRequestsPerDayPerProjectPerModel-FreeTier")

    monkeypatch.setattr(run, "answer", quota_error)
    monkeypatch.setattr(run, "make_client", lambda: None)
    monkeypatch.setattr(run, "DELAY_SECONDS", 0)
    monkeypatch.setattr(sys, "argv", ["run"])

    run.main()

    output = capsys.readouterr().out
    assert "Errors: 1" in output
    assert "Daily quota is used up" in output