import datetime as dt
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (os.path.join(ROOT, "advisor"), os.path.join(ROOT, "lib"), ROOT):
    sys.path.insert(0, p)

from core import Calendar           # noqa: E402
import model, run                   # noqa: E402

CAL = Calendar(dt.date(2026, 10, 20), dt.date(2026, 10, 25))


def test_lineup_week_monday_is_this_week():
    assert run.lineup_week(CAL, dt.date(2026, 10, 26)) == 2        # Pazartesi sabahı: kilitlenecek olan bu hafta
    assert run.lineup_week(CAL, dt.date(2026, 10, 27)) == 3        # Salı: gelecek hafta
    assert run.lineup_week(CAL, dt.date(2026, 10, 25)) == 2        # Pazar: gelecek hafta


def test_scale_proj_to_current_minutes():
    pr = {c: 1.0 for c in model.PROJ_COUNT}; pr["min"] = 20.0
    s = model.scale_proj(pr, {"min": 25.0})
    assert abs(s["pts"] - 1.25) < 1e-9 and abs(s["min"] - 25.0) < 1e-9
    assert abs(model.scale_proj(pr, {"min": 60.0})["pts"] - 1.4) < 1e-9   # üst sınır


def test_avail_games_injury_discount():
    import decide
    from types import SimpleNamespace
    d = [dt.date(2026, 11, x) for x in (3, 5, 7)]
    ctx = SimpleNamespace(week_games={3: {"IND": d}}, injuries=[
        {"name": "A", "status": "Day-To-Day", "return": ""},
        {"name": "B", "status": "Out", "return": "2026-11-06"}])
    base = {"team": "IND", "rows": [{"date": "2026-10-28"}], "missed_team_dates": ["2026-10-31", "2026-11-01"]}
    assert decide.avail_games(ctx, dict(base, name="C"), 3) == 3
    assert decide.avail_games(ctx, dict(base, name="A"), 3) == 1.5          # DTD + son 2 maç yok
    assert abs(decide.avail_games(ctx, dict(base, name="B"), 3) - 0.8) < 1e-9  # sadece 7 Kas


def test_dan_board_age_decay():
    import datetime as dt
    from signals.expert import board_age, decay
    assert board_age({"board_updated": "(Updated 10/29/26 @ 11am PT)"}, dt.date(2026, 11, 3)) == 5
    assert board_age({}, dt.date(2026, 11, 3)) is None
    assert decay(2) == 1.0 and abs(decay(5) - .7) < 1e-9 and decay(30) == .25


def test_dan_podcast_notes_fade(tmp_path):
    import datetime as dt, json
    from signals.expert import notes
    p = tmp_path / "n.json"
    p.write_text(json.dumps({"notes": [{"player": "Jalen Smith", "date": "2026-11-01", "direction": "down", "view": "Claxton back"},
                                       {"player": "Jalen Smith", "date": "2026-10-20", "direction": "up", "view": "old"},
                                       {"player": "Ace Bailey", "date": "2026-10-10", "direction": "up", "view": "too old"}]}))
    N = notes(dt.date(2026, 11, 3), str(p))
    assert N["Jalen Smith"][0]["view"] == "Claxton back" and N["Jalen Smith"][1] == 1.0
    assert "Ace Bailey" not in N
