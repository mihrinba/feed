"""K914 (Serhat 29 Ara, Bones Hyland): hurt himself + borrowed role + under 6 usable games before the teammate returns → not ROSTER."""
import datetime as dt
from collectors import label_guard as LG

T = dt.date(2026, 12, 29)
PJ = {"ros": {"mate": {"p": "Anthony Edwards", "back": "2027-01-18"}},
      "next": {"days": [["2027-01-04", .9, 22], ["2027-01-06", .9, 22], ["2027-01-08", .8, 22]]},
      "next2": {"days": [["2027-01-11", .9, 22], ["2027-01-13", .9, 22], ["2027-01-15", .9, 22]]},
      "next3": {"days": [["2027-01-18", .9, 9], ["2027-01-20", .9, 9]]}}
V = {"role": "borrowed"}
BY = {"B H": [{"date": "2026-12-23", "played": True, "min": 20}, {"date": "2026-12-26", "played": False, "min": 0}]}


def test_hurt_short_window():
    assert round(LG.short_window_games(PJ, "2027-01-18"), 1) == 5.3
    assert LG.short_hurt("B H", V, {"status": "Out", "return": "2026-12-31"}, PJ, BY, T)


def test_healthy_or_long_window_keeps_roster():
    assert not LG.short_hurt("B H", V, None, PJ, BY, T)                                   # not on the report
    long_pj = {**PJ, "ros": {"mate": {"p": "X", "back": "2027-02-10"}},
               "next3": {"days": [["2027-01-18", .9, 22], ["2027-01-20", .9, 22]]}}
    assert not LG.short_hurt("B H", V, {"status": "Out"}, long_pj, BY, T)                # 7.1 games
    played = {"B H": [{"date": "2026-12-28", "played": True, "min": 24}]}
    assert not LG.short_hurt("B H", V, {"status": "Day-To-Day"}, PJ, played, T)          # DTD but played his last game
