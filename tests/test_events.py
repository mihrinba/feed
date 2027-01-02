import events


def g(**k):
    d = {"min": 27.0, "pts": 8.0, "reb": 8.0, "ast": 1.0, "stl": 0.0, "blk": 2.0, "tpm": 0, "tov": 1.0,
         "fgm": 4, "fga": 9, "ftm": 0, "fta": 0, "starter": True}
    d.update(k)
    return d


def test_last_name():
    assert events.last_name("Larry Nance Jr.") == "Nance"
    assert events.last_name("Tristan da Silva") == "da Silva"
    assert events.last_name("Luka Doncic") == "Doncic"


def prev(n=4, **k):
    return [g(**k) for _ in range(n)]


def test_window_date_season_year():
    import datetime as dt
    ref = dt.date(2026, 11, 3)
    assert events.window_date("until Poeltl returns (ESPN ~Nov 4)", ref) == dt.date(2026, 11, 4)
    assert events.window_date("from his return ~Jan 2", ref) == dt.date(2027, 1, 2)
    assert events.window_date("rest of season", ref) is None


def test_window_due():
    import datetime as dt
    by = {"Scottie Barnes": [_row("Scottie Barnes", "2026-11-02", "TOR", "X", "1")],
          "Jakob Poeltl": [_row("Jakob Poeltl", "2026-10-28", "TOR", "X", "0")]}
    v = {"tag": "Rental", "tier": "Top 100", "window": "until Poeltl returns (ESPN ~Nov 4)", "at": "2026-11-03T08:30:00Z"}
    assert events.window_due("Scottie Barnes", v, by, dt.date(2026, 11, 3)) is None            # not yet
    assert "date passed" in events.window_due("Scottie Barnes", v, by, dt.date(2026, 11, 5))
    by["Jakob Poeltl"].append(_row("Jakob Poeltl", "2026-11-03", "TOR", "X", "2"))              # back early
    assert "Jakob Poeltl played again" in events.window_due("Scottie Barnes", v, by, dt.date(2026, 11, 3))
    st = {"tag": "Stash", "window": "from his return ~Jan 2", "at": "2026-11-01T08:00:00Z"}
    assert events.window_due("Jakob Poeltl", st, by, dt.date(2026, 11, 3)).startswith("window over: back")
    assert events.window_due("X", {"tag": "Lock", "window": "rest of season", "at": "2026-11-01"}, by, dt.date(2026, 12, 1)) is None


def _row(name, date, team, opp, gid, **k):
    r = {"name": name, "date": date, "team": team, "opp": opp, "gid": gid, "played": True, "starter": True, "pf": 2}
    r.update(g(**k))
    return r


def test_ranks_per_game_order():
    rows = [_row("A", "2026-11-01", "X", "Y", "1", pts=30.0, reb=10.0), _row("B", "2026-11-01", "X", "Y", "1", pts=5.0, reb=2.0),
            _row("A", "2026-11-02", "X", "Y", "2", pts=28.0, reb=9.0), _row("C", "2026-11-02", "Y", "X", "2", pts=15.0)]
    R = events.ranks(rows, "0000", "2026-11-02")
    assert R["A"]["rank"] == 1 and R["B"]["rank"] == 3 and R["A"]["gp"] == 2
    assert events.ranks(rows, "2026-11-02", "2026-11-02").keys() == {"A", "C"}


def test_check_takes_flags_minutes_to_injured_teammate():
    import re, check_takes as C
    snt = "With him out, expect backcourt minutes to lean more toward Franz Wagner and Jalen Suggs; not worth chasing."
    m = "Jalen Suggs"; last = "Suggs"
    nm_ = r"(?:" + re.escape(m) + r"|(?<![\w-])" + re.escape(last) + r"(?![\w-]))"
    hit = [g_ for g_ in re.finditer(r"\b(toward|towards|to|lean|leans|shift|shifts|go|goes|flow|flows)\b([^.;]{0,50}?)" + nm_, snt, re.I)
           if C.GAIN.search(snt[:g_.end()]) and not C.NOT_GAIN.search(g_.group(2)) and not C.NOT_GAIN.search(snt[g_.end():g_.end() + 40])]
    assert hit
    assert C.LABEL.search("Good game. Why: minutes.") and not C.LABEL.search("The reason is clear: minutes.")


