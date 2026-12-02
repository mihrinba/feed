"""K788 (Serhat 2 Ara, Thybulle / Edey): a player off the injury report gets a "no longer on the injury report" log line."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "collectors"))
import espn  # noqa: E402


def test_cleared_logs_players_who_left_the_report(tmp_path, monkeypatch):
    raw = tmp_path / "raw"; raw.mkdir()
    (raw / "espn_injuries.json").write_text(json.dumps([{"name": "A"}, {"name": "B"}]))
    monkeypatch.setattr(espn, "RAW", str(raw))
    espn.cleared([{"name": "B"}, {"name": "C"}])
    lines = [json.loads(l) for f in (tmp_path / "news_log").iterdir() for l in open(f)]
    assert [(x["player"], x["src"]) for x in lines] == [("A", "report")]
    assert "no longer on the injury report" in lines[0]["t"]


def test_cleared_skips_a_broken_report(tmp_path, monkeypatch):
    raw = tmp_path / "raw"; raw.mkdir()
    (raw / "espn_injuries.json").write_text(json.dumps([{"name": f"P{i}"} for i in range(100)]))
    monkeypatch.setattr(espn, "RAW", str(raw))
    espn.cleared([{"name": "P1"}])
    assert not (tmp_path / "news_log").exists()
