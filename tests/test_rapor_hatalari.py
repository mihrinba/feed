"""14 Kas sabah raporu hata listesi (reports/rapor_hatalari.jsonl) için düzeltmelerin testleri."""
import datetime as dt, glob, os, sys
import yaml
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("lib", "collectors"):
    sys.path.insert(0, os.path.join(ROOT, d))


def test_workflows_parse():
    """hat.yml'de tırnaksız ': ' içeren adım adı tüm hattı durdurdu (14 Kas, 5 çalışma)."""
    for f in glob.glob(os.path.join(ROOT, ".github", "workflows", "*.yml")):
        y = yaml.safe_load(open(f, encoding="utf-8"))
        assert isinstance(y, dict) and y.get("jobs"), f


def test_week_value_prefers_espn_return():
    import view_value as VV
    v = {"ros": "Top 150", "tier": "Top 150", "role": "out", "return": "2026-11-11", "at": "2026-11-09T06:00:00Z", "rv": 12}
    day = dt.date(2026, 11, 13)
    a = VV.week_value(v, day, "2026-12-19")
    assert a["wv"] == VV.WORST and "19.12" in a["why"]
    b = VV.week_value(v, day, None)          # görüşteki tarih geçmiş, ESPN yok → tarih yok
    assert b["wv"] == VV.WORST and "tarihi yok" in b["why"]


def test_state_stale():
    import events as E
    t = dt.date(2026, 11, 13)
    v = {"at": "2026-11-09T06:00:00Z", "return": "2026-11-11", "now_why": "Out with a calf injury"}
    assert "passed" in E.state_stale("H", v, {}, {"H": {"status": "Out", "return": "2026-11-19"}}, t)
    w = {"at": "2026-11-09T06:00:00Z", "now_why": "Day-to-day with a left ankle sprain"}
    by = {"W": [{"date": "2026-11-10", "min": 17.0}]}
    assert "played" in E.state_stale("W", w, by, {}, t)
    assert E.state_stale("W", w, {}, {}, t) is None
    assert E.state_stale("W", {**w, "now_why": "Backup center"}, by, {}, t) is None


def test_long_out_and_mate_missing():
    """K293: Caleb Wilson out a month, Powell's outlook silent → flagged; naming him (text or dep) clears it."""
    import events as E
    t = dt.date(2026, 11, 14)
    by = {"Caleb Wilson": [{"date": "2026-11-11", "team": "CHI", "min": 31.0}] * 3, "Norman Powell": [{"date": "2026-11-13", "team": "CHI", "min": 29.0}] * 3,
          "Bench Guy": [{"date": "2026-11-13", "team": "CHI", "min": 12.0}] * 3}
    I = {"Caleb Wilson": {"status": "Out", "return": "2026-12-13"}, "Bench Guy": {"status": "Out", "return": "2026-12-20"}}
    LO = E.long_out(I, {}, by, t)
    assert LO == {"CHI": [("Caleb Wilson", "2026-12-13")]}
    v = {"outlook": "Starts for Chicago at about 29 minutes.", "deps": [{"k": "starter", "v": True}]}
    assert E.mate_missing("Norman Powell", v, "CHI", LO) == [("Caleb Wilson", "2026-12-13")]
    assert E.mate_missing("Norman Powell", {**v, "outlook": "With Wilson out his shots rise."}, "CHI", LO) == []
    assert E.mate_missing("Norman Powell", {**v, "deps": [{"k": "mate_out", "p": "Caleb Wilson"}]}, "CHI", LO) == []
    assert E.long_out({"Caleb Wilson": {"status": "Out", "return": "2026-11-20"}}, {}, by, t) == {}      # back within two weeks
