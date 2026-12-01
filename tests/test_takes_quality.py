import os
"""v11.1 yorum kalitesi (8 Kas): OD14–OD19, K183, K185, K187 kontrolleri (collectors/check_takes.py) ve lib/expected.py."""
import check_takes as C
import expected as EXP

V = {"rv": 11, "at": "2026-11-08T07:00:00Z", "role": "own", "tier": "Top 150", "ros": "Top 150", "ros_range": ["Top 100", "Top 150"]}
MINS = [["10-31", 20, "X", "B", 3, 1], ["11-02", 28, "X", "S", 5, 2], ["11-04", 30, "X", "S", -4, 3], ["11-06", 38, "X", "S", 2, 1]]


def codes(text, kind="game", cx=None, view=None, ev=None, player="Walter Burries"):
    x = {"id": f"{kind}:{player}:2026-11-07", "kind": kind, "rv": 11, "at": "2026-11-08T07:00:00Z", "text": text}
    return {c: lv for lv, c, _ in C.check_quality(player, x, cx or {}, view, ev)}


def test_opener_nothing_changes_or_still():   # OD19 / K192
    assert codes("Nothing changes, a Top 150 player.")["q_opener"] == "UYARI"
    assert "q_opener" in codes("Still Top 60 until Holmgren returns (~Jan 2).")
    assert "q_opener" not in codes("A Top 150 player: the starting job is real.")


def test_streak_vs_box():   # K183 (Burries: "fourth straight start", box 3)
    cx = {"minutes": MINS}
    assert codes("A Top 150 player. It was his fourth straight start.", cx=cx)["q_streak"] == "HATA"
    assert "q_streak" not in codes("A Top 150 player. It was his third straight start.", cx=cx)
    assert "q_streak" not in codes("A Top 150 player. He started for the third straight game.", cx=cx)
    # başka oyuncunun serisi bu oyuncunun kutusuyla ölçülmez
    assert "q_streak" not in codes("A Top 150 player. Rollins came off the bench for the fourth straight game.", cx=cx)
    falling = {"minutes": [["11-01", 30, "X", "S", 0, 0], ["11-02", 17, "X", "B", 0, 0], ["11-04", 24, "X", "B", 0, 0], ["11-06", 14, "X", "B", 0, 0]]}
    assert "q_streak" in codes("A Top 150 player. His minutes have dropped every game since he lost the job.", cx=falling)


def test_normal_minutes_teammate_and_own():   # K185 (Ware: "Turner played his normal 24"; Turner averages 27.4)
    ev = {"game": {"team_box": [["Myles Turner", 24, 27.4, 5, 1, "S"]], "min_avg_before": 20.0}, "line": {"min": 13}}
    assert codes("Top 150. Turner played his normal 24 minutes.", ev=ev, player="Kel'el Ware")["q_normal_min"] == "UYARI"
    assert "q_normal_min" not in codes("Top 150. Turner played 24 minutes with five fouls.", ev=ev, player="Kel'el Ware")
    cx = {"season": {"min": 22.3}, "minutes": [["11-07", 22, "X", "B", 0, 0]]}
    assert "q_normal_min" not in codes("A Top 150 player. The night came with his normal 22 minutes.", cx=cx, player="Obi Toppin")
    assert "q_normal_min" in codes("A Top 150 player. The night came with his normal 30 minutes.", cx=cx, player="Obi Toppin")


def test_dash_ascii():   # K185 (3)
    x = {"id": "game:P:2026-11-07", "kind": "game", "rv": 11, "at": "2026-11-08T07:00:00Z", "text": "A Top 150 player. Six threes -- a hot night."}
    assert "dash" in {c for _, c, _ in C.check_take("P", x, {}, {}, {})}


def test_unusual_minutes_need_expectation():   # OD17 (Burries 38 dk)
    ev = {"game": {"min_avg_before": 26.0}, "line": {"min": 38}}
    cx = {"gp": 6, "season": {"min": 28.0}}
    assert codes("A Top 150 player. The 38 minutes came in overtime.", cx=cx, ev=ev)["q_min_range"] == "UYARI"
    assert "q_min_range" not in codes("A Top 150 player. The 38 minutes came in overtime; expect 28 to 32 as the starter.", cx=cx, ev=ev)
    low = {"game": {"min_avg_before": 26.0}, "line": {"min": 9}}
    assert "q_min_range" not in codes("A Top 150 player. He left with an ankle injury after 9 minutes.", cx=cx, ev=low)


