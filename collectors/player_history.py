"""Oyuncu dosyasının geçmiş kısmı (Serhat 5 Kas: "bir oyuncuya dair daha sonra işimize yarayabilecek her şey dosyada olmalı;
geleceği tahmin etmek için geçmişte ne olduğunu kapsamlı tutmalıyız"). Yapay zekâsız, tamamen veriden.

"tiers": {sezon: {"Top 10": değer, …, "Top 160": değer}}: roles / with_without'taki "value" (9 kategori z toplamı, maç başı) hangi
kademeye denk gelir (o sezonun havuzunda o sıradaki oyuncunun değeri).
Girdi: data/nba/<sezon>/box.jsonl (geçen sezon: collectors/history.py ile bir kez; bu sezon: hat), career.json, career_ranks.json,
takes arşivi (Claude'un eski görüşleri). Çıktı: data/nba/player_history.json = {"updated", "players": {isim: {
  "career":   [[sezon, maç, dk, sıra]]                       # 4 sezon (career.json; sıra box'ı olan sezonda box'tan, yoksa career_ranks)
  "seasons":  {"2024-25": S, "2025-26": S, "2026-27": S}     # maç maç veriden (box'ı olan sezonlar); S aşağıda
  "views":    [[tarih, tier, ros, role, upside_p, o günkü sıra]]   # Claude'un görüş geçmişi (takes/), en çok 12
  "views_now": bugünkü sezon sırası (görüşlerle karşılaştırmak için)
}}}
S = {
  "gp", "gs", "team_games", "min", "teams": [[takım, ilk, son]],
  "rank": 9 kategori maç başı sıra (o sezonun box'ından; geçen sezon 20+ maç, bu sezon 3+ maç oynayanlar arasında), "of",
  "line": maç başı {pts reb ast stl blk tpm tov fg ft fga fta usage36},
  "halves": {"h1": line, "h2": line}                         # sezonun ilk / ikinci yarısı: neyin döndüğü, neyin kaldığı
  "roles": {"starter": {gp, min, value}, "bench": {...}, "30+": ..., "24-30": ..., "<24": ...}   # role göre değer
  "role_changes": [[tarih, "bench→starter" / "min 22→31", son 5 maç dk]]   # 5 maçlık ortalamada 6+ dk ya da 3+ maç süren ilk 5 değişimi
  "absences": [{"from", "to", "games", "reason", "return": [ilk 3 maç dk], "before": önceki 10 maç dk, "back_full": kaç maçta 90%'a döndü}]
  "rest": {"b2b_second": n, "sat": n}                         # arka arkaya ikinci gün: kaç kez, kaçında oynamadı (sakatlık dışı)
  "blowouts": {"n", "min_blow", "min_close"}
  "cats": {k: [ortalama, sd, cv]}  + "zero": {"stl": oran, "blk": oran, "tpm": oran}   # kategori oynaklığı (maçtan maça)
  "with_without": [{"mate", "games_without", "min": [var, yok], "usage36": [..], "pts": [..], "ast": [..], "reb": [..]}]   # en etkili 5
  "months": {"2026-01": {gp, min, pts, fg, fga, ft, tp, tpa, tpm, ast, reb, stl, blk, tov, value}}   # OD2: ay ay (3+ maçlık aylar)
  "late": {"from": ilk ay, "gp", "line", "value", "value_before", "fg": [önce, son 3 ay], "ft", "min", "tp"}   # OD2: son 3 ayın seviyesi
  "fouls": {"pf", "pf36", "fouled_out", "limited"}           # OD6: faul sorunu (limited = 5+ faul ve dk ortalamanın 6+ altında)
  "zones": {"rim": [isabet, deneme, maç başı], "mid": [..], "three": [..], "rim_share", "rim_pct", "mid_pct", "games"}   # OD1 (bu sezon, ESPN pbp)
  line'da ayrıca: tpa, tp (3P%), tpa_share (şutların üçlük payı), pf
}
Üst düzey (oyuncu): "age", "born", "exp" (OD7, ESPN kadro), "punt" (OD8, bu sezon kurgu değeri), "market" (OD9).
  python collectors/player_history.py                 # hepsini üretir
  python collectors/player_history.py --show "Name"   # tek oyuncunun dosyası"""
import collections, datetime as dt, json, os, statistics as stt, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from core import cat_z  # noqa: E402
from seasons import NBA, NBA_SEASON, SEASON  # noqa: E402

