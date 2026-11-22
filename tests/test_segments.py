"""K577: a two-week matchup's second lineup (lib/weeks.merge_segments)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from weeks import merge_segments, in_ranges  # noqa: E402

S = lambda pos, p, st=True: {"pos": pos, "player": p, "nba": "X", "starter": st}


def test_merge():
    w = {"week": 7, "start": "2026-11-30", "end": "2026-12-13",
         "lineups": {"A": [S("G", "a1"), S("F", "a2"), S("BN", "a3", False)]},
         "segments": [{"from": "2026-12-07", "lineups": {"A": [S("G", "a1"), S("F", "a3"), S("BN", "a2", False)]}}]}
    m = merge_segments(w)
    L = {s["player"]: s for s in m["lineups"]["A"]}
    assert L["a1"]["starter"] and "part" not in L["a1"]
    assert L["a2"]["starter"] and L["a2"]["pos"] == "F" and L["a2"]["part"] == ["2026-11-30", "2026-12-06"]
    assert L["a3"]["starter"] and L["a3"]["part"] == ["2026-12-07", "2026-12-13"]
    assert m["seg_ranges"] == {"a2": [["2026-11-30", "2026-12-06"]], "a3": [["2026-12-07", "2026-12-13"]]}
    assert in_ranges("2026-12-08", m["seg_ranges"]["a3"]) and not in_ranges("2026-12-01", m["seg_ranges"]["a3"])


def test_plain_week_unchanged():
    w = {"week": 5, "start": "a", "end": "b", "lineups": {"A": [S("G", "x")]}}
    assert merge_segments(w) is w
