"""Geçen sezonun maç maç box score'ları (Serhat 5 Kas: "geleceği tahmin etmek için geçmişte ne olduğunu kapsamlı tutmalıyız").
Bir kez çekilir; biten sezon değişmez. Çıktı: data/nba/<sezon>/box.jsonl (bu sezonun box.jsonl'iyle aynı satır biçimi: oynamayanlar
"played": false + DNP sebebiyle, yani sakatlık / dinlenme / koç kararı geçmişi de buradan çıkar).

  python collectors/history.py 2025-26            # eksik maçları çeker (yarıda kalırsa sonraki koşu devam eder)
Süre sınırı: MAX_MIN dakika (Actions); her 100 maçta dosyaya yazar."""
import datetime as dt, json, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from core import http_json  # noqa: E402

SITE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
ABBR = {"GS": "GSW", "NY": "NYK", "SA": "SAS", "NO": "NOP", "UTAH": "UTA", "WSH": "WAS", "PHO": "PHX"}
SEASONS = {"2025-26": ("2025-10-21", "2026-04-12"), "2024-25": ("2024-10-22", "2025-04-13")}
MAX_MIN = 35


def tri(a):
    return ABBR.get(a, a)


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def pair(v):
    try:
        m, a = str(v).split("-")
        return int(m), int(a)
    except ValueError:
        return 0, 0


def game_rows(g):
    b = http_json(f"{SITE}/summary?event={g['id']}")
    if not b:
        return None
    out = []
    for tb in b.get("boxscore", {}).get("players", []):
        team = tri(tb["team"]["abbreviation"])
        opp = g["away"] if team == g["home"] else g["home"]
        st = (tb.get("statistics") or [{}])[0]
        lab = [x.upper() for x in (st.get("labels") or [])]
        col = lambda s, n: s[lab.index(n)] if n in lab and lab.index(n) < len(s) else "0"
        for ath in st.get("athletes", []):
            a_ = ath.get("athlete") or {}
            nm = a_.get("displayName") or a_.get("fullName") or a_.get("shortName")
            if not nm:
                continue
            s = ath.get("stats") or []
            fgm, fga = pair(col(s, "FG")); tpm, tpa = pair(col(s, "3PT")); ftm, fta = pair(col(s, "FT"))
            mins = num(col(s, "MIN"))
            played = bool(s) and not ath.get("didNotPlay") and mins > 0
            out.append({"gid": g["id"], "date": g["date"], "team": team, "opp": opp, "home": team == g["home"],
                        "name": nm, "starter": bool(ath.get("starter")), "played": played,
                        "dnp": "" if played else (ath.get("reason") or "DNP"), "min": mins, "pf": num(col(s, "PF")),
                        "pts": num(col(s, "PTS")), "reb": num(col(s, "REB")), "ast": num(col(s, "AST")), "stl": num(col(s, "STL")),
                        "blk": num(col(s, "BLK")), "tpm": tpm, "tpa": tpa, "fgm": fgm, "fga": fga, "ftm": ftm, "fta": fta,
                        "tov": num(col(s, "TO")), "pm": num(col(s, "+/-"))})
    return out


def main(season):
    a, z = (dt.date.fromisoformat(x) for x in SEASONS[season])
    d_out = os.path.join(ROOT, "data", "nba", season)
    os.makedirs(d_out, exist_ok=True)
    box_p, sch_p = os.path.join(d_out, "box.jsonl"), os.path.join(d_out, "schedule.json")
    sched = json.load(open(sch_p)) if os.path.exists(sch_p) else {}
    t0 = time.time()
    d = a
    while d <= z:
        k = d.isoformat()
        if k not in sched:
            j = http_json(f"{SITE}/scoreboard?dates={d:%Y%m%d}&limit=50")
            if j is not None:
                sched[k] = [{"id": e["id"], **{x["homeAway"]: tri(x["team"]["abbreviation"]) for x in e["competitions"][0]["competitors"]},
                             "type": (e.get("season") or {}).get("type")} for e in j.get("events", [])]
            time.sleep(0.1)
        d += dt.timedelta(days=1)
    json.dump(sched, open(sch_p, "w"), separators=(",", ":"))
    have = set()
    if os.path.exists(box_p):
        have = {json.loads(l)["gid"] for l in open(box_p) if l.strip()}
    todo = [dict(g, date=k) for k, gs in sorted(sched.items()) for g in gs if g["id"] not in have and g.get("type") in (2, None)]
    print(f"{season}: {sum(len(v) for v in sched.values())} maç takvimde, {len(have)} var, {len(todo)} çekilecek")
    buf, n = [], 0
    with open(box_p, "a") as f:
        for g in todo:
            if time.time() - t0 > MAX_MIN * 60:
                print("süre doldu; kalan bir sonraki koşuda")
                break
            try:
                r = game_rows(g)
            except Exception as e:   # tek bozuk maç bütün koşuyu düşürmesin
                print(f"{g['id']} {g['date']}: {type(e).__name__} {e}")
                r = None
            if r:
                buf += r
                n += 1
            if len(buf) > 2000:
                f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in buf)); f.flush(); buf = []
            time.sleep(0.2)
        f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in buf))
    print(f"{n} maç yazıldı")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025-26")
