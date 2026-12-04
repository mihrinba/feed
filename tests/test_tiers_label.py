"""OD21 / OD22 / OD23 (8 Kas review): v11 etiket kuralları ve aralık genişliği toplu kontrolü."""
import tiers as TR
import check_takes as C


def V(rng, ros=None, **k):
    return {"rv": 11, "role": "own", "ros_range": list(rng), "ros": ros or rng[0], "tier": ros or rng[0], **k}


UP = [{"dir": "up", "tier": "Top 100", "if": "starts at center"}]          # küçük tavan → WATCH
BIG = [{"dir": "up", "tier": "Top 60", "if": "his minutes rise to 30+"}]       # OD27: Top 60 → STASH yalnız ≤ 24 yaşta


def test_bubble_only_on_the_edge():
    assert TR.label(V(("Top 150", "150+"), "150+")) is None                    # eskiden BUBBLE (69 görüş)
    assert TR.label(V(("Top 150", "150+"), "150+", scenarios=UP)) == "WATCH"
    assert TR.label(V(("Top 100", "Top 150"), "Top 150")) == "BUBBLE"
    assert TR.label(V(("Top 100", "150+"), "Top 100")) == "BUBBLE"
    assert TR.label(V(("Top 60", "Top 100"), "Top 100")) == "ROSTER"
    assert TR.label(V(("Top 35", "Top 100"), "Top 60")) == "CORE"


def test_sell_high_needs_top60_and_l14():
    v = V(("Top 150", "150+"), "Top 150")
    assert TR.label(v, 99, 9, 98) == "BUBBLE"                                  # Caruso #99: alıcısı yok
    v = V(("Top 60", "Top 100"), "Top 60")
    assert TR.label(v, 23, 8, 18) == "CORE · SELL HIGH"                        # Duncan Robinson (OD33: birleşik)
    assert TR.label(v, 23, 8, 70) == "CORE"                                    # son 14 gün bandın içinde
    assert TR.label(v, 23, 7, 18) == "CORE"                                    # 8 maç eşiği (OD22)
    assert TR.label(V(("Top 100", "Top 150"), "Top 150"), 52, 9, 108) == "BUBBLE"   # Carter: son 14 gün #108


def test_buy_low_symmetric():
    v = V(("Top 35", "Top 60"), "Top 60")
    assert TR.label(v, 96, 9, 85) == "CORE · BUY LOW"                          # Anunoby (OD33: birleşik)
    assert TR.label(v, 95, 9, 49) == "CORE"                                    # Brunson: son 14 günde toparlandı
    assert TR.label(V(("Top 100", "Top 150"), "Top 150"), 200, 9, 210) == "BUBBLE"  # ROS Top 100'ün altı: BUY LOW değil


def test_stream_one_tier_better_than_ros():
    hayes = V(("Top 100", "150+"), "Top 150", tier="Top 100", now_range=["Top 60", "Top 100"], window_end="2026-11-20")
    assert TR.label(hayes) == "STREAM"
    same = V(("Top 100", "Top 150"), "Top 150", tier="Top 150", now_range=["Top 100", "Top 150"], window_end="2026-11-20")
    assert TR.label(same) == "BUBBLE"                                          # dönem ROS'tan iyi değil
    core = V(("Top 35", "Top 60"), "Top 60", tier="Top 35", now_range=["Top 20", "Top 35"], window_end="2026-11-20")
    assert TR.label(core) == "CORE"                                            # ROS Top 100 ve üstü zaten tutulur


def test_out_and_old_signature():
    assert TR.label(V(("Top 20", "Top 60"), "Top 35", role="out")) == "STASH"
    assert TR.label(V(("150+", "150+"), "150+", role="out", scenarios=UP)) == "WATCH"
    assert TR.label(V(("Top 60", "Top 100"), "Top 60"), 23, 8) == "CORE · SELL HIGH"   # eski çağrı (rank_l14 yok): şart atlanır
    assert TR.label({}) is None


def test_range_spread_batch():
    same = {f"p{i}": V(("Top 60", "Top 100")) for i in range(12)}
    r = C.check_range_spread(same)
    assert [c for _, c, _ in r] == ["v11_range_same"] and r[0][0] == "UYARI"
    mixed = dict(same, a=V(("Top 20", "Top 20")), b=V(("Top 60", "Top 150")))
    assert C.check_range_spread(mixed) == []                                   # 12/14 = %86
    assert C.check_range_spread({f"p{i}": V(("Top 60", "Top 100")) for i in range(5)}) == []   # az görüş
    assert C.AXIS["v11_range_same"] == "logic"


