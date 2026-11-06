"""Bu haftanın eşleşme tahmini (sadece Underwood için; site bunu okumaz).

    python3 advisor/hafta_tahmin.py                      # süren hafta, my_team
    python3 advisor/hafta_tahmin.py --set "Chet Holmgren=games:2" --set "Andrew Wiggins=x:1.15"
    python3 advisor/hafta_tahmin.py --mode lineup         # lineup kilitlenmeden: en iyi 10'u da ara
    python3 advisor/hafta_tahmin.py --json out.json

Mod:
  lineup  — hafta başlamadı (hiç maç oynanmadı): tahmin + yedeklere bakarak en iyi ilk 10.
  live    — maçlar başladı: oynanan maçlar olduğu gibi, üstüne kalan maçların tahmini.
  (varsayılan: haftada oynanmış bir maç / box score varsa live, yoksa lineup)

Oyuncu başına maç başı değer = (bu sezonun gerçek toplamı + K × BBM sezon öncesi projeksiyonu) / (maç + K).
K = 8: sezonun başında projeksiyon ağır basar, oynadıkça gerçek veri. BBM'de olmayan oyuncu: lig ortalaması ilk-10 oyuncusu.

Kalan maç: ESPN programında bugünden (live: son box score gününden sonra) hafta sonuna kadar oyuncunun takımının maçları.
ESPN 'Out' + dönüş tarihi → o tarihten önceki maçlar sayılmaz; 'Out' ve dönüş tarihi yok → 0; 'Day-To-Day' → her maç %75.
Bunları haberle düzeltmek için --set:
  NAME=games:N   kalan maçı N yap (kesin)
  NAME=p:0.6     kalan her maçta oynama olasılığı (ESPN dönüş tarihinden önceki maçlar yine sayılmaz)
  NAME=x:1.2     maç başı değerleri çarp (rol/dakika değişimi, form)
  NAME=out       hiç oynamayacak

Belirsizlik Monte Carlo ile: oyuncunun gerçek seviyesi ~ N(1, .12) (projeksiyon hatası), her maç dakika payı ~ N(1, .22),
sayımlar Poisson, isabetler binom (FG/FT, 3'lük).
"""
import argparse, datetime as dt, itertools, json, os, sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, PREV_LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, BOX, SEASON  # noqa: E402  sezon klasörleri
sys.path.insert(0, os.path.join(ROOT, "lib"))
from core import norm  # noqa: E402
import league_source  # noqa: E402

CATS = [("fg", "FG%", 1), ("ft", "FT%", 1), ("tpm", "3PT", 1), ("pts", "PTS", 1), ("reb", "REB", 1),
        ("ast", "AST", 1), ("stl", "ST", 1), ("blk", "BLK", 1), ("tov", "TO", -1)]
ST = ["pts", "reb", "ast", "stl", "blk", "tpm", "fgm", "fga", "ftm", "fta", "tov"]
SLOTS = ["G", "G", "G", "F", "F", "F", "C", "Util", "Util", "Util"]
K = 8


def load(p, default=None):
    p = os.path.join(ROOT, p)
    return json.load(open(p)) if os.path.exists(p) else default


