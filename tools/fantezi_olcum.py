"""docs/fantezi_bilgi.md'nin ölçüm bölümü: biten bir sezonun maç maç verisinden genel fantezi dersleri (yapay zekâsız).
Her sezon sonunda bir kez koşar, çıktısı fantezi_bilgi.md'ye yeni bir "Ölçümler: <sezon>" bölümü olarak eklenir (birikir).

  python tools/fantezi_olcum.py 2025-26 > /tmp/olcum.md

Ölçülenler:
  1. kategori kararlılığı: ilk 15 maç ↔ sezonun kalanı korelasyonu; kalan sezonu ilk 15 maç + geçen sezonla tahmin ağırlıkları
  2. isabet / steal / blok sapmalarının ne kadarı kalıyor (ilk 15 maçta geçen sezondan 5+ puan / %40+ sapanlar)
  3. maçtan maça ve haftadan haftaya oynaklık (kategori başına)
  4. kıtlık: kategori değerinin ilk 25 / 50 / 140'ta toplanması; 10. / 50. / 140. oyuncunun kategori ortalaması
  5. kullanım: 24+ dk oynayan takım arkadaşı yokken kalanların dakika / kullanım / isabet / asist değişimi
  6. üçlük payı artınca FG%: geçen sezona göre şutlarının daha büyük kısmı üçlük olanlar
  7. sakatlık dönüşü: 5+ maçlık yokluktan sonra 1. / 2. / 3. / 5. maçta dakika (önceki dakikanın yüzdesi) ve değer
  8. geçen sezon çok maç kaçıran bu sezon da kaçırıyor mu
  9. sezon sonu (son 20 gün): alt sıradaki takımlarda gençlerin dakikası, üst sıradakilerde yıldızların dinlenmesi
 10. fark açık maçta (20+) ilk 5'in dakika kaybı; arka arkaya ikinci günde yıldızların oturma oranı"""
import collections, datetime as dt, json, os, statistics as stt, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from core import cat_z  # noqa: E402

CATS = ["pts", "reb", "ast", "stl", "blk", "tpm", "tov"]
K9 = ["fg", "ft"] + CATS


def corr(a, b):
    if len(a) < 5:
        return None
    ma, mb = stt.mean(a), stt.mean(b)
    sa = sum((x - ma) ** 2 for x in a) ** .5
    sb = sum((y - mb) ** 2 for y in b) ** .5
    return round(sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb), 2) if sa and sb else None


def ols2(y, x1, x2):
    """y = a + b1 x1 + b2 x2 (en küçük kareler, iki değişken). (b1, b2) döner."""
    n = len(y)
    if n < 10:
        return None
    m = lambda v: sum(v) / n
    my, m1, m2 = m(y), m(x1), m(x2)
    s11 = sum((a - m1) ** 2 for a in x1); s22 = sum((a - m2) ** 2 for a in x2)
    s12 = sum((a - m1) * (b - m2) for a, b in zip(x1, x2))
    s1y = sum((a - m1) * (c - my) for a, c in zip(x1, y)); s2y = sum((b - m2) * (c - my) for b, c in zip(x2, y))
    d = s11 * s22 - s12 ** 2
    if not d:
        return None
    return round((s22 * s1y - s12 * s2y) / d, 2), round((s11 * s2y - s12 * s1y) / d, 2)


def agg(xs):
    n = len(xs)
    s = {k: sum((x.get(k) or 0) for x in xs) for k in CATS + ["min", "fgm", "fga", "ftm", "fta", "tpa"]}
    a = {k: s[k] / n for k in s}
    a["fg"] = s["fgm"] / s["fga"] if s["fga"] else None
    a["ft"] = s["ftm"] / s["fta"] if s["fta"] else None
    a["n"] = n
    return a


def value(a):
    return sum(cat_z(a).values())


def pct(x, d=0):
    return f"{x * 100:.{d}f}%" if x is not None else "–"


