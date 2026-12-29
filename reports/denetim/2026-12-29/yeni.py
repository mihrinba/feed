"""Denetim 29 Ara §4: gözden kaçan alanlar. (1) B2B ikinci gecesinde dakika, (2) dakika tahminini sezon ortalamasıyla karıştırma (tek parametre),
(3) maç farkı (blowout) beklentisi: güçlü / zayıf rakip farkı ilk 5'in dakikasını düşürüyor mu."""
import json, sys, collections, statistics, random, datetime as dt
R = sys.argv[1]; random.seed(13)
NB = f"{R}/data/nba"; WK = f"{R}/data/league/2026-27/sources/manual/weeks"

def load(season):
    return [json.loads(l) for l in open(f"{NB}/{season}/box.jsonl") if l.strip()]

def bootp(rows, B=2000):
    byp = collections.defaultdict(list)
    for p, v in rows: byp[p].append(v)
    ps = list(byp); bs = []
    for _ in range(B):
        s = [v for q in random.choices(ps, k=len(ps)) for v in byp[q]]; bs.append(statistics.mean(s))
    bs.sort(); return statistics.mean(v for _, v in rows), bs[int(.025 * B)], bs[int(.975 * B)], len(rows), len(ps)

def f(t): return f"{t[0]:+.2f} ({t[1]:+.2f} … {t[2]:+.2f}; n={t[3]}, oyuncu={t[4]})"

def b2b_rows(box, lo_d, hi_d, minavg=28):
    """oynanan maçta dakika − oyuncunun o maça kadarki sezon ort. (≥8 maç, ort ≥ minavg); B2B ikinci gecesi mi"""
    tdays = collections.defaultdict(set)
    for r in box: tdays[r["team"]].add(r["date"])
    hist = collections.defaultdict(list); out = {"b2b": [], "diğer": []}
    for r in sorted(box, key=lambda r: r["date"]):
        if not (r.get("played") and (r.get("min") or 0) > 0): continue
        h = hist[r["name"]]
        if len(h) >= 8 and statistics.mean(h) >= minavg and lo_d <= r["date"] <= hi_d:
            prev = (dt.date.fromisoformat(r["date"]) - dt.timedelta(days=1)).isoformat()
            k = "b2b" if prev in tdays[r["team"]] else "diğer"
            out[k].append((r["name"], r["min"] - statistics.mean(h)))
        h.append(r["min"])
    return out

O = []
O.append("## 1. B2B ikinci gecesi, ort ≥28 dk oyuncular: oynanan maçta dakika − sezon ortalaması (o maça kadar)")
for season, lo, hi, lab in (("2026-27", "2026-10-01", "2026-12-13", "ayar: bu sezon 13 Ara'ya kadar"), ("2026-27", "2026-12-14", "2026-12-27", "test: W8–W9"),
                            ("2025-26", "2025-10-01", "2026-04-30", "geçen sezon (Set A)"), ("2024-25", "2024-10-01", "2025-04-30", "2024-25 (Set A)")):
    try: box = load(season)
    except FileNotFoundError: continue
    d = b2b_rows(box, lo, hi)
    b, o = bootp(d["b2b"]), bootp(d["diğer"])
    # fark önyüklemesi (oyuncu bazında, iki grup ayrı)
    gb, go = collections.defaultdict(list), collections.defaultdict(list)
    for p, v in d["b2b"]: gb[p].append(v)
    for p, v in d["diğer"]: go[p].append(v)
    bs = []
    for _ in range(2000):
        x = [v for q in random.choices(list(gb), k=len(gb)) for v in gb[q]]; y = [v for q in random.choices(list(go), k=len(go)) for v in go[q]]
        bs.append(statistics.mean(x) - statistics.mean(y))
    bs.sort()
    O.append(f"- {lab}: B2B {f(b)} · diğer {f(o)} · fark {b[0]-o[0]:+.2f} ({bs[50]:+.2f} … {bs[1949]:+.2f})")

# proj_hist ile doğrudan: haftalık projeksiyon dakikası tek sayı; B2B maçlarında kalıntı farklı mı (W5–W9, proj ≥28)
box = load("2026-27"); tdays = collections.defaultdict(set)
for r in box: tdays[r["team"]].add(r["date"])
res = {"b2b": [], "diğer": []}
for n in range(5, 10):
    w = json.load(open(f"{WK}/W{n}.json")); h = json.load(open(f"{NB}/2026-27/proj_hist/W{n}.json"))["players"]
    for r in box:
        if w["start"] <= r["date"] <= w["end"] and r.get("played") and (r.get("min") or 0) > 0 and r["name"] in h and h[r["name"]]["min"] >= 28:
            prev = (dt.date.fromisoformat(r["date"]) - dt.timedelta(days=1)).isoformat()
            res["b2b" if prev in tdays[r["team"]] else "diğer"].append((r["name"], r["min"] - h[r["name"]]["min"]))
