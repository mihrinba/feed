"""F102: projeksiyon ölçümü (docs/projeksiyon.md F4–F5; Serhat 13 Kas: "her hafta bitiminde bir değerlendirme istiyorum: ne kadar tutturduk,
en yanıldıklarımız neler, bir örüntü var mı, bariz düzeltebileceğimiz hata").

  python3 tools/proj_eval.py               biten ve raporu olmayan haftaları ölçer (hat her çalışmada bunu çağırır: projections.py → auto())
  python3 tools/proj_eval.py --week 5      o haftayı yeniden ölçer
  python3 tools/proj_eval.py --backtest    bütün sürümleri geçmiş haftalarda yan yana ölçer (o günkü sakatlık / Claude ayarı saklı olmadığı için
                                           yalnız formül: yeni sürüm bunu geçmeden `active` yapılmaz) → reports/proj_eval/backtest.md

Haftalık ölçüm, hafta başlamadan önce saklanan projeksiyonu (data/nba/<sezon>/proj_hist/W<n>.json) gerçekleşenle karşılaştırır:
  oyuncu (ligde o hafta ilk 10'da olanlar): maç sayısı, dakika, 9 kategori toplamı;  takım: eşleşmelerde kategori kazananı tuttu mu.
Çıktı: reports/proj_eval/W<n>.json + W<n>.md (özet, en çok yanılınanlar ve nedeni, örüntüler, bariz hatalar)."""
import argparse, collections, datetime as dt, json, math, os, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib")); sys.path.insert(0, os.path.join(ROOT, "collectors"))
from seasons import BOX, LEAGUE, NBA_SEASON  # noqa: E402
import projections as PJ  # noqa: E402

REP = os.path.join(ROOT, "reports", "proj_eval")
WEEKS = os.path.join(LEAGUE, "sources", "manual", "weeks")
CNT = ["tpm", "pts", "reb", "ast", "stl", "blk", "tov"]
CATS = ["fg", "ft"] + CNT
LOWER = {"tov"}
SPREAD, PROBS, WINS = None, [], []   # KR-73 L4: set per evaluated week


def actual(a, e):
    """Hafta içinde oyuncu → gerçekleşen (maç, dakika, toplamlar)."""
    out = collections.defaultdict(collections.Counter)
    for r in PJ.read_box(BOX):
        if a.isoformat() <= r["date"] <= e.isoformat() and r.get("played") and (r.get("min") or 0) > 0:
            o = out[r["name"]]
            o["g"] += 1; o["min"] += r["min"]
            for k in PJ.K:
                o[k] += r.get(k) or 0
    return out


def team_tot(players, get):
    t = collections.Counter()
    for p in players:
        x = get(p)
        if x:
            for k in PJ.K:
                t[k] += x.get(k) or 0
    return {**{k: t[k] for k in CNT}, "fg": t["fgm"] / t["fga"] if t["fga"] else 0, "ft": t["ftm"] / t["fta"] if t["fta"] else 0}


def winner(a, b, c):
    if abs(a[c] - b[c]) < 1e-9:
        return 0
    return (1 if a[c] > b[c] else -1) * (-1 if c in LOWER else 1)