def test_stash_for_big_ceiling():
    """OD27 (Kel'el Ware): şimdi değeri yok ama tavanı Top 60 ve üstü → STASH (WATCH / BUBBLE yerine)."""
    assert TR.label(V(("150+", "150+"), "150+", scenarios=UP)) == "WATCH"
    assert TR.label(V(("Top 150", "150+"), "150+", scenarios=BIG)) == "WATCH"           # OD27 seçenek 2: Top 60 yalnız gence STASH
    assert TR.label(V(("Top 150", "150+"), "150+", scenarios=BIG), age=22) == "STASH"
    ware = V(("Top 100", "150+"), "Top 150", scenarios=[{"dir": "up", "tier": "Top 35", "if": "his minutes rise to 28+"}])
    assert TR.label(ware) == "STASH"
    assert TR.label(V(("Top 100", "150+"), "Top 150", scenarios=UP[:0])) == "BUBBLE"
    assert TR.label(V(("150+", "150+"), "150+", role="out", scenarios=BIG)) == "STASH"
    assert TR.label(V(("Top 60", "Top 100"), "Top 100", scenarios=[{"dir": "up", "tier": "Top 35", "if": "x"}])) == "ROSTER"   # ROS Top 100: değişmez
    hayes = V(("Top 100", "150+"), "Top 150", tier="Top 100", now_range=["Top 60", "Top 100"], window_end="2026-11-20", scenarios=BIG)
    assert TR.label(hayes) == "STREAM"                                          # dönem önce gelir


def test_label_target():
    """OD29: etiketin yanındaki hedef = en iyi yukarı senaryonun kademesi."""
    two = V(("150+", "150+"), "150+", scenarios=UP + [{"dir": "up", "tier": "Top 60", "if": "y"}, {"dir": "down", "tier": "150+", "if": "z"}])
    assert TR.label_target(two) == "Top 60"
    assert TR.label_target(V(("Top 150", "150+"), "150+")) is None
    assert TR.label_target(V(("Top 60", "Top 100"), "Top 60", scenarios=[{"dir": "up", "tier": "Top 60", "if": "x"}])) is None   # bandın içinde
    assert TR.label_target({}) is None


def CX(**k):
    return {"with_without": [], "history": {"seasons": {"2025-26": {"with_without": [
        {"mate": "Bam Adebayo", "min": [29.9, 33.9], "usage36": [17.1, 19.0]},
        {"mate": "Keyonte George", "min": [35.7, 28.0], "usage36": [24.3, 26.5]}]}}}, **k}


def codes(v, cx):
    return [c for _, c, _ in C.check_scenario_logic("Andrew Wiggins", v, cx)]


def test_scenario_mate_needs_evidence():
    """OD26: senaryo koşulu takım arkadaşına bağlıysa veride o yokken kazanç olmalı; yoksa mekanizmayı yaz."""
    v = V(("Top 150", "150+"), "150+", scenarios=[{"dir": "up", "tier": "Top 100", "if": "if Giannis or Adebayo is out"}])
    r = C.check_scenario_logic("Andrew Wiggins", v, CX())
    assert [c for _, c, _ in r if c == "v11_scen_mate"] == ["v11_scen_mate"] and ": Giannis yokken" in r[0][2]
    v["scenarios"] = [{"dir": "up", "tier": "Top 100", "if": "if Adebayo is out"}]
    assert "v11_scen_mate" not in codes(v, CX())                                # +4.0 dk: kanıt var
    v["scenarios"] = [{"dir": "up", "tier": "Top 100", "if": "if his minutes rise to 32+"}]
    assert "v11_scen_mate" not in codes(v, CX())                                # mekanizma
    v["scenarios"] = [{"dir": "up", "tier": "Top 20", "if": "if George misses time"}]
    assert "v11_scen_mate" in codes(v, CX())                                    # Markkanen: George yokken −7.7 dk, +2.2 kullanım
    assert codes(v, None) == []                                                 # ctx yoksa bakılmaz