def test_tier_text_vs_view():   # K187 (Edey: görüş Top 160, not "Still outside the Top 160")
    assert codes("Still outside the Top 150. He blocked four shots.", view=V)["q_tier_text"] == "HATA"
    assert codes("A Top 60 player. He blocked four shots.", view=V)["q_tier_text"] == "HATA"
    assert "q_tier_text" not in codes("A Top 150 player; Top 60 if Turner misses time.", view=V)
    out = dict(V, tier="150+", ros="150+", ros_range=["Top 150", "150+"])
    assert "q_tier_text" not in codes("Outside the Top 150, with Top 100 possible while he starts.", view=out)
    assert "q_tier_text" not in codes("A Top 150 player, down from the Top 60 he was last season.", view=V)


def test_view_at_picks_the_view_of_the_day():
    v = dict(V, history=[{"at": "2026-11-06T07:00:00Z", "tier": "Top 80", "ros": "Top 80", "rv": 10}])
    assert C.view_at(v, "2026-11-08T08:00:00Z")["rv"] == 11
    assert C.view_at(v, "2026-11-07T08:00:00Z")["rv"] == 10


def test_merge_down_needs_reason():   # OD14 (Collins 160 / 120 → 160)
    cx = {"view": {"tier": "Top 80", "ros": "Top 50", "rv": 10}}
    v = dict(V, ros="Top 100", tier="Top 100", ros_range=["Top 100", "Top 150"])
    hit = {c for _, c, _ in C.check_view_quality("P Q", v, cx, "A Top 100 player. The FG will improve.")}
    assert "q_merge_down" in hit
    assert "q_merge_down" not in {c for _, c, _ in C.check_view_quality("P Q", v, cx, "A Top 100 player: his minutes fell to 24 as a reserve.")}
    # Top 120 (81–120) → Top 150 (101–150) bir iniş değil: aralıklar örtüşüyor
    cx2 = {"view": {"tier": "Top 160", "ros": "Top 120", "rv": 9}}
    assert "q_merge_down" not in {c for _, c, _ in C.check_view_quality("P Q", V, cx2, "A Top 150 player.")}


def test_expected_and_last_season():   # OD15 / OD16
    hist = {"age": 34, "career": [["2026-27", 8, 30, 140], ["2025-26", 70, 34, 19], ["2024-25", 79, 35, 23], ["2023-24", 72, 34, 26]]}
    ex = EXP.expected(hist)
    assert ex["curve"] == "declining" and ex["tier"] == "Top 35" and ex["seasons"][0][0] == "2025-26"
    v = dict(V, ros="Top 100", tier="Top 100", ros_range=["Top 60", "Top 100"])
    got = {c for _, c, _ in C.check_view_quality("P Q", v, {"history": hist}, "A Top 100 player.")}
    assert {"q_expected", "q_last_season"} <= got
    ok = {c for _, c, _ in C.check_view_quality("P Q", v, {"history": hist}, "A Top 100 player. He ranked 19th last season; at 37 the usage fell.")}
    assert not ({"q_expected", "q_last_season"} & ok)
    assert EXP.expected({"age": 21, "career": [["2026-27", 8, 30, 40]]}) is None   # çaylak: geçmiş yok
    young = EXP.expected({"age": 21, "career": [["2025-26", 70, 30, 70], ["2024-25", 70, 25, 120]]})
    assert young["curve"] == "rising" and young["shift"] < 0


def test_window_same_and_capacity():   # OD18, OD15 ek
    v = dict(V, tier="150+", ros="150+", ros_range=["Top 150", "150+"], now_range=["Top 150", "150+"], window_end="2026-12-01")
    assert "q_window_same" in {c for _, c, _ in C.check_view_quality("P Q", v, {}, "Outside the Top 150.")}
    vs = [dict(V, ros="Top 10")] * 21
    assert C.capacity(vs) and C.capacity(vs)[0][1] == "q_capacity"
    assert not C.capacity([dict(V, ros="Top 10")] * 20)


