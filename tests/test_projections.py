import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "collectors"))
import projections as pj  # noqa: E402


def test_b2b_second_night_missed():
    rows = [{"date": d} for d in ("2026-10-21", "2026-10-23", "2026-10-25")]
    team = {"2026-10-21", "2026-10-22", "2026-10-23", "2026-10-24", "2026-10-25"}
    assert pj.facts_b2b(rows, team) == (2, 2)   # 21→22 and 23→24; 22 and 24 he did not play, so no pair starts there


def test_rates_per_minute():
    r = {k: 0 for k in pj.K}
    r.update(min=30, pts=30, fga=10, fgm=5)
    rt, m = pj.rates([r, dict(r)])
    assert m == 30 and rt["pts"] == 1 and rt["fgm"] / rt["fga"] == .5