def measure(pred, act, universe):
    """pred: oyuncu → {"g", "tot"}; act: oyuncu → Counter. Evren: ilk 10'da olanlar. → kategori başına ortalama mutlak hata, yön (bias), maç hatası."""
    rows = [(n, pred.get(n) or {"g": 0, "tot": {}}, act.get(n) or collections.Counter()) for n in universe]
    m = {"n": len(rows), "g_mae": statistics.mean(abs(p["g"] - a["g"]) for _, p, a in rows) if rows else 0,
         "g_bias": statistics.mean(p["g"] - a["g"] for _, p, a in rows) if rows else 0, "mae": {}, "bias": {}}
    for k in ["pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta"]:
        d = [(p["tot"].get(k) or 0) - a[k] for _, p, a in rows]
        m["mae"][k] = round(statistics.mean(abs(x) for x in d), 2) if d else 0
        m["bias"][k] = round(statistics.mean(d), 2) if d else 0
    # oynanan maç başına (maç sayısı hatasından arındırılmış): oran / dakika hatası
    pg = [(n, p, a) for n, p, a in rows if a["g"] and p["g"] >= .5]
    m["pg_mae"] = {k: round(statistics.mean(abs((p["tot"].get(k) or 0) / p["g"] - a[k] / a["g"]) for _, p, a in pg), 2) if pg else 0 for k in ["pts", "reb", "ast", "stl", "blk", "tpm", "tov"]}
    m["pg_bias"] = {k: round(statistics.mean((p["tot"].get(k) or 0) / p["g"] - a[k] / a["g"] for _, p, a in pg), 2) if pg else 0 for k in ["pts", "reb", "ast", "stl", "blk", "tpm", "tov"]}
    m["g_mae"], m["g_bias"] = round(m["g_mae"], 2), round(m["g_bias"], 2)
    return m


def spread(n):
    """KR-73 L4: the site's weekSpread — how much a team's week total varies per category over the finished weeks before n, and the
    average games a team plays in a week (template weekSpread)."""
    v, g = collections.defaultdict(list), []
    for k in range(1, n):
        wf = week_file(k)
        if not wf or not wf.get("final"):
            continue
        for t, x in (wf.get("teams") or {}).items():
            g.append(x.get("gp") or 0)
            for c in CATS:
                if x.get(c) is not None:
                    v[c].append(x[c])
    sd = {c: (statistics.stdev(v[c]) if len(v[c]) > 1 else (.03 if c in ("fg", "ft") else 10)) for c in CATS}
    return sd, (statistics.mean(g) if g else 30)


def phi(z):
    return .5 * (1 + math.erf(z / math.sqrt(2)))


def chance(pa, pb, ga, gb, c, sd, gavg):
    """the site's category chance (template projPair): normal approximation, capped 5–95%"""
    if c in ("fg", "ft") and gavg and ga and gb:   # K761 (c) / S473: a percentage's spread shrinks with games (pre-week: remaining = total)
        sig = sd[c] * math.sqrt(gavg / 2 * (1 / ga + 1 / gb))
    else:
        sig = sd[c] * math.sqrt((ga + gb) / (2 * gavg)) if gavg else 0
    diff = (-1 if c in LOWER else 1) * (pa[c] - pb[c])
    p = phi(diff / sig) if sig > 0 else (1 if diff > 0 else 0 if diff < 0 else .5)
    return min(.95, max(.05, p))


def matchups(lu_pred, pred, lu_act, act, pairs):
    """Eşleşmelerde kategori kazananı: projeksiyon (o günkü dizilişle) / gerçekleşen (kilitli dizilişle). → (tutan, toplam, beklenen skorlar)"""
    hit = n = 0
    detail = []
    for a, b in pairs:
        if not (lu_pred.get(a) and lu_pred.get(b) and lu_act.get(a) and lu_act.get(b)):
            continue
        pa, pb = (team_tot(lu_pred[t], lambda p: (pred.get(p) or {}).get("tot")) for t in (a, b))
        aa, ab = (team_tot(lu_act[t], lambda p: act.get(p)) for t in (a, b))
        ws = [(winner(pa, pb, c), winner(aa, ab, c)) for c in CATS]
        hit += sum(1 for x, y in ws if x == y); n += len(ws)
        if SPREAD:   # KR-73 L4: the chances the site showed, scored against the result
            ga, gb = (sum((pred.get(p) or {}).get("g") or 0 for p in lu_pred[t]) for t in (a, b))
            ps = [chance(pa, pb, ga, gb, c, *SPREAD) for c in CATS]
            for q, (_, y) in zip(ps, ws):
                if y:
                    PROBS.append((q, 1 if y > 0 else 0))
            dist = [1.0]
            for q in ps:
                nd = [0.0] * (len(dist) + 1)
                for k, x in enumerate(dist):
                    nd[k] += x * (1 - q); nd[k + 1] += x * q
                dist = nd
            wp = sum(x for k, x in enumerate(dist) if 2 * k > len(CATS))
            ra = sum(1 for _, y in ws if y > 0); rb = sum(1 for _, y in ws if y < 0)
            WINS.append((wp, 1 if ra > rb else 0 if rb > ra else .5, sum(ps), ra))
        detail.append({"a": a, "b": b, "proj": [sum(1 for x, _ in ws if x > 0), sum(1 for x, _ in ws if x < 0)], "real": [sum(1 for _, y in ws if y > 0), sum(1 for _, y in ws if y < 0)],
                       "miss": [c for c, (x, y) in zip(CATS, ws) if x != y]})
    return hit, n, detail