def test_now_why_mate():
    """OD26: now_why'da "with X out" ancak veride X yokken kazanç varsa; ölçülmemiş ad uyarı vermez."""
    v = V(("Top 150", "150+"), "150+", now_why="Starting forward at 33 minutes with George out")
    assert "v11_why_mate" in codes(v, CX())
    v["now_why"] = "Starting forward at 33 minutes with Adebayo out"
    assert "v11_why_mate" not in codes(v, CX())
    v["now_why"] = "Starting forward with Jackson out on Sunday"
    assert "v11_why_mate" not in codes(v, CX())                                 # Jackson veride yok: ölçülemez


def test_scenario_unlikely_and_small():
    """OD28: düşük ihtimalli senaryo ve 150+ oyuncuda tek kademelik hedef yazılmaz; tavan Top 60 ve üstüyse yazılır."""
    mc = V(("150+", "150+"), "150+", scenarios=[{"dir": "up", "tier": "Top 100", "if": "if he starts at 30+ (unlikely)"}])
    assert codes(mc, {}) == ["v11_scen_unlikely"]
    mc["scenarios"][0]["tier"] = "Top 60"
    assert codes(mc, {}) == []
    wag = V(("150+", "150+"), "150+", scenarios=[{"dir": "up", "tier": "Top 150", "if": "if he starts 25+ min"}])
    assert codes(wag, {}) == ["v11_scen_small"]
    wag["scenarios"][0]["tier"] = "Top 100"
    assert codes(wag, {}) == []                                                 # iki kademe
    ok = V(("Top 100", "Top 150"), "Top 150", scenarios=[{"dir": "up", "tier": "Top 60", "if": "if his usage climbs"}])
    assert codes(ok, {}) == []
    for c in ("v11_scen_mate", "v11_scen_unlikely", "v11_scen_small", "v11_why_mate", "q_last_reason"):
        assert C.AXIS[c] == "logic"


def test_watch_needs_top100_target():
    """OD32 (Hezonja "WATCH ↑ Top 150"): 150+ oyuncuya tek kademe yukarı senaryo WATCH vermez."""
    small = [{"dir": "up", "tier": "Top 150", "if": "x"}]
    assert TR.label(V(("150+", "150+"), "150+", scenarios=small)) is None
    assert TR.label(V(("150+", "150+"), "150+", scenarios=small), age=21) is None
    assert TR.label(V(("150+", "150+"), "150+", scenarios=UP)) == "WATCH"          # hedef Top 100
    assert TR.label(V(("150+", "150+"), "150+", role="out", scenarios=small)) is None
    assert TR.label(V(("150+", "150+"), "150+", role="out", scenarios=UP)) == "WATCH"


def test_stash_option2_top35_or_young():
    """OD27 seçenek 2 (Serhat 8 Kas gece): sakat olmayana STASH = hedef Top 35 ve üstü, ya da ≤ 24 yaş ve hedef Top 60 ve üstü."""
    t35 = [{"dir": "up", "tier": "Top 35", "if": "x"}]
    assert TR.label(V(("Top 100", "Top 150"), "Top 150", scenarios=t35)) == "STASH"
    assert TR.label(V(("Top 100", "Top 150"), "Top 150", scenarios=t35), age=33) == "STASH"
    assert TR.label(V(("Top 100", "Top 150"), "Top 150", scenarios=BIG)) == "BUBBLE"            # yaş yok: genç şartı atlanır
    assert TR.label(V(("Top 100", "Top 150"), "Top 150", scenarios=BIG), age=27) == "BUBBLE"    # Saddiq Bey
    assert TR.label(V(("Top 100", "Top 150"), "Top 150", scenarios=BIG), age=24) == "STASH"     # sınır dahil
    assert TR.label(V(("Top 100", "Top 150"), "Top 150", scenarios=BIG), age=25) == "BUBBLE"
    assert TR.label(V(("Top 150", "150+"), "150+", scenarios=BIG), age=27) == "WATCH"           # Paul Reed
    assert TR.label(V(("150+", "150+"), "150+", scenarios=UP), age=20) == "WATCH"               # genç ama hedef Top 100
    assert TR.label(V(("Top 60", "Top 100"), "Top 100", scenarios=t35), age=20) == "ROSTER"     # ROS Top 100: STASH olmaz
    # sakat kuralı aynı: out + hedef Top 60 → STASH (yaştan bağımsız)
    assert TR.label(V(("150+", "150+"), "150+", role="out", scenarios=BIG), age=33) == "STASH"


