"""OD4 / OD5 (Serhat 6 Kas, podcast karşılaştırması: "takım seviyesinde bakmıyoruz"): takım dosyası + takvim kalıbı.
Yapay zekâsız, tamamen veriden. Claude'un takım notları ayrı dosyada (team_notes.json, yorum görevi yazar) ve buraya karışmaz.

Çıktı: data/nba/<sezon>/team_context.json = {"updated", "teams": {TAKIM: {
  "gp", "w", "l", "margin"                              # kayıt, ortalama sayı farkı
  "poss": maç başı tahmini top (FGA + .44 FTA + TOV; hücum ribaundu verisi yok → tempo karşılaştırması için yeter)
  "tpa_rate": şutların üçlük payı, "tov": maç başı top kaybı, "ast_rate": isabetlerin asistli payı
  "usage": [[oyuncu, maç, dk, usage36, kullanım payı, asist payı]]   # kullanım sırası (1. / 2. / 3. opsiyon), ilk 9
  "starters": [[oyuncu, ilk 5 maç]]  "lineups": farklı ilk 5 sayısı
  "rotation": son 5 maçta 15+ dk oynayan oyuncu sayısı, "bench_min": yedeklerin dakika payı
  "blowouts": {"n", "share"}                           # 20+ farklı maç
  "dnp_cd": [[oyuncu, n]]                              # koç kararıyla oynamama (rotasyon dışı)
  "rest": [[oyuncu, sezon, B2B'de dinlendiği maç]]      # sakatlık dışı oturma (bu sezon + geçen sezon, şimdiki kadro)
  "rest_boost": [[yıldız, faydalanan, dk var, dk yok, maç]]   # yıldız dinlenince / yokken kimin dakikası artıyor (iki sezon)
  "returns": [[oyuncu, durum, dönüş tarihi, mevki]]   # ESPN sakatlık listesi (yakın dönüş başta)
  "next14": {"games": n, "dates": [..], "b2b": [[gün1, gün2]]}   # OD5: önümüzdeki 14 gün
}}}
  python collectors/team_context.py [--show TEAM]"""
import collections, datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import BOX, NBA_SEASON, PREV_NBA, RAW  # noqa: E402

OUT = os.path.join(NBA_SEASON, "team_context.json")
STAR_MIN = 28.0          # rest_boost: "yıldız" = takımda 28+ dk oynayan
INJ_WORDS = ("INJ", "SPRAIN", "STRAIN", "SORE", "KNEE", "ANKLE", "BACK", "HAMSTRING", "ILLNESS", "FOOT", "HIP", "CALF", "WRIST",
             "HAND", "SHOULDER", "CONCUSSION", "G LEAGUE", "SUSPEN", "SURGERY", "FRACTURE", "TOE", "GROIN", "ACHILLES", "THUMB", "FINGER", "ELBOW", "NECK")


