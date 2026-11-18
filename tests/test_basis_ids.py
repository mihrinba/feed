"""build.py _basis: take ids may end with ':v2' (F41 rules rewrite) — the date is still read (3 Kas: dev build fell over)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site"))
import build


def test_review_id_with_rules_suffix():
    rows = {"X Y": [{"date": "2026-11-01", "min": 30, "pts": 10, "reb": 2, "ast": 1, "stl": 1, "blk": 0, "tpm": 1, "tov": 1,
                     "fgm": 4, "fga": 9, "ftm": 1, "fta": 2, "gid": "1", "team": "AAA", "opp": "BBB", "starter": True}]}
    b = build._basis("review:X Y:2026-11-03:v2", "X Y", rows, {}, {})
    assert b and b["t"] == "review" and "Nov 3" in b["x"]


def test_injury_headline_same_sentence_once_k425():
    """K425 (Serhat 18 Kas, G. Allen): ESPN's short note and the RotoWire headline are the same sentence — show it once."""
    s = "Allen (hamstring) has been ruled out for Tuesday's game against the Kings."
    inj = {"G A": {"status": "Out", "short": s}}
    b = build._basis("status:G A:ingame:2026-11-18T02:19", "G A", {}, inj, {"G A": [{"t": s, "at": "2026-11-18T01:00", "ty": "Rotowire"}]})
    assert b["t"] == "injury" and "n" not in b
    b = build._basis("status:G A:ingame:2026-11-18T02:19", "G A", {}, inj, {"G A": [{"t": "Allen will undergo an MRI.", "at": "2026-11-18T01:00", "ty": "Rotowire"}]})
    assert b["n"].startswith("Allen will undergo")
