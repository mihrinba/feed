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



def test_expert_compute_no_crash_with_board_match():
    """K18 (6 Kas): döngü değişkeni decay ağırlığını eziyordu; eşleşen oyuncuda TypeError."""
    import datetime as dt, types
    from signals import expert
    ctx = types.SimpleNamespace(dan={"board_updated": "(Updated 11/5/26 @ 11am PT)",
                                     "board": [{"name": "Santi Aldama", "category": "Graduates", "burgers": 0, "fries": 0, "note": ""}]},
                                today=dt.date(2026, 11, 6), cur_week=4,
                                players={"aldama": {"name": "Santi Aldama", "team": "DAL", "owner": "FA"}})
    out = expert.compute(ctx)
    assert "aldama" in out and out["aldama"][0].score == 2.0


def test_punt_damp_shrinks_assist_only_role_bonus():
    """K20 (6 Kas, Tre Jones): punt kategoriden (AST) gelen artışın rol bonusu küçülür."""
    import types
    from core import Evidence
    from decide import punt_damp
    W = {c: 1.0 for c in ("fg", "ft", "pts", "reb", "ast", "stl", "blk", "tpm", "tov")}; W["ast"] = 0.0
    line = {"min": 24, "pts": 6, "reb": 2, "ast": 7, "stl": .8, "blk": .1, "tpm": .5, "tov": 2, "fgm": 2.5, "fga": 6, "ftm": .5, "fta": .6}
    ctx = types.SimpleNamespace(cfg={"category_weights": W}, players={"tj": {"name": "Tre Jones", "l3": line, "rows": [1]}})
    sig = {"tj": [Evidence("role", 2.0, "dakikası arttı"), Evidence("injury", -0.3, "x", ["injury_minor"])]}
    punt_damp(ctx, sig)
    assert sig["tj"][0].score < 2.0 and "punt_heavy" in sig["tj"][0].tags and sig["tj"][1].score == -0.3


def test_adds_left_counts_this_week():
    """K24 (6 Kas): bu haftanın eklemeleri transactions.json'dan."""
    import datetime as dt
    from render import adds_left
    a = adds_left("Underwood", dt.date(2026, 11, 6))
    assert a and a["limit"] == 3 and 0 <= a["used"] <= 3 and a["start"] == "2026-11-02" and a["end"] == "2026-11-08"


def test_returning_boost_soon_back_player():
    """K19 (6 Kas, Aldama): 0 maç, dönüşü yarın, projeksiyonu 21 dk → Out cezası kalkar, 'dönüyor' kanıtı gelir."""
    import datetime as dt, types
    from core import Evidence
    from decide import returning_boost
    ctx = types.SimpleNamespace(today=dt.date(2026, 11, 6), injuries=[{"name": "Santi Aldama", "return": "2026-11-06", "status": "Out"}],
                                players={"sa": {"name": "Santi Aldama", "owner": "FA", "rows": [], "proj": {"min": 21}, "val_proj": 0.0}})
    sig = {"sa": [Evidence("injury", -1.5, "Out: knee", ["injury"])]}
    returning_boost(ctx, sig)
    assert [e.signal for e in sig["sa"]] == ["role"] and sig["sa"][0].score == 1.0 and "returning" in sig["sa"][0].tags


def test_returning_boost_clears_long_injury_tag():
    import datetime as dt, types
    from core import Evidence
    from decide import returning_boost
    ctx = types.SimpleNamespace(today=dt.date(2026, 11, 6), injuries=[{"name": "Santi Aldama", "return": "2026-11-06", "status": "Out"}],
                                players={"sa": {"name": "Santi Aldama", "owner": "FA", "rows": [], "proj": {"min": 21}, "val_proj": -0.5}})
    sig = {"sa": [Evidence("injury", -4.0, "uzun süre yok", ["injury", "injury_long"])]}
    returning_boost(ctx, sig)
    assert all(e.signal != "injury" for e in sig["sa"])