def test_oneoff_vs_trend():   # v12 / K236 (Ware 8 Kas: "blowout cut … back near his usual 18", dakika 24/17/16/13/9)
    cx = {"minutes": [["10-31", 24, "CLE", "B", -25, 2], ["11-02", 17, "MIN", "B", -12, 3], ["11-04", 16, "BOS", "B", -7, 2],
                      ["11-06", 13, "TOR", "B", -14, 2], ["11-08", 9, "BOS", "B", -20, 0]]}
    t = "A Top 150 player. Nine minutes in a 20-point loss is a blowout cut, not a benching. Expect him back near his usual 18 minutes behind Turner."
    assert codes(t, cx=cx, player="Kel'el Ware")["q_oneoff_trend"] == "UYARI"   # rv 11: uyarı, rv 12: HATA
    x = {"id": "game:Kel'el Ware:2026-11-08", "kind": "game", "rv": 12, "at": "2026-11-09T07:00:00Z", "text": t}
    assert {c: lv for lv, c, _ in C.check_quality("Kel'el Ware", x, cx, None, None)}["q_oneoff_trend"] == "HATA"
    ok = "A Top 150 player. Nine minutes in a blowout, but his minutes have been falling for four games (17, 16, 13, 9) behind Turner."
    assert "q_oneoff_trend" not in codes(ok, cx=cx, player="Kel'el Ware")
    flat = {"minutes": [["11-02", 18, "X", "B", 0, 0], ["11-04", 19, "X", "B", 0, 0], ["11-06", 18, "X", "B", 0, 0], ["11-08", 9, "X", "B", -25, 0]]}
    assert "q_oneoff_trend" not in codes(t, cx=flat, player="Kel'el Ware")


def test_returning_mate_error_v12():   # v12 kural 10: ROS Top 100 / Top 150 / 150+ oyuncuda dönen takım arkadaşı adıyla, yoksa HATA
    cx = {"pos": "G", "team_ctx": {"returns_14d": [["Gary Trent Jr.", "Out", "2026-11-10", "G", 21.2]]}}
    def lv(rv, ros, text):
        v = {"rv": rv, "at": "2026-11-09T07:00:00Z", "role": "own", "tier": ros, "ros": ros, "ros_range": [ros, ros]}
        return {c: l for l, c, _ in C.check_view("Ryan Rollins", v, cx, text)}.get("v10_returning_mate")
    assert lv(12, "Top 150", "A Top 150 player on 24 minutes.") == "HATA"
    assert lv(11, "Top 150", "A Top 150 player on 24 minutes.") == "UYARI"
    assert lv(12, "Top 35", "A Top 35 player.") == "UYARI"
    assert lv(12, "Top 150", "A Top 150 player; Trent returns ~Nov 10 and takes six of his minutes.") is None


def test_mate_out_long():   # K272 (10 Kas, Allen / Knueppel): uzun yokluk + dakika artışı → tarihli dönem
    cx = {"pos": "G", "season": {"min": 26.0}, "last3": {"min": 34.0},
          "team_ctx": {"out_long": [["Kon Knueppel", "Out", "2026-12-12", "G", 31.0]]}}
    v = {"rv": 12, "at": "2026-11-10T07:00:00Z", "role": "own", "tier": "Top 150", "ros": "Top 150", "ros_range": ["Top 100", "150+"]}
    lv = lambda v_: {c: l for l, c, _ in C.check_view("Grayson Allen", v_, cx, "A Top 150 player.")}.get("v12_mate_out_long")
    assert lv(v) == "UYARI"
    assert lv({**v, "now_range": ["Top 60", "Top 100"], "tier": "Top 60", "window": "until Knueppel returns", "window_end": "2026-12-12"}) is None
    assert {c for _, c, _ in C.check_view("Grayson Allen", v, {**cx, "last3": {"min": 28.0}}, "A Top 150 player.")}.isdisjoint({"v12_mate_out_long"})


