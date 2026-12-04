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
                # haftalık lineup: ilk 10 (Yahoo'da boş bırakılan yer olabilir: "(Empty)"); K577 iki haftalık eşleşme: birleşik dizilişte
                # her parçanın oyuncusu ("part") yalnız kendi günlerinde sayılır — her gün en çok 10 (K813, 4 Ara: ikinci pazartesi kilitten önce)
                days = sorted({x for s in slots if s.get("part") for x in s["part"]}) or [None]
                for d in days:
                    assert sum(1 for s in slots if s["starter"] and (not s.get("part") or d is None or s["part"][0] <= d <= s["part"][1])) <= 10, (t, d)


def test_roster_names_match_player_data_k753():
    """K753 (Serhat 30 Kas): a rostered name the player data does not know (Yahoo "Nurkić" vs ESPN "Nurkic") shows the player as a
    free agent on the card and in Waivers. Every name on a league roster must exist in espn_rosters.json."""
    import json, os
    root = os.path.join(os.path.dirname(__file__), "..")
    R = json.load(open(os.path.join(root, "data", "league", "2026-27", "rosters.json"), encoding="utf-8"))
    esp = json.load(open(os.path.join(root, "data", "nba", "2026-27", "raw", "espn_rosters.json"), encoding="utf-8"))
    names = [n for L in list(R["teams"].values()) + list((R.get("il") or {}).values()) for n in L]
    assert [n for n in names if n not in esp] == []
