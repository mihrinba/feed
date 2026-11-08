"""OD15 (Serhat 6 Kas): oyuncunun beklenen seviyesi = son üç sezonun sırası + yaş eğrisi. Yapay zekâ yok.

Yorum kuralı (docs/claude_yorum.md "v11.1"): görüşün ROS kademesi beklenenden 2+ kademe saparsa yorum nedenini söyler
(rol / dakika / kullanım değişti, yaş, sakatlık, şans). Yaş eğrisi docs/fantezi_bilgi.md §2b'de, 2022-23 → 2025-26
`career_ranks.json` sezon çiftlerinden ölçüldü (aynı oyuncunun maç başı değer farkı `v`, yaşa göre medyan; kademe ≈ 0.15 v):
  19–22 +0.11 v (≈ +0.7 kademe) · 23–25 +0.04 (+0.3) · 26–30 ≈ 0 · 31–32 −0.05 (−0.3) · 33+ −0.11 (−0.7).
"""
import tiers as TR

AGE_SHIFT = ((22, -0.7), (25, -0.3), (30, 0.0), (32, 0.3), (99, 0.7))   # kademe indeksine eklenir (− = yukarı)
CURVE = ((22, "rising"), (25, "rising"), (30, "peak"), (32, "declining"), (99, "declining"))
MIN_GP = 20
WEIGHTS = (3, 2, 1)


def shift(age):
    for hi, s in AGE_SHIFT:
        if age is not None and age <= hi:
            return s
    return 0.0


def curve(age):
    for hi, c in CURVE:
        if age is not None and age <= hi:
            return c
    return None


def expected(hist, current="2026-27"):
    """ctx.history → {"tier", "idx", "base", "age", "curve", "shift", "seasons"} ya da None (geçmiş sezon yoksa: çaylak).
    base = son üç tamamlanmış sezonun (20+ maç) kademe indekslerinin ağırlıklı ortası (yeni 3, sonra 2, 1; az maç az ağırlık)."""
    h = hist or {}
    rows = [c for c in (h.get("career") or []) if len(c) > 3 and isinstance(c[3], int) and (c[1] or 0) >= MIN_GP and str(c[0]) < current]
    rows = sorted(rows, key=lambda c: str(c[0]), reverse=True)[:3]
    if not rows:
        return None
    num = den = 0.0
    for w, c in zip(WEIGHTS, rows):
        ww = w * min(c[1], 60) / 60
        num += ww * TR.ORDER.index(TR.band(c[3]))
        den += ww
    base = num / den
    age = h.get("age")
    s = shift(age)
    i = max(0, min(len(TR.ORDER) - 1, round(base + s)))
    return {"tier": TR.ORDER[i], "idx": i, "base": round(base, 1), "age": age, "curve": curve(age), "shift": s,
            "seasons": [[c[0], c[1], c[3]] for c in rows]}
