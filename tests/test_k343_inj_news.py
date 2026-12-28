"""K343 (Serhat 29 Ara, Diabaté): a newer 'probable' headline replaces ESPN's stale Out entry."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "collectors"))
import inj_news as IN


def test_newer_probable_headline_wins():
    inj = [{"name": "Moussa Diabate", "status": "Out", "short": "Diabate (concussion-like symptoms) has been ruled out for Sunday's game against Miami.",
            "date": "2026-12-27", "return": "2026-12-29"}]
    news = {"players": {"Moussa Diabate": [
        {"t": "Diabate (concussion-like symptoms) is listed as probable for Tuesday's game against Orlando.", "at": "2026-12-28T19:34:00Z"},
        {"t": "Diabate (concussion-like symptoms) has been ruled out for Sunday's game against Miami.", "at": "2026-12-27T18:08:52Z"}]}}
    assert IN.apply(inj, news) == 1
    assert inj[0]["status"] == "Day-To-Day" and "probable" in inj[0]["short"] and inj[0]["espn"]["status"] == "Out"


def test_older_or_downgrade_headline_does_nothing():
    inj = [{"name": "A B", "status": "Out", "short": "B is out for Friday.", "date": "2026-12-28", "return": ""}]
    news = {"players": {"A B": [{"t": "B is probable for Friday.", "at": "2026-12-27T10:00:00Z"}]}}
    assert IN.apply(inj, news) == 0 and inj[0]["status"] == "Out"
    news = {"players": {"A B": [{"t": "B has been ruled out for Saturday.", "at": "2026-12-29T10:00:00Z"}]}}
    assert IN.apply(inj, news) == 0
