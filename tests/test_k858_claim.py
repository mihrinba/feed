"""K858 (Serhat 18 Ara 12:14, Grayson Allen): an "above last season" shooting claim is judged on the window the sentence speaks of."""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "collectors"))
import events as E  # noqa: E402


def _rows():
    # 10 games: the first 6 (older than two weeks) 4/4 FT, the last 4 (inside two weeks) 2/4 FT → season 32/40 = 80%, last two weeks 8/16 = 50%
    out = []
    for i in range(10):
        d = dt.date(2026, 11, 20) + dt.timedelta(days=i * 3)
        ft = (4, 4) if i < 6 else (2, 4)
        out.append({"date": d.isoformat(), "played": True, "min": 28, "ftm": ft[0], "fta": ft[1], "tpm": 2, "tpa": 6, "fgm": 5, "fga": 11})
    return {"X": out}


HIST = {"X": {"seasons": {"2025-26": {"line": {"ft": 0.70, "tp": 0.35}}}}}
TODAY = dt.date(2026, 12, 18)


def test_season_claim_judged_on_season():
    v = {"outlook": "Free throws carry the line, and his 80% free-throw mark sits above last season."}
    assert E.claim_check("X", v, _rows(), HIST, TODAY) is None


def test_recent_claim_judged_on_two_weeks():
    v = {"outlook": "Lately his free throws sit above last season."}
    why = E.claim_check("X", v, _rows(), HIST, TODAY)
    assert why and "last two weeks" in why
