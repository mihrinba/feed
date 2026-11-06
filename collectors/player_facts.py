"""F40 (Serhat 4 Kas: "daha çok bilgi tutmalıyız"): oyuncu dosyasının veriden çıkan, yapay zekâsız kısmı.
Claude bunları yeniden hesaplamaz; okur, yorumlar ve önemli olanı player_notes.json'a kendi cümlesiyle işler.

Çıktı: data/nba/<sezon>/player_facts.json = {"updated": ISO, "players": {isim: {
  "teams":  [[takım, ilk maç, son maç]]                 # takas / kadro değişikliği
  "gp", "gs", "min", "min_l5"                            # maç, ilk 5, dakika (sezon / son 5)
  "months": {"2026-11": {gp, gs, min, pts, reb, ast, stl, blk, tpm, tov, fg, ft}}   # sezon içi seyir (sezon sonu → draft)
  "opportunity": [{"without": oyuncu, "games": n, "min": [yanında, yokken], "pts": [..], "reb": [..], "ast": [..], "dates": [son 5]}]
                 # "15 dk oynayan adam X yokken 30'a çıkıyor": takımın rotasyon oyuncusu (24+ dk) oynamadığı maçlarda dakika farkı 4+
  "blowouts": {"n", "min_blow", "min_close", "games": [[tarih, fark, dk]]}   # 20+ sayı farklı maçlar
  "dnp": {"counts": {sebep: n}, "last": [[tarih, sebep]]}
  "shots": {"games", "tpa", "tp", "fga", "tpa_share"}       # OD1: 3PA (satırlarda tpa olan maçlardan)
  "zones": {"rim": [isabet, deneme, maç başı], "mid", "three", "rim_share", "rim_pct", "mid_pct", "games"}   # OD1: ESPN pbp
  "fouls": {"pf", "pf36", "fouled_out", "limited": [[tarih, faul, dk]]}    # OD6
}}}"""
import collections, datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import BOX, NBA_SEASON  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "collectors"))
from player_history import zones  # noqa: E402  OD1: aynı bölge hesabı

OUT = os.path.join(NBA_SEASON, "player_facts.json")
ROT_MIN, OPP_MIN, BLOW = 24.0, 4.0, 20
CATS = ["pts", "reb", "ast", "stl", "blk", "tpm", "tov"]


def rows():
    if not os.path.exists(BOX):
        return []
    return [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]


def avg(xs, k):
    return round(sum(x[k] or 0 for x in xs) / len(xs), 1) if xs else None


def pct(xs, m, a):
    A = sum(x[a] or 0 for x in xs)
    return round(sum(x[m] or 0 for x in xs) / A, 3) if A else None


def reason(r):
    t = (r.get("dnp") or "DNP").strip()
    return t if t == "DNP" else t[:1].upper() + t[1:].lower()


