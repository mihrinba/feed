"""NBA.com box score'larından ilk beşin gerçek pozisyonları (PG / SG / SF / PF / C).
ESPN box score'u ve kadroları sadece G / F / C verir; Games sekmesindeki Pos kolonu bunu kullanır.
Çıktı: data/nba/<sezon>/raw/nba_starter_pos.json = {"games": {gameId: {"date": "YYYY-MM-DD", "teams": [..], "pos": {oyuncu: "PG"}}}}
Biten maçlar bir kez çekilir (önbellek). Hata olursa sessizce eski dosya kalır; hat'ı durdurmaz."""
import datetime as dt, json, os, sys, time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, PREV_LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, BOX, SEASON  # noqa: E402  sezon klasörleri
OUT = os.path.join(RAW, "nba_starter_pos.json")
SCHED = "https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json"
BOX = "https://cdn.nba.com/static/json/liveData/boxscore/boxscore_{}.json"
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
     "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9", "Origin": "https://www.nba.com", "Referer": "https://www.nba.com/"}
ESPN = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"


def get(url):
    r = requests.get(url, headers=H, timeout=25)
    r.raise_for_status()
    return r.json()


def depth_charts():
    """ESPN takım derinlik şemaları: oyuncu → PG/SG/SF/PF/C (listelendiği en üst sıradaki pozisyon). NBA.com açılmazsa yedek."""
    out = {}
    tl = get(f"{ESPN}/teams")
    for t in tl["sports"][0]["leagues"][0]["teams"]:
        try:
            j = get(f"{ESPN}/teams/{t['team']['id']}/depthcharts")
        except Exception as e:
            print("depth yok", t["team"]["abbreviation"], e); continue
        best = {}
        for ch in j.get("depthchart") or []:
            for key, slot in (ch.get("positions") or {}).items():
                ab = ((slot.get("position") or {}).get("abbreviation") or key).upper()
                for i, a in enumerate(slot.get("athletes") or []):
                    n = a.get("displayName") or (a.get("athlete") or {}).get("displayName")
                    if n and (n not in best or i < best[n][1]):
                        best[n] = (ab, i)
        out.update({n: v[0] for n, v in best.items()})
        time.sleep(0.1)
    return out


def main(limit=150):
    settings = json.load(open(os.path.join(LEAGUE, "settings.json")))
    start = settings.get("season_start", "2026-10-20")
    cache = json.load(open(OUT)) if os.path.exists(OUT) else {"games": {}}
    try:
        dc = depth_charts()
        if dc:
            cache["depth"] = dc
    except Exception as e:
        cache["depth_error"] = f"{type(e).__name__}: {str(e)[:200]}"
    try:
        sch = get(SCHED)
    except Exception as e:      # NBA.com may refuse cloud IPs: keep the depth charts
        cache["error"] = f"{dt.datetime.utcnow():%Y-%m-%d %H:%M} {type(e).__name__}: {str(e)[:300]}"
        json.dump(cache, open(OUT, "w"), ensure_ascii=False, indent=0); print("NBA.com yok:", e); return
    todo = []
    for gd in sch["leagueSchedule"]["gameDates"]:
        for g in gd.get("games", []):
            d = (g.get("gameDateEst") or g.get("gameDateTimeEst") or "")[:10]
            if d >= start and g.get("gameStatus") == 3 and g["gameId"] not in cache["games"]:
                todo.append((d, g["gameId"]))
    n = 0
    for d, gid in sorted(todo)[:limit]:
        try:
            b = get(BOX.format(gid))["game"]
        except Exception as e:
            print("box yok", gid, e); continue
        pos = {}
        for side in ("awayTeam", "homeTeam"):
            for p in b[side].get("players", []):
                if str(p.get("starter")) == "1" and p.get("position"):
                    pos[p["name"]] = p["position"]
        cache["games"][gid] = {"date": d, "teams": [b["awayTeam"]["teamTricode"], b["homeTeam"]["teamTricode"]], "pos": pos}
        n += 1
        time.sleep(0.2)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cache.pop("error", None)
    json.dump(cache, open(OUT, "w"), ensure_ascii=False, indent=0)
    print(f"NBA.com pozisyonları: {n} yeni maç, toplam {len(cache['games'])}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:      # never break the pipeline; the reason is kept in the file for debugging
        print("NBA.com pozisyonları alınamadı:", e)
        c = json.load(open(OUT)) if os.path.exists(OUT) else {"games": {}}
        c["error"] = f"{dt.datetime.utcnow():%Y-%m-%d %H:%M} {type(e).__name__}: {str(e)[:300]}"
        os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(c, open(OUT, "w"), ensure_ascii=False, indent=0)
        sys.exit(0)
