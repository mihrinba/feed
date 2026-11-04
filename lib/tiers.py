"""Görüş kademeleri (Serhat 4 Kas, v9): sıra ilerledikçe açılan basamaklar; eski (v1–v8) adlar karşılaştırma için eşlenir.

  v9:  Top 10 · Top 25 · Top 50 · Top 80 · Top 120 · Top 160 · 160+
  eski: Top 25 · Top 50 · Top 75 · Top 100 · Top 125 · Top 150 · Below 150 (ve v1: Top 50 / 100 / 150 / Below 150)
"""

ORDER = ["Top 10", "Top 25", "Top 50", "Top 80", "Top 120", "Top 160", "160+"]
BOUNDS = {"Top 10": (1, 10), "Top 25": (11, 25), "Top 50": (26, 50), "Top 80": (51, 80), "Top 120": (81, 120),
          "Top 160": (121, 160), "160+": (161, 9999)}
LEGACY = {"Top 25": (1, 25), "Top 50": (26, 50), "Top 75": (51, 75), "Top 100": (76, 100), "Top 125": (101, 125),
          "Top 150": (126, 150), "Below 150": (151, 9999)}
LEGACY_ORDER = ["Top 25", "Top 50", "Top 75", "Top 100", "Top 125", "Top 150", "Below 150"]
ROLES = ("own", "borrowed", "out")
UPSIDE_P = ("low", "mid", "high")


def band(rank):
    """Rank → v9 tier name."""
    for t in ORDER:
        if rank <= BOUNDS[t][1]:
            return t
    return ORDER[-1]


def bounds(name, rv=9):
    """(lo, hi) of a tier name; old names keep their old ranges (a view is judged by the scale it was written in)."""
    if rv and rv < 9 and name in LEGACY:
        return LEGACY[name]
    return BOUNDS.get(name) or LEGACY.get(name)


def idx(name, rv=9):
    """Index on the v9 scale (0 = best); old names map by the middle of their range."""
    b = bounds(name, rv)
    if not b:
        return None
    mid = (b[0] + min(b[1], 200)) // 2
    return ORDER.index(band(mid))


def is_tier(name):
    return name in BOUNDS or name in LEGACY


def legacy_tag(v):
    """For code that still reasons by the old tag (window ends, evaluation windows, next-week value): v9 role → old tag."""
    if not v:
        return None
    if v.get("tag"):
        return v["tag"]
    r = v.get("role")
    return {"borrowed": "Rental", "out": "Stash", "own": "Lock"}.get(r)