OUT = os.path.join(NBA, "player_history.json")
CATS = ["pts", "reb", "ast", "stl", "blk", "tpm", "tov"]
ROT_MIN, BLOW, MIN_GP = 24.0, 20, {"prev": 20, "cur": 3}


def load(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return d


def box(season):
    p = os.path.join(NBA, season, "box.jsonl")
    if not os.path.exists(p):
        return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def played(r):
    return r.get("played") and (r.get("min") or 0) > 0


def r1(x, n=1):
    return round(x, n) if x is not None else None


def line(xs):
    if not xs:
        return None
    n = len(xs)
    s = {k: sum((x.get(k) or 0) for x in xs) for k in CATS + ["min", "fgm", "fga", "ftm", "fta", "pf"]}
    out = {k: r1(s[k] / n) for k in CATS + ["min", "fga", "fta", "pf"]}
    out["fg"] = r1(s["fgm"] / s["fga"], 3) if s["fga"] else None
    out["ft"] = r1(s["ftm"] / s["fta"], 3) if s["fta"] else None
    t = [x for x in xs if "tpa" in x]          # OD1: 3PA (bu sezonun eski satırlarında yok; olan satırlardan)
    if t and len(t) * 2 >= n:
        a, m = sum(x["tpa"] or 0 for x in t), sum(x.get("tpm") or 0 for x in t)
        out["tpa"] = r1(a / len(t))
        out["tp"] = r1(m / a, 3) if a else None
        fa = sum(x.get("fga") or 0 for x in t)
        out["tpa_share"] = r1(a / fa, 2) if fa else None      # şutlarının ne kadarı üçlük (FG% bununla birlikte okunur)
    out["usage36"] = r1((s["fga"] + .44 * s["fta"] + s["tov"]) / s["min"] * 36) if s["min"] else None
    return out


def val(xs):
    """9 kategori maç başı değer (core.cat_z; site ile aynı ölçek)."""
    if not xs:
        return None
    n = len(xs)
    a = {k: sum((x.get(k) or 0) for x in xs) / n for k in CATS + ["fgm", "fga", "ftm", "fta"]}
    return round(sum(cat_z(a).values()), 2)


def zones(xs):
    """OD1: şut bölgeleri (ESPN play-by-play; satırda "zones" varsa): {"rim": [isabet, deneme, maç başı deneme], ...}."""
    z = [x["zones"] for x in xs if x.get("zones")]
    if len(z) < 3:
        return None
    out = {}
    for k in ("rim", "mid", "three"):
        m, a = sum(q[k][0] for q in z), sum(q[k][1] for q in z)
        out[k] = [m, a, r1(a / len(z))]
    tot = sum(v[1] for v in out.values())
    out["games"] = len(z)
    out["rim_share"] = r1(out["rim"][1] / tot, 2) if tot else None
    out["rim_pct"] = r1(out["rim"][0] / out["rim"][1], 3) if out["rim"][1] else None
    out["mid_pct"] = r1(out["mid"][0] / out["mid"][1], 3) if out["mid"][1] else None
    return out


def extras(xs, mpg):
    """OD2 / OD6 / OD1 (6 Kas, podcast karşılaştırması): ay ay seyir, son 3 ayın seviyesi, faul, şut bölgeleri."""
    e = {}
    mon = {}
    for m in sorted({x["date"][:7] for x in xs}):
        ys = [x for x in xs if x["date"][:7] == m]
        if len(ys) < 3:
            continue
        L = line(ys)
        mon[m] = {"gp": len(ys), "min": L["min"], "pts": L["pts"], "fg": L["fg"], "fga": L["fga"], "ft": L["ft"],
                  **({"tp": L["tp"], "tpa": L["tpa"]} if "tpa" in L else {}), "tpm": L["tpm"], "ast": L["ast"], "reb": L["reb"],
                  "stl": L["stl"], "blk": L["blk"], "tov": L["tov"], "value": val(ys)}
    if len(mon) >= 2:
        e["months"] = mon
    ms = sorted({x["date"][:7] for x in xs})
    if len(ms) >= 5:
        # OD2 kuralı: "dönüş" kariyer ortalamasına değil son 3 ayın seviyesine göre tartılır (Gillespie: FG Şub–Nis'te düştü)
        late = [x for x in xs if x["date"][:7] in ms[-3:]]
        early = [x for x in xs if x["date"][:7] not in ms[-3:]]
        if len(late) >= 10 and len(early) >= 10:
            Ll, Le = line(late), line(early)
            e["late"] = {"from": ms[-3], "gp": len(late), "line": Ll, "value": val(late), "value_before": val(early),
                         "fg": [Le["fg"], Ll["fg"]], "ft": [Le["ft"], Ll["ft"]], "min": [Le["min"], Ll["min"]],
                         **({"tp": [Le.get("tp"), Ll.get("tp")]} if "tp" in Ll else {})}
    # OD6: faul — 36 dk'da faul, 6 faulla atılma, faul sorunuyla kısalan maç (5+ faul ve dk ortalamanın 6+ altında)
    pf = [x.get("pf") or 0 for x in xs]
    mins = sum(x["min"] for x in xs)
    if xs and mins:
        e["fouls"] = {"pf": r1(sum(pf) / len(xs)), "pf36": r1(sum(pf) / mins * 36), "fouled_out": sum(1 for v in pf if v >= 6),
                      "limited": sum(1 for x in xs if (x.get("pf") or 0) >= 5 and x["min"] <= (mpg or 0) - 6)}
    z = zones(xs)
    if z:
        e["zones"] = z
    return e


def season_profile(R, min_gp):
    """Bir sezonun maç maç satırlarından her oyuncunun S kaydı."""
    R = sorted(R, key=lambda r: (r["date"], r["gid"]))
    pts = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in R:
        pts[r["gid"]][r["team"]] += r.get("pts") or 0
    margin = {(g, t): v[t] - sum(x for k, x in v.items() if k != t) for g, v in pts.items() for t in v}
    tgames = collections.defaultdict(list)       # team → [(date, gid)] sıralı
    seen_g = set()
    for r in R:
        if (r["team"], r["gid"]) not in seen_g:
            seen_g.add((r["team"], r["gid"]))
            tgames[r["team"]].append((r["date"], r["gid"]))
    tdates = {t: {d for d, _ in v} for t, v in tgames.items()}
    rows_of = collections.defaultdict(list)
    for r in R:
        rows_of[r["name"]].append(r)
    play_of = {n: [r for r in v if played(r)] for n, v in rows_of.items()}
    # takımın rotasyon oyuncuları (24+ dk, 5+ maç): with/without için
    rot = collections.defaultdict(list)
    for n, xs in play_of.items():
        for t in {x["team"] for x in xs}:
            ys = [x for x in xs if x["team"] == t]
            if len(ys) >= 5 and sum(x["min"] for x in ys) / len(ys) >= ROT_MIN:
                rot[t].append((n, {x["gid"] for x in ys}))
    # sıra: maç başı değer, en az min_gp maç
    V = {n: val(xs) for n, xs in play_of.items() if len(xs) >= min_gp}
    order = sorted(V, key=lambda n: -V[n])
    RANK = {n: i + 1 for i, n in enumerate(order)}
    out = {"_tiers": {f"Top {k}": V[order[k - 1]] for k in (10, 20, 35, 60, 100, 150) if len(order) >= k}}   # v11 kademeleri (8 Kas)
    for n, xs in play_of.items():
        if len(xs) < 2:
            continue
        allr = rows_of[n]
        teams = []
        for x in allr:
            if teams and teams[-1][0] == x["team"]:
                teams[-1][2] = x["date"]
            else:
                teams.append([x["team"], x["date"], x["date"]])
        # takım maçları (oyuncu o takımdayken): ilk görünüşten son görünüşe
        tg = []
        for t, a, b in teams:
            tg += [(d, g, t) for d, g in tgames[t] if a <= d <= b]
        tg.sort()
        pg = {x["gid"] for x in xs}
        rowg = {x["gid"]: x for x in allr}
        S = {"gp": len(xs), "gs": sum(1 for x in xs if x.get("starter")), "team_games": len(tg), "min": r1(sum(x["min"] for x in xs) / len(xs)),
             "teams": teams, "rank": RANK.get(n), "of": len(RANK), "line": line(xs)}
        h = len(xs) // 2
        if len(xs) >= 20:
            S["halves"] = {"h1": line(xs[:h]), "h2": line(xs[h:])}
        roles = {}
        for k, f in (("starter", lambda x: x.get("starter")), ("bench", lambda x: not x.get("starter")),
                     ("30+", lambda x: x["min"] >= 30), ("24-30", lambda x: 24 <= x["min"] < 30), ("<24", lambda x: x["min"] < 24)):
            ys = [x for x in xs if f(x)]
            if len(ys) >= 3:
                roles[k] = {"gp": len(ys), "min": r1(sum(y["min"] for y in ys) / len(ys)), "value": val(ys)}
        S["roles"] = roles
        # rol değişimleri: ilk 5 / yedek durumu 3+ maç süren değişim; 5 maçlık dk ortalamasında 6+ dk kayma
        ch, st_prev, run = [], None, 0
        for i, x in enumerate(xs):
            s = "starter" if x.get("starter") else "bench"
            if st_prev is None:
                st_prev = s
            if s != st_prev:
                run += 1
                if run >= 3 and xs[i - 2]["date"] not in [c[0] for c in ch]:
                    m5 = r1(sum(y["min"] for y in xs[i - 2:i + 3]) / len(xs[i - 2:i + 3]))
                    ch.append([xs[i - 2]["date"], f"{st_prev}→{s}", m5])
                    st_prev, run = s, 0
            else:
                run = 0
        base = None
        for i in range(5, len(xs) + 1, 5):
            m = sum(y["min"] for y in xs[i - 5:i]) / 5
            if base is not None and abs(m - base) >= 6:
                ch.append([xs[i - 5]["date"], f"min {round(base)}→{round(m)}", r1(m)])
            base = m if base is None or abs(m - base) >= 6 else base
        S["role_changes"] = sorted(ch)[:12]
        S.update(extras(xs, S["min"]))
        # yokluklar: takımın oynadığı, onun oynamadığı arka arkaya maçlar
        ab, cur = [], None
        for d, g, t in tg:
            if g in pg:
                if cur:
                    ab.append(cur); cur = None
                continue
            rr = rowg.get(g)
            why = ((rr or {}).get("dnp") or ("not listed" if rr is None else "DNP")).strip()
            if cur is None:
                cur = {"from": d, "to": d, "games": 0, "reasons": collections.Counter()}
            cur["to"] = d; cur["games"] += 1; cur["reasons"][why] += 1
        if cur:
            ab.append(cur)
        absn = []
        for a in ab:
            reason = a["reasons"].most_common(1)[0][0]
            e = {"from": a["from"], "to": a["to"], "games": a["games"], "reason": reason[:60]}
            before = [x for x in xs if x["date"] < a["from"]][-10:]
            after = [x for x in xs if x["date"] > a["to"]]
            if after:
                e["return"] = [int(x["min"]) for x in after[:3]]
            if len(before) >= 3:
                b = sum(x["min"] for x in before) / len(before)
                e["before"] = r1(b)
                k = next((i + 1 for i, x in enumerate(after[:15]) if x["min"] >= .9 * b), None)
                if after:
                    e["back_full"] = k
            absn.append(e)
        # sakatlık sayılan, 1 maçlık dinlenme / koç kararı değil: 2+ maç ya da sebebi sakatlık olanlar ayrı listede kalsın
        S["absences"] = [e for e in absn if e["games"] >= 2 or not any(w in e["reason"].upper() for w in ("COACH", "REST"))][-15:]
        S["missed"] = sum(e["games"] for e in absn)
        # arka arkaya ikinci gün
        b2, sat = 0, 0
        for i in range(1, len(tg)):
            d0, d1 = dt.date.fromisoformat(tg[i - 1][0]), dt.date.fromisoformat(tg[i][0])
            if (d1 - d0).days == 1:
                b2 += 1
                g = tg[i][1]
                if g not in pg:
                    why = ((rowg.get(g) or {}).get("dnp") or "").upper()
                    if g in rowg and not any(w in why for w in ("INJ", "SPRAIN", "STRAIN", "SORE", "KNEE", "ANKLE", "BACK", "HAMSTRING", "ILLNESS", "FOOT", "HIP", "CALF", "WRIST", "HAND", "SHOULDER", "CONCUSSION", "G LEAGUE", "SUSPEN")):
                        sat += 1
        S["rest"] = {"b2b_second": b2, "sat": sat}
        bl = [x for x in xs if abs(margin.get((x["gid"], x["team"]), 0)) >= BLOW]
        cl = [x for x in xs if x not in bl]
        if bl and cl:
            S["blowouts"] = {"n": len(bl), "min_blow": r1(sum(x["min"] for x in bl) / len(bl)), "min_close": r1(sum(x["min"] for x in cl) / len(cl))}
        if len(xs) >= 8:
            cats = {}
            for k in CATS:
                v = [x.get(k) or 0 for x in xs]
                m, sd = stt.mean(v), stt.pstdev(v)
                cats[k] = [r1(m), r1(sd), r1(sd / m, 2) if m else None]
            S["cats"] = cats
            S["zero"] = {k: r1(sum(1 for x in xs if not x.get(k)) / len(xs), 2) for k in ("stl", "blk", "tpm")}
        ww = []
        for t in {x["team"] for x in xs}:
            mine = [x for x in xs if x["team"] == t]
            for o, og in rot[t]:
                if o == n:
                    continue
                w = [x for x in mine if x["gid"] in og]
                wo = [x for x in mine if x["gid"] not in og]
                if len(w) >= 3 and len(wo) >= 3:
                    lw, lo = line(w), line(wo)
                    ww.append({"mate": o, "team": t, "games_without": len(wo), "min": [lw["min"], lo["min"]], "usage36": [lw["usage36"], lo["usage36"]],
                               "pts": [lw["pts"], lo["pts"]], "ast": [lw["ast"], lo["ast"]], "reb": [lw["reb"], lo["reb"]], "value": [val(w), val(wo)]})
        ww.sort(key=lambda z: -(abs((z["min"][1] or 0) - (z["min"][0] or 0)) + abs((z["usage36"][1] or 0) - (z["usage36"][0] or 0))))
        S["with_without"] = ww[:5]
        out[n] = S
    return out, RANK


def views(cur_rank):
    """Claude'un görüş geçmişi (takes arşivi): tarih, tier, ros, role, upside_p, yazıldığı günkü sıra."""
    d = os.path.join(NBA_SEASON, "takes")
    V = collections.defaultdict(list)
    if not os.path.isdir(d):
        return V
    for f in sorted(os.listdir(d)):
        for l in open(os.path.join(d, f), encoding="utf-8"):
            try:
                t = json.loads(l)
            except ValueError:
                continue
            v = t.get("view") or {}
            if not (t.get("player") and v.get("tier")):
                continue
            V[t["player"]].append([(t.get("at") or t.get("date") or "")[:10], v.get("tier"), v.get("ros"), v.get("role"), v.get("upside_p"), v.get("rank_now")])
    out = {}
    for n, xs in V.items():
        xs.sort(key=lambda z: z[0])
        ded = []
        for x in xs:                       # aynı günün aynı görüşü bir kez
            if ded and ded[-1][0] == x[0] and ded[-1][1:5] == x[1:5]:
                continue
            ded.append(x)
        out[n] = ded[-12:]
    return out


PUNTS = ("pts", "fg", "ft", "tov", "ast", "reb", "tpm")


def punt_values(R, min_gp=3):
    """OD8 (6 Kas): bu sezonun kurgu değeri. 9 kategori z (maç başı) + bir kategori punt edilince sıra.
    {isim: {"z": {kat: z}, "rank9": sıra, "punt": {kat: o kategori yokken sıra}, "best": en çok kazandıran punt}}.
    Görüşü değiştirmez (Underwood AST punt: bağlam)."""
    by = collections.defaultdict(list)
    for r in R:
        if played(r):
            by[r["name"]].append(r)
    Z = {}
    for n, xs in by.items():
        if len(xs) < min_gp:
            continue
        a = {k: sum((x.get(k) or 0) for x in xs) / len(xs) for k in CATS + ["fgm", "fga", "ftm", "fta"]}
        Z[n] = {k: round(v, 2) for k, v in cat_z(a).items()}
    tot = {n: sum(z.values()) for n, z in Z.items()}
    rk = lambda f: {n: i + 1 for i, n in enumerate(sorted(Z, key=lambda n: -f(n)))}
    R9 = rk(lambda n: tot[n])
    RP = {k: rk(lambda n, k=k: tot[n] - Z[n][k]) for k in PUNTS}
    out = {}
    for n in Z:
        pr = {k: RP[k][n] for k in PUNTS}
        b = min(pr, key=pr.get)
        out[n] = {"z": Z[n], "rank9": R9[n], "punt": pr, **({"best": b} if R9[n] - pr[b] >= 15 else {})}
    return out


def market():
    """OD9 (6 Kas): piyasa bağlamı — sezon öncesi sıra (BBM sezon öncesi projeksiyonu, bizim 9 kategori değerimizle sıralı) ve
    ESPN genel lig sahiplik % ile 7 / 14 günlük değişim. Görüşe girmez; takas / satış zamanı için."""
    import csv
    out = collections.defaultdict(dict)
    p = os.path.join(NBA_SEASON, "projections", "bbm_preseason_2026.csv")
    if os.path.exists(p):
        V = {}
        for r in csv.DictReader(open(p, encoding="utf-8")):
            try:
                f = {k: float(r[k]) for k in ("pts", "tpm", "reb", "ast", "stl", "blk", "fgp", "fga", "ftp", "fta", "tov")}
            except (KeyError, ValueError):
                continue
            a = {**{k: f[k] for k in ("pts", "tpm", "reb", "ast", "stl", "blk", "tov")}, "fga": f["fga"], "fgm": f["fga"] * f["fgp"],
                 "fta": f["fta"], "ftm": f["fta"] * f["ftp"]}
            V[r["name"]] = sum(cat_z(a).values())
        for i, n in enumerate(sorted(V, key=lambda n: -V[n])):
            out[n]["preseason_rank"] = i + 1
    H = load(os.path.join(NBA_SEASON, "raw", "espn_ownership_hist.json"), {}) or {}
    ds = sorted(H)
    if ds:
        now = H[ds[-1]]
        ago = lambda k: H[max([d for d in ds if d <= (dt.date.fromisoformat(ds[-1]) - dt.timedelta(days=k)).isoformat()] or [ds[0]])]
        a7, a14 = ago(7), ago(14)
        for n, v in now.items():
            out[n]["own"] = v
            if n in a7:
                out[n]["own_7d"] = round(v - a7[n], 1)
            if n in a14:
                out[n]["own_14d"] = round(v - a14[n], 1)
    return dict(out)


def build():
    CAR = load(os.path.join(NBA, "career.json"), {}) or {}
    CR = load(os.path.join(NBA, "career_ranks.json"), {}) or {}
    ss = lambda k: f"{int(SEASON[:4]) - k}-{str(int(SEASON[:4]) - k + 1)[2:]}"
    OLD = {}
    for k in (2, 1):                      # iki biten sezon (box varsa): 2024-25, 2025-26
        R = box(ss(k))
        if R:
            OLD[ss(k)] = season_profile(R, MIN_GP["prev"])[0]
    C, RC = season_profile(box(SEASON), MIN_GP["cur"])
    TIERS = {k: X.pop("_tiers") for k, X in list(OLD.items()) + [(SEASON, C)]}
    V = views(RC)
    names = set(C) | set(V) | set(CAR) | {n for X in OLD.values() for n in X}
    ROS = load(os.path.join(NBA_SEASON, "raw", "espn_rosters.json"), {}) or {}
    PUNT = punt_values(box(SEASON))
    MK = market()
    out = {}
    for n in sorted(names):
        e = {}
        r_ = ROS.get(n) or {}
        for k in ("age", "born", "exp"):            # OD7
            if r_.get(k) is not None:
                e[k] = r_[k]
        if n in PUNT:
            e["punt"] = PUNT[n]
        if n in MK:
            e["market"] = MK[n]
        c, r = CAR.get(n) or {}, CR.get(n) or {}
        # 6 Kas (sıra kaynağı tek): box'ı olan sezonda sıra box'tan (bu sezonla aynı yöntem); yoksa BBM (career_ranks)
        boxr = lambda s_: ((OLD.get(s_) or {}).get(n) or {}).get("rank")
        car = [[f"{int(y) - 1}-{y[2:]}", int(v.get("g") or 0), r1(v.get("min") or 0),
                boxr(f"{int(y) - 1}-{y[2:]}") or (r.get(y) or {}).get("rank")]
               for y, v in sorted(c.items(), reverse=True) if v.get("g")]
        if car:
            e["career"] = car
        s = {k: X[n] for k, X in OLD.items() if n in X}
        if n in C:
            s[SEASON] = C[n]
        if s:
            e["seasons"] = s
        if n in V:
            e["views"] = V[n]
            e["views_now"] = RC.get(n)
        if e:
            out[n] = e
    return out, TIERS, sum(len(X) for X in OLD.values()), len(C)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--show":   # noqa
        H = (load(OUT, {}) or {}).get("players") or {}
        print(json.dumps(H.get(sys.argv[2]), ensure_ascii=False, indent=1))
        return
    H, T, a, b = build()
    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "tiers": T, "players": H},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"player_history: {len(H)} oyuncu (biten sezonlar maç maç {a} oyuncu-sezon, bu sezon {b})")


if __name__ == "__main__":
    main()
