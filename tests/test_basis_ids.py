"""build.py _basis: take ids may end with ':v2' (F41 rules rewrite) — the date is still read (3 Kas: dev build fell over)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site"))
import build


def test_review_id_with_rules_suffix():
    rows = {"X Y": [{"date": "2026-11-01", "min": 30, "pts": 10, "reb": 2, "ast": 1, "stl": 1, "blk": 0, "tpm": 1, "tov": 1,
                     "fgm": 4, "fga": 9, "ftm": 1, "fta": 2, "gid": "1", "team": "AAA", "opp": "BBB", "starter": True}]}
    b = build._basis("review:X Y:2026-11-03:v2", "X Y", rows, {}, {})
    assert b and b["t"] == "review" and "Nov 3" in b["x"]