def test_future_claim_and_rotation_link():   # K273 / K274 (10 Kas, Detroit)
    x = {"id": "game:Daniss Jenkins:2026-11-09", "kind": "game", "rv": 12, "at": "2026-11-10T07:00:00Z",
         "text": "A 150+ player. He is not listed starting the next game against the Knicks."}
    cs = [c for _, c, _ in C.check_quality("Daniss Jenkins", x, {"team": "DET"}, None, None)]
    assert "q_future_claim" in cs
    tn = {"rotation_questions": [{"q": "Who leaves the starting five when Duren returns?", "players": ["Daniss Jenkins", "John Collins"]}]}
    x2 = {**x, "text": "A 150+ player. He starts while Duren is out."}
    assert "q_rotation_link" in [c for _, c, _ in C.check_quality("Daniss Jenkins", x2, {"team": "DET", "team_notes": tn}, None, None)]
    x3 = {**x, "text": "A 150+ player. He or Collins leaves the starting five when Duren returns."}
    assert "q_rotation_link" not in [c for _, c, _ in C.check_quality("Daniss Jenkins", x3, {"team": "DET", "team_notes": tn}, None, None)]


def test_events_carry_and_mates_exist():   # K279 / K280 (12 Kas): yazılmamış status olayı taşınır; uzun yoklukta takım arkadaşı olayı
    src = open(os.path.join(os.path.dirname(__file__), "..", "collectors", "events.py"), encoding="utf-8").read()
    assert "def mate_events(" in src and ":mate:" in src and 'e.get("kind") in ("status", "news") and e.get("id") not in done' in src


def test_team_file_issues_f129():
    """K396 (17 Kas, Murray): a trade absence in the team file vs a one-game dtd in the player's view → HATA."""
    import check_takes as CT
    teams = {"NOP": {"mode": "tank", "absences": [{"p": "Dejounte Murray", "reason": "trade", "until": None, "sure": False}]},
             "UTA": {"absences": [{"p": "N", "reason": "injury", "until": "2026-11-27", "sure": False}, {"p": "X", "reason": "flu"}]}}
    PS = {"Dejounte Murray": {"proj": {"dtd": {"call": "out", "games": 1}}},
          "N": {"return": "2026-11-22"}, "H": {"proj": {"mate": {"p": "N", "back_sure": True}}}}
    codes = [(lv, c) for lv, c, _ in CT.team_file_issues(teams, PS, today="2026-11-17")]
    assert ("HATA", "tf_short") in codes and ("HATA", "tf_absence") in codes
    assert ("UYARI", "tf_return") in codes and ("UYARI", "tf_mate_sure") in codes


def test_k420_watch_healthy_star():
    """K420 (18 Kas, Kornet): Watch triggered by a healthy star's absence → HATA."""
    import check_takes as CT
    x = {"verdict": "Watch", "bottom": "Only a Wembanyama absence makes him a starter.", "text": "Thirteen minutes.", "at": "2026-11-18T07:00:00Z", "kind": "game"}
    codes = [c for _, c, _ in CT.check_take("Luke Kornet", x, {}, {}, {}, view={})]
    assert "k420_watch" in codes
    codes2 = [c for _, c, _ in CT.check_take("Luke Kornet", x, {}, {}, {"Victor Wembanyama": "SAS"}, view={})]
    assert "k420_watch" not in codes2


def test_k419_repeat():
    """K419 (18 Kas, M. Thomas): the game note repeats the same-run Outlook's mate + date + tier."""
    import check_takes as CT
    v = {"outlook": "A bench scorer at 25 minutes while Evan Mobley is out; Top 150 until about Nov 30.", "outlook_at": "2026-11-18T07:51:00Z"}
    x = {"text": "Thirty minutes with Mobley out until Nov 30, so Thomas is Top 150 until then.", "at": "2026-11-18T08:05:00Z", "kind": "game"}
    codes = [c for _, c, _ in CT.check_take("Meleek Thomas", x, {}, {}, {}, view=v)]
    assert "k419_repeat" in codes


def test_k427_news_note_repeats_outlook():
    """K427 (18 Kas, Ja'Kobe Walter): a teammate (news) note written with the Outlook repeats it too; one short 'what changed' sentence is fine."""
    import check_takes as CT
    v = {"outlook": "Starts on the wing only because Kawhi Leonard is out; Top 150 until about Nov 27, then 150+.", "outlook_at": "2026-11-18T13:01:00Z"}
    x = {"text": "Leonard will miss at least another week, so the start now runs to about Nov 27 (ESPN). In a locked week that is one game before Leonard is back, so Walter stays Top 150 until then.",
         "at": "2026-11-18T13:01:30Z", "kind": "news"}
    assert "k419_repeat" in [c for _, c, _ in CT.check_take("Ja'Kobe Walter", x, {}, {}, {}, view=v)]
    x = dict(x, text="Leonard's return moved to about Nov 27.")
    assert "k419_repeat" not in [c for _, c, _ in CT.check_take("Ja'Kobe Walter", x, {}, {}, {}, view=v)]


