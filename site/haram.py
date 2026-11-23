"""Lig istatistikleri: haram kontrol (herkesle eşleşseydin), şans endeksi, kategori sıraları, güç sıralaması, rekorlar.

Girdi: haftalık takım toplamları (data/league/<sezon>/sources/<kaynak>/weeks/W<n>.json; Yahoo gelene kadar site/mock/weeks/):
  {"week": 1, "start": "2026-10-20", "end": "2026-10-25", "final": true,
   "teams": {"Takım": {"gp": 34, "pts": .., "reb": .., "ast": .., "stl": .., "blk": .., "tpm": ..,
                       "fgm": .., "fga": .., "ftm": .., "fta": .., "tov": ..}},
   "matchups": [["Takım A", "Takım B"], ...]}
Bu modül kimsenin stratejisini bilmez; 14 takıma eşit davranır.
"""

CATS = [  # Yahoo sırası. (anahtar, Türkçe ad, kısa ad, yön: +1 büyük iyi, -1 küçük iyi)
    ("fg", "FG%", "FG%", 1), ("ft", "FT%", "FT%", 1), ("tpm", "Üçlük", "3PT", 1),
    ("pts", "Sayı", "PTS", 1), ("reb", "Ribaund", "REB", 1), ("ast", "Asist", "AST", 1),
    ("stl", "Top çalma", "ST", 1), ("blk", "Blok", "BLK", 1), ("tov", "Top kaybı", "TO", -1),
]


def val(t, c):
    if c in ("fg", "ft") and c in t and f"{c}a" not in t:      # ekran görüntüsü kaynağı: yüzde hazır
        return round(float(t[c]), 3)
    if c == "fg":
        return round(t["fgm"] / t["fga"], 3) if t.get("fga") else 0.0
    if c == "ft":
        return round(t["ftm"] / t["fta"], 3) if t.get("fta") else 0.0
    return t.get(c, 0)


def xval(t, c):
    """K602 (Yahoo W5: Y. Bloods FT% .7534 vs Underwood .7529 → Yahoo gave Y. Bloods the category): decided on the exact percentage."""
    if c == "fg" and t.get("fga"):
        return t["fgm"] / t["fga"]
    if c == "ft" and t.get("fta"):
        return t["ftm"] / t["fta"]
    return val(t, c)


def compare(a, b):
    """a'nın b'ye karşı kategori skoru (kazandı, kaybetti, berabere)."""
    w = l = d = 0
    for c, _, _, sign in CATS:
        x, y = xval(a, c), xval(b, c)
        if x == y:
            d += 1
        elif (x > y) == (sign > 0):
            w += 1
        else:
            l += 1
    return w, l, d


def cat_outcomes(a, b):
    """Kategori sırasıyla (CATS) her biri için 'G' kazandı / 'M' kaybetti / 'B' eşit."""
    out = ""
    for c, _, _, sign in CATS:
        x, y = xval(a, c), xval(b, c)
        out += "B" if x == y else ("G" if (x > y) == (sign > 0) else "M")
    return out


def result(w, l):
    return "G" if w > l else ("M" if w < l else "B")       # galibiyet / mağlubiyet / beraberlik


def week_table(wk):
    teams = wk["teams"]
    names = sorted(teams)
    opp = {}
    for a, b in wk.get("matchups", []):
        opp[a], opp[b] = b, a
    rows = []
    for n in names:
        ap = dict(w=0, l=0, t=0, cw=0, cl=0, ct=0)
        vs = {}
        for m in names:
            if m == n:
                continue
            w, l, d = compare(teams[n], teams[m])
            vs[m] = [w, l, d, cat_outcomes(teams[n], teams[m])]
            ap["cw"] += w; ap["cl"] += l; ap["ct"] += d
            ap[{"G": "w", "M": "l", "B": "t"}[result(w, l)]] += 1
        catwins = {c: sum(1 for m in names if m != n and cat_outcomes(teams[n], teams[m])[i] == "G")
                   for i, (c, *_) in enumerate(CATS)}
        games = ap["w"] + ap["l"] + ap["t"]
        ap["avg"] = [round(ap["cw"] / max(1, len(names) - 1), 1), round(ap["cl"] / max(1, len(names) - 1), 1)]
        ap["catwins"] = catwins
        ap["pct"] = round((ap["w"] + 0.5 * ap["t"]) / games, 3) if games else 0
        actual = None
        if n in opp:
            w, l, d = compare(teams[n], teams[opp[n]])
            yr = (wk.get("yahoo_result") or {}).get(n)
            if yr and [w, l, d] != yr:   # F209 / K602: Yahoo's own score wins (its stat corrections; our ESPN totals can differ by one)
                w, l, d = yr
            actual = {"opp": opp[n], "res": result(w, l), "score": f"{w}-{l}-{d}", **({"yahoo": True} if yr else {})}
        rows.append({"team": n, "gp": teams[n].get("gp", 0), "vs": vs,
                     "vals": {c: val(teams[n], c) for c, *_ in CATS}, "ap": ap, "actual": actual})
    _ranks(rows)
    # şans etiketi: gerçek sonuç ile o haftaki gücü (haram kontrol) çelişiyorsa
    for r in rows:
        a, pct = r["actual"], r["ap"]["pct"]
        r["luck"] = ("şanslı" if a and a["res"] == "G" and pct < 0.4 else
                     "şanssız" if a and a["res"] == "M" and pct > 0.6 else "")
    rows.sort(key=lambda r: (-r["ap"]["pct"], -r["ap"]["cw"]))
    return rows


