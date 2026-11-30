"""v12.1 (9 Kas akşam): OD35, change_why, K232, K233, K238, K240, K197 / K200 (events.py), OD20 (take_eval)."""
import datetime as dt
import check_takes as C
import events as EV
import take_eval as TE
import tiers as TR
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import event_chunks as ECH  # noqa: E402
import k233_ayni_gun_review as K233  # noqa: E402

AT = "2026-11-10T07:00:00Z"   # V121_AT sonrası
TODAY = dt.date(2026, 11, 9)


def V(**k):
    return {"rv": 12, "at": AT, "role": "own", "tier": "Top 150", "ros": "Top 150", "ros_range": ["Top 100", "Top 150"], "now_why": "x", **k}


def vcodes(v, cx=None, text=""):
    return {c: lv for lv, c, _ in C.check_v121("John Collins", v, cx or {}, text)}


# ---- OD35 -------------------------------------------------------------------------------------------------------------------
def test_sell_high_season_value_mcdaniels():
    mc = {"rv": 11, "role": "borrowed", "tier": "Top 60", "ros": "Top 100", "ros_range": ["Top 60", "Top 100"],
          "now_range": ["Top 35", "Top 60"], "window_end": "2026-12-21"}
    sv = TR.season_value(mc, TODAY)
    assert 3.5 < sv < 4                                        # ~6 hafta Top 60 + ~16 hafta Top 100 → Top 100'e yakın
    assert TR.label(mc, 48, 10, 45, today=TODAY) == "ROSTER · SELL HIGH"   # KR-1: iki parça; eskiden bandın içinde → yok
    assert TR.label(mc, 48, 10, 70, today=TODAY) == "ROSTER"                # son 14 gün de değerden iyi olmalı
    nodate = {k: v for k, v in mc.items() if k not in ("now_range", "window_end")}
    assert TR.season_value(nodate, TODAY) is None
    assert TR.label(nodate, 48, 10, 45, today=TODAY) == "ROSTER · SELL HIGH"   # K727 (30 Kas): dönemsiz referans en olası ROS (Top 100), bandın iyi ucu değil
    assert TR.label(nodate, 48, 10, 70, today=TODAY) == "ROSTER"            # son 14 gün de ROS'tan iyi olmalı
    over = dict(mc, window_end="2026-11-01")
    assert TR.season_value(over, TODAY) is None                             # dönem bitti


def test_scenario_p():
    s = {"dir": "up", "tier": "Top 100", "if": "if usage returns to 16"}
    txt = "A Top 150 player. Cade (25.3) and Robinson take the ball first; 16 again is possible."
    assert vcodes(V(scenarios=[s]), text=txt)["v12_scen_p"] == "UYARI"
    assert vcodes(V(scenarios=[{**s, "p": "maybe"}]), text=txt)["v12_scen_p"] == "HATA"
    assert "v12_scen_p" not in vcodes(V(scenarios=[{**s, "p": "possible"}]), text=txt)
    assert "q_scen_p_text" in vcodes(V(scenarios=[{**s, "p": "possible"}]), text="A Top 150 player. Cade takes the ball.")
    assert vcodes(V(scenarios=[{**s, "p": "long shot"}]), text=txt)["v11_scen_unlikely"] == "UYARI"   # OD28: hedef Top 60'tan aşağı
    old = dict(V(scenarios=[s]), at="2026-11-09T18:40:00Z")
    assert C.check_v121("John Collins", old, {}, txt) == []                  # v12.1 öncesi görüş denetlenmez


def test_usage_who():
    s = {"dir": "up", "tier": "Top 100", "if": "if usage returns to 16", "p": "possible"}
    cx = {"team_ctx": {"usage": [["Cade Cunningham", 25.3, 34.0], ["Duncan Robinson", 17.3, 30.6], ["Paul Reed", 16.0, 26.6]]}}
    assert "q_usage_who" in vcodes(V(scenarios=[s]), cx, "A Top 150 player. His usage is possible to return.")
    assert "q_usage_who" not in vcodes(V(scenarios=[s]), cx, "A Top 150 player. Cunningham and Reed take the ball; possible once Duren is back.")