def test_check_takes_v5_rules():
    import check_takes as C
    assert C.bad_top_n("near last year's Top 51 level, Top-88 too") == ["Top 51", "Top-88"]
    assert C.bad_top_n("Lock around the Top 75, upside Top 50; ranked 51st") == []
    assert C.OPENER.search("Reaves' question is whether his shooting holds.")
    assert C.OPENER.search("LaRavia's question is whether it sticks.")
    assert not C.OPENER.search("Reaves' shooting is the question.")
    ww = [{"teammate": "Dejounte Murray", "with": 24.2, "without": 28.7, "games_with": 4, "games_without": 3},
          {"teammate": "Jordan Poole", "with": 24.2, "without": 28.7, "games_with": 4, "games_without": 3},
          {"teammate": "Yves Missi", "with": 23.0, "without": 27.4, "games_with": 2, "games_without": 5}]
    assert "2 maç" in C.rental_link_issue("until Missi returns ~Nov 8", ww)
    assert "aynı" in C.rental_link_issue("until Poole returns ~Nov 4", ww)
    assert "yok" in C.rental_link_issue("until Jones returns ~Nov 4", ww)
    assert C.rental_link_issue("until Missi returns", [{"teammate": "Yves Missi", "with": 20, "without": 27, "games_with": 4}]) is None


def test_check_takes_v6_rules():
    import check_takes as C
    powell = ("He's a Lock at Top 75: not Top 100, since nothing points to a decline; not Top 50, since he's settled "
              "in the #73-81 range.")
    assert len(C.rote_not_tiers(powell)) == 2
    assert len(C.rote_not_tiers("a Lock at Top 75, not Top 25 or Top 50 like last season")) == 2
    assert len(C.rote_not_tiers("Top 75 because the shooting should cool, not Top 50 yet.")) == 1
    out = {"Alex Caruso": "OKC", "Ousmane Dieng": "OKC"}
    mc = "McCain is starting with Caruso and Topic out. He's a Radar."
    assert C.names_out_without_date(mc, out, "Jared McCain", "OKC") == ["Alex Caruso"]
    assert C.names_out_without_date(mc, {"Grant Williams": "CHA"}, "Jared McCain", "OKC") == []
    assert C.names_out_without_date("With Caruso out (ESPN ~Nov 12), he's a Radar.", out, "Jared McCain") == []
    assert C.names_out_without_date("Caruso has no return date yet.", out, "Jared McCain") == []
    mk = "Once it clears, the Top 25 upside from last season is back in play."
    assert C.upside_unrecorded(mk, {"tag": "Lock", "tier": "Top 75"})
    assert not C.upside_unrecorded(mk, {"tag": "Lock", "tier": "Top 75", "upside": "Top 25"})
    assert not C.upside_unrecorded("A Rental at Top 125.", {"tag": "Lock"})


def test_check_takes_v7_rules():
    import check_takes as C
    bey = ("He's a Lock around the Top 150 for the season, matching his #85-88 finish last season and the 108th-129th run before; "
           "with Missi off the floor he's played only two games, too few to separate that link.")
    k = [x[0] for x in C.v7_issues(bey)]
    assert k.count("range") == 2 and "vague" in k and "ruled_out" in k
    assert "turn" in [x[0] for x in C.v7_issues("Ware's minutes are capped at 19-20 even though nobody is hurt.")]
    reaves = ("Reaves' 53.9% shooting is above his 48% mark, rank (54) above (77), minutes 35.8 and usage 22 match 34.5 and 22, "
              "turnovers 4.6 up from 3.0.")
    assert [x[0] for x in C.v7_issues(reaves)] == ["long"]
    herro = ("Herro's free throws (69.6%) are far below his 89.7% career mark. Expect a Top 75 player for the rest of the season (Lock). "
             "Top 50 if the free throws recover.")
    assert C.v7_issues(herro) == []