def _ranks(rows):
    for c, _, _, sign in CATS:
        order = sorted(rows, key=lambda r: -sign * r["vals"][c])
        for r in rows:
            # eşitlerde aynı sıra
            r.setdefault("ranks", {})[c] = 1 + sum(1 for o in order if sign * o["vals"][c] > sign * r["vals"][c])


def season(weeks):
    """Sadece kesinleşmiş haftalar."""
    fin = [w for w in weeks if w.get("final")]
    if not fin:
        return None
    tables = [(w, week_table(w)) for w in fin]
    names = sorted(fin[-1]["teams"])
    tot = {n: {"gp": 0, "pts": 0, "reb": 0, "ast": 0, "stl": 0, "blk": 0, "tpm": 0, "fgm": 0, "fga": 0, "ftm": 0, "fta": 0, "tov": 0}
           for n in names}
    S = {n: dict(team=n, rw=0, rl=0, rt=0, w=0, l=0, t=0, cw=0, cl=0, ct=0, exp=0.0, recent=[],
                 pw=0, pl=0, pt=0, pexp=0.0) for n in names}
    for wk, rows in tables:
        for r in rows:
            n = r["team"]
            if n not in S:
                continue
            s = S[n]
            for k in ("w", "l", "t", "cw", "cl", "ct"):
                s[k] += r["ap"][k]
            s["exp"] += r["ap"]["pct"]
            s["recent"].append(r["ap"]["pct"])
            if r["actual"]:
                s[{"G": "rw", "M": "rl", "B": "rt"}[r["actual"]["res"]]] += 1
                aw, al, ad = map(int, r["actual"]["score"].split("-"))
                s["pw"] += aw; s["pl"] += al; s["pt"] += ad
            k_opp = max(1, len(rows) - 1)
            s["pexp"] += (r["ap"]["cw"] + 0.5 * r["ap"]["ct"]) / k_opp   # rastgele bir rakibe karşı beklenen kategori puanı
            for k in tot[n]:
                tot[n][k] += wk["teams"][n].get(k, 0)
    out = []
    for n, s in S.items():
        games = s["w"] + s["l"] + s["t"]
        s["pct"] = round((s["w"] + 0.5 * s["t"]) / games, 3) if games else 0
        s["luck"] = round(s["rw"] + 0.5 * s["rt"] - s["exp"], 1)   # + şanslı: fikstür kazandırdı
        s["exp"] = round(s["exp"], 1)
        s["pts"] = s["pw"] + 0.5 * s["pt"]                        # gerçek puan: kazanılan kategori (beraberlik yarım)
        s["pexp"] = round(s["pexp"], 1)
        s["pdiff"] = round(s["pts"] - s["pexp"], 1)               # + : fikstür puan kazandırdı
        last = s.pop("recent")[-3:]
        s["power"] = round(sum(last) / len(last), 3) if last else 0
        s["vals"] = {c: val(tot[n], c) for c, *_ in CATS}
        s["gp"] = tot[n]["gp"]
        out.append(s)
    _ranks(out)
    by_power = sorted(out, key=lambda s: (-s["power"], -s["pct"]))
    for i, s in enumerate(by_power, 1):
        s["power_rank"] = i
    out.sort(key=lambda s: (-s["pts"], -s["pexp"]))
    return {"through": fin[-1]["week"], "rows": out}


def records(weeks):
    fin = [w for w in weeks if w.get("final")]
    recs = []
    for c, name, short, sign in CATS:
        best = None
        for wk in fin:
            for n, t in wk["teams"].items():
                v = val(t, c)
                if best is None or sign * v > sign * best[0]:
                    best = (v, n, wk["week"])
        if best:
            recs.append({"title": f"En iyi {name}", "team": best[1], "week": best[2], "value": best[0], "cat": c})
    luckiest = unluckiest = None
    for wk in fin:
        for r in week_table(wk):
            a = r["actual"]
            if not a:
                continue
            if a["res"] == "G" and (luckiest is None or r["ap"]["pct"] < luckiest[0]):
                luckiest = (r["ap"]["pct"], r["team"], wk["week"], a)
            if a["res"] == "M" and (unluckiest is None or r["ap"]["pct"] > unluckiest[0]):
                unluckiest = (r["ap"]["pct"], r["team"], wk["week"], a)
    if luckiest:
        p, n, w, a = luckiest
        recs.append({"title": "En şanslı galibiyet", "team": n, "week": w,
                     "value": f"{a['opp']} karşısında {a['score']} kazandı; o haftaki haram kontrol kazanma oranı %{round(p * 100)}"})
    if unluckiest:
        p, n, w, a = unluckiest
        recs.append({"title": "En şanssız mağlubiyet", "team": n, "week": w,
                     "value": f"{a['opp']} karşısında {a['score']} kaybetti; o haftaki haram kontrol kazanma oranı %{round(p * 100)}"})
    return recs
