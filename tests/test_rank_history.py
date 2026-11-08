"""K227: P8 sıra geçmişi (site/build.py rank_history) — haftalık nokta ancak oyuncunun en az 5 maçı varsa; bugünün noktası her zaman."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site"))
import build


def _rows():
    d0, rows = dt.date(2026, 10, 20), []   # Tue; Sundays 25 Oct, 1 Nov, 8 Nov; last day 10 Nov
    for i in range(60):   # a pool of 60 players playing every day
        for k in range(22):
            d = (d0 + dt.timedelta(days=k)).isoformat()
            rows.append(dict(name=f"P{i}", date=d, played=True, pts=10 + i % 7, reb=5, ast=3, stl=1, blk=1, tov=2, tpm=1, fgm=4, fga=9, ftm=2, fta=3))
    for k in (0, 2, 4, 6, 8, 10, 12):   # "Late": 7 games, the 5th on 28 Oct → first weekly point 1 Nov
        rows.append(dict(name="Late", date=(d0 + dt.timedelta(days=k)).isoformat(), played=True, pts=30, reb=10, ast=8, stl=2, blk=1, tov=3, tpm=3, fgm=11, fga=20, ftm=5, fta=6))
    rows.append(dict(name="Few", date="2026-11-08", played=True, pts=20, reb=5, ast=5, stl=1, blk=1, tov=1, tpm=2, fgm=8, fga=15, ftm=2, fta=2))
    for d in ("2026-11-09", "2026-11-10"):
        rows.append(dict(name="Few", date=d, played=True, pts=20, reb=5, ast=5, stl=1, blk=1, tov=1, tpm=2, fgm=8, fga=15, ftm=2, fta=2))
    return rows


def test_first_point_after_fifth_game(monkeypatch):
    monkeypatch.setattr(build, "_box", _rows)
    H = build.rank_history({"Late", "Few", "P3"})
    assert [d for d, _ in H["Late"]] == ["2026-11-01", "2026-11-08", "2026-11-10"]   # 25 Oct (3 games) left out
    assert [d for d, _ in H["P3"]][0] == "2026-10-25"   # 6 games by the first Sunday
    assert [d for d, _ in H["Few"]] == ["2026-11-10"]   # 3 games: only today's point