def test_check_take_codes_and_v8_strictness():
    import check_takes as C
    x = {"id": "t", "kind": "review", "at": "2026-11-04T07:00:00Z", "rv": 7,
         "text": "He is a Lock around the Top 150, even though his minutes fell. Expect him to hold the role (Lock)."}
    codes = {c: lv for lv, c, m in C.check_take("P", x, {}, {}, {})}
    assert codes["vague"] == "UYARI" and codes["turn"] == "UYARI"
    codes8 = {c: lv for lv, c, m in C.check_take("P", dict(x, rv=8), {}, {}, {})}
    assert codes8["vague"] == "HATA" and codes8["turn"] == "HATA"
    good = {"id": "g", "kind": "review", "at": "2026-11-04T07:00:00Z", "rv": 8,
            "text": "Herro's free throws are far below his career mark, and that will turn. Expect a Top 50 player for the rest of the season (Lock). Watch his FT% over the next ten games."}
    assert not [1 for lv, c, m in C.check_take("Tyler Herro", good, {}, {}, {}) if lv == "HATA"]


def test_watch_status():
    import datetime as dt
    rs = [_row("P", d, "X", "Y", d, min=m, fgm=5, fga=10) for d, m in (("2026-11-05", 30.0), ("2026-11-07", 36.0), ("2026-11-09", 39.0))]
    w = {"id": "w1", "metric": "min", "op": ">=", "value": 34, "games": 3, "since": "2026-11-05", "expires": "2026-11-25"}
    assert events.watch_status(w, rs, dt.date(2026, 11, 10)) == ("hit", 35.0, 3)
    assert events.watch_status(dict(w, value=36), rs, dt.date(2026, 11, 10))[0] == "miss"
    assert events.watch_status(dict(w, games=5), rs, dt.date(2026, 11, 10))[0] is None
    assert events.watch_status(dict(w, games=5), rs, dt.date(2026, 11, 26))[0] == "expired"
    assert events.watch_status(dict(w, metric="fg", op=">=", value=.45), rs, dt.date(2026, 11, 10)) == ("hit", 0.5, 3)


def test_expert_due_is_blind_and_once():
    import datetime as dt, events
    from unittest import mock
    xs = [{"player": "A", "source": "bbm", "date": "2026-11-04", "tier": "Top 25"},
          {"player": "B", "source": "dan_youtube", "date": "2026-11-03", "tier": "Top 100"},
          {"player": "C", "source": "bbm", "date": "2026-11-04", "tier": "Top 25"},
          {"player": "D", "source": "bbm", "date": "2026-10-01", "tier": "Top 25"}]
    PST = {"A": {"tier": "Top 100", "at": "2026-11-03T10:00:00Z"}, "C": {"tier": "Top 100", "at": "2026-11-05T10:00:00Z"},
           "D": {"tier": "Top 150", "at": "2026-09-01"}}
    by = {k: [{}] for k in "ABCD"}
    with mock.patch("takestore.load_experts", return_value=xs):
        d = events.expert_due(PST, by, dt.date(2026, 11, 5))
    assert set(d) == {"A", "B"}                      # C: our view is newer; D: source too old
    assert "Top 25" not in d["A"] and "bbm" not in d["A"]