GROUP = {"pts": "rol", "reb": "rol", "ast": "rol", "tov": "rol", "tpm": "isabet", "stl": "savunma", "blk": "savunma"}
SHARE_ORDER = ["maç", "dakika", "rol", "isabet", "savunma"]


def decomp(pred, act, uni, sd):
    """F223 (Serhat 29 Kas, docs/iyilestirme_sistemi.md §10): split each player's miss into causes, in the scale of the category spread:
    maç = (g_act − g_proj) × proj per game; dakika = g_act × (min_act − min_proj) × proj per minute; the rest is per-minute rate:
    rol (pts / reb / ast / tov: usage), isabet (3PM and FG% / FT%), savunma (stl / blk: noisy, regresses). Kalıcı nedenler (maç, dakika, rol)
    düzeltme hipotezi olabilir; isabet ve savunma düzeltilmez, yalnız yorumda anılır (§10 karar kuralı)."""
    tot = collections.Counter(); rows = []
    for p in uni:
        pr, ac = pred.get(p) or {}, act.get(p) or collections.Counter()
        gp, mp, T = pr.get("g") or 0, pr.get("min") or 0, pr.get("tot") or {}
        ga = ac["g"]; ma = ac["min"] / ga if ga else 0
        if not gp and not ga:
            continue
        eff = collections.Counter()
        for k in CNT:
            pk = T.get(k) or 0
            per_g = pk / gp if gp else 0; per_m = per_g / mp if mp else 0
            sgn = -1 if k == "tov" else 1
            e_g = (ga - gp) * per_g
            e_m = ga * (ma - mp) * per_m
            e_r = (ac[k] - pk) - e_g - e_m
            eff["maç"] += sgn * e_g / sd[k]; eff["dakika"] += sgn * e_m / sd[k]; eff[GROUP[k]] += sgn * e_r / sd[k]
        for m_, a_, k_ in (("fgm", "fga", "fg"), ("ftm", "fta", "ft")):   # percentage: made above / below projection at the shots he took
            if ac[a_] and (T.get(a_) or 0):
                eff["isabet"] += (ac[m_] - ac[a_] * (T.get(m_) or 0) / T[a_]) / max(1.0, sd.get("pts", 1) / 3)
        for c, v in eff.items():
            tot[c] += abs(v)
        main = max(eff, key=lambda c: abs(eff[c]))
        rows.append({"player": p, "main": main, "eff": {c: round(eff[c], 2) for c in SHARE_ORDER}, "size": round(sum(abs(v) for v in eff.values()), 2)})
    rows.sort(key=lambda r: -r["size"])
    S = sum(tot.values()) or 1
    return {"share": {c: round(tot[c] / S, 3) for c in SHARE_ORDER}, "top": rows[:15],
            "fixable_share": round(sum(tot[c] for c in ("maç", "dakika", "rol")) / S, 3)}


def week_file(n):
    return PJ.load(os.path.join(WEEKS, f"W{n}.json"), None)