def test_combined_market_label():
    """OD33: SELL HIGH / BUY LOW asıl etiketle birleşik ("CORE · SELL HIGH"); asıl yoksa tek başına."""
    assert TR.label(V(("Top 60", "Top 100"), "Top 100"), 23, 9, 20) == "ROSTER · SELL HIGH"
    assert TR.label(V(("Top 60", "Top 150"), "Top 100"), 226, 9, 230) == "ROSTER · BUY LOW"      # Buzelis
    dos = V(("Top 100", "Top 150"), "Top 150", tier="Top 100", now_range=["Top 60", "Top 100"], window_end="2026-11-20")
    assert TR.label(dos, 40, 9, 30) == "STREAM · SELL HIGH"                                      # Dosunmu: asıl STREAM, piyasa SELL HIGH
    assert TR.label(V(("150+", "150+"), "150+"), 40, 9, 30) == "SELL HIGH"                       # asıl yok
    assert TR.label(V(("150+", "150+"), "150+", role="out"), 40, 9, 30) is None                 # sakata piyasa etiketi yok
    assert TR.label_parts("CORE · SELL HIGH") == ["CORE", "SELL HIGH"]
    assert TR.label_parts("SELL HIGH") == ["SELL HIGH"] and TR.label_parts(None) == []
    for lb in ("CORE · SELL HIGH", "ROSTER · BUY LOW", "SELL HIGH"):
        assert all(p in TR.LABELS for p in TR.label_parts(lb))


def test_kr42_long_absence_needs_a_better_player():
    """KR-42 (Serhat 21 Kas 05:08, Champagnie): out until late February → STASH only for a ROS Top 60 player (or a Top 35 ceiling)."""
    import datetime as dt
    t = dt.date(2026, 11, 21)
    assert TR.label(V(("Top 150", "150+"), "150+", role="out", **{"return": "2027-02-25"}), today=t) is None
    assert TR.label(V(("Top 35", "Top 60"), "Top 60", role="out", **{"return": "2027-02-25"}), today=t) == "STASH"
    assert TR.label(V(("Top 100", "Top 150"), "Top 100", role="out", **{"return": "2026-12-20"}), today=t) == "STASH"     # ~4 weeks: Top 100 is enough
    assert TR.label(V(("Top 150", "150+"), "150+", role="out", **{"return": "2026-12-01"}), today=t) is None             # short, but ROS 150+ (Serhat 25 Kas, Lawal: the most likely ROS counts too)
    assert TR.label(V(("Top 150", "150+"), "Top 150", role="out", **{"return": "2026-12-01"}), today=t) == "STASH"     # short and ROS Top 150


def test_k599_stream_while_hot_and_window_tier():
    """K599 / KR-53 (Serhat 23 Kas): Hunter (ROS Top 150, no upside, hot) → STREAM · while hot; Bassey (#157 season, Top 100 window to Dec 12) → ROSTER · until."""
    import datetime as dt
    hunter = {"rv": 13, "role": "own", "ros": "Top 150", "tier": "Top 150", "ros_range": ["Top 150", "150+"], "scenarios": [], "rank_now": 168}
    # KR-88 (Serhat 4 Ara 23:45): the gray zone is BUBBLE from the view — hot form, a role cap or an upside no longer change it
    assert TR.final_label("ROSTER", hunter, l5=52, l14=51, mt=4.2, rank=172) == "BUBBLE"
    assert TR.final_label("ROSTER", {**hunter, "proj": {"min": 20}}, l5=52, l14=51, mt=4.2, rank=172) == "BUBBLE"
    assert TR.final_label("ROSTER", hunter, l5=150, l14=150, mt=0, rank=172) == "BUBBLE"
    assert TR.final_label("ROSTER", {**hunter, "ros_range": ["Top 100", "150+"]}, l5=52, l14=51, mt=4.2, rank=172) == "BUBBLE"
    bassey = {"rv": 13, "role": "borrowed", "ros": "150+", "tier": "Top 100", "ros_range": ["Top 150", "150+"], "rank_now": 158, "window_end": "2026-12-12"}
    assert TR.final_label("STREAM", bassey, we="2026-12-12", today=dt.date(2026, 11, 23), l5=121, l14=123, rank=157).startswith("ROSTER · until")
    assert TR.final_label("STREAM", {**bassey, "tier": "Top 150"}, we="2026-12-12", today=dt.date(2026, 11, 23), l5=121, l14=123, rank=157) == "STREAM"


