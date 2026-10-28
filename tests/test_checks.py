import datetime as dt, types
import checks


def _ctx(**kw):
    c = types.SimpleNamespace(cfg={"my_team": "U"}, players={}, injuries=[], il={}, today=dt.date(2026, 10, 28),
                              cur_week=2, diff={})
    c.__dict__.update(kw)
    return c


def _D(**kw):
    d = {"moves": [], "worst": [], "news": [], "radar": [], "lineup": None, "on_il": [], "il_tips": [],
         "next": {"week": 3}}
    d.update(kw)
    return d


def bad(res, code):
    return next(c for c in res if c["code"] == code)["bad"]


def test_owned_pickup_and_il_first_flagged():
    a = {"name": "X", "owner": "Other"}; d = {"name": "Y", "owner": "U"}
    res = checks.run(_ctx(), _D(moves=[{"add": a, "drop": d, "text": "Y yerine alırsak kazandırdığı: sayı."}],
                               il_tips=[{"name": "Z"}]), {})
    assert bad(res, "alim_bosta") == ["X"] and bad(res, "il_once")


def test_gain_only_turnovers_flagged():
    a = {"name": "X", "owner": "FA"}; d = {"name": "Y", "owner": "U"}
    res = checks.run(_ctx(), _D(moves=[{"add": a, "drop": d, "text": "Y yerine alırsak kazandırdığı: daha az top kaybı; kaybettirdiği: sayı."}]), {})
    assert bad(res, "al_kazanc") == ["X"]


def test_important_injury_missing_flagged():
    inj = [{"name": "Star", "status": "Out", "return": "2026-12-20", "short": "surgery"}]
    ctx = _ctx(injuries=inj, diff={"inj_updated": ["Star"]},
               players={"s": {"name": "Star", "owner": "T", "season": {"min": 34}, "proj": None}})
    assert bad(checks.run(ctx, _D(), {}), "onemli_sakatlik") == ["Star"]