def facts(R):
    played = [r for r in R if r.get("played") and (r.get("min") or 0) > 0]
    pts = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in R:
        pts[r["gid"]][r["team"]] += r.get("pts") or 0
    margin = {(g, t): int(v[t] - sum(x for k, x in v.items() if k != t)) for g, v in pts.items() for t in v}
    games = collections.defaultdict(dict)        # team → gid → date
    for r in R:
        games[r["team"]][r["gid"]] = r["date"]
    by = collections.defaultdict(list)           # player → played rows
    seen = collections.defaultdict(list)          # player → every row (DNP too)
    for r in sorted(R, key=lambda r: r["date"]):
        seen[r["name"]].append(r)
    for r in sorted(played, key=lambda r: r["date"]):
        by[r["name"]].append(r)
    # rotation players per team: 24+ minutes a game over 3+ games on that team
    rot = collections.defaultdict(list)
    for n, xs in by.items():
        for t in {x["team"] for x in xs}:
            ys = [x for x in xs if x["team"] == t]
            if len(ys) >= 3 and avg(ys, "min") >= ROT_MIN:
                span = [x["date"] for x in seen[n] if x["team"] == t]
                rot[t].append((n, min(span), max(span), {x["gid"] for x in ys}))
    out = {}
    for n, xs in by.items():
        if len(xs) < 2:
            continue
        teams = []
        for x in xs:
            if teams and teams[-1][0] == x["team"]:
                teams[-1][2] = x["date"]
            else:
                teams.append([x["team"], x["date"], x["date"]])
        mon = {}
        for m in sorted({x["date"][:7] for x in xs}):
            ys = [x for x in xs if x["date"][:7] == m]
            t3 = [y for y in ys if "tpa" in y]
            mon[m] = {"gp": len(ys), "gs": sum(1 for y in ys if y.get("starter")), "min": avg(ys, "min"),
                      **{k: avg(ys, k) for k in CATS}, "fg": pct(ys, "fgm", "fga"), "ft": pct(ys, "ftm", "fta"),
                      **({"tpa": avg(t3, "tpa"), "tp": pct(t3, "tpm", "tpa")} if len(t3) * 2 >= len(ys) else {})}
        opp = []
        for t in {x["team"] for x in xs}:
            mine = [x for x in xs if x["team"] == t]
            for (o, a, b, og) in rot[t]:
                if o == n:
                    continue
                inside = [x for x in mine if a <= x["date"] <= b or x["date"] > b]   # after he left the team counts as "without" too
                w = [x for x in inside if x["gid"] in og]
                wo = [x for x in inside if x["gid"] not in og]
                if len(w) >= 2 and len(wo) >= 2 and avg(wo, "min") - avg(w, "min") >= OPP_MIN:
                    also = sorted(q for (q, qa, qb, qg) in rot[t] if q not in (n, o) and sum(1 for x in wo if x["gid"] not in qg and qa <= x["date"]) * 2 >= len(wo))
                    opp.append({"without": o, "team": t, "games": len(wo), "min": [avg(w, "min"), avg(wo, "min")], "also_out": also,
                                **{k: [avg(w, k), avg(wo, k)] for k in ("pts", "reb", "ast")}, "dates": [x["date"] for x in wo][-5:]})
        opp.sort(key=lambda z: z["min"][0] - z["min"][1])
        bl = [x for x in xs if abs(margin.get((x["gid"], x["team"]), 0)) >= BLOW]
        cl = [x for x in xs if x not in bl]
        dn = [r for r in seen[n] if not (r.get("played") and (r.get("min") or 0) > 0)]
        f = {"teams": teams, "gp": len(xs), "gs": sum(1 for x in xs if x.get("starter")), "min": avg(xs, "min"), "min_l5": avg(xs[-5:], "min"),
             "months": mon}
        if opp:
            f["opportunity"] = opp[:4]
        if bl:
            f["blowouts"] = {"n": len(bl), "min_blow": avg(bl, "min"), "min_close": avg(cl, "min"),
                             "games": [[x["date"], margin.get((x["gid"], x["team"]), 0), x["min"]] for x in bl][-5:]}
        # OD1 / OD6 (6 Kas): 3PA payı, şut bölgeleri, faul
        t3 = [x for x in xs if "tpa" in x]
        if len(t3) * 2 >= len(xs):
            f["shots"] = {"games": len(t3), "tpa": avg(t3, "tpa"), "tp": pct(t3, "tpm", "tpa"), "fga": avg(t3, "fga"),
                          "tpa_share": round(sum(x["tpa"] for x in t3) / max(1, sum(x["fga"] for x in t3)), 2)}
        z = zones(xs)
        if z:
            f["zones"] = z
        mins = sum(x["min"] for x in xs)
        f["fouls"] = {"pf": round(sum(x.get("pf") or 0 for x in xs) / len(xs), 1), "pf36": round(sum(x.get("pf") or 0 for x in xs) / max(1, mins) * 36, 1),
                      "fouled_out": sum(1 for x in xs if (x.get("pf") or 0) >= 6),
                      "limited": [[x["date"], int(x["pf"]), int(x["min"])] for x in xs if (x.get("pf") or 0) >= 5 and x["min"] <= f["min"] - 6][-5:]}
        if dn:
            f["dnp"] = {"counts": dict(collections.Counter(reason(r) for r in dn)),
                        "last": [[r["date"], reason(r)] for r in dn][-5:]}
        out[n] = f
    return out


def main():
    P = facts(rows())
    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "players": P},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"player_facts: {len(P)} oyuncu, {sum(1 for v in P.values() if v.get('opportunity'))} fırsat kaydı")


if __name__ == "__main__":
    main()
