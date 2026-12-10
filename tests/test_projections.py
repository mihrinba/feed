import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "collectors"))
import projections as pj  # noqa: E402


def test_b2b_second_night_missed():
    rows = [{"date": d} for d in ("2026-10-21", "2026-10-23", "2026-10-25")]
    team = {"2026-10-21", "2026-10-22", "2026-10-23", "2026-10-24", "2026-10-25"}
    assert pj.facts_b2b(rows, team) == (2, 2)   # 21→22 and 23→24; 22 and 24 he did not play, so no pair starts there


G = lambda d, **k: {"date": d, "team": "AAA", "played": True, "min": 30, "reb": 6, "ast": 3, "stl": 1, "blk": 0, "tov": 2, "fgm": 6, "fga": 12, "tpm": 2, "tpa": 5,
                    "ftm": 4, "fta": 5, **k}
V2 = pj.params("v2")[1]


def test_bir_macin_satiri_sut_dagilimindan():
    rate = {"reb": .2, "ast": .1, "stl": .03, "blk": 0, "tov": .06, "fga2": .2, "tpa": .2, "fta": .1}
    L = pj.line(rate, {"p2": .5, "p3": .4, "ft": .8}, 30)
    assert round(L["fga"], 6) == 12 and round(L["fgm"], 6) == 5.4 and round(L["pts"], 6) == round(2 * 3 + 3 * 2.4 + 2.4, 6)
    big = pj.line({**rate, "fga2": .4, "tpa": 0}, {"p2": .5, "p3": .4, "ft": .8}, 30)       # üçlük atmayan: FG daha yüksek
    assert big["fgm"] / big["fga"] > L["fgm"] / L["fga"]


def test_serbest_atis_kariyere_cekilir():
    """5 yıldır %90 atan, bu sezon 40 atışta %78: projeksiyon %90'a yakın kalır (Serhat 13 Kas)."""
    rows = [G(f"2026-11-{d:02d}", ftm=3.9, fta=5) for d in range(1, 9)]                       # 40 atışta 31,2 → %78
    import collections
    pri = {"t": collections.Counter({"min": 2400, "gp": 75, "ftm": 360, "fta": 400, "fgm2": 300, "fga2": 600, "tpm": 150, "tpa": 400,
                                     "reb": 480, "ast": 240, "stl": 80, "blk": 0, "tov": 160, "fga": 1000, "fgm": 450}), "gp": 75, "miss": 2}
    w = {"season": .5, "l14": .3, "l7": .2, "prev": 0.0}
    rate, pct, mins, adj = pj.player_rates(rows, w, pri, V2, {}, "default")
    assert .87 < pct["ft"] < .90 and adj["ft"][0] == .78
    _, pct2, _, _ = pj.player_rates(rows, w, pri, V2, {"prior_off": ["ft"]}, "claude")           # bilek sakatlığı: çekme kapalı
    assert abs(pct2["ft"] - .78) < 1e-6
    _, pct1, _, adj1 = pj.player_rates(rows, w, pri, pj.params("v1")[1], {}, "default")          # v1: çekme yok
    assert abs(pct1["ft"] - .78) < 1e-6 and not adj1


def test_rol_degistiyse_hacim_cekilmez():
    import collections
    rows = [G(f"2026-11-{d:02d}", fga=20, fgm=10, tpa=5, tpm=2) for d in range(1, 9)]          # yeni rol: çok şut
    pri = {"t": collections.Counter({"min": 2400, "gp": 80, "fga2": 400, "fgm2": 200, "tpa": 200, "tpm": 70, "fta": 200, "ftm": 160, "reb": 480, "ast": 240,
                                     "stl": 80, "blk": 0, "tov": 160}), "gp": 80, "miss": 0}
    keep = pj.player_rates(rows, {"season": .5, "l14": .5, "l7": 0, "prev": 0}, pri, V2, {}, "claude")[0]          # Claude: geçen sezon 0 → rol değişti
    pull = pj.player_rates(rows, {"season": .5, "l14": .25, "l7": 0, "prev": .25}, pri, V2, {}, "claude")[0]       # aynı rol → geçmişe çekilir
    assert abs(keep["fga2"] - 15 / 30) < 1e-9 and pull["fga2"] < keep["fga2"]