def evaluate(n):
    snap = PJ.load(os.path.join(PJ.HIST, f"W{n}.json"), None)
    wf = week_file(n)
    if not snap or not wf:
        return None
    a, e = dt.date.fromisoformat(wf["start"]), dt.date.fromisoformat(wf["end"])
    act = actual(a, e)
    lu_act = {t: [s["player"] for s in sl if s.get("starter")] for t, sl in (wf.get("lineups") or {}).items()}
    uni = sorted({p for sl in lu_act.values() for p in sl})
    pred = snap["players"]
    res = {"week": n, "pv": snap.get("pv"), "made": snap.get("made"), "start": wf["start"], "end": wf["end"], "all": measure(pred, act, uni), "versions": {}}
    for v, o in (snap.get("others") or {}).items():
        if "error" not in o:
            res["versions"][v] = measure(o, act, uni)
    sch = (PJ.load(os.path.join(LEAGUE, "schedule.json"), {}).get("weeks") or {}).get(str(n), {}).get("matchups") or []
    global SPREAD
    SPREAD = spread(n); PROBS.clear(); WINS.clear()
    hit, tot, det = matchups(snap.get("lineups") or lu_act, pred, lu_act, act, sch)
    res["matchups"] = {"hit": hit, "n": tot, "detail": det}
    if PROBS:   # KR-73 L4 calibration: Brier (0 = perfect, 0.25 = coin flip), and per band how often the favourite won
        bands = [(.5, .62), (.62, .85), (.85, 1.01)]
        cal = []
        for lo, hi in bands:
            xs = [(max(q, 1 - q), y if q >= .5 else 1 - y) for q, y in PROBS if lo <= max(q, 1 - q) < hi]
            cal.append({"band": f"{int(lo * 100)}–{min(100, int(hi * 100))}%", "n": len(xs), "said": round(statistics.mean(q for q, _ in xs), 3) if xs else None,
                        "won": round(statistics.mean(y for _, y in xs), 3) if xs else None})
        res["calib"] = {"brier": round(statistics.mean((q - y) ** 2 for q, y in PROBS), 4), "n": len(PROBS), "bands": cal,
                        "win_brier": round(statistics.mean((w - y) ** 2 for w, y, _, _ in WINS), 4) if WINS else None,
                        "exp_mae": round(statistics.mean(abs(e - r) for _, _, e, r in WINS), 2) if WINS else None, "matchups": len(WINS)}
    # en çok yanılınanlar: kategori hatalarının (oyuncular arası yayılıma göre ölçekli) toplamı; nedeni: maç sayısı / dakika / oran
    sd = {k: (statistics.pstdev([act[p][k] for p in uni]) or 1) for k in CNT}
    miss = []
    for p in uni:
        pr, ac = pred.get(p) or {"g": 0, "tot": {}, "min": 0}, act.get(p) or collections.Counter()
        sc = sum(abs((pr["tot"].get(k) or 0) - ac[k]) / sd[k] for k in CNT)
        gd = pr["g"] - ac["g"]
        amin = ac["min"] / ac["g"] if ac["g"] else 0
        why = ("maç sayısı" if abs(gd) >= 1 else "dakika" if ac["g"] and abs((pr.get("min") or 0) - amin) >= 5 else "oran")
        miss.append({"player": p, "score": round(sc, 2), "why": why, "g": [pr["g"], ac["g"]], "min": [pr.get("min") or 0, round(amin, 1)],
                     "pts": [pr["tot"].get("pts") or 0, ac["pts"]], "reb": [pr["tot"].get("reb") or 0, ac["reb"]], "ast": [pr["tot"].get("ast") or 0, ac["ast"]],
                     "tags": [x for x in ("dtd", "mate", "ramp") if pr.get(x)] + [pr.get("src") or "?"]})
    miss.sort(key=lambda x: -x["score"])
    res["misses"] = miss[:12]
    res["decomp"] = decomp(pred, act, uni, sd)
    # örüntüler: hata nedenlerinin dağılımı, gruplar
    res["patterns"] = {"why": dict(collections.Counter(x["why"] for x in miss[:30])),
                       "zero_games": [x["player"] for x in miss if x["g"][0] >= 1 and x["g"][1] == 0],
                       "unexpected": [x["player"] for x in miss if x["g"][0] < .5 and x["g"][1] >= 1],
                       "groups": {g: measure(pred, act, [p for p in uni if f(pred.get(p) or {})]) for g, f in
                                  {"claude ayarı": lambda x: x.get("src") == "claude", "varsayılan ayar": lambda x: x.get("src") == "default",
                                   "day-to-day": lambda x: bool(x.get("dtd")), "takım arkadaşına bağlı": lambda x: bool(x.get("mate")), "kademeli dönüş": lambda x: bool(x.get("ramp"))}.items()}}
    A = res["all"]
    fl = []
    avg = {k: statistics.mean(act[p][k] for p in uni) or 1 for k in CNT}
    for k in CNT:
        if abs(A["bias"][k]) > .12 * avg[k]:
            fl.append(f"{k.upper()} toplamı sistematik {'yüksek' if A['bias'][k] > 0 else 'düşük'} tahmin edildi ({A['bias'][k]:+.1f}, ortalama {avg[k]:.1f})")
    if abs(A["g_bias"]) >= .25:
        fl.append(f"maç sayısı sistematik {'yüksek' if A['g_bias'] > 0 else 'düşük'} ({A['g_bias']:+.2f} maç / oyuncu): sakatlık / dinlenme olasılıkları gözden geçirilmeli")
    if len(res["patterns"]["zero_games"]) >= 5:
        fl.append(f"{len(res['patterns']['zero_games'])} oyuncu en az 1 maç beklenirken hiç oynamadı: " + ", ".join(res["patterns"]["zero_games"][:8]))
    for v, m in res["versions"].items():
        if m["mae"]["pts"] < A["mae"]["pts"] * .95 and m["g_mae"] <= A["g_mae"]:
            fl.append(f"{v} bu hafta etkin sürümden ({res['pv']}) iyi: sayı hatası {m['mae']['pts']} / {A['mae']['pts']}")
    res["flags"] = fl
    return res