O.append(f"- proj_hist W5–W9 (proj ≥28 dk), maç dakikası − proj: B2B {f(bootp(res['b2b']))} · diğer {f(bootp(res['diğer']))}")

# ---- 2. dakika karışımı: adj = (1−k)·proj + k·sezon ort (hafta öncesi); k W5–W7'de, sınama W8–W9
O.append("\n## 2. proj dakikasını sezon ortalamasıyla karıştırma (tek parametre k)")
def rows_for(weeks):
    out = []
    for n in weeks:
        w = json.load(open(f"{WK}/W{n}.json")); h = json.load(open(f"{NB}/2026-27/proj_hist/W{n}.json"))["players"]
        act = collections.defaultdict(list); prev = collections.defaultdict(list)
        for r in box:
            if not (r.get("played") and (r.get("min") or 0) > 0): continue
            if r["date"] < w["start"]: prev[r["name"]].append(r["min"])
            elif r["date"] <= w["end"]: act[r["name"]].append(r["min"])
        for p, x in h.items():
            if act.get(p) and len(prev.get(p, [])) >= 5 and x.get("min"):
                out.append((p, x["min"], statistics.mean(prev[p]), statistics.mean(act[p]), len(act[p])))
    return out
tr, te = rows_for([5, 6, 7]), rows_for([8, 9])
def mae(rows, k): return statistics.mean(abs((1 - k) * m + k * s - a) for _, m, s, a, g in rows)
ks = [i / 20 for i in range(21)]
kb = min(ks, key=lambda k: mae(tr, k))
O.append(f"- ayar W5–W7 (n={len(tr)}): k=0 MAE {mae(tr,0):.3f}, en iyi k={kb} MAE {mae(tr,kb):.3f}, k=1 (yalnız sezon ort) {mae(tr,1):.3f}")
diff = [(p, abs(m - a) - abs((1 - kb) * m + kb * s - a)) for p, m, s, a, g in te]
O.append(f"- test W8–W9 (n={len(te)}): k=0 MAE {mae(te,0):.3f}, k={kb} MAE {mae(te,kb):.3f}, k=1 {mae(te,1):.3f}; iyileşme (k=0 − k={kb}) {f(bootp(diff))}")
for lo, hi in ((0, 18), (18, 28), (28, 99)):
    sub = [x for x in te if lo <= x[1] < hi]
    d2 = [(p, abs(m - a) - abs((1 - kb) * m + kb * s - a)) for p, m, s, a, g in sub]
    O.append(f"  - test, proj {lo}–{hi} dk: {f(bootp(d2))}")

# ---- 3. beklenen maç farkı: takımların o güne kadarki maç başı sayı farkı (net) → |beklenen fark|; ilk 5 / ort ≥30 dk oyuncunun dakikası
O.append("\n## 3. beklenen maç farkı (iki takımın o güne kadarki net sayı farkı farkı) ve ≥30 dk oyuncuların dakikası")
def margin_rows(box, lo_d, hi_d):
    g = collections.defaultdict(lambda: collections.Counter())
    for r in box: g[(r["gid"], r["date"], r["team"], r["opp"])]["pts"] += r.get("pts") or 0
    games = collections.defaultdict(dict)
    for (gid, d, t, o), c in g.items(): games[(gid, d)][t] = c["pts"]
    net = collections.defaultdict(list); expm = {}
    for (gid, d), sc in sorted(games.items(), key=lambda kv: kv[0][1]):
        if len(sc) != 2: continue
        a, b = list(sc)
        if len(net[a]) >= 10 and len(net[b]) >= 10:
            expm[(gid, a)] = statistics.mean(net[a]) - statistics.mean(net[b]); expm[(gid, b)] = -expm[(gid, a)]
        net[a].append(sc[a] - sc[b]); net[b].append(sc[b] - sc[a])
    hist = collections.defaultdict(list); rows = collections.defaultdict(list)
    for r in sorted(box, key=lambda r: r["date"]):
        if not (r.get("played") and (r.get("min") or 0) > 0): continue
        h = hist[r["name"]]
        if len(h) >= 8 and statistics.mean(h) >= 30 and lo_d <= r["date"] <= hi_d and (r["gid"], r["team"]) in expm:
            e = abs(expm[(r["gid"], r["team"])]); k = "≥10" if e >= 10 else "6–10" if e >= 6 else "<6"
            rows[k].append((r["name"], r["min"] - statistics.mean(h)))
        h.append(r["min"])
    return rows
for season, lo, hi, lab in (("2026-27", "2026-10-01", "2026-12-13", "ayar: bu sezon 13 Ara'ya kadar"), ("2026-27", "2026-12-14", "2026-12-27", "test: W8–W9"),
                            ("2025-26", "2025-10-01", "2026-04-30", "geçen sezon (Set A)")):
    rr = margin_rows(load(season), lo, hi)
    O.append(f"- {lab}: " + " · ".join(f"|beklenen fark| {k}: {f(bootp(rr[k]))}" for k in ("<6", "6–10", "≥10") if rr.get(k)))
print("\n".join(O))
