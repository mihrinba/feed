"""F15 (9 Kas): tavsiye motoru görüş arşivinden — view_value, pool, team_advice ve bağlı K222–K226, K234, K235, K237."""
import datetime as dt
import os, sys, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (os.path.join(ROOT, "advisor"), os.path.join(ROOT, "lib"), os.path.join(ROOT, "collectors"), ROOT):
    if p not in sys.path:
        sys.path.insert(0, p)

import view_value as VV          # noqa: E402
from core import Calendar, Evidence   # noqa: E402

MON = dt.date(2026, 11, 9)       # H4'ün Pazartesi'si: bugün eklenen H5'te (16 Kas) oynar
CAL = Calendar(dt.date(2026, 10, 20), dt.date(2026, 10, 25))
W = {"pts": 1.0, "reb": 1.0, "ast": 0.0, "stl": 0.8, "blk": 1.0, "tpm": 1.0, "fg": 1.0, "ft": 1.0, "tov": 0.6}


def v11(**kw):
    v = {"rv": 12, "role": "own", "at": "2026-11-09T07:00:00Z"}
    v.update(kw)
    return v


def test_play_start_monday_next_week_sunday_tomorrow():
    assert VV.play_start(MON) == dt.date(2026, 11, 16)
    assert VV.play_start(dt.date(2026, 11, 15)) == dt.date(2026, 11, 16)
    assert VV.play_start(dt.date(2026, 11, 12)) == dt.date(2026, 11, 16)


def test_window_ending_before_play_week_counts_ros_K234():
    """Alijah Martin (7 Kas): borrowed dönem kilit günü bitiyor → oynayacağı haftaya değeri ROS."""
    v = v11(role="borrowed", ros="150+", ros_range=["150+", "150+"], tier="Top 150", now_range=["Top 100", "Top 150"], window_end="2026-11-16")
    w = VV.week_value(v, MON)
    assert w["wv"] == 6 and "yetmiyor" in w["why"]
    v["window_end"] = "2026-11-22"            # da Silva: dönem H5'i kapsıyor → dönem kademesi
    assert VV.week_value(v, MON)["wv"] == 5


def test_minutes_cap_is_not_role_loss_K224():
    """Aldama: son görüş dönemi bırakmış, bir önceki görüşte ~15 Kas'a kadar sınır var → değer ROS, neden 'geçici sınır'."""
    hist = {"rv": 11, "role": "own", "at": "2026-11-08T23:11:14Z", "ros": "Top 150", "ros_range": ["Top 100", "150+"],
            "tier": "150+", "now_range": ["Top 150", "150+"], "window_end": "2026-11-15"}
    v = v11(ros="Top 150", ros_range=["Top 100", "150+"], tier="150+", at="2026-11-09T18:40:00Z", history=[hist])
    w = VV.week_value(v, MON)
    assert w["wv"] == 5 and "geçici sınır" in w["why"] and w["window"][2] == "geçmiş görüş"
    old = dict(hist, at="2026-11-01T00:00:00Z")          # 4 günden eski geçmiş görüş okunmaz
    assert VV.week_value(dict(v, history=[old]), MON)["window"] is None


def test_out_player_by_return_date():
    v = v11(role="out", ros="Top 60", ros_range=["Top 35", "Top 60"], **{"return": "2027-01-02"})
    assert VV.week_value(v, MON)["wv"] == 6
    v["return"] = "2026-11-11"
    assert VV.week_value(v, MON)["wv"] == 3
    del v["return"]
    assert VV.week_value(v, MON, espn_return="2026-11-17")["wv"] == 3      # görüşte yoksa ESPN, oynayacağı haftanın 2. günü