def md(res):
    A = res["all"]
    L = [f"# Projeksiyon değerlendirmesi · Hafta {res['week']} ({res['start']} – {res['end']})", "",
         f"Sürüm **{res['pv']}** · projeksiyon {res['made']} (hafta başlamadan önceki son hâl) · {A['n']} oyuncu (o hafta ligde ilk 10'da olanlar)", "",
         "## Ne kadar tutturduk",
         f"- Eşleşmelerde kategori kazananı: **{res['matchups']['hit']} / {res['matchups']['n']}**" + (f" (%{100 * res['matchups']['hit'] / res['matchups']['n']:.0f})" if res["matchups"]["n"] else " (diziliş kaydı yok)"),
         *([f"- Kategori olasılıkları (KR-73 L4): Brier **{res['calib']['brier']}** (0 = kusursuz, 0.25 = yazı tura; {res['calib']['n']} kategori) · "
            + " · ".join(f"{b['band']} dediğimizde %{100 * b['won']:.0f} tuttu ({b['n']})" for b in res['calib']['bands'] if b['n'])
            + f" · eşleşme kazananı Brier {res['calib']['win_brier']} · beklenen skor hatası {res['calib']['exp_mae']} kategori"] if res.get("calib") else []),
         f"- Maç sayısı: oyuncu başına ortalama hata {A['g_mae']} maç (yön {A['g_bias']:+})",
         "- Haftalık toplam, oyuncu başına ortalama mutlak hata: " + " · ".join(f"{k.upper()} {A['mae'][k]}" for k in ["pts", "reb", "ast", "tpm", "stl", "blk", "tov"]),
         "- Oynanan maç başına (maç sayısı hatası hariç): " + " · ".join(f"{k.upper()} {A['pg_mae'][k]} ({A['pg_bias'][k]:+})" for k in ["pts", "reb", "ast", "tpm", "stl", "blk", "tov"]), ""]
    if res["versions"]:
        L += ["## Sürümler (aynı hafta)", "| sürüm | maç | PTS | REB | AST | 3PM | STL | BLK | TO |", "|---|---|---|---|---|---|---|---|---|",
              f"| **{res['pv']}** (etkin) | {A['g_mae']} | " + " | ".join(str(A["mae"][k]) for k in ["pts", "reb", "ast", "tpm", "stl", "blk", "tov"]) + " |"]
        L += [f"| {v} | {m['g_mae']} | " + " | ".join(str(m["mae"][k]) for k in ["pts", "reb", "ast", "tpm", "stl", "blk", "tov"]) + " |" for v, m in res["versions"].items()] + [""]
    L += ["## En çok yanıldıklarımız", "| oyuncu | neden | maç (bek. / oyn.) | dakika | sayı | ribaund | asist | ayar |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {x['player']} | {x['why']} | {x['g'][0]} / {x['g'][1]} | {x['min'][0]} / {x['min'][1]} | {x['pts'][0]:.0f} / {x['pts'][1]:.0f} | {x['reb'][0]:.0f} / {x['reb'][1]:.0f} | {x['ast'][0]:.0f} / {x['ast'][1]:.0f} | {', '.join(x['tags'])} |" for x in res["misses"]]
    P = res["patterns"]
    if res.get("decomp"):
        D = res["decomp"]
        L += ["", "## Sapma ayrıştırması (F223)", "",
              "Hatanın nedenlere dağılımı (kategori yayılımına göre ölçekli): " + ", ".join(f"{c} %{100 * v:.0f}" for c, v in D["share"].items())
              + f". Düzeltilebilir (maç + dakika + rol): %{100 * D['fixable_share']:.0f}; isabet ve savunma şans / geri dönüş, düzeltme yok.", "",
              "| oyuncu | asıl neden | maç | dakika | rol | isabet | savunma |", "|---|---|---|---|---|---|---|"]
        L += [f"| {r['player']} | {r['main']} | " + " | ".join(f"{r['eff'][c]:+.1f}" for c in SHARE_ORDER) + " |" for r in D["top"][:10]]
    L += ["", "## Örüntüler", "- En büyük 30 hatanın nedeni: " + ", ".join(f"{k} {v}" for k, v in P["why"].items()),
          "- Beklenirken hiç oynamayan: " + (", ".join(P["zero_games"]) or "yok"), "- Beklenmezken oynayan: " + (", ".join(P["unexpected"]) or "yok")]
    L += [f"- {g} ({m['n']} oyuncu): maç {m['g_mae']} ({m['g_bias']:+}) · sayı {m['mae']['pts']} ({m['bias']['pts']:+})" for g, m in P["groups"].items() if m["n"]]
    L += ["", "## Bariz, düzeltilebilir görünenler"] + ([f"- {x}" for x in res["flags"]] or ["- Eşiği aşan sistematik hata yok."])
    if res["matchups"]["detail"]:
        L += ["", "## Eşleşmeler (beklenen / gerçekleşen kategori skoru)"] + [f"- {d['a']} – {d['b']}: {d['proj'][0]}–{d['proj'][1]} / {d['real'][0]}–{d['real'][1]}" + (f" · tutmayan: {', '.join(d['miss'])}" if d["miss"] else "") for d in res["matchups"]["detail"]]
    return "\n".join(L) + "\n"


