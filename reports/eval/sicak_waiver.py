"""Serhat 2 Oca 17:15 ("waiver taglerinde kötüyüz, McCain bir süredir iyi oynuyor hâlâ bubble"): son 14 günü iyi, sezonu zayıf oyuncular
sonraki 14 günde ne yaptı? Haftalık kesitler (her Pazartesi, 23 Kas–21 Ara), bizim değer ölçümüz (maç başı, havuz 156)."""
import json, sys, os, collections, datetime as dt, statistics as st
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "lib")); sys.path.insert(0, os.path.join(ROOT, "collectors"))
import projections as PJ  # noqa: E402
box = [json.loads(l) for l in open(os.path.join(ROOT, "data/nba/2026-27/box.jsonl"))]
K = ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta", "min")
def ranks(lo, hi, mn):
    by = collections.defaultdict(list)
    for r in box:
        if r["played"] and r["min"] > 0 and lo <= r["date"] < hi: by[r["name"]].append(r)
    pg = {n: {k: sum(r[k] for r in rs) / len(rs) for k in K} for n, rs in by.items() if len(rs) >= mn}
    return PJ._rank({n: {"ros": {"min": pg[n]["min"]}} for n in pg}, list(pg), pg, 156)[1], {n: len(rs) for n, rs in by.items()}
rows = []
for d0 in ("2026-11-23", "2026-11-30", "2026-12-07", "2026-12-14", "2026-12-21"):
    D = dt.date.fromisoformat(d0); a14 = (D - dt.timedelta(14)).isoformat(); f14 = (D + dt.timedelta(14)).isoformat()
    S, _ = ranks("2026-10-01", d0, 8); M = {}; L, gl = ranks(a14, d0, 4); F, gf = ranks(d0, f14, 3)
    for n in L:
        if L[n] <= 75 and S.get(n, 999) >= 110 and n in F:
            rows.append((d0, n, S.get(n), L[n], F[n]))
print(f"{len(rows)} vaka: son 14 gün ≤ #75, sezon ≥ #110 (sonraki 14 günde ≥ 3 maç)")
f = [r[4] for r in rows]
print(f"sonraki 14 gün: medyan #{st.median(f):.0f} · Top 60'ta %{100*sum(x<=60 for x in f)/len(f):.0f} · Top 100'de %{100*sum(x<=100 for x in f)/len(f):.0f} · Top 150'de %{100*sum(x<=150 for x in f)/len(f):.0f} · 150+ %{100*sum(x>150 for x in f)/len(f):.0f}")
rows = [r for r in rows if r[2] is not None] or rows
print("karşılaştırma — sezon sırası ortalaması %.0f, son 14 gün %.0f, sonraki 14 gün %.0f" % (st.mean(r[2] or 250 for r in rows), st.mean(r[3] for r in rows), st.mean(f)))
for r in sorted(rows, key=lambda r: r[3])[:12]: print("  ", r)

for lab, fl in (("son 14 gün ≤ #40", lambda r: r[3] <= 40), ("son 14 gün #41–75", lambda r: r[3] > 40)):
    xs = [r[4] for r in rows if fl(r)]
    print(f"{lab}: n={len(xs)} · sonraki 14 gün medyan #{st.median(xs):.0f} · Top 100 %{100*sum(x<=100 for x in xs)/len(xs):.0f} · Top 150 %{100*sum(x<=150 for x in xs)/len(xs):.0f}")
