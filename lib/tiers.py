"""Görüş kademeleri.

  v11 (Serhat 8 Kas, görüş kartı P8): Top 10 · Top 20 · Top 35 · Top 60 · Top 100 · Top 150 · 150+
       eşit satır ≈ eşit değer adımı (üç sezonda kademe başına ~0.15 v; R² 0.9996)
  v9–v10: Top 10 · Top 25 · Top 50 · Top 80 · Top 120 · Top 160 · 160+
  eski (v1–v8): Top 25 · Top 50 · Top 75 · Top 100 · Top 125 · Top 150 · Below 150

Bir görüş yazıldığı ölçekle okunur (`rv`); karşılaştırmalar sıra aralığının ortasıyla v11 ölçeğine eşlenir.
Dikkat: "Top 100" ve "Top 150" hem v11'de hem eski ölçekte var (aralıkları farklı) → her zaman `rv` ile oku.
"""

ORDER = ["Top 10", "Top 20", "Top 35", "Top 60", "Top 100", "Top 150", "150+"]
BOUNDS = {"Top 10": (1, 10), "Top 20": (11, 20), "Top 35": (21, 35), "Top 60": (36, 60), "Top 100": (61, 100),
          "Top 150": (101, 150), "150+": (151, 9999)}
V9_ORDER = ["Top 10", "Top 25", "Top 50", "Top 80", "Top 120", "Top 160", "160+"]
V9_BOUNDS = {"Top 10": (1, 10), "Top 25": (11, 25), "Top 50": (26, 50), "Top 80": (51, 80), "Top 120": (81, 120),
             "Top 160": (121, 160), "160+": (161, 9999)}
LEGACY = {"Top 25": (1, 25), "Top 50": (26, 50), "Top 75": (51, 75), "Top 100": (76, 100), "Top 125": (101, 125),
          "Top 150": (126, 150), "Below 150": (151, 9999)}
LEGACY_ORDER = ["Top 25", "Top 50", "Top 75", "Top 100", "Top 125", "Top 150", "Below 150"]
ROLES = ("own", "borrowed", "out")
UPSIDE_P = ("low", "mid", "high")
LABELS = ("CORE", "ROSTER", "BUBBLE", "STREAM", "WATCH", "STASH", "SELL HIGH", "BUY LOW")
V11 = 11
WINDOW_MIN_DAYS = 7      # v11: tarihli kısa dönem en az bir hafta (Serhat 8 Kas: bir iki maçlık yokluk grafiğe girmez)


def scale(rv):
    """(order, bounds) of the scale a view with rules version `rv` was written in."""
    rv = rv or 0
    if rv >= V11:
        return ORDER, BOUNDS
    if rv >= 9:
        return V9_ORDER, V9_BOUNDS
    return LEGACY_ORDER, LEGACY


def order(rv=V11):
    return scale(rv)[0]


def band(rank, rv=V11):
    """Rank → tier name (v11 by default)."""
    O, B = scale(rv)
    for t in O:
        if rank <= B[t][1]:
            return t
    return O[-1]


def bounds(name, rv=V11):
    """(lo, hi) of a tier name in the scale of `rv`; unknown in that scale → any scale that knows it."""
    B = scale(rv)[1]
    return B.get(name) or BOUNDS.get(name) or V9_BOUNDS.get(name) or LEGACY.get(name)


def idx(name, rv=V11):
    """Index on the v11 scale (0 = best); names of older scales map by the middle of their range."""
    b = bounds(name, rv)
    if not b:
        return None
    mid = (b[0] + min(b[1], 200)) // 2
    return ORDER.index(band(mid))


def is_tier(name):
    return name in BOUNDS or name in V9_BOUNDS or name in LEGACY


def legacy_tag(v):
    """For code that still reasons by the old tag (window ends, evaluation windows, next-week value): role → old tag."""
    if not v:
        return None
    if v.get("tag"):
        return v["tag"]
    r = v.get("role")
    return {"borrowed": "Rental", "out": "Stash", "own": "Lock"}.get(r)


def rng(v, key="ros_range"):
    """(best_idx, worst_idx) of a v11 range field on the v11 scale; falls back to the single tier."""
    r = v.get(key) or []
    if len(r) == 2 and all(x in BOUNDS for x in r):
        a, b = ORDER.index(r[0]), ORDER.index(r[1])
        return min(a, b), max(a, b)
    t = v.get("ros") if key == "ros_range" else v.get("tier")
    i = idx(t, v.get("rv")) if is_tier(t) else None
    return (i, i) if i is not None else (None, None)


def label(v, rank_now=None, gp=0):
    """v11 action label, from the view alone (Serhat 8 Kas, P8). Herkese aynı: oyuncuyu anlatır, okuyan takımına uygular.
    STASH (out, worth holding) > SELL HIGH / BUY LOW (today's rank a full tier outside the band, 7+ games) > STREAM (dated window
    only) > CORE (ROS Top 60) > BUBBLE (range across 150) > ROSTER (61–150) > WATCH (150+ with a path up) > None."""
    if not v:
        return None
    lo, hi = rng(v)
    if lo is None:
        return None
    ros_i = idx(v.get("ros"), v.get("rv")) if is_tier(v.get("ros")) else lo
    if v.get("role") == "out":
        return "STASH" if lo <= ORDER.index("Top 150") else ("WATCH" if v.get("scenarios") else None)
    if rank_now and gp >= 7:
        ri = ORDER.index(band(rank_now))
        if ri < lo and lo - ri >= 1 and ri <= ORDER.index("Top 100"):
            return "SELL HIGH"
        if ri > hi and ri - hi >= 1 and lo <= ORDER.index("Top 100"):
            return "BUY LOW"
    n_lo, _ = rng(v, "now_range") if v.get("now_range") else (None, None)
    if n_lo is not None and v.get("window_end") and n_lo <= ORDER.index("Top 150") and lo > ORDER.index("Top 150") - (1 if hi >= 6 else 0):
        return "STREAM"
    if ros_i is not None and ros_i <= ORDER.index("Top 60"):
        return "CORE"
    if lo <= ORDER.index("Top 150") and hi >= ORDER.index("150+"):
        return "BUBBLE"
    if ros_i is not None and ros_i <= ORDER.index("Top 150"):
        return "ROSTER"
    if any((s or {}).get("dir") == "up" for s in (v.get("scenarios") or [])):
        return "WATCH"
    return None