def main(season):
    R = [json.loads(l) for l in open(os.path.join(ROOT, "data", "nba", season, "box.jsonl")) if l.strip()]
    R.sort(key=lambda r: (r["date"], r["gid"]))
    CAR = json.load(open(os.path.join(ROOT, "data", "nba", "career.json")))
    yr = str(int(season[:4]) + 1)            # 2025-26 → career "2026"
    py = str(int(yr) - 1)                     # geçen sezon
    P = collections.defaultdict(list)
    for r in R:
        if r.get("played") and (r.get("min") or 0) > 0:
            P[r["name"]].append(r)
    out = []
    w = out.append
    w(f"## Ölçümler: {season} (normal sezon, {len({r['gid'] for r in R})} maç, `tools/fantezi_olcum.py`)\n")

    # 1. kararlılık
    E, rows = 15, []
    base = {n: xs for n, xs in P.items() if len(xs) >= 40 and agg(xs)["min"] >= 15}
    w(f"### 1. Kategori kararlılığı (ilk {E} maç → sezonun kalanı; 40+ maç, 15+ dk: {len(base)} oyuncu)")
    w("Korelasyon yüksekse ilk haftalara güvenilir; düşükse kalan sezonu en çok geçen sezon belirler. Ağırlıklar: kalan sezonu "
      "(ilk 15 maç, geçen sezon) ile tahmin eden doğrusal modelin katsayıları (dakika başı; isabet için oran).\n")
    w("| kategori | ilk 15 ↔ kalan (korelasyon) | geçen sezon ↔ kalan | ağırlık: ilk 15 | ağırlık: geçen sezon |")
    w("|---|---|---|---|---|")
    for k in K9:
        e, rest, prev = [], [], []
        for n, xs in base.items():
            a, b = agg(xs[:E]), agg(xs[E:])
            c = (CAR.get(n) or {}).get(py) or {}
            if k in ("fg", "ft"):
                ma, mb = ("fgm", "fga") if k == "fg" else ("ftm", "fta")
                if not (a[k] is not None and b[k] is not None and c.get(mb, 0) >= (3 if k == "fg" else 1.5)):
                    continue
                e.append(a[k]); rest.append(b[k]); prev.append(c[ma] / c[mb])
            else:
                if not (c.get("min") or 0) >= 10:
                    continue
                e.append(a[k] / a["min"] * 36); rest.append(b[k] / b["min"] * 36); prev.append((c.get(k) or 0) / c["min"] * 36)
        cf = ols2(rest, e, prev)
        rows.append((k, corr(e, rest), corr(prev, rest), cf))
        w(f"| {k} | {corr(e, rest)} | {corr(prev, rest)} | {cf[0] if cf else '–'} | {cf[1] if cf else '–'} |")
    w("")

    # 2. sapma ne kadar kalıyor
    w("### 2. Sapmanın ne kadarı kalıyor (ilk 15 maçta geçen sezondan sapanlar; kalan sezonda sapmanın yüzde kaçı sürdü)")
    w("| kategori | eşik | oyuncu | ilk 15'te ortalama sapma | kalanda ortalama sapma | kalan oran |")
    w("|---|---|---|---|---|---|")
    for k, thr in (("ft", .05), ("fg", .04), ("tpm", .4), ("stl", .4), ("blk", .4), ("tov", .4), ("ast", .4), ("reb", .25), ("pts", .25)):
        d1, d2 = [], []
        for n, xs in base.items():
            c = (CAR.get(n) or {}).get(py) or {}
            a, b = agg(xs[:E]), agg(xs[E:])
            if k in ("fg", "ft"):
                ma, mb = ("fgm", "fga") if k == "fg" else ("ftm", "fta")
                if c.get(mb, 0) < (3 if k == "fg" else 1.5) or a[k] is None or b[k] is None:
                    continue
                p0 = c[ma] / c[mb]
                if abs(a[k] - p0) >= thr:
                    d1.append(a[k] - p0); d2.append((b[k] - p0) * (1 if a[k] > p0 else 1))
            else:
                if (c.get("min") or 0) < 10:
                    continue
                p0 = (c.get(k) or 0) / c["min"] * 36
                x1, x2 = a[k] / a["min"] * 36, b[k] / b["min"] * 36
                if p0 > 0 and abs(x1 - p0) / p0 >= thr:
                    d1.append(x1 - p0); d2.append(x2 - p0)
        if d1:
            keep = sum(y / x for x, y in zip(d1, d2) if x) / len(d1)
            f = (lambda v: pct(v, 1)) if k in ("fg", "ft") else (lambda v: f"{v:+.2f}/36")
            w(f"| {k} | {pct(thr) if k in ('fg', 'ft') else pct(thr) + ' (dakika başı)'} | {len(d1)} | {f(stt.mean(map(abs, d1)))} | "
              f"{f(stt.mean([y * (1 if x > 0 else -1) for x, y in zip(d1, d2)]))} | {pct(keep)} |")
    w("")

    # 3. oynaklık
    w("### 3. Oynaklık (25+ dk ortalaması olan, 40+ maç; medyan değerler)")
    w("Maç cv = maçtan maça standart sapma / ortalama. Hafta cv = Pazartesi–Pazar haftalık ortalamaların cv'si (haftalık eşleşmede hissedilen). "
      "\"Sıfır maç\" = o kategoride hiç üretmediği maç oranı.\n")
    w("| kategori | maç cv | hafta cv | sıfır maç |")
    w("|---|---|---|---|")
    big = {n: xs for n, xs in P.items() if len(xs) >= 40 and agg(xs)["min"] >= 25}
    for k in CATS:
        cvs, wcv, zero = [], [], []
        for n, xs in big.items():
            v = [x.get(k) or 0 for x in xs]
            m = stt.mean(v)
            if m <= 0:
                continue
            cvs.append(stt.pstdev(v) / m)
            zero.append(sum(1 for t in v if not t) / len(v))
            wk = collections.defaultdict(list)
            for x in xs:
                d = dt.date.fromisoformat(x["date"])
                wk[d - dt.timedelta(days=d.weekday())].append(x.get(k) or 0)
            wm = [stt.mean(t) for t in wk.values() if len(t) >= 3]
            if len(wm) >= 8:
                wcv.append(stt.pstdev(wm) / m)
        w(f"| {k} | {stt.median(cvs):.2f} | {stt.median(wcv):.2f} | {pct(stt.median(zero))} |")
    for k, (mk, ak) in (("fg", ("fgm", "fga")), ("ft", ("ftm", "fta"))):
        sd = []
        for n, xs in big.items():
            wk = collections.defaultdict(list)
            for x in xs:
                d = dt.date.fromisoformat(x["date"])
                wk[d - dt.timedelta(days=d.weekday())].append(x)
            v = [sum(t[mk] for t in g) / sum(t[ak] for t in g) for g in wk.values() if len(g) >= 3 and sum(t[ak] for t in g) > 0]
            if len(v) >= 8:
                sd.append(stt.pstdev(v))
        w(f"| {k}% | – | haftalık sd {pct(stt.median(sd), 1)} | – |")
    w("")

    # 4. kıtlık
    pool = {n: agg(xs) for n, xs in P.items() if len(xs) >= 30}
    order = sorted(pool, key=lambda n: -value(pool[n]))
    w(f"### 4. Kıtlık (30+ maç: {len(order)} oyuncu)")
    w("Kategorinin kendi sıralamasında 10. / 25. / 50. / 100. / 140. oyuncunun maç başı değeri (isabet: z, hacimle) ve 10. / 140. oranı: "
      "oran büyükse kategori tepede yoğun, aşağıda bulunmaz. Son sütun: genel sırada ilk 140'ın kategori z toplamının yüzde kaçı ilk 25'te.\n")
    w("| kategori | #10 | #25 | #50 | #100 | #140 | #10 / #140 | ilk 25'in payı (ilk 140 içinde) |")
    w("|---|---|---|---|---|---|---|---|")
    top = order[:140]
    for k in K9:
        if k in ("fg", "ft"):
            v = sorted((cat_z(a)[k] for a in pool.values()), reverse=True)
            f = lambda x: f"{x:+.2f}z"
        elif k == "tov":
            v = sorted((a[k] for a in pool.values()))
            f = lambda x: f"{x:.1f}"
        else:
            v = sorted((a[k] for a in pool.values()), reverse=True)
            f = lambda x: f"{x:.1f}" if k in ("pts", "reb", "ast") else f"{x:.2f}"
        z = [max(0.0, cat_z(pool[n])[k]) for n in top]
        tot = sum(z) or 1
        ratio = f"{v[9] / v[139]:.1f}×" if k not in ("fg", "ft", "tov") and v[139] > 0 else "–"
        w(f"| {k} | {f(v[9])} | {f(v[24])} | {f(v[49])} | {f(v[99])} | {f(v[139])} | {ratio} | {pct(sum(z[:25]) / tot)} |")
    w("(TO küçükten büyüğe: 10. en az top kaybeden. TO'nun ilk 25'teki payı küçük: tepedeki oyuncular topu çok kullanır, TO onların bedelidir.)")
    w("")

    # 5. kullanım
    w("### 5. Kullanım: 24+ dk oynayan takım arkadaşı yokken (en az 3 maç yok, 3 maç var; 15+ dk oynayanlar)")
    rot = collections.defaultdict(list)
    for n, xs in P.items():
        for t in {x["team"] for x in xs}:
            ys = [x for x in xs if x["team"] == t]
            if len(ys) >= 10 and stt.mean(x["min"] for x in ys) >= 24:
                rot[t].append((n, {x["gid"] for x in ys}, stt.mean((x["fga"] + .44 * x["fta"] + x["tov"]) / x["min"] * 36 for x in ys)))
    deltas = collections.defaultdict(list)
    for n, xs in P.items():
        for t in {x["team"] for x in xs}:
            mine = [x for x in xs if x["team"] == t]
            if len(mine) < 10 or stt.mean(x["min"] for x in mine) < 15:
                continue
            for o, og, ou in rot[t]:
                if o == n:
                    continue
                a = [x for x in mine if x["gid"] in og]; b = [x for x in mine if x["gid"] not in og]
                if len(a) < 3 or len(b) < 3:
                    continue
                A, B = agg(a), agg(b)
                u = lambda Z: (Z["fga"] + .44 * Z["fta"] + Z["tov"]) / Z["min"] * 36
                ts = lambda Z: Z["pts"] / (2 * (Z["fga"] + .44 * Z["fta"])) if Z["fga"] + Z["fta"] else None
                grp = "yüksek kullanımlı (25+) yokken" if ou >= 25 else "diğerleri yokken"
                deltas[grp].append({"min": B["min"] - A["min"], "use": u(B) - u(A), "ts": (ts(B) or 0) - (ts(A) or 0),
                                    "ast36": B["ast"] / B["min"] * 36 - A["ast"] / A["min"] * 36, "fg": (B["fg"] or 0) - (A["fg"] or 0),
                                    "val": value(B) - value(A)})
    w("| durum | çift | dakika | kullanım/36 | TS | FG% | asist/36 | 9-cat değer |")
    w("|---|---|---|---|---|---|---|---|")
    for g, ds in sorted(deltas.items()):
        m = lambda k: stt.mean(d[k] for d in ds)
        w(f"| {g} | {len(ds)} | {m('min'):+.1f} | {m('use'):+.1f} | {m('ts') * 100:+.1f} puan | {m('fg') * 100:+.1f} puan | {m('ast36'):+.2f} | {m('val'):+.2f} |")
    # usage → efficiency slope
    us, tss = [], []
    for ds in deltas.values():
        for d in ds:
            us.append(d["use"]); tss.append(d["ts"])
    if us:
        sl = sum((a - stt.mean(us)) * (b - stt.mean(tss)) for a, b in zip(us, tss)) / max(1e-9, sum((a - stt.mean(us)) ** 2 for a in us))
        w(f"\nKullanım ↔ isabet: kullanım/36 1 artınca TS ortalama {sl * 100:+.2f} puan değişiyor (n={len(us)}).")
    w("")

    # 6. üçlük payı
    w("### 6. Şutlarının daha büyük kısmı üçlük olunca FG% (geçen sezona göre; 300+ FGA, geçen sezon 5+ FGA/maç)")
    ch = []
    pprev = os.path.join(ROOT, "data", "nba", f"{int(season[:4]) - 1}-{season[2:4]}", "box.jsonl")
    PB = collections.defaultdict(list)
    if os.path.exists(pprev):
        for l in open(pprev):
            r = json.loads(l)
            if r.get("played") and (r.get("min") or 0) > 0:
                PB[r["name"]].append(r)
    for n, xs in P.items():
        if PB.get(n) and len(PB[n]) >= 20:
            a, b = agg(xs), agg(PB[n])
            if a["fga"] * a["n"] >= 300 and b["fga"] >= 5 and b.get("tpa") is not None and a.get("tpa") is not None:
                ch.append((a["tpa"] / a["fga"] - b["tpa"] / b["fga"], (a["fg"] or 0) - (b["fg"] or 0), n))
            continue
        if PB:
            continue
        a = agg(xs); c = (CAR.get(n) or {}).get(py) or {}
        if a["fga"] * a["n"] < 300 or (c.get("fga") or 0) < 5:
            continue
        r0 = (c.get("tpm") or 0) / c["fga"]; r1 = a["tpm"] / a["fga"]       # üçlük isabeti / FGA: tpa yoksa pay vekili
        if a.get("tpa"):
            r1 = a["tpa"] / a["fga"]
            r0 = None if not c.get("tpa") else c["tpa"] / c["fga"]
        if r0 is None:
            r0 = (c.get("tpm") or 0) / c["fga"] / .36          # geçen sezonun deneme payı: isabetli üçlük / %36
        ch.append((r1 - r0, (a["fg"] or 0) - c["fgm"] / c["fga"], n))
    for lo, hi, lab in ((.08, 9, "üçlük payı +8 puan ve üstü"), (.03, .08, "+3 ile +8 arası"), (-.03, .03, "aynı (±3)"), (-9, -.03, "azaldı (−3 ve altı)")):
        g = [x for x in ch if lo <= x[0] < hi]
        if g:
            w(f"- {lab}: {len(g)} oyuncu, FG% ortalama {stt.mean(x[1] for x in g) * 100:+.1f} puan"
              + (f" (ör. {', '.join(x[2] for x in sorted(g, key=lambda z: -abs(z[0]))[:4])})" if lo >= .08 or hi <= -.03 else ""))
    w("")

    # 7. sakatlık dönüşü
    w("### 7. Sakatlık dönüşü (5+ maçlık yokluk, öncesinde 10+ maç ve 20+ dk)")
    tg = collections.defaultdict(list)
    seen = set()
    for r in R:
        if (r["team"], r["gid"]) not in seen:
            seen.add((r["team"], r["gid"])); tg[r["team"]].append(r["gid"])
    ramps = collections.defaultdict(list); vals = []
    for n, xs in P.items():
        t = xs[0]["team"]
        if any(x["team"] != t for x in xs):
            continue
        g = tg[t]; pos = {gid: i for i, gid in enumerate(g)}
        idx = [pos[x["gid"]] for x in xs]
        for j in range(1, len(xs)):
            gap = idx[j] - idx[j - 1] - 1
            if gap >= 5 and j >= 10:
                pre = xs[max(0, j - 10):j]
                pm = stt.mean(x["min"] for x in pre)
                if pm < 20:
                    continue
                for k in (1, 2, 3, 5, 10):
                    if j + k - 1 < len(xs):
                        ramps[k].append(xs[j + k - 1]["min"] / pm)
                if j + 5 <= len(xs):
                    vals.append((value(agg(xs[j:j + 5])) - value(agg(pre)), gap))
    w("| dönüşten sonra maç | dakika (öncekinin %'si, medyan) | oyuncu |")
    w("|---|---|---|")
    for k in (1, 2, 3, 5, 10):
        if ramps[k]:
            w(f"| {k}. | {pct(stt.median(ramps[k]))} | {len(ramps[k])} |")
    if vals:
        long_ = [v for v, g in vals if g >= 15]; short = [v for v, g in vals if g < 15]
        w(f"\nİlk 5 maçın 9-cat değeri, yokluk öncesine göre: 5–14 maçlık yoklukta {stt.mean(short):+.2f} (n={len(short)})"
          + (f", 15+ maçlıkta {stt.mean(long_):+.2f} (n={len(long_)})" if long_ else "") + " (bir kademe ≈ 1.0–1.5).")
    w("")

    # 8. sakatlık tekrarı
    w("### 8. Geçen sezon çok maç kaçıran bu sezon da kaçırıyor mu")
    gp_now = {n: len(xs) for n, xs in P.items()}
    team_n = {t: len(v) for t, v in tg.items()}
    grp = collections.defaultdict(list)
    for n, c in CAR.items():
        p, q = c.get(py) or {}, c.get(str(int(py) - 1)) or {}
        if not p.get("g") or n not in gp_now or (p.get("min") or 0) < 20:
            continue
        miss_prev = 82 - p["g"]
        g = "geçen sezon 25+ maç kaçırdı" if miss_prev >= 25 else ("10–24 kaçırdı" if miss_prev >= 10 else "10'dan az kaçırdı")
        grp[g].append(82 - gp_now[n])
        if q.get("g") and 82 - q["g"] >= 25 and miss_prev >= 25:
            grp["son iki sezon 25+ kaçırdı"].append(82 - gp_now[n])
    w("| grup | oyuncu | bu sezon kaçırılan maç (medyan) | 25+ kaçıran oranı |")
    w("|---|---|---|---|")
    for g in ("10'dan az kaçırdı", "10–24 kaçırdı", "geçen sezon 25+ maç kaçırdı", "son iki sezon 25+ kaçırdı"):
        v = grp.get(g) or []
        if v:
            w(f"| {g} | {len(v)} | {stt.median(v):.0f} | {pct(sum(1 for x in v if x >= 25) / len(v))} |")
    w("(Takas / serbest oyuncu geçişi kaçırılan maç gibi sayılır; kaba ölçü.)\n")

    # 9. sezon sonu
    last = max(r["date"] for r in R)
    cut = (dt.date.fromisoformat(last) - dt.timedelta(days=20)).isoformat()
    marg = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in R:
        marg[r["gid"]][r["team"]] += r["pts"] or 0
    wins = collections.Counter(); games = collections.Counter()
    for g, v in marg.items():
        if len(v) == 2:
            (a, pa), (b, pb) = v.items()
            games[a] += 1; games[b] += 1
            wins[a if pa > pb else b] += 1
    wp = {t: wins[t] / games[t] for t in games}
    bottom = set(sorted(wp, key=wp.get)[:8]); topt = set(sorted(wp, key=wp.get)[-8:])
    w(f"### 9. Sezon sonu (son 20 gün, {cut} sonrası) — en kötü 8 ve en iyi 8 takım")
    for lab, S in (("en kötü 8 takım", bottom), ("en iyi 8 takım", topt)):
        up, down, star_sit, star_n = [], [], 0, 0
        for n, xs in P.items():
            if xs[-1]["team"] not in S or len(xs) < 30:
                continue
            a = [x for x in xs if x["date"] < cut]; b = [x for x in xs if x["date"] >= cut]
            if len(a) < 20 or len(b) < 3:
                continue
            d = stt.mean(x["min"] for x in b) - stt.mean(x["min"] for x in a)
            (up if d >= 5 else down if d <= -5 else []).append(n)
            A = agg(a)
            if A["min"] >= 30:
                star_n += 1
                tgs = [gid for gid in tg[xs[-1]["team"]]]
                late = [r for r in R if r["team"] == xs[-1]["team"] and r["date"] >= cut]
                lg = {r["gid"] for r in late}
                star_sit += len(lg) - len(b)
        w(f"- {lab}: son 20 günde dakikası 5+ artan {len(up)} oyuncu ({', '.join(up[:8])}), 5+ düşen {len(down)} ({', '.join(down[:8])}); "
          f"30+ dk oynayanlar bu dönemde toplam {star_sit} maç kaçırdı ({star_n} oyuncu).")
    w("")

    # 10. blowout ve arka arkaya
    w("### 10. Fark açık maç ve arka arkaya ikinci gün")
    blo, clo = [], []
    for n, xs in P.items():
        st_ = [x for x in xs if x.get("starter")]
        if len(st_) < 30 or stt.mean(x["min"] for x in st_) < 28:
            continue
        for x in st_:
            v = marg[x["gid"]]
            if len(v) == 2:
                mm = abs(v[x["team"]] - sum(p for t, p in v.items() if t != x["team"]))
                (blo if mm >= 20 else clo if mm <= 10 else []).append(x["min"])
    if blo and clo:
        w(f"- 28+ dk oynayan ilk 5 oyuncusu 20+ farklı maçta ortalama {stt.mean(blo):.1f} dk, 10 ve altı farklı maçta {stt.mean(clo):.1f} dk "
          f"({stt.mean(blo) - stt.mean(clo):+.1f}). Haftada bir blowout ≈ o hafta dakika başı üretimde bu kadar kayıp.")
    rk = {n: i for i, n in enumerate(order)}
    sat = collections.Counter(); tot = collections.Counter()
    tdate = collections.defaultdict(dict)
    for r in R:
        tdate[r["team"]][r["date"]] = r["gid"]
    rows_by = collections.defaultdict(dict)
    for r in R:
        rows_by[r["name"]][r["gid"]] = r
    for n, xs in P.items():
        if n not in rk or len(xs) < 30:
            continue
        band = "ilk 25" if rk[n] < 25 else "26–80" if rk[n] < 80 else "81–160" if rk[n] < 160 else "160+"
        t = xs[0]["team"]
        ds = sorted(tdate[t])
        for a, b in zip(ds, ds[1:]):
            if (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days != 1:
                continue
            g1, g2 = tdate[t][a], tdate[t][b]
            r1, r2 = rows_by[n].get(g1), rows_by[n].get(g2)
            if r1 and r1.get("played") and r2 is not None:
                tot[band] += 1
                why = (r2.get("dnp") or "").upper()
                if not r2.get("played") and not any(s in why for s in ("ANKLE", "KNEE", "HAMSTRING", "BACK", "FOOT", "SPRAIN", "STRAIN", "ILLNESS", "CALF", "HIP", "WRIST", "SHOULDER", "CONCUSSION", "HAND", "GROIN", "SUSPEN", "G LEAGUE")):
                    sat[band] += 1
    w("- Arka arkaya ikinci günde (ilk gün oynadıysa) sakatlık dışı sebeple oturma oranı: "
      + ", ".join(f"{b} {pct(sat[b] / tot[b], 1)} ({tot[b]} çift)" for b in ("ilk 25", "26–80", "81–160", "160+") if tot[b]))
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025-26")
