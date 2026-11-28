"""KR-73 · Set A: geçen sezonlar, ay ay (docs/iyilestirme_sistemi.md §4, plan 1).

Soru: bir günden sonraki 14 günde oyuncunun maç başı sırası ne olacak — bunu hangi bilgi daha iyi tahmin ediyor, ve bu ay ay değişiyor mu?
Yalnız box'a dayanır (görüş, kadro yok); bizim etiket kurallarının (L3) ve projeksiyon formülünün (L1) dayandığı varsayımları sınar.

    python3 tools/sezon_testi.py                    # 2024-25 + 2025-26 (+ bu sezon, biten kısmı) → reports/karne/sezon_testi.md / .json
    python3 tools/sezon_testi.py --seasons 2025-26 --step 7 --horizon 14

Her kesit D (7 günde bir, sezonun 3. haftasından son 14 güne kadar):
  tahminciler (D'den önceki maçlar): sezon sırası · son 14 gün · son 5 maç · karışım (0.6 sezon + 0.4 son 14, sıra üstünden)
  gerçek: D … D+13 maç başı sıra (events.ranks: sitenin yöntemi, havuz ilk 168) — en az 3 maç
Ölçüler (kesit başına, sonra ay ortalaması):
  ρ (Spearman): tahminci sırası ile gerçek sıra, sezon sırası ilk 250'de ve dönemde 3+ maç oynayanlar
  Top 150 isabeti: "≤ 150 tahmini" doğru mu (aynı oyuncular)
  sıcak seri geri dönüşü: son 14'ü sezonundan 40+ sıra iyi olanların dönemdeki sırası, sezon ↔ son 14 aralığının neresinde
      (0 = son 14 kaldı, 1 = sezona döndü)  — soğuk seri için de aynısı
  sınır bölgesi: sezon sırası 120–180 olanların kaçı dönemde ≤ 150 (gri bölgenin gerçek olasılığı)
  oynama: dönemde takvimdeki maçlarının kaçını oynadı (sezon ilk 150'si) — sakatlık / dinlenme ayı
"""
import argparse, collections, datetime as dt, json, math, os, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib")); sys.path.insert(0, os.path.join(ROOT, "collectors"))
import events as EV  # noqa: E402

OUT = os.path.join(ROOT, "reports", "karne")
AY = {10: "Eki", 11: "Kas", 12: "Ara", 1: "Oca", 2: "Şub", 3: "Mar", 4: "Nis"}


def load(season):
    p = os.path.join(ROOT, "data", "nba", season, "box.jsonl")
    rows = [json.loads(l) for l in open(p, encoding="utf-8")]
    for r in rows:
        for k in EV.KEYS:
            r[k] = r.get(k) or 0
    return rows


def rk(rows, lo, hi):
    return {n: v["rank"] for n, v in EV.ranks(rows, lo, hi).items() if v.get("rank")}


def spearman(a, b):
    n = len(a)
    if n < 10:
        return None
    ra = {x: i for i, x in enumerate(sorted(range(n), key=lambda i: a[i]))}
    rb = {x: i for i, x in enumerate(sorted(range(n), key=lambda i: b[i]))}
    d = sum((ra[i] - rb[i]) ** 2 for i in range(n))
    return 1 - 6 * d / (n * (n * n - 1))


def cut(rows, D, H, by_name, team_games):
    lo = min(r["date"] for r in rows)
    d0 = D.isoformat()
    prev = (D - dt.timedelta(days=1)).isoformat()
    hi = (D + dt.timedelta(days=H - 1)).isoformat()
    S = rk([r for r in rows if r.get("played")], lo, prev)
    L14 = rk([r for r in rows if r.get("played")], (D - dt.timedelta(days=14)).isoformat(), prev)
    # last 5 games of each player before D
    l5rows = []
    for n, gs in by_name.items():
        g = [r for r in gs if r["date"] < d0 and r.get("played")][-5:]
        if len(g) >= 3:
            l5rows += g
    L5 = rk(l5rows, "0000", "9999")
    O = rk([r for r in rows if r.get("played")], d0, hi)
    gp = collections.Counter(r["name"] for r in rows if d0 <= r["date"] <= hi and r.get("played"))
    pool = [n for n, s in S.items() if s <= 250 and gp[n] >= 3 and n in O]
    res = {}
    for key, P in (("sezon", S), ("son14", L14), ("son5", L5)):
        ns = [n for n in pool if n in P]
        res[key] = {"rho": spearman([P[n] for n in ns], [O[n] for n in ns]),
                    "acc": sum(((P[n] <= 150) == (O[n] <= 150)) for n in ns) / max(1, len(ns)), "n": len(ns)}
    ns = [n for n in pool if n in L14]
    mix = {n: 0.6 * S[n] + 0.4 * L14[n] for n in ns}
    mr = {n: i + 1 for i, n in enumerate(sorted(mix, key=mix.get))}
    res["karisim"] = {"rho": spearman([mix[n] for n in ns], [O[n] for n in ns]),
                      "acc": sum(((mr_n := mix[n]) <= 150) == (O[n] <= 150) for n in ns) / max(1, len(ns)), "n": len(ns)}
    # streak regression
    def back(sign):
        xs = []
        for n in pool:
            if n not in L14:
                continue
            gap = S[n] - L14[n]   # >0: hot (last 14 better)
            if sign * gap >= 40:
                xs.append(max(-0.5, min(1.5, (O[n] - L14[n]) / (S[n] - L14[n]))))
        return (statistics.median(xs), len(xs)) if xs else (None, 0)
    res["sicak_donus"], res["soguk_donus"] = back(1), back(-1)
    edge = [n for n in pool if 120 <= S[n] <= 180]
    res["sinir"] = (sum(O[n] <= 150 for n in edge) / len(edge), len(edge)) if edge else (None, 0)
    top = [n for n, s in S.items() if s <= 150]
    tg = [(gp[n], team_games(n, d0, hi)) for n in top]
    tg = [x for x in tg if x[1]]
    res["oynama"] = sum(a for a, _ in tg) / max(1, sum(b for _, b in tg))
    return res