def test_one_game_flip_and_trigger_window():
    prev = {"rv": 12, "at": "2026-11-08T07:00:00Z", "tier": "Top 150", "ros": "Top 150", "ros_range": ["Top 100", "Top 150"],
            "scenarios": [{"dir": "up", "tier": "Top 100", "if": "if usage returns to 16"}]}
    v = V(tier="Top 100", ros="Top 100", ros_range=["Top 60", "Top 100"], change_why="usage up", history=[prev])
    one = {"minutes": [["11-06", 30, "X", "S", 0, 0], ["11-09", 32, "X", "S", 0, 0]]}
    assert "q_one_game_flip" in vcodes(v, one, "A Top 100 player. Possible.")
    three = {"minutes": [["11-08", 30, "X", "S", 0, 0], ["11-09", 32, "X", "S", 0, 0], ["11-10", 33, "X", "S", 0, 0], ["11-11", 31, "X", "S", 0, 0]]}
    three["minutes"] = [[m[0], *m[1:]] for m in three["minutes"]]
    assert "q_one_game_flip" not in vcodes(v, three, "A Top 100 player. Possible.")
    # maç notu: bu gece eşiğin üstünde, son 5 ortalaması altında → ortalamayı an
    x = {"id": "game:John Collins:2026-11-10", "kind": "game", "rv": 12, "at": AT, "text": "A Top 150 player: usage 17 tonight."}
    ev = {"game": {"usage36": 17.0}, "line": {"min": 28}}
    cx = {"last5": {"games": 5, "min": 27.0, "usage36": 14.1}}
    view = {"scenarios": [{"dir": "up", "tier": "Top 100", "if": "if usage returns to 16"}]}
    assert [c for _, c, _ in C.check_trigger_window("John Collins", x, cx, view, ev)] == ["q_trigger_window"]
    x2 = dict(x, text="A Top 150 player: usage 17 tonight, a 5-game average of 14.1 of the 16 needed.")
    assert C.check_trigger_window("John Collins", x2, cx, view, ev) == []


def test_recover_goes_into_view():
    cx = {"rank": {"season": 178}, "gp": 10}
    t = "A Top 150 player. His shooting should recover toward last season."
    assert "q_recover_view" in vcodes(V(ros="150+", tier="150+", ros_range=["Top 150", "150+"]), cx, t)
    assert "q_recover_view" not in vcodes(V(ros="Top 100", tier="Top 100", ros_range=["Top 100", "Top 150"]), cx, t)


# ---- change_why -------------------------------------------------------------------------------------------------------------
def test_change_why():
    prev = {"rv": 11, "at": "2026-11-05T07:00:00Z", "tier": "150+", "ros": "150+", "ros_range": ["Top 150", "150+"]}
    assert vcodes(V(history=[prev]))["v12_change_why"] == "UYARI"
    assert "v12_change_why" not in vcodes(V(history=[prev], change_why="Duren hurt"))
    assert "v12_change_why" in vcodes(V(history=[prev], change_why="his role grew because Duren got hurt badly"))   # > 40
    same = dict(V(), history=[{**V(), "at": "2026-11-05T07:00:00Z"}], change_why="Duren hurt")
    assert "v12_change_why" in vcodes(same)                                   # değişmedi: yazılmaz
    assert C.view_changed(V(), {"rv": 10, "tier": "Top 160"})                 # eski ölçek: hep değişmiş sayılır


def test_merge_carries_change_why_and_drops_same_day_review(tmp_path, monkeypatch):
    import json, os
    d = tmp_path / "d"
    os.makedirs(d)
    old_view = {"rv": 11, "at": "2026-11-08T07:00:00Z", "tier": "150+", "ros": "150+", "ros_range": ["Top 150", "150+"], "change_why": "lost the start"}
    json.dump({"players": {"P Q": [{"id": "review:P Q:2026-11-09:v12", "kind": "review", "date": "2026-11-09", "text": "old", "at": "2026-11-09T06:00:00Z"},
                                   {"id": "game:P Q:2026-11-08", "kind": "game", "date": "2026-11-08", "text": "g"}]}, "teams": {}}, open(d / "advice.json", "w"))
    json.dump({"players": {"P Q": old_view}}, open(d / "player_state.json", "w"))
    json.dump({"players": {}}, open(d / "player_notes.json", "w"))
    out = tmp_path / "ev"
    os.makedirs(out)
    json.dump({"events": [{"id": "review:P Q:2026-11-09:v12od", "player": "P Q", "kind": "review"}]}, open(out / "in_1.json", "w"))
    json.dump({"rules": 12, "players": {"P Q": {"take": {"id": "review:P Q:2026-11-09:v12od", "kind": "review", "date": "2026-11-09", "text": "new"},
                                                 "view": {"tier": "Top 150", "ros": "Top 150", "ros_range": ["Top 100", "Top 150"], "change_why": "starting since Nov 2"}}}},
              open(out / "out_1.json", "w"))
    monkeypatch.setattr(ECH, "D", str(d))
    ECH.merge(str(out))
    adv = json.load(open(d / "advice.json"))["players"]["P Q"]
    assert [x["id"] for x in adv] == ["review:P Q:2026-11-09:v12od", "game:P Q:2026-11-08"]   # K233
    st = json.load(open(d / "player_state.json"))["players"]["P Q"]
    assert st["change_why"] == "starting since Nov 2" and st["history"][0]["change_why"] == "lost the start"


