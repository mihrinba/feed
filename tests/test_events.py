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


def test_auto_game_explains_minutes_with_absent_teammate():
    e = {"player": "Neemias Queta"}
    wo = [{"teammate": "Mitchell Robinson", "with": 19.6, "without": 27.0, "games_without": 1}]
    inj = [{"name": "Mitchell Robinson", "status": "Out", "return": "2026-11-02"}]
    t = events.auto_game(e, ["minutes 27 vs 19.6 avg"], g(), prev(min=19.6, starter=False), wo, inj, 3)
    assert t.startswith("Bigger role while Robinson is out.") and "27.0 without Robinson and 19.6 with him" in t
    assert "around Nov 2" in t and "3 games next week" in t


def test_auto_game_bad_night_in_normal_role_says_so():
    e = {"player": "Austin Reaves"}
    p = prev(min=36.0, pts=25.0, fgm=8, fga=14, stl=1.0, tov=3.0)
    t = events.auto_game(e, ["bad night"], g(min=39.0, pts=15.0, fgm=5, fga=16, stl=0.0, blk=0.0, tov=6.0), p, [], [])
    assert t.startswith("One quiet night, role unchanged. 15 points against his 25.0 average, on 5-of-16 shooting")
    assert "No clear reason" not in t


def test_auto_game_no_reason_and_steady():
    e = {"player": "Tristan da Silva"}
    assert events.auto_game(e, ["minutes"], g(min=35.0), prev(min=27.6), [], []).startswith("More minutes, no clear reason.")
    assert events.auto_game(e, ["steady"], g(), prev(min=26.0), [], []).startswith("Normal night")


def test_core_player_gets_minutes_not_useful():
    e = {"player": "Desmond Bane"}
    wo = [{"teammate": "Paolo Banchero", "with": 30.0, "without": 37.0, "games_without": 4}]
    inj = [{"name": "Paolo Banchero", "status": "Out", "return": "2026-11-22"}]
    t = events.auto_game(e, ["minutes"], g(min=40.0), prev(min=33.6), wo, inj, 3, core=True)
    assert "expect the extra minutes until then" in t and "useful" not in t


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
    assert C.names_out_without_date(mc, out, "Jared McCain") == ["Alex Caruso"]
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
