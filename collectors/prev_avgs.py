"""Geçen sezonun maç başı ortalamaları (oyuncu kartı → Season averages, 25-26 satırı) — BBM dosyasında olmayan oyuncular için ESPN'den.
Bir kez çekilir, önbellekte kalır (biten sezon değişmez). Çıktı: data/nba/<önceki sezon>/espn_avgs.json = {oyuncu: {g, min, pts, ...}}.
Hata olursa sessizce eski dosya kalır; hattı durdurmaz."""
import json, os, sys, time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import RAW, PREV_NBA  # noqa: E402

OUT = os.path.join(PREV_NBA, "espn_avgs.json")
URL = "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{}/stats?region=us&lang=en&contentorigin=espn"
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
YEAR = int(os.path.basename(PREV_NBA)[:4]) + 1          # 2025-26 → ESPN season 2026
MAP = {"gamesPlayed": "g", "avgMinutes": "min", "avgPoints": "pts", "avgThreePointFieldGoalsMade": "tpm", "avgRebounds": "reb", "avgAssists": "ast",
       "avgSteals": "stl", "avgBlocks": "blk", "avgTurnovers": "tov", "avgFieldGoalsMade": "fgm", "avgFieldGoalsAttempted": "fga",
       "avgFreeThrowsMade": "ftm", "avgFreeThrowsAttempted": "fta"}
ABBR = {"GP": "g", "MIN": "min", "PTS": "pts", "3PM": "tpm", "REB": "reb", "AST": "ast", "STL": "stl", "BLK": "blk", "TO": "tov"}


def pick(j):
    """ESPN 'averages' category → our keys, for the season row YEAR (regular season)."""
    for cat in j.get("categories") or []:
        if cat.get("name") not in ("averages",):
            continue
        names = cat.get("names") or []
        labels = cat.get("labels") or []
        for row in cat.get("statistics") or []:
            if int((row.get("season") or {}).get("year") or 0) != YEAR:
                continue
            vals = row.get("stats") or []
            out = {}
            for i, v in enumerate(vals):
                k = MAP.get(names[i] if i < len(names) else "") or ABBR.get(labels[i] if i < len(labels) else "")
                lab = labels[i] if i < len(labels) else ""
                try:
                    if lab in ("FG", "FT", "3PT") and "-" in str(v):          # "7.1-15.2" made-attempted
                        m, a = (float(x) for x in str(v).split("-"))
                        pre = {"FG": "fg", "FT": "ft", "3PT": "tp"}[lab]
                        out[pre + "m"], out[pre + "a"] = m, a
                        continue
                    if k:
                        out[k] = float(v)
                except Exception:
                    pass
            if "tpm" not in out and "tpm" in out:
                pass
            out.pop("tpa", None)
            if out.get("g"):
                return out
    return None


def main():
    p = os.path.join(RAW, "espn_rosters.json")
    ros = json.load(open(p)) if os.path.exists(p) else {}
    have = json.load(open(OUT)) if os.path.exists(OUT) else {}
    bbm = os.path.join(PREV_NBA, "season.json")
    known = set((json.load(open(bbm)).get("players") or {}).keys()) if os.path.exists(bbm) else set()
    todo = [(n, v["id"]) for n, v in ros.items() if v.get("id") and n not in have and n not in known]
    print("geçen sezon ortalaması eksik:", len(todo))
    got, err = 0, ""
    for n, pid in todo[:600]:
        try:
            r = requests.get(URL.format(pid), headers=H, timeout=15)
            if r.status_code == 404:
                have[n] = {}; continue
            r.raise_for_status()
            row = pick(r.json())
            have[n] = row or {}
            got += bool(row)
        except Exception as e:
            err = str(e)[:160]
        time.sleep(0.12)
    print("alındı:", got, "hata:", err)
    if got or not os.path.exists(OUT):
        json.dump(have, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
