"""F22 · olay tespiti (yapay zekâ yok, bedava): Claude'un yorum yazacağı olayları ve her olayın bağlam paketini çıkarır.
Olaylar:
  game    — son biten maç gecesinde kayda değer maç: dakika ±6 (ortalamaya göre), ortalamadan çok iyi / kötü gece,
            ilk 5'e girdi / düştü. Ligdeki kadrolar + öne çıkan FA'lar (24+ dk ya da ESPN'de %5+ sahiplik).
  injury  — ESPN sakatlık listesinde yeni "Out" olan oyuncu (önceki çalışmada Out değildi) + etkilenen takım arkadaşları
            (o yokken dakikası 4+ artanlar).
  trade   — ESPN kadrosunda NBA takımı değişen oyuncu.
Her olayın bağlamı: sezon ve son 3 maç ortalaması, dakika ve ilk 5 geçmişi, takımın sakatları (ESPN dönüş tahmini + kısa not),
eksik takım arkadaşı varken / yokken dakika, gelecek hafta maçları, son haber başlıkları, ESPN sahiplik.
Çıktı: data/nba/<sezon>/events.json  {updated, events: [{id, kind, date, player, team, why, ctx}]}  (yorumu bekleyenler)
Durum:  data/nba/<sezon>/events_state.json  (görülen sakatlıklar / takımlar); advice.json'daki id'ler işlenmiş sayılır
Hata olursa eski dosyalar kalır; hattı durdurmaz."""
import datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, NBA_SEASON, RAW, BOX  # noqa: E402

OUT = os.path.join(NBA_SEASON, "events.json")
STATE = os.path.join(NBA_SEASON, "events_state.json")
KEYS = ["min", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta"]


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

    def ctx(name, focus=None):
        rs = by.get(name, [])
        team = rs[-1]["team"] if rs else (ros.get(name) or {}).get("team", "")
        tm_inj = [{"name": i["name"], "status": i["status"], "return": i.get("return", ""), "note": i.get("short", "")[:220]}
                  for i in inj if (ros.get(i["name"]) or {}).get("team") == team and i["name"] != name]
        # minutes with / without each absent teammate (games the team played)
        wo = []
        for i in tm_inj:
            mate = {r["date"] for r in by.get(i["name"], [])}
            dates = team_dates.get(team, set())
            w = [r["min"] for r in rs if r["date"] in mate]
            x = [r["min"] for r in rs if r["date"] in dates - mate]
            if w and x:
                wo.append({"teammate": i["name"], "with": round(sum(w) / len(w), 1), "without": round(sum(x) / len(x), 1), "games_without": len(x)})
        today = dt.date.today()
        nxt = today + dt.timedelta(days=(7 - today.weekday()) % 7 or 7)   # next Monday = next fantasy week
        return {"team": team, "fantasy_team": owner.get(name, "FA"), "gp": len(rs), "season": avg(rs), "last3": avg(rs[-3:]),
                "minutes": [[r["date"][5:], int(r["min"]), r["opp"], "S" if r["starter"] else "B"] for r in rs[-8:]],
                "starts": sum(1 for r in rs if r["starter"]), "injury": I.get(name, {}).get("status", ""),
                "team_injuries": tm_inj, "with_without": wo,
                "next_week": week_games(team, nxt.isoformat()) if team else [],
                "news": [x["t"] for x in (news.get(name) or [])[:3]],
                "espn_rostered_pct": (own.get(name) or {}).get("pct")}

    ev = []
    # 1) games: the latest night in the box file
    last = max((r["date"] for r in rows), default="")
    for name, rs in by.items():
        g = rs[-1]
        if g["date"] != last or len(rs) < 4:
            continue
        prev = rs[:-1]; a = avg(prev)
        relevant = name in owner or g["min"] >= 24 or ((own.get(name) or {}).get("pct") or 0) >= 5
        if not relevant:
            continue
        why = []
        if abs(g["min"] - a["min"]) >= 6:
            why.append(f"minutes {int(g['min'])} vs {a['min']} avg")
        fv, fa = fval(g), sum(fval(r) for r in prev) / len(prev)
        if fv - fa >= 12:
            why.append("big night")
        elif fa - fv >= 12:
            why.append("bad night")
        s_prev = sum(1 for r in prev if r["starter"]) / len(prev)
        tdates = sorted(d for d in team_dates.get(g["team"], set()) if d < g["date"])
        if tdates and tdates[-1] not in {r["date"] for r in prev}:
            why.append("back after missing games")
        if g["starter"] and s_prev < .5:
            why.append("moved into the starting five")
        elif not g["starter"] and s_prev >= .5:
            why.append("came off the bench")
        if why:
            eid = f"game:{name}:{g['date']}"
            if eid not in done:
                ev.append({"id": eid, "kind": "game", "date": g["date"], "player": name, "team": g["team"], "why": why,
                           "line": {k: g[k] for k in KEYS + ["starter", "opp", "pf"]}, "ctx": ctx(name)})
    # 2) injuries: newly Out → the player + teammates whose minutes rise without him
    prev_inj = st.get("inj") or {}
    first = not prev_inj      # first run: just remember who is out, no flood of "new" injuries
    def relevant(n):
        rs = by.get(n, [])
        return n in owner or ((own.get(n) or {}).get("pct") or 0) >= 5 or (rs and sum(r["min"] for r in rs) / len(rs) >= 20)
    for i in ([] if first else inj):
        n = i["name"]
        if i.get("status") != "Out" or prev_inj.get(n) == "Out":
            continue
        team = (ros.get(n) or {}).get("team", "")
        eid = f"injury:{n}:{i.get('date', '')}"
        if eid in done:
            continue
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
        ev.append({"id": eid, "kind": "injury", "date": i.get("date", ""), "player": n, "team": team,
                   "why": [f"Out: {i.get('short', '')[:200]}", f"ESPN return estimate {i.get('return', '')}"],
                   "affected": mates, "ctx": ctx(n)})
    # 3) trades: NBA team changed
    prev_team = st.get("team") or {}
    for n, v in ros.items():
        t0, t1 = prev_team.get(n), v.get("team")
        if t0 and t1 and t0 != t1:
            eid = f"trade:{n}:{t0}>{t1}"
            if eid not in done:
                ev.append({"id": eid, "kind": "trade", "date": dt.date.today().isoformat(), "player": n, "team": t1,
                           "why": [f"moved {t0} → {t1}"], "ctx": ctx(n)})

    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "last_night": last, "events": ev},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    st["inj"] = {i["name"]: i.get("status", "") for i in inj}
    st["team"] = {n: v.get("team") for n, v in ros.items()}
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("olaylar:", len(ev), "·", ", ".join(f"{k}={sum(1 for e in ev if e['kind'] == k)}" for k in ("game", "injury", "trade")))


if __name__ == "__main__":
    main()