def test_kr59_gray_zone_by_role():
    """KR-59 (Serhat 24–25 Kas): Top 101–150 — ROSTER when a Top 100 ceiling is realistic and he plays 85%+; else BUBBLE; the form breaks ties."""
    ware = V(("Top 150", "Top 60"), "Top 150", scenarios=[{"dir": "up", "tier": "Top 35", "if": "Turner out", "p": "possible"}])
    assert TR.final_label("ROSTER", ware, l5=120, l14=118, mt=1, rank=168, gp_rate=.91) == "BUBBLE"   # KR-88: the gray zone is BUBBLE
    rwill = V(("Top 150", "150+"), "Top 150", scenarios=[{"dir": "up", "tier": "Top 35", "if": "24+ min", "p": "long shot"}])
    assert TR.final_label("ROSTER", rwill, l5=150, l14=153, mt=0, rank=127, gp_rate=.77) == "BUBBLE"       # a long shot and rest nights
    assert TR.final_label("ROSTER", ware, l5=120, l14=118, mt=1, rank=168, gp_rate=.70) == "BUBBLE"        # plays too little
    assert TR.final_label("ROSTER", ware, l5=200, l14=190, mt=-4, rank=168, gp_rate=.91) == "BUBBLE"       # cold form: ROSTER → BUBBLE


def test_short_absence_is_roster_not_stash():
    """K698 / K596 (KR-62): back within 5 days → ROSTER; a longer absence stays STASH."""
    import datetime as dt
    today = dt.date(2026, 11, 27)
    short = V(("Top 20", "Top 60"), "Top 35", role="out", **{"return": "2026-11-30"})
    longer = V(("Top 20", "Top 60"), "Top 35", role="out", **{"return": "2026-12-12"})
    assert TR.label(short, today=today) == "ROSTER"
    assert TR.label(longer, today=today) == "STASH"


def test_k769_until_only_when_not_rosterable_after():   # KR-78 (Serhat 1 Ara 11:50, Ware)
    import datetime as dt
    ware = {"rv": 13, "role": "own", "tier": "Top 60", "ros": "Top 150", "ros_range": ["Top 100", "150+"], "now_range": ["Top 60", "Top 100"],
            "window_end": "2027-01-12", "scenarios": [], "rank_now": 119}
    assert TR.final_label("STREAM", ware, l5=30, l14=46, mt=4, rank=119, we="2027-01-12", today=dt.date(2026, 12, 1), gp_rate=.95) == "ROSTER"
    bassey = {**ware, "ros": "150+", "ros_range": ["Top 150", "150+"], "tier": "Top 100", "now_range": ["Top 100", "Top 150"]}
    assert TR.final_label("STREAM", bassey, l5=60, l14=80, mt=4, rank=157, we="2027-01-12", today=dt.date(2026, 12, 1)).startswith("ROSTER · until")


def test_k779_borrowed_role_streams():   # KR-79 (Serhat 1 Ara 15:49, Hield): a well-played borrowed role → a short stream, whatever the return date
    hield = {"rv": 13, "role": "borrowed", "tier": "150+", "ros": "150+", "ros_range": ["150+", "150+"], "window_end": "2026-12-13", "scenarios": [],
             "deps": [{"k": "mate_out", "p": "Caleb Wilson"}, {"k": "mate_out", "p": "Norman Powell"}], "proj": {"fill": {"p": "Norman Powell", "min": 28}}}
    assert TR.final_label("", hield, l5=36, l14=39, mt=10, rank=147) == ""   # KR-87 (4 Ara): no stream from the form; a review updates the view
    assert TR.final_label("", hield, l5=160, l14=150, mt=0, rank=147) == ""
    assert TR.final_label("", {**hield, "role": "out"}, l5=36, l14=39, mt=10, rank=147) == ""


def test_k791_borrowed_stream_names_the_teammate():
    import tiers as TR
    v = {"ros": "Top 150", "ros_range": ["Top 150", "150+"], "window": "until Murray returns", "proj": {"min": 24},
         "deps": [{"k": "mate_out", "p": "Dejounte Murray"}, {"k": "min", "lo": 20, "hi": 28}]}
    lb = TR.final_label("BUBBLE", v, owned=False, l5=90, l14=100, mt=3)
    assert lb == "BUBBLE"   # KR-88: ROS Top 150 with no dated window better than it
    v2 = dict(v); v2.pop("window"); v2["deps"] = v["deps"][1:]
    assert "until" not in (TR.final_label("BUBBLE", v2, owned=False, l5=90, l14=100, mt=3) or "")