def write(res):
    os.makedirs(REP, exist_ok=True)
    json.dump(res, open(os.path.join(REP, f"W{res['week']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(REP, f"W{res['week']}.md"), "w", encoding="utf-8").write(md(res))


def auto():
    """Biten (hafta dosyası `final` ya da bitişinden 1 gün geçmiş) ve raporu olmayan haftalar."""
    if not os.path.isdir(PJ.HIST):
        return
    today = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=10)).date()
    for f in sorted(os.listdir(PJ.HIST)):
        n = int(f[1:-5])
        wf = week_file(n)
        if not wf or os.path.exists(os.path.join(REP, f"W{n}.json")):
            continue
        if wf.get("final") or today > dt.date.fromisoformat(wf["end"]) + dt.timedelta(days=1):
            res = evaluate(n)
            if res:
                write(res)
                print(f"proj_eval: Hafta {n} ölçüldü → reports/proj_eval/W{n}.md")


def backtest():
    """Her sürüm, her geçmiş hafta: o haftanın ilk gününe kadarki maçlarla (sakatlık / Claude ayarı yok) projeksiyon → gerçekleşen."""
    cfg = PJ.load(PJ.CFG, {})
    ws = sorted(int(f[1:-5]) for f in os.listdir(WEEKS) if f.startswith("W") and f.endswith(".json"))
    out = {}
    today = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=10)).date()
    for n in ws:
        wf = week_file(n)
        a, e = dt.date.fromisoformat(wf["start"]), dt.date.fromisoformat(wf["end"])
        if n < 2 or e >= today:
            continue
        act = actual(a, e)
        lu = {t: [s["player"] for s in sl if s.get("starter")] for t, sl in (wf.get("lineups") or {}).items()}
        uni = sorted({p for sl in lu.values() for p in sl})
        sch = (PJ.load(os.path.join(LEAGUE, "schedule.json"), {}).get("weeks") or {}).get(str(n), {}).get("matchups") or []
        for v in cfg["versions"]:
            P = PJ.project(a, v, asof=True)
            pred = {p: {"g": x["cur"]["g"], "tot": x["cur"]["tot"]} for p, x in P["players"].items()}
            m = measure(pred, act, uni)
            # sakatlığı bilmediği için maç sayısı hatası sürümden bağımsız büyüktür; oran kalitesi = oynanan maç başına hata
            hit, tot, _ = matchups(lu, pred, lu, act, sch)
            out.setdefault(v, {})[n] = {**m, "hit": hit, "hn": tot}
    L = ["# Projeksiyon sürümleri: geriye dönük ölçüm", "",
         "Her hafta, o haftanın ilk gününe kadarki maçlarla hesaplanan projeksiyon (o günkü sakatlık raporu ve Claude ayarı saklı değil: yalnız formül).",
         "Evren: o hafta ligde ilk 10'da olan oyuncular. Hata = oyuncu başına ortalama mutlak hata.", ""]
    ks = ["pts", "reb", "ast", "tpm", "stl", "blk", "tov"]
    L += ["## Haftalık toplam hatası", "| sürüm | hafta | maç | " + " | ".join(k.upper() for k in ks) + " | kategori kazananı |", "|---|---|---|" + "---|" * (len(ks) + 1)]
    for v, d in out.items():
        for n, m in d.items():
            L.append(f"| {v} | {n} | {m['g_mae']} | " + " | ".join(str(m["mae"][k]) for k in ks) + f" | {m['hit']}/{m['hn']} |")
    L += ["", "## Oynanan maç başına hata (oran ve dakika kalitesi; yön parantezde)", "| sürüm | " + " | ".join(k.upper() for k in ks) + " | kategori kazananı |", "|---|" + "---|" * (len(ks) + 1)]
    summ = {}
    for v, d in out.items():
        avg = {k: statistics.mean(m["pg_mae"][k] for m in d.values()) for k in ks}
        bias = {k: statistics.mean(m["pg_bias"][k] for m in d.values()) for k in ks}
        hit, hn = sum(m["hit"] for m in d.values()), sum(m["hn"] for m in d.values())
        summ[v] = {"pg_mae": {k: round(avg[k], 3) for k in ks}, "hit": hit, "hn": hn}
        L.append(f"| {v} | " + " | ".join(f"{avg[k]:.2f} ({bias[k]:+.2f})" for k in ks) + f" | {hit}/{hn} |")
    act_v = cfg.get("active")
    os.makedirs(REP, exist_ok=True)
    open(os.path.join(REP, "backtest.md"), "w", encoding="utf-8").write("\n".join(L) + f"\n\nEtkin sürüm: **{act_v}**. Ölçüm: {dt.date.today().isoformat()}.\n")
    json.dump({"at": dt.date.today().isoformat(), "active": act_v, "summary": summ, "weeks": out}, open(os.path.join(REP, "backtest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(L[5:]))
    return summ


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--week", type=int); ap.add_argument("--backtest", action="store_true")
    a = ap.parse_args()
    if a.backtest:
        backtest()
    elif a.week:
        r = evaluate(a.week)
        if r:
            write(r); print(md(r))
        else:
            print("bu hafta için saklı projeksiyon ya da hafta dosyası yok")
    else:
        auto()