def run_season(season, step, H):
    rows = load(season)
    by_name = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r["date"]):
        by_name[r["name"]].append(r)
    tgames = collections.defaultdict(set)   # team → game dates
    for r in rows:
        tgames[r["team"]].add(r["date"])
    last_team = {}
    for n, gs in by_name.items():
        last_team[n] = gs

    def team_games(n, lo, hi):
        gs = [r for r in by_name[n] if r["date"] < lo]
        t = gs[-1]["team"] if gs else None
        return sum(1 for d in tgames.get(t, ()) if lo <= d <= hi) if t else 0
    first = dt.date.fromisoformat(min(r["date"] for r in rows)) + dt.timedelta(days=21)
    last = dt.date.fromisoformat(max(r["date"] for r in rows)) - dt.timedelta(days=H - 1)
    out, D = [], first
    while D <= last:
        out.append({"d": D.isoformat(), **cut(rows, D, H, by_name, team_games)})
        D += dt.timedelta(days=step)
    return out


def by_month(cuts):
    M = collections.OrderedDict()
    for c in cuts:
        m = int(c["d"][5:7])
        M.setdefault(m, []).append(c)
    return M


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def f(x, p=2):
    return "–" if x is None else f"{x:.{p}f}"


def report(R, H):
    L = [f"# Set A · geçen sezonlar ay ay (KR-73) — {dt.date.today().isoformat()}", "",
         f"Soru: bir günden sonraki {H} günün maç başı sırasını ne tahmin ediyor? ρ = sıra korelasyonu (1 = mükemmel), isabet = \"Top 150 içinde / dışında\" doğru mu. "
         "Oyuncular: o güne kadar sezon sırası ilk 250, dönemde 3+ maç.", ""]
    for s, cuts in R.items():
        L += [f"## {s} ({len(cuts)} kesit)", "",
              "| ay | ρ sezon | ρ son 14 | ρ son 5 | ρ karışım | isabet sezon | isabet son 14 | isabet karışım | sıcak seri dönüşü | soğuk seri dönüşü | sınır (120–180) Top 150'ye | oynama (ilk 150) |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for m, cs in by_month(cuts).items():
            g = lambda k, x: mean([c[k][x] for c in cs])
            hot = mean([c["sicak_donus"][0] for c in cs]); cold = mean([c["soguk_donus"][0] for c in cs])
            L.append(f"| {AY.get(m, m)} | {f(g('sezon', 'rho'))} | {f(g('son14', 'rho'))} | {f(g('son5', 'rho'))} | {f(g('karisim', 'rho'))} | "
                     f"{f(g('sezon', 'acc'))} | {f(g('son14', 'acc'))} | {f(g('karisim', 'acc'))} | {f(hot)} | {f(cold)} | "
                     f"{f(mean([c['sinir'][0] for c in cs]))} | {f(mean([c['oynama'] for c in cs]))} |")
        L.append("")
    L += ["## Okuma", "",
          "- **Sıcak / soğuk seri dönüşü:** 0 = son 14 günün sırası kaldı, 1 = sezon sırasına tamamen döndü, 0.5 = yarı yolda. "
          "Kuralımız (KR-41 gri bölge, form) son 14'e ne kadar ağırlık veriyorsa bu sayı ona yol gösterir.",
          "- **Sınır:** sezon sırası 120–180 olan bir oyuncunun sonraki 14 günde Top 150'de olma olasılığı (BUBBLE'ın gerçek anlamı).",
          "- **Oynama:** ilk 150'nin takvimdeki maçlarının kaçını oynadığı; ay ilerledikçe düşüyorsa (dinlenme, tank) maç oranı kuralı (KR-66) aya göre ayarlanmalı.",
          "- Bu set görüşleri (L2) ölçmez; yalnız box'a dayanan varsayımları.", ""]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seasons", default="2024-25,2025-26")
    ap.add_argument("--step", type=int, default=7)
    ap.add_argument("--horizon", type=int, default=14)
    a = ap.parse_args()
    R = collections.OrderedDict()
    for s in a.seasons.split(","):
        R[s] = run_season(s, a.step, a.horizon)
        print(f"{s}: {len(R[s])} kesit", file=sys.stderr)
    os.makedirs(OUT, exist_ok=True)
    json.dump(R, open(os.path.join(OUT, "sezon_testi.json"), "w"), ensure_ascii=False, indent=0)
    md = report(R, a.horizon)
    open(os.path.join(OUT, "sezon_testi.md"), "w").write(md)
    print(md)


if __name__ == "__main__":
    main()
