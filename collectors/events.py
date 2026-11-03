"""F22 · olay tespiti (yapay zekâ yok, bedava): oyuncu olaylarını bulur, her olaya şablon not yazar ve Claude'un
yorumlayacaklarını seçer.
Olaylar:
  game    — son biten maç gecesinde kayda değer maç: dakika ±5 (ortalamaya göre), ortalamadan çok iyi / kötü gece,
            ilk 5'e girdi / düştü, kaçırdığı maçlardan döndü. Ligdeki kadrolar + öne çıkan FA'lar (20+ dk ya da ESPN'de %3+).
            Ligdeki kadrolarda olup sakin geçen maç da şablon not alır ("steady"; Claude'a gitmez).
  injury  — ESPN sakatlık listesinde yeni "Out" olan oyuncu + etkilenen takım arkadaşları (o yokken dakikası 4+ artanlar).
  trade   — ESPN kadrosunda NBA takımı değişen oyuncu.
İki katman:
  auto_takes.json — her olay için veriden üretilen kısa şablon not (3 Kas'tan beri sitede GÖSTERİLMEZ; sadece kayıt / hata ayıklama).
  events.json     — Claude'un yazacağı olaylar (`must: true` = görüş değişmese de yorum yazılır: takım arkadaşı yokken artan dakika,
                    ilk 5'e girme / çıkma, sakatlıktan dönüş, yeni sakatlık, takas) (en çok CLAUDE_MAX, öncelik puanına göre; sakin maçlar da "steady" olarak; bir gecenin seçimi bir kez yapılır,
                    events_state.json'da saklanır) + takım bağlamı bir kez (`teams`) + aynı eksikten etkilenen gruplar (`groups`).
Durum:  data/nba/<sezon>/events_state.json; advice.json'daki id'ler işlenmiş sayılır.
Hata olursa eski dosyalar kalır; hattı durdurmaz."""
import datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, NBA_SEASON, RAW, BOX  # noqa: E402

