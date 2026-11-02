"""F22 · olay tespiti (yapay zekâ yok, bedava): oyuncu olaylarını bulur, her olaya şablon not yazar ve Claude'un
yorumlayacaklarını seçer.
Olaylar:
  game    — son biten maç gecesinde kayda değer maç: dakika ±5 (ortalamaya göre), ortalamadan çok iyi / kötü gece,
            ilk 5'e girdi / düştü, kaçırdığı maçlardan döndü. Ligdeki kadrolar + öne çıkan FA'lar (20+ dk ya da ESPN'de %3+).
            Ligdeki kadrolarda olup sakin geçen maç da şablon not alır ("steady"; Claude'a gitmez).
  injury  — ESPN sakatlık listesinde yeni "Out" olan oyuncu + etkilenen takım arkadaşları (o yokken dakikası 4+ artanlar).
  trade   — ESPN kadrosunda NBA takımı değişen oyuncu.
İki katman:
  auto_takes.json — her olay için veriden üretilen kısa şablon not (bedava, herkes için; sitede "Quick note").
  events.json     — Claude'un yazacağı olaylar (en çok CLAUDE_MAX, öncelik puanına göre; bir gecenin seçimi bir kez yapılır,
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
CLAUDE_MAX = 35      # Claude'un bir çalıştırmada yazacağı en çok olay
AUTO_KEEP = 3        # oyuncu başına saklanan şablon not
MIN_DELTA, VAL_DELTA, WO_DELTA = 5, 10, 3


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


def auto_game(e, why, g, prev, wo, tm_inj, n_next=None):
    """Template note answering the reader's question: did anything change, why, for how long, what to watch.
    Never a bare box score: everything is said against his own average / role."""
    nm = last_name(e["player"])
    a = avg(prev)
    role_same = (g["starter"] == (sum(r["starter"] for r in prev) / len(prev) >= .5)) if prev else True
    min_same = abs(g["min"] - a["min"]) < MIN_DELTA
    nx = f" {n_next} games next week." if n_next else ""
    out_now = {i["name"]: i for i in tm_inj if i["status"] in ("Out", "Day-To-Day", "Suspension")}
    up = sorted([w for w in wo if w["teammate"] in out_now and w["without"] - w["with"] >= WO_DELTA and w.get("games_with", 2) >= 2],
                key=lambda w: w["without"] - w["with"], reverse=True)
    good, bad = "big night" in why, "bad night" in why
    # 1) what happened, against his own numbers
    if good or bad:
        cats = vs_usual(g, a, good)
        t = (f"{'Above' if good else 'Below'} his usual: " + ", ".join(cats) + ".") if cats else \
            f"{'A strong' if good else 'A quiet'} all-round night against his averages."
        if not min_same:
            t += f" {int(g['min'])} minutes (avg {a['min']})."
    elif why == ["steady"]:
        t = ""
    else:
        t = f"{int(g['min'])} minutes (avg {a['min']})."
    # trend: the last 3 games against the earlier ones, only when it runs the same way as tonight (a slump / a hot run)
    trend = 0
    if len(prev) >= 4:
        last3 = prev[-2:] + [g]
        v3, v0 = sum(fval(r) for r in last3) / 3, sum(fval(r) for r in prev[:-2]) / len(prev[:-2])
        if abs(v3 - v0) >= 8 and ((good and v3 > v0) or (bad and v3 < v0) or why == ["steady"]):
            trend = 1 if v3 > v0 else -1
            t += f" Last 3 games: {', '.join(n_(r['pts']) for r in last3)} pts, after {round(sum(r['pts'] for r in prev[:-2]) / len(prev[:-2]), 1)} per game before."
    # 2) why  3) how long  4) what it means
    if g["min"] > a["min"] and not min_same and up:
        w = up[0]; r = out_now[w["teammate"]].get("return", "")
        t += f" The extra minutes come from {w['teammate']}'s absence: {w['without']} without him, {w['with']} with him."
        t += (f" ESPN estimates {last_name(w['teammate'])} back around {md(r)}; relevant until then, then watch his minutes." if r
              else f" Relevant while {last_name(w['teammate'])} is out.") + nx
    elif "moved into the starting five" in why:
        t += " He moved into the starting five" + (", with no injury in the data to explain it: watch whether he keeps the spot." if not up
                                                  else f" with {up[0]['teammate']} out; likely back to the bench when he returns.")
    elif "came off the bench" in why:
        t += " He came off the bench after mostly starting; watch whether the starting spot is gone."
    elif "back after missing games" in why:
        t += " He was back after missing games; " + ("full minutes, so no restriction showed." if min_same else "minutes were limited, watch the next game.")
    elif not min_same and g["min"] > a["min"]:
        t += " No clear reason in the data for the extra minutes; one game is not a new role yet."
    elif not min_same:
        t += " No injury in the data explains the drop; if the next game is also short, the role may be shrinking."
    elif (good or bad) and trend:
        t += f" Minutes ({int(g['min'])}) and role have not changed, so this is " + \
             ("a hot run in the same role." if good else "a slump, not a role change; watch whether the minutes start to slip.")
    elif good or bad:
        t += f" Minutes ({int(g['min'])}) and role were normal, so this is {'a hot night' if good else 'a cold night'}, not a role change: " \
             + ("expect him back near his averages." if good else "nothing to act on while the minutes hold.")
    else:
        t = f"Normal night: {int(g['min'])} minutes {'starting' if g['starter'] else 'off the bench'}, close to his {a['min']} average." + t
        if trend:
            t += " Same role, so " + ("the scoring jump is coming from his own play; watch whether it holds." if trend > 0
                                       else "the dip is not about playing time; watch whether the minutes start to slip.")
    return t.strip()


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
        return {"team": team, "fantasy_team": owner.get(name, "FA"), "gp": len(rs), "season": avg(rs), "last3": avg(rs[-3:]),
                "minutes": [[r["date"][5:], int(r["min"]), r["opp"], "S" if r["starter"] else "B"] for r in rs[-6:]],
                "starts": sum(1 for r in rs if r["starter"]), "injury": I.get(name, {}).get("status", ""),
                "with_without": wo, "news": [x["t"][:160] for x in (news.get(name) or [])[:2]],
                "espn_rostered_pct": (own.get(name) or {}).get("pct")}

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
        auto.append((eid, name, "game", g["date"], auto_game(e, why or ["steady"], g, prev, wo, tm["injuries"], len(tm["next_week"]))))
        if not why or eid in done:
            continue
        explained = any(w["without"] - w["with"] >= 4 for w in wo
                        if (I.get(w["teammate"]) or {}).get("status") in ("Out", "Day-To-Day", "Suspension"))
        score = (3 if rostered else 0) + (2 if any(w in why for w in ("moved into the starting five", "came off the bench")) else 0) \
            + (2 if explained else 0) + (1 if any(w in why for w in ("big night", "bad night")) else 0) \
            + (1 if why[0].startswith("minutes") else 0) + (1 if "back after missing games" in why else 0) + min(pct(name), 100) / 50
        if score >= 2:
            cand.append((score, dict(e, why=why, line={k: g[k] for k in KEYS + ["starter", "opp"]}, ctx=ctx(name))))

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
        t = f"{last_name(n)} is out ({i.get('short', '')[:140].rstrip()})" + (f"; ESPN estimates a return around {md(r)}." if r else ".")
        auto.append((eid, n, "injury", i.get("date", ""), t))
        for m in mates:
            auto.append((eid + ">" + m["player"], m["player"], "injury", i.get("date", ""),
                         f"With {n} out: {last_name(m['player'])} has averaged {m['without']} minutes without him ({m['with']} with)."
                         + (f" ESPN estimates {last_name(n)} back around {md(r)}." if r else "")))
        if eid in done:
            continue
        team_ctx(team)
        cand.append((100, {"id": eid, "kind": "injury", "date": i.get("date", ""), "player": n, "team": team,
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
                cand.append((100, {"id": eid, "kind": "trade", "date": today.isoformat(), "player": n, "team": t1,
                                   "why": [f"moved {t0} → {t1}"], "ctx": ctx(n)}))

    # Claude's pick: game events are chosen once per night (so the evening run does not pick the next batch)
    picked = st.get("picked") or {}
    cand.sort(key=lambda x: -x[0])
    frozen = any(i in done for i in picked.get(last, []))   # Claude already wrote for this night → keep its pick
    if last and not frozen:
        picked = {last: [e["id"] for s, e in cand if e["kind"] == "game"][:CLAUDE_MAX]}
    keep = set(picked.get(last, []))
    ev = [e for s, e in cand if e["kind"] != "game" or e["id"] in keep][:CLAUDE_MAX]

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
        f.write('{"updated":%s,"last_night":%s,\n"teams":{%s},\n"groups":[%s],\n"events":[%s]}\n' % (
            J(now), J(last), ",\n".join(J(t) + ":" + J(v) for t, v in tms.items()),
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
    print("olaylar:", len(ev), "·", ", ".join(f"{k}={sum(1 for e in ev if e['kind'] == k)}" for k in ("game", "injury", "trade")),
          "· gruplar:", len(grp), "· şablon not:", len(auto))


if __name__ == "__main__":
    main()