def load(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return d


def rows(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []


def played(r):
    return r.get("played") and (r.get("min") or 0) > 0


def r1(x, n=1):
    return round(x, n) if x is not None else None


def is_rest(r):
    why = (r.get("dnp") or "").upper()
    return not played(r) and why and not any(w in why for w in INJ_WORDS)


def rest_patterns(R, roster_team, season):
    """B2B ikinci gününde sakatlık dışı oturan 20+ dk oyuncular ve yıldız yokken dakikası artanlar (şimdiki kadroya göre)."""
    games = collections.defaultdict(dict)
    by_g = collections.defaultdict(list)
    for r in R:
        games[r["team"]][r["gid"]] = r["date"]
        by_g[(r["team"], r["gid"])].append(r)
    mins = collections.defaultdict(list)
    for r in R:
        if played(r):
            mins[(r["team"], r["name"])].append(r["min"])
    mpg = {k: sum(v) / len(v) for k, v in mins.items() if len(v) >= 10}
    rest, boost = collections.defaultdict(list), collections.defaultdict(list)
    for t, gs in games.items():
        order = sorted(gs.items(), key=lambda x: x[1])
        b2b2 = {order[i][0] for i in range(1, len(order)) if (dt.date.fromisoformat(order[i][1]) - dt.date.fromisoformat(order[i - 1][1])).days == 1}
        stars = [n for (tt, n), m in mpg.items() if tt == t and m >= STAR_MIN]
        for n in [n for (tt, n), m in mpg.items() if tt == t and m >= 20]:
            sat = sum(1 for g in b2b2 if any(r["name"] == n and is_rest(r) for r in by_g[(t, g)]))
            if sat and roster_team.get(n) == t:
                rest[t].append([n, season, sat])
        for s in stars:
            span = [gs[g] for g in gs if any(r["name"] == s for r in by_g[(t, g)])]
            a, b = min(span), max(span)
            # takımdayken (ilk–son görünüş) oynamadığı maçlar: sakatlık dahil "yokken" (geçen sezonun box'ında DNP satırı çoğu zaman yok)
            out = {g for g in gs if a <= gs[g] <= b and not any(r["name"] == s and played(r) for r in by_g[(t, g)])}
            if len(out) < 3:
                continue
            for (tt, n), m in mpg.items():
                if tt != t or n == s or roster_team.get(n) != t:
                    continue
                w = [r["min"] for g in gs if g not in out for r in by_g[(t, g)] if r["name"] == n and played(r)]
                wo = [r["min"] for g in out for r in by_g[(t, g)] if r["name"] == n and played(r)]
                if len(w) >= 5 and len(wo) >= 3 and sum(wo) / len(wo) - sum(w) / len(w) >= 4:
                    boost[t].append([s, n, r1(sum(w) / len(w)), r1(sum(wo) / len(wo)), len(wo), season])
    return rest, boost


def schedule14(today):
    cache = load(os.path.join(RAW, "espn_schedule_cache.json"), {}) or {}
    out = collections.defaultdict(list)
    for i in range(0, 15):
        d = today + dt.timedelta(days=i)
        for g in cache.get(d.strftime("%Y%m%d"), []):
            for t in (g.get("home"), g.get("away")):
                if t:
                    out[t].append(d.isoformat())
    res = {}
    for t, ds in out.items():
        ds = sorted(set(ds))
        b2b = [[ds[i - 1], ds[i]] for i in range(1, len(ds)) if (dt.date.fromisoformat(ds[i]) - dt.date.fromisoformat(ds[i - 1])).days == 1]
        res[t] = {"games": len(ds), "dates": ds, "b2b": b2b}
    return res


def build(today=None):
    today = today or dt.date.today()
    R = rows(BOX)
    P = rows(os.path.join(PREV_NBA, "box.jsonl"))
    ros = load(os.path.join(RAW, "espn_rosters.json"), {}) or {}
    roster_team = {n: v.get("team") for n, v in ros.items()}
    for r in sorted(R, key=lambda r: r["date"]):          # ESPN kadrosu yoksa son maçın takımı
        roster_team.setdefault(r["name"], r["team"])
    inj = load(os.path.join(RAW, "espn_injuries.json"), []) or []
    pts = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in R:
        pts[r["gid"]][r["team"]] += r.get("pts") or 0
    margin = {(g, t): v[t] - sum(x for k, x in v.items() if k != t) for g, v in pts.items() for t in v if len(v) == 2}
    T = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in R:
        T[r["team"]][r["gid"]].append(r)
    rest_c, boost_c = rest_patterns(R, roster_team, "26-27")
    rest_p, boost_p = rest_patterns(P, roster_team, "25-26")
    sch = schedule14(today)
    out = {}
    for t, gs in T.items():
        gids = sorted(gs, key=lambda g: gs[g][0]["date"])
        n = len(gids)
        if not n:
            continue
        ms = [margin.get((g, t), 0) for g in gids]
        tot = collections.Counter()
        for g in gids:
            for r in gs[g]:
                if played(r):
                    for k in ("fga", "fta", "tov", "fgm", "ast", "tpa", "min"):
                        tot[k] += r.get(k) or 0
        has_tpa = sum(1 for g in gids for r in gs[g] if "tpa" in r and played(r)) * 2 >= sum(1 for g in gids for r in gs[g] if played(r))
        use_tot = tot["fga"] + .44 * tot["fta"] + tot["tov"]
        pl = collections.defaultdict(list)
        for g in gids:
            for r in gs[g]:
                if played(r):
                    pl[r["name"]].append(r)
        usage = []
        for nm, xs in pl.items():
            if len(xs) < 3 or roster_team.get(nm) != t:
                continue
            u = sum(x["fga"] + .44 * x["fta"] + x["tov"] for x in xs)
            m = sum(x["min"] for x in xs)
            usage.append([nm, len(xs), r1(m / len(xs)), r1(u / m * 36) if m else None, r1(u / use_tot * n / len(xs), 3) if use_tot else None,
                          r1(sum(x["ast"] for x in xs) / max(1, tot["ast"]) * n / len(xs), 3)])
        usage.sort(key=lambda z: -(z[4] or 0))
        st = collections.Counter()
        lu = set()
        for g in gids:
            s5 = tuple(sorted(r["name"] for r in gs[g] if r.get("starter")))
            lu.add(s5)
            st.update(s5)
        last5 = gids[-5:]
        rot = collections.defaultdict(list)
        for g in last5:
            for r in gs[g]:
                if played(r):
                    rot[r["name"]].append(r["min"])
        bench = sum(r["min"] for g in gids for r in gs[g] if played(r) and not r.get("starter"))
        dnpcd = collections.Counter(r["name"] for g in gids for r in gs[g] if not played(r) and "COACH" in (r.get("dnp") or "").upper())
        ret = [[i["name"], i["status"], i.get("return", ""), (ros.get(i["name"]) or {}).get("pos", "")] for i in inj if roster_team.get(i["name"]) == t]
        ret.sort(key=lambda x: x[2] or "9999")
        e = {"gp": n, "w": sum(1 for m in ms if m > 0), "l": sum(1 for m in ms if m < 0), "margin": r1(sum(ms) / n),
             "poss": r1(use_tot / n), "tov": r1(tot["tov"] / n), "ast_rate": r1(tot["ast"] / max(1, tot["fgm"]), 3),
             **({"tpa_rate": r1(tot["tpa"] / max(1, tot["fga"]), 3)} if has_tpa else {}),
             "usage": usage[:9], "starters": [[k, v] for k, v in st.most_common(8)], "lineups": len(lu),
             "rotation": sum(1 for v in rot.values() if sum(v) / len(last5) >= 15), "bench_min": r1(bench / max(1, tot["min"]), 3),
             "blowouts": {"n": sum(1 for m in ms if abs(m) >= 20), "share": r1(sum(1 for m in ms if abs(m) >= 20) / n, 2)},
             "dnp_cd": [[k, v] for k, v in dnpcd.most_common(6)],
             "rest": rest_c.get(t, []) + rest_p.get(t, []),
             # geçen sezonun boost'u karışık olabilir (yıldızla birlikte başkaları da yoktu): bağlam, kesin neden değil
             "rest_boost": sorted(boost_c.get(t, []) + boost_p.get(t, []), key=lambda z: (z[5] != "26-27", z[2] - z[3]))[:10],
             "returns": ret, "next14": sch.get(t, {"games": 0, "dates": [], "b2b": []})}
        out[t] = e
    return out


def player_view(TC, team, name, mpg=None):
    """events.py ctx için oyuncuya göre kısaltılmış takım bağlamı. mpg: {isim: geçen sezon / bu sezon dk} (dönen oyuncunun rolü)."""
    mpg = mpg or {}
    t = TC.get(team)
    if not t:
        return None
    u = [x[0] for x in t["usage"]]
    a = sorted(t["usage"], key=lambda z: -(z[5] or 0))
    return {"record": f"{t['w']}-{t['l']}", "margin": t["margin"], "poss": t["poss"], "blowout_share": t["blowouts"]["share"],
            "usage_order": u.index(name) + 1 if name in u else None, "creator_order": [x[0] for x in a].index(name) + 1 if name in u else None,
            "top_usage": [x[0] for x in t["usage"][:3]], "top_creators": [x[0] for x in a[:2]], "rotation": t["rotation"],
            # OD35 #2 (9 Kas, Collins): kullanım sebepse yorum "kim alıyor"u adıyla söyler: [[oyuncu, usage36, dk]] (kullanım sırası, ilk 5)
            "usage": [[x[0], x[3], x[2]] for x in t["usage"][:5]],
            "lineups": t["lineups"], "next14": t["next14"],
            "rest_boost": [x for x in t["rest_boost"] if x[1] == name], "rests_on_b2b": [x for x in t["rest"] if x[0] == name],
            # OD10: 14 gün içinde dönen takım arkadaşları (mevkiyle; aynı mevki yorumda adıyla geçmeli)
            "returns_14d": [x + [mpg.get(x[0])] for x in t["returns"] if x[2] and x[2] <= (dt.date.today() + dt.timedelta(days=14)).isoformat() and x[0] != name],
            # K272 (10 Kas, Allen / Knueppel): 14 günden uzun (ya da tarihsiz) Out takım arkadaşları: [oyuncu, durum, dönüş, mevki, dk]
            "out_long": [x + [mpg.get(x[0])] for x in t["returns"] if x[1] == "Out" and x[0] != name
                         and (not x[2] or x[2] > (dt.date.today() + dt.timedelta(days=14)).isoformat())]}


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--show":
        print(json.dumps((load(OUT, {}) or {}).get("teams", {}).get(sys.argv[2]), ensure_ascii=False, indent=1))
        return
    TC = build()
    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "teams": TC},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"team_context: {len(TC)} takım")


if __name__ == "__main__":
    main()