def test_k427_one_note_per_run():
    import check_takes as CT
    L = [{"id": "game:W:2026-11-18", "kind": "game", "at": "2026-11-18T13:01:57Z"}, {"id": "news:W:mate:L", "kind": "news", "at": "2026-11-18T13:02:10Z"},
         {"id": "game:W:2026-11-20", "kind": "game", "at": "2026-11-20T07:00:00Z"}]
    assert len(CT.note_pairs_same_run(L)) == 1


def test_k439_return_stale():
    import check_takes as CT
    PS = {"Austin Reaves": {"return": "2026-11-18"}, "Duncan Robinson": {"return": "2026-11-27"}}
    inj = [{"name": "Austin Reaves", "status": "Out", "return": "2026-11-20"}, {"name": "Duncan Robinson", "status": "Out"}]
    r = CT.return_stale(PS, inj, "2026-11-19")
    assert [c for _, c, _ in r] == ["ps_return_stale"] and "Reaves" in r[0][2]


def test_internal_words_k766():   # K766 (Serhat 1 Ara): "watch hit", "we wanted" — HATA from 1 Dec, UYARI before
    x = {"id": "game:Tyler Herro:2026-11-30", "kind": "game", "rv": 13, "at": "2026-12-01T05:03:00Z", "text": "The free-throw watch hit at 92% over eight games."}
    assert {c: lv for lv, c, _ in C.check_quality("Tyler Herro", x, {}, None, None)}["q_internal"] == "HATA"
    assert codes("The five-game average of 35 minutes clears the 30 we wanted.")["q_internal"] == "UYARI"
    assert "q_internal" not in codes("He has made 92% of his free throws over eight games; the thing to watch is his minutes.")
    assert "q_internal" in codes("Both watches are met (67.2% from the field and eight starts in eight games).")   # Queta, 1 Ara 10:55
    assert "q_internal" in codes("The 1.8-steals watch is met at 2.4 over eight games.")                           # Thybulle


def test_min_cause_k770():   # K770 (Serhat 1 Ara, Collins / Reed): an odd night with a missing rotation player names him
    ev = {"game": {"min_avg_before": 25.5, "absent_tonight": [["Cade Cunningham", 34.9, "Out"], ["Paul Reed", 25.9, "Day-To-Day"]]},
          "line": {"min": 30, "pts": 33}}
    x = {"id": "game:John Collins:2026-11-30", "kind": "game", "rv": 13, "at": "2026-12-01T05:03:00Z",
         "text": "Thirty-three points with six threes is one big shooting night, not a new share of the shots."}
    assert {c: lv for lv, c, _ in C.check_quality("John Collins", x, {"season": {"pts": 13.6}}, None, ev)}["q_min_cause"] == "HATA"
    x["text"] = "With Paul Reed out and Cade Cunningham sitting, he took 30 minutes and the shots: a one-night bump until they return."
    assert "q_min_cause" not in {c for _, c, _ in C.check_quality("John Collins", x, {"season": {"pts": 13.6}}, None, ev)}


def test_long_absence_role_k772():   # K772 (Serhat 1 Ara, Dieng): a long absence + two big-minute games → a window or an up scenario
    cx = {"team_ctx": {"out_long": [["Myles Turner", "Out", "2027-01-12", "C", 27.6]]}, "minutes": [["11-28", 28, "OKC", "B", 3, 2], ["11-30", 31, "SAS", "B", 7, 1]],
          "season": {"min": 14.0}}
    v = {"rv": 13, "at": "2026-12-01T05:03:46Z", "tier": "150+", "ros": "150+", "ros_range": ["150+", "150+"], "scenarios": [], "role": "borrowed"}
    assert ("HATA", "q_long_absence_role") in {(lv, c) for lv, c, _ in C.check_view_quality("Ousmane Dieng", v, cx, "")}
    v2 = {**v, "scenarios": [{"dir": "up", "tier": "Top 100", "if": "if minutes stay 28+"}]}
    assert "q_long_absence_role" not in {c for _, c, _ in C.check_view_quality("Ousmane Dieng", v2, cx, "")}
