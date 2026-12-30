"""K879 (Serhat 26 Ara 18:08): a free agent's label the facts overtook is withheld; the review event opens."""
import datetime as dt, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from collectors import label_guard as LG  # noqa: E402

D = dt.date


def test_gone():
    assert LG.gone({"short": "Mitchell suffered a torn ACL and MCL and will miss the remainder of the season"})
    assert LG.gone({"short": "Porzingis announced on his social media that he's stepping away from basketball."})
    assert LG.gone({"short": "x", "return": "2027-10-01"}, D(2027, 4, 25))
    assert not LG.gone({"short": "Fox is expected to miss several weeks", "return": "2027-01-06"}, D(2027, 4, 25))


def test_long_out():
    assert LG.long_out({"status": "Out", "return": "2027-01-06"}, D(2026, 12, 26))
    assert not LG.long_out({"status": "Out", "return": "2026-12-28"}, D(2026, 12, 26))
    assert not LG.long_out({"status": "Day-To-Day", "return": "2027-01-06"}, D(2026, 12, 26))


def test_role_ended():
    v = {"at": "2026-12-21T10:00:00Z", "deps": [{"k": "mate_out", "p": "Draymond Green"}]}
    by = {"Draymond Green": [{"date": "2026-12-23", "played": True, "min": 31}]}
    assert LG.role_ended("Charles Bassey", v, by) == "Draymond Green"
    assert LG.role_ended("Charles Bassey", v, {"Draymond Green": [{"date": "2026-12-20", "played": True, "min": 30}]}) is None


def test_wired():
    b = open(os.path.join(ROOT, "site/build.py"), encoding="utf-8").read()
    e = open(os.path.join(ROOT, "collectors/events.py"), encoding="utf-8").read()
    t = open(os.path.join(ROOT, "site/template.html"), encoding="utf-8").read()
    assert "lb = _label_guard(name, v, lb)" in b and "LG.role_ended(n, v, by)" in e and "b.dm - a.dm" in t


def test_k880_k883_wired():
    t = open(os.path.join(ROOT, "site/template.html"), encoding="utf-8").read()
    e = open(os.path.join(ROOT, "collectors/events.py"), encoding="utf-8").read()
    p = open(os.path.join(ROOT, "collectors/projections.py"), encoding="utf-8").read()
    assert "&& !outT(n)).length" in t and "ml && !tOut(s) &&" in t                 # K880
    assert "(LNC[l] || 0) > 1" in t                                               # K881
    assert "data-pc=\"${esc(pcN(n))}\"" in t                                      # K882
    assert "v150(pv) && v150(vt)" in t                                            # K883
    assert "ret_ = missed >= 5" in e and "len(by[m]) == 1" in p                   # K878 / DiVincenzo note


def test_k884_market_needs_projection():
    sys.path.insert(0, os.path.join(ROOT, "lib"))
    import tiers as TR
    v = {"rv": 13, "tier": "Top 100", "ros": "Top 100", "ros_range": ["Top 60", "Top 100"]}
    a = TR.label(v, rank_now=45, gp=20, rank_l14=50)
    b = TR.label(v, rank_now=45, gp=20, rank_l14=50, proj_rank=53)
    c = TR.label(v, rank_now=45, gp=20, rank_l14=50, proj_rank=90)
    assert "SELL HIGH" in TR.label_parts(a) and "SELL HIGH" not in TR.label_parts(b) and "SELL HIGH" in TR.label_parts(c)


def test_k878_mate_cap():
    p = open(os.path.join(ROOT, "collectors/projections.py"), encoding="utf-8").read()
    assert p.count('if mb > mo and not mate.get("min_back")') == 3   # K923: the this-season branch caps too