def test_check_view_proj():
    import check_takes as ct
    v = {"tag": None, "tier": "Top 100", "at": "2026-11-04T10:00:00Z"}
    codes = lambda pj: {c for _, c, _ in ct.check_view("A B", {**v, "proj": pj}, {}, "")}
    assert not codes({"w": {"season": .5, "l14": .3, "l7": .2}, "min": 30, "b2b": "plays", "why": "steady role"}) & {"proj_w", "proj_b2b", "proj_min", "proj_why"}
    # KR-33 (16 Kas): `w` is gone; a moved balance needs `trust` with a reason and the categories it touches
    assert "proj_trust" in codes({"min": 30, "why": "a", "trust": {"cats": ["ast"], "now": .5}})
    assert "proj_trust" in codes({"min": 30, "why": "a", "trust": {"cats": ["dunks"], "now": .5, "why": "teammate out"}})
    assert "proj_trust" not in codes({"min": 30, "why": "a", "trust": {"cats": ["ast", "tov"], "since": "2026-11-03", "now": .5, "why": "Banchero and Suggs out: he runs the offense"}})
    assert "proj_b2b" in codes({"w": {"l7": 1}, "b2b": "maybe", "why": "a"})
    assert "proj_why" in codes({"w": {"l7": 1}, "why": ""})
    assert "proj_min" in codes({"w": {"l7": 1}, "min": 60, "why": "a"})


def test_check_view_v9():
    import check_takes as ct
    base = {"tag": None, "tier": "Top 120", "role": "own", "window": "", "ros": "Top 80", "rv": 9, "at": "2026-11-04T22:00:00Z"}
    cx = {"rank": {"adjusted": 110}, "seasons": [["2025-26", "NOP", 70, 30.0, 90]]}
    codes = lambda v: {c for lv, c, _ in ct.check_view("A B", v, cx, "last season") if lv == "HATA"}
    assert not codes(base)
    assert "v9_tag" in codes({**base, "tag": "Lock"})
    assert "v9_ros" in codes({**base, "ros": "Top 75"})
    assert "v9_borrowed_window" in codes({**base, "role": "borrowed", "window": "for now"})
    assert "v9_now" in codes({**base, "tier": None})
    assert not codes({**base, "tier": None, "role": "out", "window": "out until ~Jan 2"})
    assert "v9_upside_p" in codes({**base, "upside": "Top 50"})
    assert "v9_upside_low" in codes({**base, "upside": "Top 120", "upside_p": "low", "upside_if": "x"})


def test_k785_fold_into_review_without_game():
    # LaVine 2 Ara: the watch note and the due review (Outlook after "listed out") are one note
    ev = [{"id": "review:L:2026-12-02:due", "kind": "review", "player": "L", "must": True},
          {"id": "watch:L:w4:hit", "kind": "watch", "player": "L", "must": True, "why": ["x"]},
          {"id": "news:M:1", "kind": "news", "player": "M"},
          {"id": "game:N:2026-12-01", "kind": "game", "player": "N"},
          {"id": "review:N:2026-12-02:due", "kind": "review", "player": "N"}]
    F = {}
    out = events.fold_events(ev, F)
    assert [e["id"] for e in out] == ["review:L:2026-12-02:due", "news:M:1", "game:N:2026-12-01"]
    assert F == {"review:L:2026-12-02:due": ["watch:L:w4:hit"], "game:N:2026-12-01": ["review:N:2026-12-02:due"]}


def test_k785_expired_and_gp_watch_are_silent():
    import inspect
    src = inspect.getsource(events)
    assert 'stt == "expired" or _old or _fresh or w.get("metric") in ("gp", "starts")' in src   # K861: starts too; K926: stale / same-day results silent


def test_k786_claim_check():
    import collections, datetime as dt
    rows = [dict(_row("W", f"2026-11-{d:02d}", "BOS", "X", f"2026-11-{d:02d}", min=30.0, fgm=4, fga=10), blk=0.0 if d % 3 else 1.0, ftm=1, fta=4)
            for d in range(10, 28, 2)]
    by = collections.defaultdict(list); by["W"] = rows
    H = {"W": {"seasons": {"2025-26": {"line": {"blk": 1.3, "ft": .90, "tp": .35}}}}}
    v = {"outlook": "Starting guard: assists, steals, blocks and free throws hold."}
    assert "blocks" in events.claim_check("W", v, by, H, dt.date(2026, 11, 28))
    assert events.claim_check("W", {"outlook": "Efficient finishing on low volume."}, by, H, dt.date(2026, 11, 28)).startswith("40%")
    assert events.claim_check("W", {"outlook": "A starting guard at 30 minutes."}, by, H, dt.date(2026, 11, 28)) is None