def test_k233_dry_run_finds_same_day():
    P = {"A": [{"id": "review:A:2026-11-08:v11od", "kind": "review", "date": "2026-11-08", "at": "2026-11-08T23:00:00Z"},
               {"id": "review:A:2026-11-08:v11", "kind": "review", "date": "2026-11-08", "at": "2026-11-08T07:00:00Z"},
               {"id": "review:A:2026-11-07", "kind": "review", "date": "2026-11-07", "at": "2026-11-07T07:00:00Z"},
               {"id": "game:A:2026-11-08", "kind": "game", "date": "2026-11-08"}]}
    assert K233.dupes(P) == {"A": ["review:A:2026-11-08:v11"]}


# ---- K232 / K238 / K240 -----------------------------------------------------------------------------------------------------
def test_start_count_from_ctx():
    x = {"id": "game:Brayden Burries:2026-11-06", "kind": "game", "rv": 12, "at": AT, "date": "2026-11-06",
         "text": "A Top 150 player: 38 minutes in his fourth straight start."}
    cx = {"start_streak": ["S", 3, "2026-11-02"], "starts": 3}
    assert [(lv, c) for lv, c, _ in C.check_start_count("Brayden Burries", x, cx)] == [("HATA", "q_start_count")]
    assert C.check_start_count("Brayden Burries", dict(x, text="A Top 150 player: his third straight start."), cx) == []
    assert C.check_start_count("Brayden Burries", dict(x, text="A Top 150 player after three starts in a row."), cx) == []
    assert C.check_start_count("Brayden Burries", dict(x, text="A Top 150 player in his 4th start of the season."), cx)[0][1] == "q_start_count"
    assert C.check_start_count("Brayden Burries", dict(x, text="A Top 150 player; Rollins has five straight starts."), cx) == []
    rows = [{"date": "2026-11-0" + str(i), "starter": i >= 4, "min": 20, "fga": 5, "fta": 2, "tov": 1} for i in range(1, 8)]
    assert EV.start_streak(rows) == ["S", 4, "2026-11-04"]
    assert EV.last5(rows)["games"] == 5


def test_rookie_range():
    cx = {"history": {"exp": 0, "career": None}}
    assert vcodes(V(ros_range=["Top 150", "150+"]), cx)["v11_rookie_range"] == "UYARI"
    assert "v11_rookie_range" not in vcodes(V(ros_range=["Top 100", "150+"]), cx)
    assert "v11_rookie_range" not in vcodes(V(ros_range=["Top 150", "150+"]), {"history": {"exp": 3}})


def test_dense_and_adjacent_expectation():
    hol = "A Top 60 player. Expect 26 to 28 minutes once he is fully back, against 29 last season; if they stay near 24 he falls to the Top 100."
    assert [c for _, c, _ in C.check_dense({"text": hol})] == ["q_dense"]
    good = "A Top 60 player. Expect 26 to 28 minutes once he is fully back. Near 24 he falls to the Top 100."
    assert C.check_dense({"text": good}) == []
    v = {"rv": 11, "ros_range": ["Top 35", "Top 60"], "scenarios": [{"dir": "down", "tier": "Top 100", "if": "if minutes fall to 24"}]}
    assert "q_scen_expect" not in [c for _, c, _ in C.check_scenario_text("Chet Holmgren", v, good)]


# ---- K197 / K200 (events.py), OD20 (take_eval) -------------------------------------------------------------------------------
def test_events_pool_source():
    src = open(EV.__file__, encoding="utf-8").read()
    assert "OLD_SCALE" in src and 'r.get("starter")' in src          # eski ölçek havuzda, ilk beş de
    assert "1 if not PST.get(n) else 2 if n in OLD_SCALE" in src     # görüşsüz eski kuraldan önce


def test_action_claims():
    assert TE.action_claim({"action": "droppable", "teams": 12}) == {"kind": "out", "cut": 144}
    assert TE.action_claim({"action": "maybe_add", "teams": 14}) == {"kind": "in", "cut": 168}
    assert TE.action_claim({"action": "hold"}) == {"kind": "in", "cut": 168}
    assert TE.action_claim({"action": "stream"}) is None
    v = {"rv": 11, "ros": "Top 100"}
    assert TE.our_claim(v, {"kind": "in", "cut": 144}, 120) is True
    assert TE.our_claim({"rv": 11, "ros": "150+"}, {"kind": "out", "cut": 144}, 120) is True
    assert TE.our_claim(v, {"kind": "up", "cut": 144}, 130) is True     # ROS Top 100, bugün #130 (Top 150) → yükselir
    assert TE.our_claim(None, {"kind": "in", "cut": 144}, 1) is None