def test_rest_is_not_injury_K223():
    from signals import injury
    rest = {"name": "Robert Williams III", "status": "Out", "short": "Williams (rest) won't play in Saturday's game against the Spurs.",
            "long": "", "return": "2026-11-10"}
    hurt = {"name": "Ariel Hukporti", "status": "Out", "short": "Hukporti has sustained a season-ending ruptured right Achilles tendon",
            "long": "out for the rest of the season", "return": ""}
    assert injury.is_rest(rest) and not injury.is_rest(hurt)
    ctx = types.SimpleNamespace(injuries=[rest], cal=CAL, cur_week=4, players={"rw": {"name": "Robert Williams III"}})
    ev = injury.compute(ctx)["rw"][0]
    assert ev.score == 0 and "injury" not in ev.tags and "rest" in ev.tags


def _row(d, mins, margin=0, starter=False, gid=None):
    return {"date": d, "min": mins, "pf": 2, "margin": margin, "starter": starter, "gid": gid or d, "played": True,
            "pts": 8, "reb": 3, "ast": 1, "stl": 1, "blk": 0, "tpm": 1, "fgm": 3, "fga": 7, "ftm": 1, "fta": 1, "tov": 1}


def test_blowout_minutes_not_role_increase_K225():
    from core import avg
    from signals import role
    rows = [_row(f"2026-11-0{i}", 14) for i in range(1, 6)] + [_row("2026-11-06", 33, margin=39), _row("2026-11-07", 13)]
    p = {"rows": rows, "prior": avg(rows[:-3]), "proj": None}
    out = role.compute(types.SimpleNamespace(players={"s": p}, cfg={"category_weights": W}))
    assert "s" not in out                         # 33 dk'lık fark açık maç trende girmez → "dakikası arttı" yok
    rows[-2]["margin"] = 5                        # aynı maç yakın bitseydi artış sayılırdı
    out = role.compute(types.SimpleNamespace(players={"s": dict(p, prior=avg(rows[:-3]))}, cfg={"category_weights": W}))
    assert "s" in out and out["s"][0].score > 0


def test_model_marks_margin_and_position_source_K225_K226():
    import model
    cfg = {"category_weights": W, "sources": {"projections": "yok.csv"}, "decision": {"prior_games": 6}}
    box = [dict(_row("2026-11-07", 30, gid="g1"), name="A A", team="X", pts=120),
           dict(_row("2026-11-07", 30, gid="g1"), name="B B", team="Y", pts=90)]
    for r in box:
        r.pop("margin")
    ctx = model.build(cfg, CAL, MON, {"U": ["A A", "B B"]}, [], box, [], {"A A": {"team": "X", "pos": "C"}, "B B": {"team": "Y", "pos": "G"}},
                      {}, {}, positions={"B B": "G/F"})
    a, b = ctx.players["a a"], ctx.players["b b"]
    assert a["rows"][0]["margin"] == 30 and b["rows"][0]["margin"] == -30 and model.blowout(a["rows"][0])
    assert a["pos_src"] == "espn" and b["pos_src"] == "yahoo" and b["pos"] == {"G", "F"}


LINE_GOOD = {"min": 22, "pts": 10, "reb": 8, "ast": 1, "stl": .6, "blk": 1.6, "tpm": .3, "fgm": 4.5, "fga": 8, "ftm": 1.5, "fta": 2, "tov": 1, "gp": 5}
LINE_BAD = {"min": 26, "pts": 4, "reb": 3, "ast": 2, "stl": 1.2, "blk": .6, "tpm": .3, "fgm": 1.6, "fga": 4.5, "ftm": .5, "fta": .8, "tov": 1, "gp": 5}


def _pl(name, owner, line, val=0.0):
    return {"key": name.lower(), "name": name, "team": "POR" if owner == "FA" else "WAS", "owner": owner, "pos": {"C"}, "rows": [],
            "season": dict(line, gp=5), "line": line, "l3": line, "val": val}


def _ctx(views, players):
    wk = {5: {"POR": [dt.date(2026, 11, d) for d in (16, 18, 20, 22)], "WAS": [dt.date(2026, 11, d) for d in (17, 19, 21)]}}
    return types.SimpleNamespace(players={p["key"]: p for p in players}, views=views, injuries=[], report_day=MON, cal=CAL,
                                 dan={}, week_games=wk, cfg={"category_weights": W}, ages={})


