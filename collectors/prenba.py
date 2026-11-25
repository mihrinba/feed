"""F215 (Serhat 24 Kas 22:47–22:57; 25 Kas 10:41 "yap"): a rookie's pre-NBA season (college) as his projection's prior.

The projection pulls a player with no NBA past toward his position's league rate (KR-33). Now, when he has a last college season, it pulls
toward that season translated to the NBA instead. Fetched once per player and kept: a finished season does not change; a player with no
college season on ESPN (Europe, G League only) is recorded as {"none": ...} and not searched again.

Source: ESPN's athlete stats (the same athlete id as his NBA page; college seasons under mens-college-basketball).
Translation (`_factors`): per category, NBA rookie rate per minute ÷ his last college season's rate per minute, the median over the last
rookie class (2025-26 rookies with 300+ NBA minutes and a college season); shooting percentages the same as ratios. Computed once (kept
with the class it came from); a new class recomputes.

Output: data/nba/prenba.json = {"players": {name: {"src": "ncaa", "year": 2026, "g", "min", "reb", ... per game} | {"none": "<date>"}},
"_factors": {"class": "2025-26", "n": {...}, "rate": {cat: f}, "pct": {p2, p3, ft}}}.
Runs in the pipeline before projections (hat.yml); at most CAP requests a run; errors leave the old file."""
import collections, datetime as dt, json, os, statistics, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import NBA, PREV, RAW, prev_season  # noqa: E402

OUT = os.path.join(NBA, "prenba.json")
URL = "https://site.web.api.espn.com/apis/common/v3/sports/basketball/mens-college-basketball/athletes/{}/stats?region=us&lang=en&contentorigin=espn"
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
CAP = 160
CNT = ["reb", "ast", "stl", "blk", "tov"]
VOL = ["fga2", "tpa", "fta"]
LAB = {"GP": "g", "MIN": "min", "REB": "reb", "AST": "ast", "STL": "stl", "BLK": "blk", "TO": "tov", "PTS": "pts"}
SHOT = {"FG": ("fgm", "fga"), "3PT": ("tpm", "tpa"), "FT": ("ftm", "fta")}


def college(j, before):
    """ESPN stats JSON → his last college season before NBA season-year `before` (per game), or None."""
    best = None
    for cat in j.get("categories") or []:
        if cat.get("name") != "averages":
            continue
        labels = cat.get("labels") or []
        for row in cat.get("statistics") or []:
            y = int((row.get("season") or {}).get("year") or 0)
            if not y or y >= before:
                continue
            d = {"src": "ncaa", "year": y}
            for lab, v in zip(labels, row.get("stats") or []):
                try:
                    if lab in SHOT and "-" in str(v):
                        m, a = (float(x) for x in str(v).split("-"))
                        d[SHOT[lab][0]], d[SHOT[lab][1]] = m, a
                    elif lab in LAB:
                        d[LAB[lab]] = float(v)
                except Exception:
                    pass
            if d.get("g") and d.get("min") and (best is None or y > best["year"]):
                best = d
    if best:
        best["fgm2"] = best.get("fgm", 0) - best.get("tpm", 0)
        best["fga2"] = best.get("fga", 0) - best.get("tpa", 0)
        best = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in best.items()}
    return best


def nba_minutes(season):
    tot, rows = collections.Counter(), collections.defaultdict(collections.Counter)
    p = os.path.join(NBA, season, "box.jsonl")
    if not os.path.exists(p):
        return tot, rows
    for line in open(p, encoding="utf-8"):
        r = json.loads(line)
        if not r.get("played") or not (r.get("min") or 0) > 0:
            continue
        n = r["name"]; tot[n] += r["min"]
        a = rows[n]; a["min"] += r["min"]; a["gp"] += 1
        for k in CNT + ["fta", "ftm", "tpa", "tpm"]:
            a[k] += r.get(k) or 0
        a["fga2"] += (r.get("fga") or 0) - (r.get("tpa") or 0); a["fgm2"] += (r.get("fgm") or 0) - (r.get("tpm") or 0)
    return tot, rows


def targets():
    """(current players with no NBA past, the last rookie class) — names."""
    cur = os.path.basename(os.path.dirname(RAW))
    p1, p2 = PREV, prev_season(PREV)
    m0, _ = nba_minutes(cur)
    m1, R1 = nba_minutes(p1)
    m2, _ = nba_minutes(p2)
    now = [n for n in m0 if m1[n] + m2[n] < 200]
    cls = [n for n in m1 if m2[n] < 50 and m1[n] >= 300]
    return now, cls, R1, p1