def bbm():
    import csv
    p = os.path.join(NBA_SEASON, "projections", "bbm_preseason_2026.csv")
    out = {}
    if not os.path.exists(p):
        return out
    for r in csv.DictReader(open(p)):
        f = lambda k: float(r[k] or 0)
        fga, fta = f("fga"), f("fta")
        out[norm(r["name"])] = {"pts": f("pts"), "reb": f("reb"), "ast": f("ast"), "stl": f("stl"), "blk": f("blk"),
                                "tpm": f("tpm"), "fga": fga, "fgm": fga * f("fgp"), "fta": fta, "ftm": fta * f("ftp"),
                                "tov": f("tov"), "pos": r.get("pos", "")}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team")
    ap.add_argument("--week", type=int)
    ap.add_argument("--mode", choices=["lineup", "live"])
    ap.add_argument("--today", help="YYYY-MM-DD (NBA oyun günü); varsayılan New York tarihi")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--json")
    a = ap.parse_args()

    ros = load(os.path.join(LEAGUE, "rosters.json"), {})
    me = a.team or ros.get("my_team") or "Underwood"
    weeks, _ = league_source.weeks()
    w = next((x for x in weeks if x["week"] == a.week), None) if a.week else next((x for x in weeks if not x.get("final")), weeks[-1])
    opp = next((b if x == me else x for x, b in w["matchups"] if me in (x, b)), None)
    if not opp:
        sys.exit(f"{me} için Week {w['week']} eşleşmesi yok")

    box = [json.loads(l) for l in open(BOX)]
    played = [r for r in box if r.get("played")]
    inwk = [r for r in played if w["start"] <= r["date"] <= w["end"]]
    through = max((r["date"] for r in inwk), default="")
    sched = load(os.path.join(RAW, "espn_schedule_cache.json"), {})
    try:
        from zoneinfo import ZoneInfo
        ny = dt.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    except Exception:
        ny = dt.date.today().isoformat()
    today = a.today or ny
    mode = a.mode or ("live" if inwk else "lineup")
    # remaining games start: lineup mode → from the week start (or today); live → the day after the last box score day
    start = max(w["start"], today) if mode == "lineup" else (max(through, today) if through else today)
    if mode == "live" and through and through >= today:
        start = (dt.date.fromisoformat(through) + dt.timedelta(days=1)).isoformat()
    days = {f"{d[:4]}-{d[4:6]}-{d[6:]}": g for d, g in sched.items()}
    tg = {}
    for d, games in days.items():
        if start <= d <= w["end"]:
            for g in games:
                for t in (g["home"], g["away"]):
                    tg.setdefault(t, []).append(d)

    espn = load(os.path.join(RAW, "espn_rosters.json"), {})
    inj = {i["name"]: i for i in load(os.path.join(RAW, "espn_injuries.json"), [])}
    proj = bbm()
    pos_y = ros.get("positions", {})

    # season so far (all played games, current week included)
    tot = {}
    for r in played:
        o = tot.setdefault(r["name"], {"gp": 0, **{c: 0.0 for c in ST}, "last": []})
        o["gp"] += 1
        for c in ST:
            o[c] += r[c]
        o["last"].append(r)
    # league-average starter (fallback)
    lg = {c: 0.0 for c in ST}; lgn = 0
    for x in weeks:
        for sl in (x.get("lineups") or {}).values():
            for s in sl:
                if s["starter"] and s["player"] in tot:
                    t = tot[s["player"]]; lgn += t["gp"]
                    for c in ST:
                        lg[c] += t[c]
    lg = {c: v / max(1, lgn) for c, v in lg.items()}

    over = {}
    for s in a.set:
        n, v = s.split("=", 1)
        over[n.strip()] = (over[n.strip()] + "," if n.strip() in over else "") + v.strip()   # same player twice → both apply

    def player(s):
        n = s["player"]
        team = (espn.get(n) or {}).get("team") or s["nba"]
        pr = proj.get(norm(n))
        base = pr or lg
        t = tot.get(n, {"gp": 0, **{c: 0.0 for c in ST}, "last": []})
        rate = {c: (t[c] + K * base[c]) / (t["gp"] + K) for c in ST}
        rate["tpm"] = min(rate["tpm"], rate["fgm"] * .95)
        g = list(tg.get(team, []))
        i = inj.get(n); status = i["status"] if i else ""
        p = 1.0
        if status == "Out":
            ret = i.get("return") or ""
            g = [d for d in g if ret and d >= ret]
            p = .85 if g else 1.0
        elif status == "Day-To-Day":
            p = .75
        o = over.get(n, "")
        mult = 1.0
        for oo in sorted(filter(None, o.split(",")), key=lambda x: not x.startswith("games:")):   # games: first, then p:/x:
            if oo == "out":
                g = []
            elif oo.startswith("games:"):     # exactly N games: after his return date if ESPN gave one, else the first N
                k = int(oo.split(":")[1]); allg = tg.get(team, []); src = g if len(g) >= k else allg; g = src[:k]; p = 1.0
            elif oo.startswith("p:"):         # chance per game, on the games left after the injury filter above
                p = float(oo.split(":")[1])
            elif oo.startswith("x:"):
                mult *= float(oo.split(":")[1])
        rate = {c: v * mult for c, v in rate.items()}
        now = {c: 0.0 for c in ST}; gp = 0
        for r in inwk:
            if r["name"] == n:
                gp += 1
                for c in ST:
                    now[c] += r[c]
        last3 = t["last"][-3:]
        form = " ".join(f"{int(r['pts'])}/{int(r['reb'])}/{int(r['ast'])}" for r in last3)
        elig = set()
        for src in (pos_y.get(n, ""), (espn.get(n) or {}).get("pos", ""), (pr or {}).get("pos", "")):
            elig |= {x for x in src.replace(",", "/").split("/") if x in ("G", "F", "C", "PG", "SG", "SF", "PF")}
        elig = {"G" if x in ("PG", "SG") else "F" if x in ("SF", "PF") else x for x in elig}
        if s["pos"] in ("G", "F", "C"):
            elig.add(s["pos"])
        return {"name": n, "team": team, "slot": s["pos"], "starter": s["starter"], "rate": rate, "games": g, "p": p,
                "status": status, "ret": (i or {}).get("return", ""), "now": now, "gp": gp, "seasongp": t["gp"],
                "proj": bool(pr), "form": form, "elig": elig, "over": o}

    A = [player(s) for s in w["lineups"][me] if s["pos"] != "IL"]
    B = [player(s) for s in w["lineups"][opp] if s["pos"] != "IL"]
    rng = np.random.default_rng(7)

    def sim(starters, n):
        T = {c: np.zeros(n) for c in ST}
        for pl in starters:
            for c in ST:
                T[c] += pl["now"][c]
            G = len(pl["games"])
            if not G:
                continue
            r = pl["rate"]
            import zlib
            rng = np.random.default_rng(zlib.crc32(pl["name"].encode()) + n)   # same draws for a player in every lineup tried (fair comparison)
            plays = rng.random((n, G)) < pl["p"]
            u = np.clip(rng.normal(1, .12, (n, 1)), .6, 1.4)          # we don't know his true level exactly (same for all his games)
            m = np.clip(rng.normal(1, .22, (n, G)), .3, 1.7) * u * plays
            fga = rng.poisson(r["fga"] * m); fgm = rng.binomial(fga, min(.95, r["fgm"] / max(r["fga"], 1e-6)))
            tpm = rng.binomial(fgm, min(.95, r["tpm"] / max(r["fgm"], 1e-6)))
            fta = rng.poisson(r["fta"] * m); ftm = rng.binomial(fta, min(.99, r["ftm"] / max(r["fta"], 1e-6)))
            vals = {"fga": fga, "fgm": fgm, "tpm": tpm, "fta": fta, "ftm": ftm, "pts": 2 * fgm + tpm + ftm}
            for c in ("reb", "ast", "stl", "blk", "tov"):
                vals[c] = rng.poisson(r[c] * m)
            for c in ST:
                T[c] += vals[c].sum(axis=1)
        T["fg"] = np.where(T["fga"] > 0, T["fgm"] / np.maximum(T["fga"], 1), 0)
        T["ft"] = np.where(T["fta"] > 0, T["ftm"] / np.maximum(T["fta"], 1), 0)
        return T

    def compare(TA, TB):
        res = []
        for c, lab, d in CATS:
            diff = d * (TA[c] - TB[c])
            tol = 5e-4 if c in ("fg", "ft") else .5
            res.append(((diff > tol).mean(), (np.abs(diff) <= tol).mean(), np.median(TA[c]), np.median(TB[c])))
        wins = sum(((d * (TA[c] - TB[c])) > (5e-4 if c in ("fg", "ft") else .5)).astype(float) for c, _, d in CATS)
        loss = sum(((d * (TB[c] - TA[c])) > (5e-4 if c in ("fg", "ft") else .5)).astype(float) for c, _, d in CATS)
        return res, (wins > loss).mean(), (wins == loss).mean(), (wins + .5 * (9 - wins - loss)).mean()

    n = a.sims
    TB = sim([p for p in B if p["starter"]], n)
    TA = sim([p for p in A if p["starter"]], n)
    res, pw, pt, ex = compare(TA, TB)

    def fmt(c, v):
        return f"{v:.3f}".lstrip("0") if c in ("fg", "ft") else f"{v:.0f}"

    out = {"week": w["week"], "mode": mode, "team": me, "opp": opp, "start": start, "through": through,
           "players": {"me": A, "opp": B}, "cats": [], "win": pw, "tie": pt, "exp": ex}
    print(f"# Week {w['week']} · {me} vs {opp} · mod: {'LINEUP (kilit öncesi)' if mode == 'lineup' else 'LIVE (oynananlar + kalan)'}")
    print(f"kalan maçlar {start} – {w['end']}" + (f" · box score {through} dahil" if through else ""))
    for side, L in (("BEN", A), ("RAKİP", B)):
        print(f"\n## {side}: {me if side == 'BEN' else opp}")
        print("slot | oyuncu | takım | durum | kalan | p | maç başı (pts/reb/ast/stl/blk/3pm, fg%, ft%, to) | sezon gp | son 3 (pts/reb/ast) | uygun")
        for p in L:
            r = p["rate"]
            fgp = r["fgm"] / max(r["fga"], 1e-6); ftp = r["ftm"] / max(r["fta"], 1e-6)
            st = (p["status"] + (f"→{p['ret']}" if p["ret"] else "")) or "-"
            print(f"{p['slot'] if p['starter'] else 'BN'} | {p['name']} | {p['team']} | {st}{' [' + p['over'] + ']' if p['over'] else ''} | {len(p['games'])} | {p['p']:.2f} | "
                  f"{r['pts']:.1f}/{r['reb']:.1f}/{r['ast']:.1f}/{r['stl']:.1f}/{r['blk']:.1f}/{r['tpm']:.1f}, {fgp:.3f}, {ftp:.3f}, {r['tov']:.1f} | "
                  f"{p['seasongp']}{'' if p['proj'] else ' (BBM yok)'} | {p['form'] or '-'} | {'/'.join(sorted(p['elig'])) or '?'}")
    print("\n## Kategoriler (şu an → tahmini final, kazanma olasılığı)")
    for (c, lab, d), (pwin, ptie, ma, mb) in zip(CATS, res):
        nowA = sum(p["now"][c] for p in A if p["starter"]) if c not in ("fg", "ft") else None
        print(f"{lab:4} | tahmin {fmt(c, ma)} – {fmt(c, mb)} | kazanma %{pwin * 100:.0f}" + (f" · berabere %{ptie * 100:.0f}" if ptie >= .03 else ""))
        out["cats"].append({"cat": lab, "me": float(ma), "opp": float(mb), "win": float(pwin), "tie": float(ptie)})
    print(f"\nBeklenen kategori puanı {ex:.1f} / 9 · eşleşmeyi kazanma %{pw * 100:.0f}, berabere %{pt * 100:.0f}")

    if mode == "lineup":
        # best 10 of the roster (12 + no IL) that fills G×3, F×3, C, Util×3
        pool = A
        def fits(ten):
            cand = sorted(ten, key=lambda p: len(p["elig"]))
            need = ["C", "G", "G", "G", "F", "F", "F"]
            # bipartite by brute force on the 7 fixed slots
            for perm in itertools.permutations(range(10), 7):
                if all(need[k] in cand[perm[k]]["elig"] for k in range(7)):
                    return True
            return False
        n2 = max(600, n // 4)
        TB2 = sim([p for p in B if p["starter"]], n2)
        scored = []
        for ten in itertools.combinations(range(len(pool)), 10):
            L = [pool[i] for i in ten]
            if not fits(L):
                continue
            _, w2, t2, e2 = compare(sim(L, n2), TB2)
            scored.append((e2, w2, t2, ten))
        scored.sort(key=lambda x: (-x[0], -x[1]))
        cur = tuple(i for i, p in enumerate(pool) if p["starter"])
        print("\n## En iyi ilk 10 (yedekler dahil, pozisyon uygunluğuyla)")
        for e2, w2, t2, ten in scored[:4]:
            bench = [pool[i]["name"] for i in range(len(pool)) if i not in ten]
            tag = " ← şu anki" if ten == cur else ""
            print(f"beklenen {e2:.2f} · kazanma %{w2 * 100:.0f} · yedek: {', '.join(bench)}{tag}")
        cs = next((x for x in scored if x[3] == cur), None)
        if cs:
            print(f"şu anki lineup: beklenen {cs[0]:.2f} · kazanma %{cs[1] * 100:.0f}")
        out["lineups"] = [{"exp": float(e), "win": float(wv), "bench": [pool[i]["name"] for i in range(len(pool)) if i not in ten]} for e, wv, _, ten in scored[:6]]
    if a.json:
        for side in ("me", "opp"):
            for p in out["players"][side]:
                p["elig"] = sorted(p["elig"])
        json.dump(out, open(a.json, "w"), ensure_ascii=False, indent=1, default=float)


if __name__ == "__main__":
    main()
