"""K923 (Serhat 30 Ara 21:47 "önerini uygula"): takım arkadaşı (m) en az 5 takım maçı yok olup döndüğünde oyuncunun (p) dönüş sonrası
dakika başı oranlarını en iyi ne gösterir? (a) geçmiş sezonlar (bugünkü K296), (b) bu sezon m ile birlikte oynadığı maçlar (yokluktan önce),
(c) bu sezonun tümü (yokluktan önce). Ölçü: dönüş sonrası ilk 8 birlikte maçın gerçeği; dakika da ayrıca. Çift: aynı takım, p'nin yokluk
öncesi m ile ≥ 6 ortak maçı ve dönüş sonrası ≥ 3 ortak maçı, p dakikası ≥ 15."""
import json, os, collections, statistics as st
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def rd(s): return [json.loads(l) for l in open(os.path.join(ROOT, f"data/nba/{s}/box.jsonl"))]
cur = [r for r in rd("2026-27") if r["played"] and r["min"] > 0]
prior = collections.defaultdict(collections.Counter)
for s, w in (("2025-26", 1.0), ("2024-25", 0.5)):
    try:
        for r in rd(s):
            if r["played"] and r["min"] > 0:
                for k in ("min", "pts", "reb", "ast", "stl", "blk", "tpm", "tov"): prior[r["name"]][k] += w * r[k]
                prior[r["name"]]["gp"] += w
    except FileNotFoundError:
        pass
C = ("pts", "reb", "ast", "stl", "blk", "tpm", "tov")
by = collections.defaultdict(list); tdates = collections.defaultdict(set)
for r in sorted(cur, key=lambda r: r["date"]): by[r["name"]].append(r); tdates[r["team"]].add(r["date"])
def rate(rows): m = sum(r["min"] for r in rows); return {c: sum(r[c] for r in rows) / m for c in C}, m / len(rows)
res = collections.defaultdict(list); pairs = 0
for m, mr in by.items():
    team = mr[-1]["team"]; md = sorted(r["date"] for r in mr if r["team"] == team); td = sorted(tdates[team])
    # m'nin ≥ 5 takım maçlık yokluğu: iki oynadığı maç arasında
    for a, b in zip(md, md[1:]):
        gap = [d for d in td if a < d < b]
        if len(gap) < 5: continue
        for p, pr in by.items():
            if p == m: continue
            mine = [r for r in pr if r["team"] == team]
            before = [r for r in mine if r["date"] <= a and r["date"] in set(md)]
            after = [r for r in mine if r["date"] >= b and r["date"] in set(md)][:8]
            allb = [r for r in mine if r["date"] <= a]
            if len(before) < 6 or len(after) < 3 or st.mean(r["min"] for r in after) < 15: continue
            PT = prior.get(p)
            if not PT or PT["gp"] < 10: continue
            pairs += 1
            ra, ma = rate(after); rb, mb = rate(before); rc, mc = rate(allb)
            rp = {c: PT[c] / PT["min"] for c in C}; mp = PT["min"] / PT["gp"]
            n = len(after)
            for c in C:
                for lab, x in (("geçmiş sezon", rp), ("birlikte (bu sezon)", rb), ("bu sezon tümü", rc)):
                    res[(c, lab)].append((abs(x[c] * ma - ra[c] * ma), n))   # aynı dakikada maç başına fark
            for lab, x in (("geçmiş sezon", mp), ("birlikte (bu sezon)", mb), ("bu sezon tümü", mc)):
                res[("min", lab)].append((abs(x - ma), n))
print(f"{pairs} çift (oyuncu × arkadaşın dönüşü)\n")
print("maç başı |hata| (dönüş sonrası dakikada): ", "  ".join(f"{c:>5s}" for c in C + ("min",)))
for lab in ("geçmiş sezon", "birlikte (bu sezon)", "bu sezon tümü"):
    print(f"  {lab:20s}", "  ".join(f"{sum(a*b for a,b in res[(c,lab)])/sum(b for a,b in res[(c,lab)]):5.2f}" for c in C + ("min",)))

# karışım: oran = w × bu sezon (tümü) + (1 − w) × geçmiş sezon; ayrıca birlikte maçlarla
mix = collections.defaultdict(list)
for m, mr in by.items():
    team = mr[-1]["team"]; md = sorted(r["date"] for r in mr if r["team"] == team); td = sorted(tdates[team]); mds = set(md)
    for a, b in zip(md, md[1:]):
        if len([d for d in td if a < d < b]) < 5: continue
        for p, pr in by.items():
            if p == m: continue
            mine = [r for r in pr if r["team"] == team]
            before = [r for r in mine if r["date"] <= a and r["date"] in mds]; after = [r for r in mine if r["date"] >= b and r["date"] in mds][:8]
            allb = [r for r in mine if r["date"] <= a]
            if len(before) < 6 or len(after) < 3 or st.mean(r["min"] for r in after) < 15: continue
            PT = prior.get(p)
            if not PT or PT["gp"] < 10: continue
            ra, ma = rate(after); rb, _ = rate(before); rc, _ = rate(allb); rp = {c: PT[c] / PT["min"] for c in C}
            half = sorted(r["date"] for r in after)[0] < "2026-12-01"
            for w in [i / 10 for i in range(11)]:
                for c in C:
                    mix[("tümü", w, c, half)].append((abs((w * rc[c] + (1 - w) * rp[c] - ra[c]) * ma), len(after)))
                    mix[("birlikte", w, c, half)].append((abs((w * rb[c] + (1 - w) * rp[c] - ra[c]) * ma), len(after)))
E = lambda k: sum(a * b for a, b in mix[k]) / sum(b for a, b in mix[k])
print("\nKarışım (eğitim: dönüşü Aralık'tan önce olanlar → test: Aralık):")
for src in ("tümü", "birlikte"):
    for c in C:
        best = min([i / 10 for i in range(11)], key=lambda w: E((src, w, c, True)))
        print(f"  {src:8s} {c:4s} en iyi w={best} · test geçmiş sezon {E((src, 0.0, c, False)):.3f} → w ile {E((src, best, c, False)):.3f}")
