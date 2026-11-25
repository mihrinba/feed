"""F215: a rookie's last college season (ESPN stats JSON) → translated NBA rates; 'none' and too-short seasons give no prior."""
import os, sys
import prenba  # noqa: E402

J = {"categories": [{"name": "averages", "labels": ["GP", "MIN", "FG", "3PT", "FT", "REB", "AST", "BLK", "STL", "TO", "PTS"],
                     "statistics": [{"season": {"year": 2025}, "stats": ["30", "20.0", "3.0-7.0", "1.0-3.0", "1.0-2.0", "4.0", "1.0", "0.5", "0.5", "1.0", "8.0"]},
                                    {"season": {"year": 2026}, "stats": ["35", "30.0", "6.0-12.0", "2.0-5.0", "4.0-5.0", "6.0", "2.4", "1.2", "0.9", "2.1", "18.0"]}]}]}
F = {"rate": {k: .8 for k in prenba.CNT + prenba.VOL}, "pct": {"p2": .95, "p3": .9, "ft": 1.0}}


def test_last_college_season_before_the_nba():
    c = prenba.college(J, 2027)
    assert c["year"] == 2026 and c["fga2"] == 7.0 and c["tpa"] == 5.0
    assert prenba.college(J, 2026)["year"] == 2025


def test_translated():
    t = prenba.translated("X", {"players": {"X": prenba.college(J, 2027)}, "_factors": F})
    assert abs(t["rate"]["reb"] - 6.0 / 30 * .8) < 1e-9
    assert abs(t["pct"]["ft"] - .8) < 1e-9 and abs(t["pct"]["p3"] - .4 * .9) < 1e-9


def test_no_prior():
    assert prenba.translated("X", {"players": {"X": {"none": "2026-11-25"}}, "_factors": F}) is None
    assert prenba.translated("X", {"players": {"X": {"g": 5, "min": 10.0}}, "_factors": F}) is None   # 50 minutes say nothing
    assert prenba.translated("X", {"players": {"X": prenba.college(J, 2027)}}) is None                  # no factors yet
