"""Lig verisi kaynağı seçimi (lib/league_source.py)."""
import league_source

def test_env_override_and_weeks_sorted(monkeypatch):
    monkeypatch.setenv("LEAGUE_SOURCE", "mock")
    assert league_source.active() == "mock"
    weeks, src = league_source.weeks()
    assert src == "mock" and [w["week"] for w in weeks] == sorted(w["week"] for w in weeks)

def test_unknown_source_rejected():
    import pytest
    with pytest.raises(SystemExit):
        league_source.set_active("excel")

def test_week_files_have_required_shape():
    for src in league_source.SOURCES:
        for w in league_source.weeks(src)[0]:
            assert {"week", "start", "end", "teams", "matchups"} <= set(w)
            for a, b in w["matchups"]:
                assert a in w["teams"] and b in w["teams"]
            for t, slots in (w.get("lineups") or {}).items():
                assert sum(s["starter"] for s in slots) <= 10, t   # haftalık lineup: ilk 10 (Yahoo'da boş bırakılan yer olabilir: "(Empty)")