def test_kisa_yokluklar_takim_gunlerinden():
    td = {"AAA": {f"2026-11-{d:02d}" for d in range(1, 21)}}
    rows = [G(f"2026-11-{d:02d}") for d in (1, 2, 4, 5, 6, 19, 20)]                             # 3 Kas'ı kaçırdı (kısa); 7–18 uzun sakatlık
    assert pj.short_absences(rows, 10, td) == (7, 1)


def test_cup_fill_k290():
    """K290: Cup week, every team gets placeholder games up to 2 in 8–11 Dec; real games replace them; nothing after the week."""
    import datetime as dt
    from collectors import espn
    c = {"20261208": [{"id": "1", "home": "TBD", "away": "TBD"}], "20261210": [{"id": "2", "home": "LAL", "away": "BOS"}],
         "20261212": [{"id": "3", "home": "MIA", "away": "NYK"}]}
    espn.cup_fill(c, dt.date(2026, 11, 15))
    n = lambda t: sum(t in (e["home"], e["away"]) for k in ("20261208", "20261209", "20261210", "20261211") for e in c.get(k, []))
    assert n("MIA") == 2 and n("LAL") == 2 and n("BOS") == 2
    assert sum(1 for e in c["20261208"] if e.get("tbd")) == 4      # LAL, BOS: one real game, one placeholder each; MIA, NYK: two (8 and 10 Dec)
    espn.cup_fill(c, dt.date(2026, 12, 12))
    assert not any(e.get("tbd") for v in c.values() for e in v)


def test_cup_fill_season_82_k751():
    """K751 (BBM grid, 29 Kas): a team whose season already has 82 listed games gets no placeholder; 81 → one; the real cache sums to 82."""
    import datetime as dt, json, os, collections
    from collectors import espn
    c = {f"2026{m:02d}{d:02d}": [] for m in (10, 11) for d in range(1, 29)}
    days = sorted(c)
    for i in range(81):
        c.setdefault(f"2027{i:04d}", []).append({"id": f"a{i}", "home": "AAA", "away": "BBB" if i < 80 else "CCC"})
    c["20261210"] = [{"id": "x", "home": "AAA", "away": "CCC"}]           # AAA 82 listed (one in the window), BBB 80, CCC 2
    espn.cup_fill(c, dt.date(2026, 11, 29))
    tbd = collections.Counter(e["home"] for v in c.values() for e in v if e.get("tbd"))
    assert tbd["AAA"] == 0 and tbd["BBB"] == 2 and tbd["CCC"] == 1
    p = os.path.join(os.path.dirname(__file__), "..", "data", "nba", "2026-27", "raw", "espn_schedule_cache.json")
    n = collections.Counter(t for v in json.load(open(p)).values() for e in v for t in (e["home"], e["away"]) if t != "TBD")
    assert set(n.values()) == {82}, collections.Counter(n.values())


def test_cup_final_dropped_k846():
    """K846: the Cup final (both teams past 82) is not a fantasy game; a regular game that day stays."""
    import datetime as dt
    from collectors import espn
    c = {f"2026{i:04d}": [{"id": f"r{i}", "home": "BOS", "away": "SAS"}] for i in range(1, 83)}
    c["20261211"] = [{"id": "f", "home": "BOS", "away": "SAS"}, {"id": "o", "home": "AAA", "away": "BBB"}]
    espn.cup_fill(c, dt.date(2026, 12, 10))
    assert [e["id"] for e in c["20261211"]] == ["o"]


def test_team_absences_f129():
    """F129 / K396: the team file's absences — open trade absence never sure, past dates dropped."""
    import datetime as _dt
    t = _dt.date(2026, 11, 17)
    a = pj.team_absences({"NOP": {"absences": [{"p": "A", "reason": "trade", "until": None},
                                              {"p": "B", "reason": "injury", "until": "2026-11-10"},
                                              {"p": "C", "reason": "injury", "until": "2026-11-25", "sure": True}]}}, t)
    assert a["A"]["open"] and not a["A"]["sure"] and a["A"]["back"] == t + _dt.timedelta(days=pj.ABS_OPEN_DAYS)
    assert "B" not in a
    assert a["C"]["sure"] and a["C"]["back"] == _dt.date(2026, 11, 25) and not a["C"]["open"]
    assert "trade" in pj.ABS_GONE
