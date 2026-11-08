"""OD21 / OD22 / OD23 (8 Kas review): v11 etiket kuralları ve aralık genişliği toplu kontrolü."""
import tiers as TR
import check_takes as C


def V(rng, ros=None, **k):
    return {"rv": 11, "role": "own", "ros_range": list(rng), "ros": ros or rng[0], "tier": ros or rng[0], **k}


UP = [{"dir": "up", "tier": "Top 60", "if": "starts at center"}]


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
    assert TR.label(v, 23, 8, 18) == "SELL HIGH"                               # Duncan Robinson
    assert TR.label(v, 23, 8, 70) == "CORE"                                    # son 14 gün bandın içinde
    assert TR.label(v, 23, 7, 18) == "CORE"                                    # 8 maç eşiği (OD22)
    assert TR.label(V(("Top 100", "Top 150"), "Top 150"), 52, 9, 108) == "BUBBLE"   # Carter: son 14 gün #108


def test_buy_low_symmetric():
    v = V(("Top 35", "Top 60"), "Top 60")
    assert TR.label(v, 96, 9, 85) == "BUY LOW"                                 # Anunoby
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
    assert TR.label(V(("Top 60", "Top 100"), "Top 60"), 23, 8) == "SELL HIGH"   # eski çağrı (rank_l14 yok): şart atlanır
    assert TR.label({}) is None


def test_range_spread_batch():
    same = {f"p{i}": V(("Top 60", "Top 100")) for i in range(12)}
    r = C.check_range_spread(same)
    assert [c for _, c, _ in r] == ["v11_range_same"] and r[0][0] == "UYARI"
    mixed = dict(same, a=V(("Top 20", "Top 20")), b=V(("Top 60", "Top 150")))
    assert C.check_range_spread(mixed) == []                                   # 12/14 = %86
    assert C.check_range_spread({f"p{i}": V(("Top 60", "Top 100")) for i in range(5)}) == []   # az görüş
    assert C.AXIS["v11_range_same"] == "logic"
