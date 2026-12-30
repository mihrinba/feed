"""K868 (Serhat 30 Ara 03:55 "sına"): genç oyuncuların geçen sezon(lar)ına çekme dozu (`young` {"1": 2. yıl, "2": 3. yıl}).
Geçmiş haftaların başında asof projeksiyon (yalnız o günden önceki maçlar), haftanın maç başı gerçeğiyle karşılaştırma.
Eğitim W5–W7, test W8–W10. Grup: 2. yıl (geçmiş sezon sayısı 1), 3. yıl (2), veteran."""
import json, sys, os, datetime as dt, statistics as st, collections, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "lib")); sys.path.insert(0, os.path.join(ROOT, "collectors"))
import projections as PJ  # noqa: E402
VERS = sys.argv[1].split(",")
box = [json.loads(l) for l in open(os.path.join(ROOT, "data/nba/2026-27/box.jsonl"))]
by = collections.defaultdict(list)
for r in box:
    if r["played"] and r["min"] > 0: by[r["name"]].append(r)
weeks = {}
for f in glob.glob(os.path.join(ROOT, "data/nba/2026-27/proj_hist/W*.json")):
    H = json.load(open(f))
    if 5 <= H["week"] <= 10: weeks[H["week"]] = dt.date.fromisoformat(H["today"]) + dt.timedelta(1)
PRI = PJ.priors(PJ.params(VERS[0])[1])
def grp(n):
    ns = (PRI.get(n) or {}).get("ns", 0)
    return {1: "2. yıl", 2: "3. yıl"}.get(ns, "veteran" if ns >= 3 else "çaylak")
C = ["pts", "reb", "ast", "stl", "blk", "tpm", "tov"]
res = collections.defaultdict(list)
for v in VERS:
    for w, d0 in sorted(weeks.items()):
        P = PJ.project(d0, v, asof=True)["players"]
        d1 = (d0 + dt.timedelta(7)).isoformat()
        for n, x in P.items():
            c = x.get("cur") or {}
            if not c.get("pg") or c["pg"].get("min", 0) < 10: continue
            A = [r for r in by.get(n, []) if d0.isoformat() <= r["date"] < d1]
            if len(A) < 2: continue
            g = grp(n)
            for k in C:
                res[(v, w, g, k)].append((st.mean(r[k] for r in A) - c["pg"][k], len(A)))
for part, ws in (("eğitim W5–7", (5, 6, 7)), ("test W8–10", (8, 9, 10))):
    print("==", part)
    for g in ("2. yıl", "3. yıl", "veteran"):
        for v in VERS:
            out = []
            for k in C:
                xs = [t for w in ws for t in res[(v, w, g, k)]]
                if not xs: continue
                n = sum(b for a, b in xs)
                out.append(f"{k} {sum(a*b for a,b in xs)/n:+.2f}/{sum(abs(a)*b for a,b in xs)/n:.2f}")
            print(f"  {g:8s} {v:14s} n={len([t for w in ws for t in res[(v,w,g,'pts')]]):4d} | " + " · ".join(out))