OUT = os.path.join(NBA_SEASON, "events.json")
AUTO = os.path.join(NBA_SEASON, "auto_takes.json")
STATE = os.path.join(NBA_SEASON, "events_state.json")
KEYS = ["min", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta"]
CLAUDE_MAX = 150     # Claude'un bir çalıştırmada yazacağı en çok olay (Serhat 2 Kas: hepsini Claude yazsın, deneme)
AUTO_KEEP = 3        # oyuncu başına saklanan şablon not
MIN_DELTA, VAL_DELTA, WO_DELTA = 5, 10, 3
REVIEW_MAX = 25      # F37: players whose view (player_state.json) is missing or older than REVIEW_DAYS get a "review" event, this many per run
REVIEW_DAYS = 7
SHORT_DAYS = 3       # an absence with an ESPN return within this many days is short: template note only, no Claude take (F37 2.4)
STATE_F = os.path.join(NBA_SEASON, "player_state.json")
PILOT_F = os.path.join(NBA_SEASON, "pilot.json")   # F41: {"fa": 10, "extra": [names]} (optional)
PILOT_FA = 10        # F41 (Serhat 3 Kas): while the comment rules change, Claude writes only for a small set: my team + the best free agents
RULES_F = os.path.join(ROOT, "docs", "claude_yorum.md")
FA_REVIEW = 40       # free agents in weekly review coverage: the best FA by season per-game rank (neutral list; never the advisor's candidates, G12)


def rules_version():
    """F41: "Kural sürümü: N" line in docs/claude_yorum.md; a view written under an older version is re-reviewed (pilot only)."""
    import re
    try:
        m = re.search(r"Kural sürümü:\s*(\d+)", open(RULES_F, encoding="utf-8").read())
        return int(m.group(1)) if m else 0
    except Exception:
        return 0
K9 = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def fval(r):   # rough fantasy value of one game line (9-cat feel), only to spot unusual nights
    return r["pts"] + 1.2 * r["reb"] + 1.5 * r["ast"] + 3 * r["stl"] + 3 * r["blk"] + r["tpm"] - r["tov"]


def avg(rs):
    n = len(rs)
    return {k: round(sum(r[k] for r in rs) / n, 1) for k in KEYS} if n else {}


def md(d):     # "2026-11-10" → "Nov 10"
    try:
        x = dt.date.fromisoformat(d[:10])
        return x.strftime("%b ") + str(x.day)
    except Exception:
        return ""


def last_name(n):
    p = n.split()
    return " ".join(p[1:]) if len(p) > 1 and p[-1] not in ("Jr.", "Sr.", "II", "III", "IV") else (p[-2] if len(p) > 2 else n)


def ranks(rows, lo, hi, top_n=168):
    """9-cat per-game rank of every player who played between lo and hi (inclusive), the site's method (build.py league_norms +
    template zScores): pool = top_n by totals value (two passes), z per game against the pool's per-game spread, rank by the average z."""
    import math
    tot = {}
    for r in rows:
        if lo <= r["date"] <= hi:
            o = tot.setdefault(r["name"], {"gp": 0, **{k: 0 for k in KEYS}})
            o["gp"] += 1
            for k in KEYS:
                o[k] += r[k] or 0
    return ranks_tot(tot, top_n)


def ranks_tot(tot, top_n=168, z=False):
    """Same ranking from totals {name: {gp, min, pts, …, fga, fta}} (K52: older seasons from career.json; K51: adjusted lines)."""
    import math
    if not tot:
        return {}

    def raw(t, lg, pg):
        k = 1 / t["gp"] if pg else 1
        d = {"fg": t["fgm"] - lg["fg"] * t["fga"], "ft": t["ftm"] - lg["ft"] * t["fta"], "tov": -t["tov"]}
        for c in ("tpm", "pts", "reb", "ast", "stl", "blk"):
            d[c] = t[c]
        return {c: v * k for c, v in d.items()}

    def norms(pool, pg):
        lg = {"fg": sum(t["fgm"] for t in pool) / max(1, sum(t["fga"] for t in pool)),
              "ft": sum(t["ftm"] for t in pool) / max(1, sum(t["fta"] for t in pool))}
        R = [raw(t, lg, pg) for t in pool]
        ent = {"lg": lg}
        for c in K9:
            v = [x[c] for x in R]
            m = sum(v) / max(1, len(v))
            ent[c] = (m, math.sqrt(sum((x - m) ** 2 for x in v) / max(1, len(v))) or 1)
        return ent

    def val(t, ent, pg):
        r = raw(t, ent["lg"], pg)
        return sum((r[c] - ent[c][0]) / ent[c][1] for c in K9) / len(K9)
    allp = list(tot.values()); pool = allp
    for _ in range(2):
        ent = norms(pool, False)
        pool = sorted(allp, key=lambda t: -val(t, ent, False))[:top_n]
    pg = norms(pool, True)
    order = sorted(tot, key=lambda n: -val(tot[n], pg, True))
    if z:
        zz = lambda t: (lambda r: {c: round((r[c] - pg[c][0]) / pg[c][1], 2) for c in K9})(raw(t, pg["lg"], True))
        return {n: {"rank": i + 1, "v": round(val(tot[n], pg, True), 2), "gp": tot[n]["gp"], "z": zz(tot[n])} for i, n in enumerate(order)}
    return {n: {"rank": i + 1, "v": round(val(tot[n], pg, True), 2), "gp": tot[n]["gp"]} for i, n in enumerate(order)}


PRIOR = {"fg": 25, "ft": 40, "tpm": 15, "stl": 15, "blk": 15}   # K51: games of "career" mixed into this season's rate (FT% settles slowest)


def adjusted(rows, car, lo, hi):
    """K51 (Serhat 3 Kas, Powell / Herro): luck-adjusted rank. For each player this season: FG%, FT% and 3PM / STL / BLK per minute
    are pulled toward his last seasons (career.json, games-weighted) by PRIOR games; minutes, usage, pts-from-volume stay his own.
    Both ways: a cold FT% comes up, a hot 3PT streak comes down. Returns {name: {rank, v, moves: {cat: [now, adj]}}}."""
    tot = {}
    for r in rows:
        if lo <= r["date"] <= hi:
            o = tot.setdefault(r["name"], {"gp": 0, **{k: 0 for k in KEYS}})
            o["gp"] += 1
            for k in KEYS:
                o[k] += r[k] or 0
    out_m = {}
    for n, t in tot.items():
        c = car.get(n) or {}
        G = sum((v.get("g") or 0) for v in c.values())
        if G < 40 or not t["min"]:
            continue
        cs = {k: sum((v.get(k) or 0) * (v.get("g") or 0) for v in c.values()) for k in ("fgm", "fga", "ftm", "fta", "tpm", "stl", "blk", "min")}
        g, mv = t["gp"], {}
        w = lambda k: g / (g + PRIOR[k])
        for k in ("tpm", "stl", "blk"):              # per minute, then back to his current minutes
            if cs["min"]:
                now = t[k] / t["min"]; car_r = cs[k] / cs["min"]
                new = (w(k) * now + (1 - w(k)) * car_r) * t["min"]
                d = new - t[k]
                if k == "tpm":
                    t["pts"] += 3 * d; t["fgm"] += d; t["fga"] += d / .36   # a three made / missed changes points and shots
                t[k] = new
                if abs(d / g) >= .15:
                    mv[k] = [round((new - d) / g, 1), round(new / g, 1)]
        for m, a, k in (("fgm", "fga", "fg"), ("ftm", "fta", "ft")):
            if t[a] and cs[a]:
                now = t[m] / t[a]; car_r = cs[m] / cs[a]
                new = w(k) * now + (1 - w(k)) * car_r
                d = new * t[a] - t[m]
                t["pts"] += (2 if k == "fg" else 1) * d; t[m] += d
                if abs(new - now) >= .015:
                    mv[k] = [round(now, 3), round(new, 3)]
        out_m[n] = mv
    R = ranks_tot(tot)
    return {n: {"rank": q["rank"], "v": q["v"], "moves": out_m.get(n, {})} for n, q in R.items()}


def shooting(fgm, fga, ftm, fta):
    return {"fg": round(fgm / fga, 3) if fga else None, "ft": round(ftm / fta, 3) if fta else None}


CAT = [("pts", "pts"), ("reb", "reb"), ("ast", "ast"), ("tpm", "3s"), ("stl", "stl"), ("blk", "blk")]


def n_(x):
    return str(int(x)) if float(x).is_integer() else f"{x:.1f}"


SCALE = {"pts": 4.5, "reb": 2.5, "ast": 2, "tpm": 1.2, "stl": .9, "blk": .9}   # roughly one game-to-game spread


def vs_usual(g, a, up):
    """The 2–3 categories that moved most against his average, in the night's direction ("19 pts (avg 23.8)")."""
    d = []
    for k, lab in CAT:
        z = (g[k] - a[k]) / SCALE[k]
        if (z > 0) == up and abs(z) >= 1:
            d.append((abs(z), f"{n_(g[k])} {lab} (avg {a[k]})"))
    d.sort(reverse=True)
    top = {x for _, x in d[:3]}
    out = [x for _, x in sorted(d, key=lambda y: [l for _, l in CAT].index(y[1].split(" (")[0].split(" ", 1)[1])) if x in top]   # pts, reb, ast… order
    fg, fga = g["fgm"], g["fga"]
    pa = a["fgm"] / a["fga"] if a["fga"] else 0
    if fga >= 8 and pa and abs(fg / fga - pa) >= .08 and (fg / fga > pa) == up:
        out.append(f"{int(fg)}-of-{int(fga)} FG")
    if not up and g["tov"] >= a["tov"] + 2:
        out.append(f"{int(g['tov'])} turnovers")
    return out


WORD = {"pts": "points", "reb": "rebounds", "ast": "assists", "tpm": "threes", "stl": "steals", "blk": "blocks"}


def and_(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def auto_game(e, why, g, prev, wo, tm_inj, n_next=None, core=False):
    """Template note in three short sentences: the message first, then one line of proof, then what to watch.
    Said against the player's own average and role, never a bare box score."""
    nm = last_name(e["player"])
    a = avg(prev)
    mins = int(g["min"])
    min_same = abs(g["min"] - a["min"]) < MIN_DELTA
    nx = f" {n_next} games next week." if n_next else ""
    out_now = {i["name"]: i for i in tm_inj if i["status"] in ("Out", "Day-To-Day", "Suspension")}
    up = sorted([w for w in wo if w["teammate"] in out_now and w["without"] - w["with"] >= WO_DELTA and w.get("games_with", 2) >= 2],
                key=lambda w: w["without"] - w["with"], reverse=True)
    good, bad = "big night" in why, "bad night" in why
    # the one category that moved most, and the shooting if it stood out
    best = None
    for k in WORD:
        z = (g[k] - a[k]) / SCALE[k]
        if (good and z >= 1) or (bad and z <= -1):
            if not best or abs(z) > best[0]:
                best = (abs(z), k)
    pa = a["fgm"] / a["fga"] if a["fga"] else 0
    fg = (g["fga"] >= 8 and pa and abs(g["fgm"] / g["fga"] - pa) >= .08 and (g["fgm"] / g["fga"] > pa) == good)
    shot = f"{int(g['fgm'])}-of-{int(g['fga'])} shooting"
    stat = f"{n_(g[best[1]])} {WORD[best[1]]} against his {a[best[1]]} average" if best else ""
    # trend: last 3 games against the earlier ones, only when it runs the same way as tonight
    trend, tr = 0, ""
    if len(prev) >= 4:
        last3 = prev[-2:] + [g]
        v3, v0 = sum(fval(r) for r in last3) / 3, sum(fval(r) for r in prev[:-2]) / len(prev[:-2])
        if abs(v3 - v0) >= 8 and ((good and v3 > v0) or (bad and v3 < v0) or why == ["steady"]):
            trend = 1 if v3 > v0 else -1
            tr = f"{and_([n_(r['pts']) for r in last3])} points in his last three games, after {round(sum(r['pts'] for r in prev[:-2]) / len(prev[:-2]), 1)} per game before"

    if g["min"] > a["min"] and not min_same and up:
        w = up[0]; mate = last_name(w["teammate"]); r = out_now[w["teammate"]].get("return", "")
        return (f"Bigger role while {mate} is out. {mins} minutes tonight; he averages {w['without']} without {mate} "
                f"and {w['with']} with him. " + ((f"ESPN estimates {mate} back around {md(r)}; expect the extra minutes until then." if r
                 else f"Expect the extra minutes while {mate} is out.") if core else
                (f"ESPN estimates {mate} back around {md(r)}; useful until then." if r else f"Useful while {mate} is out.")) + nx)
    if "moved into the starting five" in why:
        if up:
            mate = last_name(up[0]["teammate"])
            return f"Starting while {mate} is out. He played {mins} minutes in the starting five; expect the bench again when {mate} returns."
        return f"New starter, no injury behind it. He started and played {mins} minutes (usually {a['min']}). Watch whether he keeps the spot."
    if "came off the bench" in why:
        return f"Moved to the bench. He came off the bench for {mins} minutes after mostly starting. Watch whether the starting spot is gone."
    if "back after missing games" in why:
        return (f"Back from missed games with no limit: {mins} minutes, his usual load." if min_same else
                f"Back from missed games, minutes limited. He played {mins} minutes (usually {a['min']}); watch the next game.")
    if not min_same and g["min"] > a["min"]:
        return f"More minutes, no clear reason. He played {mins} minutes (usually {a['min']}) with no injury in the data behind it. One game is not a new role yet."
    if not min_same:
        return f"Fewer minutes, no clear reason. He played {mins} minutes (usually {a['min']}) with no injury in the data behind it. If the next game is short too, his role may be shrinking."
    if bad and trend:
        head = "Shooting slump, not a role change." if fg else "Quiet stretch, not a role change."
        return f"{head} He still played {mins} minutes but has {tr}" + (f", with {shot} tonight." if fg else ".") + \
               " Nothing changes while his minutes hold."
    if good and trend:
        return f"Hot stretch in the same role. He has {tr}, on unchanged minutes ({mins} tonight). Watch whether it holds."
    if bad:
        return f"One quiet night, role unchanged. {stat[:1].upper() + stat[1:] if stat else 'Below his averages'}" + \
               (f", on {shot}" if fg else "") + f", in his usual {mins} minutes. Nothing to act on."
    if good:
        return f"One big night, role unchanged. {stat[:1].upper() + stat[1:] if stat else 'Above his averages'}" + \
               (f", on {shot}" if fg else "") + f", in his usual {mins} minutes. Expect him back near his averages."
    if trend:
        return (f"{'Scoring up' if trend > 0 else 'Scoring down'} in the same role. He has {tr}, on unchanged minutes. Watch whether it "
                + ("holds." if trend > 0 else "turns into fewer minutes."))
    return f"Normal night. {mins} minutes, close to his {a['min']} average; no change in role."


def main():
    rows = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r.get("played")]
    inj = load(os.path.join(RAW, "espn_injuries.json"), [])
    ros = load(os.path.join(RAW, "espn_rosters.json"), {})
    own = load(os.path.join(RAW, "espn_ownership.json"), {})
    news = load(os.path.join(RAW, "news.json"), {}).get("players", {})
    sched = load(os.path.join(RAW, "espn_schedule_cache.json"), {})
    lg = load(os.path.join(LEAGUE, "rosters.json"), {})
    owner = {n: t for t, pl in (lg.get("teams") or {}).items() for n in pl}
    for t, pl in (lg.get("il") or {}).items():
        for n in pl:
            owner[n] = t
    st = load(STATE, {"inj": {}, "team": {}, "done": []})
    adv = load(os.path.join(NBA_SEASON, "advice.json"), {}).get("players", {})
    done = set(st.get("done") or []) | {x.get("id") for v in adv.values() for x in v}   # already written by Claude
    pct = lambda n: (own.get(n) or {}).get("pct") or 0
    # F37: ranks (season and last 14 days, the site's per-game method), game margins, last season, career shooting, Claude's saved view
    last_d = max((r["date"] for r in rows), default="")
    lo14 = (dt.date.fromisoformat(last_d) - dt.timedelta(days=13)).isoformat() if last_d else ""
    RK = ranks(rows, "0000", last_d) if last_d else {}
    RK14 = ranks(rows, lo14, last_d) if last_d else {}
    pts_g = {}
    for r in rows:
        pts_g.setdefault(r["gid"], {}).setdefault(r["team"], 0)
        pts_g[r["gid"]][r["team"]] += r["pts"] or 0
    margin = lambda r: int(pts_g.get(r["gid"], {}).get(r["team"], 0) - pts_g.get(r["gid"], {}).get(r["opp"], 0))
    PREV = load(os.path.join(os.path.dirname(NBA_SEASON), "2025-26", "season.json"), {}).get("players") or {}
    CAR = load(os.path.join(os.path.dirname(NBA_SEASON), "career.json"), {})
    PST = load(STATE_F, {}).get("players") or {}
    RKA = adjusted(rows, CAR, "0000", last_d) if last_d else {}   # K51
    CR = load(os.path.join(os.path.dirname(NBA_SEASON), "career_ranks.json"), {})       # K52
    NOTES = load(os.path.join(NBA_SEASON, "player_notes.json"), {}).get("players") or {}   # F40

    def seasons_of(n):
        c, r = CAR.get(n) or {}, CR.get(n) or {}
        return [[f"{int(y) - 1}-{y[2:]}", int(v.get("g") or 0), round(v.get("min") or 0, 1), (r.get(y) or {}).get("rank")]
                for y, v in sorted(c.items(), reverse=True) if v.get("g")]

    def last_season(n):
        q = PREV.get(n)
        if not q:
            return None
        g = q.get("g") or 0
        use = lambda x: round((x["fga"] + .44 * x["fta"] + x["tov"]) / x["min"] * 36, 1) if x.get("min") else None   # shots + trips + turnovers per 36: a usage proxy
        return {"gp": g, "min": round(q["min"], 1), "rank": q.get("rank"), "usage36": use(q), **shooting(q["fgm"], q["fga"], q["ftm"], q["fta"]),
                "stl": round(q["stl"], 1), "blk": round(q["blk"], 1), "tov": round(q["tov"], 1)}

    def career_shoot(n):
        c = CAR.get(n) or {}
        g = sum(v.get("g") or 0 for v in c.values())
        if g < 60:
            return None
        t = {k: sum((v.get(k) or 0) * (v.get("g") or 0) for v in c.values()) for k in ("fgm", "fga", "ftm", "fta")}
        return {"games": int(g), **shooting(t["fgm"], t["fga"], t["ftm"], t["fta"])}

    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    for v in by.values():
        v.sort(key=lambda r: r["date"])
    team_dates = {}
    for r in rows:
        team_dates.setdefault(r["team"], set()).add(r["date"])
    I = {i["name"]: i for i in inj}

    def week_games(team, start):
        a = dt.date.fromisoformat(start); out = []
        for k in range(7):
            d = (a + dt.timedelta(days=k)).isoformat(); key = d.replace("-", "")
            for g in sched.get(key, []):
                if team in (g.get("home"), g.get("away")):
                    out.append(d[5:] + (" vs " + g["away"] if g["home"] == team else " @ " + g["home"]))
        return out

    today = dt.date.today()
    nxt = today + dt.timedelta(days=(7 - today.weekday()) % 7 or 7)   # next Monday = next fantasy week
    teams = {}   # team context once (not repeated per player)

    def team_ctx(team):
        if team and team not in teams:
            teams[team] = {"injuries": [{"name": i["name"], "status": i["status"], "return": i.get("return", ""),
                                         "note": i.get("short", "")[:160]}
                                        for i in inj if (ros.get(i["name"]) or {}).get("team") == team],
                           "next_week": week_games(team, nxt.isoformat())}
        return teams.get(team, {"injuries": [], "next_week": []})

    def with_without(name, team, rs):
        wo = []
        for i in team_ctx(team)["injuries"]:
            if i["name"] == name:
                continue
            mate = {r["date"] for r in by.get(i["name"], [])}
            dates = team_dates.get(team, set())
            w = [r["min"] for r in rs if r["date"] in mate]
            x = [r["min"] for r in rs if r["date"] in dates - mate]
            if w and x:
                wo.append({"teammate": i["name"], "with": round(sum(w) / len(w), 1), "without": round(sum(x) / len(x), 1),
                           "games_with": len(w), "games_without": len(x)})
        return wo

    def ctx(name):
        rs = by.get(name, [])
        team = rs[-1]["team"] if rs else (ros.get(name) or {}).get("team", "")
        team_ctx(team)
        wo = [w for w in with_without(name, team, rs) if abs(w["without"] - w["with"]) >= WO_DELTA]
        tt = {k: sum(r[k] for r in rs) for k in ("fgm", "fga", "ftm", "fta")}
        use = round(sum(r["fga"] + .44 * r["fta"] + r["tov"] for r in rs) / max(1, sum(r["min"] for r in rs)) * 36, 1) if rs else None
        return {"team": team, "fantasy_team": owner.get(name, "FA"), "gp": len(rs), "season": avg(rs), "last3": avg(rs[-3:]),
                "rank": {"season": (RK.get(name) or {}).get("rank"), "last14": (RK14.get(name) or {}).get("rank"),
                         "v": (RK.get(name) or {}).get("v"), "of": len(RK),
                         **({"adjusted": (RKA.get(name) or {}).get("rank"), "luck": RKA[name]["moves"]} if (RKA.get(name) or {}).get("moves") else {})},
                "shooting": shooting(**tt), "usage36": use, "last_season": last_season(name), "career": career_shoot(name),
                "minutes": [[r["date"][5:], int(r["min"]), r["opp"], "S" if r["starter"] else "B", margin(r), int(r.get("pf") or 0)] for r in rs[-6:]],
                "starts": sum(1 for r in rs if r["starter"]), "injury": I.get(name, {}).get("status", ""),
                "with_without": wo, "news": [x["t"][:160] for x in (news.get(name) or [])[:2]],
                "espn_rostered_pct": (own.get(name) or {}).get("pct"), "view": PST.get(name),
                "seasons": seasons_of(name), "notes": NOTES.get(name)}

    # F41 pilot: my team (+ IL) + the best free agents by season per-game rank (neutral list, G12) + extra names; only they go to Claude
    pc = load(PILOT_F, {})
    me = lg.get("my_team", "")
    fa_rank = [n for n in sorted(RK, key=lambda n: RK[n]["rank"]) if n not in owner and RK[n]["gp"] >= 3]
    PILOT = set((lg.get("teams") or {}).get(me, [])) | set((lg.get("il") or {}).get(me, [])) | set(fa_rank[:pc.get("fa", PILOT_FA)]) | set(pc.get("extra") or [])
    RV = rules_version()

    cand, auto = [], []   # cand: (score, event) for Claude; auto: (id, player, kind, date, text)
    # 1) games: the latest night in the box file
    last = max((r["date"] for r in rows), default="")
    for name, rs in by.items():
        g = rs[-1]
        if g["date"] != last or len(rs) < 4:
            continue
        prev = rs[:-1]; a = avg(prev)
        rostered = name in owner
        if not (rostered or g["min"] >= 20 or pct(name) >= 3):
            continue
        why = []
        if abs(g["min"] - a["min"]) >= MIN_DELTA:
            why.append(f"minutes {int(g['min'])} vs {a['min']} avg")
        fv, fa = fval(g), sum(fval(r) for r in prev) / len(prev)
        if fv - fa >= VAL_DELTA:
            why.append("big night")
        elif fa - fv >= VAL_DELTA:
            why.append("bad night")
        s_prev = sum(1 for r in prev if r["starter"]) / len(prev)
        tdates = sorted(d for d in team_dates.get(g["team"], set()) if d < g["date"])
        if tdates and tdates[-1] not in {r["date"] for r in prev}:
            why.append("back after missing games")
        if g["starter"] and s_prev < .5:
            why.append("moved into the starting five")
        elif not g["starter"] and s_prev >= .5:
            why.append("came off the bench")
        if not why and not rostered:
            continue
        eid = f"game:{name}:{g['date']}"
        tm = team_ctx(g["team"])
        wo = with_without(name, g["team"], rs)
        e = {"id": eid, "kind": "game", "date": g["date"], "player": name, "team": g["team"]}
        auto.append((eid, name, "game", g["date"], auto_game(e, why or ["steady"], g, prev, wo, tm["injuries"], len(tm["next_week"]), pct(name) >= 50)))
        if eid in done:
            continue
        if not why:      # steady night: the template note is enough (F37); a player without a recent view gets a "review" event instead
            continue
        explained = any(w["without"] - w["with"] >= 4 for w in wo
                        if (I.get(w["teammate"]) or {}).get("status") in ("Out", "Day-To-Day", "Suspension"))
        score = (3 if rostered else 0) + (2 if any(w in why for w in ("moved into the starting five", "came off the bench")) else 0) \
            + (2 if explained else 0) + (1 if any(w in why for w in ("big night", "bad night")) else 0) \
            + (1 if why[0].startswith("minutes") else 0) + (1 if "back after missing games" in why else 0) + min(pct(name), 100) / 50
        if True:   # all events go to Claude (the template note stays as a fallback until Claude writes)
            must = explained or any(w in why for w in ("moved into the starting five", "came off the bench", "back after missing games"))
            cand.append((score, dict(e, why=why, must=must, line={**{k: g[k] for k in KEYS + ["starter", "opp"]}, "pf": int(g.get("pf") or 0), "margin": margin(g)}, ctx=ctx(name))))

    # 2) injuries: newly Out → the player + teammates whose minutes rise without him
    prev_inj = st.get("inj") or {}
    first = not prev_inj      # first run: just remember who is out, no flood of "new" injuries

    def relevant(n):
        rs = by.get(n, [])
        return n in owner or pct(n) >= 3 or (rs and sum(r["min"] for r in rs) / len(rs) >= 20)
    for i in ([] if first else inj):
        n = i["name"]
        if i.get("status") != "Out" or prev_inj.get(n) == "Out":
            continue
        team = (ros.get(n) or {}).get("team", "")
        eid = f"injury:{n}:{i.get('date', '')}"
        mates = []
        mate_dates = {r["date"] for r in by.get(n, [])}
        for m, rs in by.items():
            if m == n or not rs or rs[-1]["team"] != team:
                continue
            w = [r["min"] for r in rs if r["date"] in mate_dates]
            x = [r["min"] for r in rs if r["date"] not in mate_dates]
            if w and x and sum(x) / len(x) - sum(w) / len(w) >= 4 and relevant(m):
                mates.append({"player": m, "with": round(sum(w) / len(w), 1), "without": round(sum(x) / len(x), 1)})
        if not (relevant(n) or mates):
            continue
        r = i.get("return", "")
        short = bool(r) and (dt.date.fromisoformat(r[:10]) - today).days <= SHORT_DAYS
        t = f"{last_name(n)} is out ({i.get('short', '')[:140].rstrip()})" + (f"; ESPN estimates a return around {md(r)}." if r else ".")
        auto.append((eid, n, "injury", i.get("date", ""), t))
        for m in mates:
            auto.append((eid + ">" + m["player"], m["player"], "injury", i.get("date", ""),
                         f"With {n} out: {last_name(m['player'])} has averaged {m['without']} minutes without him ({m['with']} with)."
                         + (f" ESPN estimates {last_name(n)} back around {md(r)}." if r else "")))
        if eid in done or short:   # a rest day / one-game absence: the template note says it, no Claude take (F37 2.4)
            continue
        team_ctx(team)
        cand.append((100, {"id": eid, "kind": "injury", "must": True, "date": i.get("date", ""), "player": n, "team": team,
                           "why": [f"Out: {i.get('short', '')[:160]}", f"ESPN return estimate {r}"],
                           "affected": mates, "ctx": ctx(n)}))
    # 3) trades: NBA team changed
    prev_team = st.get("team") or {}
    for n, v in ros.items():
        t0, t1 = prev_team.get(n), v.get("team")
        if t0 and t1 and t0 != t1:
            eid = f"trade:{n}:{t0}>{t1}"
            auto.append((eid, n, "trade", today.isoformat(), f"{last_name(n)} moved from {t0} to {t1}."))
            if eid not in done:
                team_ctx(t1)
                cand.append((100, {"id": eid, "kind": "trade", "must": True, "date": today.isoformat(), "player": n, "team": t1,
                                   "why": [f"moved {t0} → {t1}"], "ctx": ctx(n)}))

    # Claude's pick: game events are chosen once per night (so the evening run does not pick the next batch)
    picked = st.get("picked") or {}
    cand.sort(key=lambda x: -x[0])
    frozen = any(i in done for i in picked.get(last, []))   # Claude already wrote for this night → keep its pick
    if last and not frozen:
        picked = {last: [e["id"] for s, e in cand if e["kind"] == "game"][:CLAUDE_MAX]}
    keep = set(picked.get(last, []))
    ev = [e for s, e in cand if e["kind"] != "game" or e["id"] in keep][:CLAUDE_MAX]
    skipped = 0   # F41 (Serhat 3 Kas, düzeltme): günlük çalıştırma geniş kalır; pilot set sadece kural değişince yeniden yazılır

    # F37 coverage: every rostered player and the best free agents (neutral: season per-game rank) get a fresh view at least weekly
    in_ev = {e["player"] for e in ev}
    old_rules = lambda n: n in PILOT and PST.get(n) and (PST[n].get("rv") or 0) < RV      # F41: written under older rules → rewrite (pilot only)
    stale = lambda n: not PST.get(n) or (PST[n].get("at", "")[:10] < (today - dt.timedelta(days=REVIEW_DAYS)).isoformat()) or old_rules(n)
    fa_top = [n for n in fa_rank][:FA_REVIEW]
    pool_r = sorted({n for n in owner} | set(fa_top) | PILOT, key=lambda n: (not old_rules(n), n not in PILOT, n not in owner, (RK.get(n) or {}).get("rank", 999)))   # pilot rewrites first
    rev = []
    for n in pool_r:
        eid = f"review:{n}:{today.isoformat()}" + (f":v{RV}" if old_rules(n) else "")   # F41: a rules rewrite is a new event
        if n in in_ev or eid in done or not stale(n) or not by.get(n):
            continue
        rev.append({"id": eid, "kind": "review", "date": today.isoformat(), "player": n, "team": by[n][-1]["team"],
                    "why": ["no view yet" if not PST.get(n) else f"rules v{RV} (view written under v{PST[n].get('rv') or 0})"
                            if old_rules(n) else f"view from {PST[n].get('at', '')[:10]}"], "ctx": ctx(n)})
        if len(rev) >= REVIEW_MAX:
            break
    ev += rev

    # groups: players of the same team whose minutes rose with the same teammate(s) out (one shared team note)
    groups = {}
    for e in ev:
        if e["kind"] != "game":
            continue
        out = sorted(w["teammate"] for w in e["ctx"]["with_without"] if w["without"] - w["with"] >= 4
                     and (I.get(w["teammate"]) or {}).get("status") in ("Out", "Day-To-Day", "Suspension"))
        if out:
            groups.setdefault((e["team"], tuple(out)), []).append(e["player"])
    grp = [{"id": f"team:{t}:{last}:" + "+".join(last_name(x) for x in o), "team": t, "absent": list(o), "players": p}
           for (t, o), p in groups.items() if len(p) >= 2]

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # compact (Claude reads this file: fewer tokens); one team / group / event per line
    J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    tms = {t: teams[t] for t in sorted({e["team"] for e in ev}) if t in teams}
    with open(OUT, "w", encoding="utf-8") as f:
        f.write('{"updated":%s,"rules":%d,"pilot":%s,"last_night":%s,\n"teams":{%s},\n"groups":[%s],\n"events":[%s]}\n' % (
            J(now), RV, J(sorted(PILOT)), J(last), ",\n".join(J(t) + ":" + J(v) for t, v in tms.items()),
            ",\n".join(J(g) for g in grp), ",\n".join(J(e) for e in ev)))

    # template notes: keep the first `at` of an id, newest AUTO_KEEP per player
    A = load(AUTO, {}).get("players") or {}
    for eid, n, kind, date, text in auto:
        L = A.setdefault(n, [])
        old = next((x for x in L if x["id"] == eid), None)
        if old:
            old["text"] = text[:1].upper() + text[1:]
        else:
            L.append({"id": eid, "kind": kind, "date": date, "at": now, "text": text[:1].upper() + text[1:]})
    for n in A:
        A[n] = sorted(A[n], key=lambda x: (x.get("date", ""), x.get("at", "")), reverse=True)[:AUTO_KEEP]
    json.dump({"updated": now, "players": A}, open(AUTO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    st["inj"] = {i["name"]: i.get("status", "") for i in inj}
    st["team"] = {n: v.get("team") for n, v in ros.items()}
    st["picked"] = picked
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("olaylar:", len(ev), "·", ", ".join(f"{k}={sum(1 for e in ev if e['kind'] == k)}" for k in ("game", "injury", "trade", "review")),
          "· gruplar:", len(grp), "· şablon not:", len(auto), f"· pilot {len(PILOT)} oyuncu · kural v{RV} (yeniden yazılacak pilot: {sum(1 for e in rev if e['id'].endswith(f':v{RV}'))})")


if __name__ == "__main__":
    main()
