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