def _pool(adds_left, n_fa=2):
    import pool
    views = {"Coulibaly": v11(ros="150+", ros_range=["Top 150", "150+"], tier="150+"),
             "Ware": v11(ros="150+", ros_range=["Top 150", "150+"], tier="150+"),
             "Towns": v11(ros="Top 35", ros_range=["Top 20", "Top 35"], tier="Top 35")}
    mine = [_pl("Coulibaly", "U", LINE_BAD, -2), _pl("Ware", "U", LINE_BAD, -2.5), _pl("Towns", "U", LINE_GOOD, 3)]
    fas = []
    for i in range(n_fa):
        n = f"Fa{i}"
        views[n] = v11(ros="Top 150", ros_range=["Top 100", "Top 150"], tier="Top 150")      # RWIII tipi: 16 dk, görüş Top 150
        fas.append(_pl(n, "FA", dict(LINE_GOOD, min=16), 0.5))
    ctx = _ctx(views, mine + fas)
    adds = {"left": adds_left, "limit": 3, "used": 3 - adds_left, "faab_left": 30}
    return pool.build(ctx, {}, mine, [], 0, adds, lambda ten: True)


def test_moves_capped_by_adds_left_K222_and_no_minutes_threshold_K223():
    r = _pool(2)
    assert [m["add"]["name"] for m in r["moves"]] == ["Fa0", "Fa1"]           # 16 dk'lık adaylar havuzda (eşik yok)
    assert [m["cmp"]["name"] for m in r["moves"]] == ["Ware", "Coulibaly"] or len({m["cmp"]["name"] for m in r["moves"]}) == 2
    assert all(m["kind"] == "AL" and m["bid_range"] == (1, 3) for m in r["moves"])
    r = _pool(1)
    assert len(r["moves"]) == 1 and "hakkı" in r["all_pool"][1]["pool_note"]
    r = _pool(0)
    assert r["moves"] == [] and "kalmadı" in r["all_pool"][0]["pool_note"]


def test_core_never_dropped_and_pool_note_K235():
    r = _pool(3, n_fa=3)
    assert "Towns" in [p["name"] for p in r["protected"]] and all(m["cmp"]["name"] != "Towns" for m in r["moves"])
    assert len(r["moves"]) == 2 and r["pool"][0]["pool_note"]                 # 3. aday: bırakılacak uygun oyuncu yok, nedeni yazılı


def test_checks_adds_limit_and_top_candidates():
    import checks
    ctx = types.SimpleNamespace(cfg={"my_team": "U"}, players={}, injuries=[], il={}, today=MON, cur_week=4, diff={})
    a = {"name": "X", "owner": "FA", "vw": {"ros": 5}}
    D = {"moves": [{"add": a, "drop": None, "text": ""}], "worst": [], "news": [], "radar": [], "lineup": None, "on_il": [],
         "il_tips": [], "next": {"week": 4}, "adds": {"left": 0}, "pool": [], "all_pool": [a, {"name": "Y", "vw": {"role": "own"}}]}
    res = {c["code"]: c["bad"] for c in checks.run(ctx, D, {})}
    assert res["hak_siniri"] and res["ust_aday_taslakta"] == ["Y"]


def test_team_advice_speculative_from_v11_scenarios_K237():
    import team_advice as TA
    up = v11(ros="150+", ros_range=["150+", "150+"], tier="150+", scenarios=[{"dir": "up", "tier": "Top 100", "if": "if he starts"}])
    wv, why, w = TA.week_value(up, MON)
    assert wv == 6 and w["up"] == 4
    r = TA._row("Stewart", up, MON, "add")
    assert r["ros_i"] - r["up"] >= 2 and r["rv"] == 12      # spekülatif koşulu (ROS'tan 2+ kademe iyi) artık v11'den okunuyor
    assert TA.week_value(None, MON)[0] == 6