def factors(D, cls, R1, season):
    """Median NBA ÷ college ratio per category (per minute) and per percentage, over the class."""
    rat = collections.defaultdict(list)
    for n in cls:
        c, a = D.get(n) or {}, R1.get(n)
        if not c.get("min") or c.get("none") or not a or not a["min"]:
            continue
        cm = c["min"]
        for x in CNT + VOL:
            cr = (c.get(x) or 0) / cm
            if cr > 0:
                rat[x].append((a[x] / a["min"]) / cr)
        for p, (mk, at) in {"p2": ("fgm2", "fga2"), "p3": ("tpm", "tpa"), "ft": ("ftm", "fta")}.items():
            if c.get(at, 0) >= 1 and a[at] >= 30:
                rat["pct_" + p].append((a[mk] / a[at]) / (c[mk] / c[at]) if c.get(mk) else 1.0)
    if len(rat.get("reb", [])) < 12:
        return None
    return {"class": season, "n": {k: len(v) for k, v in rat.items()},
            "rate": {x: round(statistics.median(rat[x]), 3) for x in CNT + VOL if rat.get(x)},
            "pct": {p: round(statistics.median(rat["pct_" + p]), 3) for p in ("p2", "p3", "ft") if rat.get("pct_" + p)}}


def translated(name, data=None):
    """For projections: his college season translated to NBA rates per minute and percentages, or None."""
    data = data if data is not None else (json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {})
    c, F = (data.get("players") or {}).get(name) or {}, data.get("_factors") or {}
    if not c.get("min") or c.get("none") or not F.get("rate") or c["min"] * c.get("g", 0) < 200:
        return None
    m = c["min"]
    rate = {x: (c.get(x) or 0) / m * F["rate"].get(x, 1.0) for x in CNT + VOL}
    pct = {}
    for p, (mk, at) in {"p2": ("fgm2", "fga2"), "p3": ("tpm", "tpa"), "ft": ("ftm", "fta")}.items():
        if c.get(at, 0) * c.get("g", 0) >= 30 and c.get(mk) is not None:
            pct[p] = min(.95, c[mk] / c[at] * (F.get("pct") or {}).get(p, 1.0))
    return {"rate": rate, "pct": pct, "year": c.get("year"), "g": c.get("g"), "min": m}


def main():
    import requests
    ros = json.load(open(os.path.join(RAW, "espn_rosters.json"))) if os.path.exists(os.path.join(RAW, "espn_rosters.json")) else {}
    data = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    D = data.setdefault("players", {})
    now, cls, R1, season = targets()
    cur_y = int(os.path.basename(os.path.dirname(RAW))[:4]) + 1      # 2026-27 → 2027 (ESPN season year)
    prev_y = int(season[:4]) + 1
    todo = [(n, cur_y) for n in now if n not in D] + [(n, prev_y) for n in cls if n not in D]
    todo = [(n, y, ros[n]["id"]) for n, y in todo if (ros.get(n) or {}).get("id")]
    print("NBA öncesi veri eksik:", len(todo))
    got = none = 0; err = ""; new = {}
    for n, y, pid in todo[:CAP]:
        try:
            r = requests.get(URL.format(pid), headers=H, timeout=15)
            if r.status_code == 404:
                new[n] = {"none": dt.date.today().isoformat()}; none += 1; continue
            r.raise_for_status()
            c = college(r.json(), y)
            if c:
                new[n] = c; got += 1
            else:
                new[n] = {"none": dt.date.today().isoformat()}; none += 1
        except Exception as e:
            err = str(e)[:160]
        time.sleep(0.12)
    print("alındı:", got, "yok:", none, "hata:", err)
    if len(todo) >= 15 and not got:
        print("hiç bulunamadı: kaynak bozuk sayılır, 'yok' kayıtları yazılmaz")
        new = {}
    D.update(new)
    F = data.get("_factors") or {}
    if F.get("class") != season or new:
        f = factors(D, cls, R1, season)
        if f:
            data["_factors"] = f
    print("çeviri:", json.dumps(data.get("_factors") or {}, ensure_ascii=False)[:400])
    if new or not os.path.exists(OUT):
        json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)


if __name__ == "__main__":
    main()