def test_v132_quality_patterns():
    import check_takes as C
    q = lambda t: [c for _, c, _ in C.check_quality("X", {"text": t, "at": "2026-12-04"}, {}, {})]
    assert "q_tail_repeat" in q("Eight assists in 28 minutes. Top 100 stays.")
    assert "q_jargon" in q("His usage was 9.7 per 36 against 16.0.")
    assert "q_vague_lever" in q("Top 60 if his usage climbs.")
    assert q("Top 100 if usage climbs back to 16.") == []
    assert q("Eight assists in 28 minutes. Top 100 stays.".replace("2026", "")) and \
        [c for _, c, _ in C.check_quality("X", {"text": "Top 100 stays.", "at": "2026-12-01"}, {}, {})] == []


def test_k791_window_mate_and_notebook_outlook():
    import check_takes as C, collections, datetime as dt
    inj = {"Dejounte Murray": {"status": "Out"}}
    team = {"Jordan Poole": "NO", "Dejounte Murray": "NO", "Zion Williamson": "NO"}
    v = {"role": "own", "window": "until Murray returns", "deps": [], "at": "2026-12-03T05:00:00Z"}
    r = C.check_k791("Jordan Poole", v, inj, team)
    assert r and r[0][0] == "HATA" and "Dejounte Murray" in r[0][2]
    v["deps"] = [{"k": "mate_out", "p": "Dejounte Murray"}]
    assert C.check_k791("Jordan Poole", v, inj, team) == []
    rs = collections.defaultdict(list)
    assert "notebook" in events.claim_check("P", {"outlook": "He plays 24, above the 20 the view assumed."}, rs, {}, dt.date(2026, 12, 2))


def test_k799_exit_cause():
    import check_takes as C
    t = "Back trouble ended his night after 11 minutes, so the short line says nothing about his role."
    inj = {"X": {"short": "X won't return to Wednesday's game against the Pelicans.", "long": "", "date": "2026-12-03"}}
    assert "K799" in C.check_k799("X", t, "2026-12-02", news=[], inj=inj)
    ok = {"X": {"short": "X (back) won't return to Wednesday's game.", "long": "", "date": "2026-12-03"}}
    assert C.check_k799("X", t, "2026-12-02", news=[], inj=ok) == ""
    assert C.check_k799("X", "He left after 11 minutes and did not return; the cause was not reported.", "2026-12-02", news=[], inj=inj) == ""


def test_k802_k804_view_checks():
    import check_takes as C
    v = {"proj": {"min": 14, "fill": {"p": "Norman Powell", "min": 28}}, "window_end": "2026-12-13", "at": "2026-12-04T05:00:00Z", "tier": "150+"}
    assert C.check_k802("X", v)[0][0] == "HATA"
    assert C.check_k802("X", dict(v, now_range=["Top 100", "Top 150"])) == []
    o = {"outlook": "One start does not make a role; only a repeat with 25-plus minutes would change that.", "scenarios": [], "at": "2026-12-04"}
    assert C.check_k804("X", o)[0][1] == "k804_lever_scenario"
    assert C.check_k804("X", dict(o, scenarios=[{"dir": "up", "tier": "Top 100", "if": "if he keeps starting"}])) == []


def test_k861_watch_results_merge_and_daily_cap():
    """K861 (Serhat 19 Ara, Queta: two "our take" notes at 10:56 from two watch items): one event per player per run, none on a day he
    already got a note; merged done ids expand back to the single items."""
    import inspect
    src = inspect.getsource(events)
    assert 'n in noted_today' in src and '":all"' in src and 'done.add(f"watch:{n_}:{wid_}:{stt_}")' in src
