"""K860 (Serhat 18 Ara 23:14/23:32): no forced teammate note for stars or for a player who is hurt himself."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "collectors"))
import events as E  # noqa: E402
import check_takes as C  # noqa: E402


def test_star_view():
    assert E.star_view({"tier": "Top 10"}) and E.star_view({"rank_now": 5}) and not E.star_view({"tier": "Top 60", "rank_now": 45})


def test_self_hurt():
    assert E.self_hurt("A", {"role": "out"}, {}) and E.self_hurt("A", {}, {"A": {"status": "Questionable"}}) and not E.self_hurt("A", {"role": "own"}, {})


def test_nowwhy_out_contradiction():
    bad = {"role": "out", "now_why": "Back from the abdominal tear: 31 minutes on his return, off the injury report."}
    ok = {"role": "out", "now_why": "Out with a sore elbow; ESPN has him back for the next game."}
    assert C.check_k860("X", bad) and not C.check_k860("X", ok)
