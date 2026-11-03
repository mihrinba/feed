"""F2: oyuncuların eski sezon maç başı ortalamaları (oyuncu kartı → "More seasons"; Kyrie gibi geçen sezon oynamayanlar).
ESPN oyuncu istatistik sayfası tüm sezonları tek yanıtta verir; biten sezonlar değişmez → bir kez çekilir, önbellekte kalır.
Çıktı: data/nba/career.json = {oyuncu: {"2025": {g, min, pts, ...}, ...}} (yıl = ESPN sezon yılı: 2025 = 2024-25).
Her koşuda en çok CAP oyuncu (Actions dakikası); hata olursa sessizce eski dosya kalır, hattı durdurmaz."""
import json, os, sys, time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import RAW, PREV_NBA  # noqa: E402

OUT = os.path.join(ROOT, "data", "nba", "career.json")
URL = "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{}/stats?region=us&lang=en&contentorigin=espn"
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
LAST = int(os.path.basename(PREV_NBA)[:4]) + 1        # 2025-26 → 2026: the last finished season
KEEP = 4                                              # seasons kept: 2026, 2025, 2024, 2023
CAP = 250
MAP = {"gamesPlayed": "g", "avgMinutes": "min", "avgPoints": "pts", "avgThreePointFieldGoalsMade": "tpm", "avgRebounds": "reb", "avgAssists": "ast",
       "avgSteals": "stl", "avgBlocks": "blk", "avgTurnovers": "tov"}
ABBR = {"GP": "g", "MIN": "min", "PTS": "pts", "3PM": "tpm", "REB": "reb", "AST": "ast", "STL": "stl", "BLK": "blk", "TO": "tov"}


def seasons(j):
    """ESPN 'averages' → {year: line} for the regular-season rows of the kept years (a traded player's rows: the season total row wins)."""
    out = {}
    for cat in j.get("categories") or []:
        if cat.get("name") != "averages":
            continue
        names, labels = cat.get("names") or [], cat.get("labels") or []
        for row in cat.get("statistics") or []:
            y = int((row.get("season") or {}).get("year") or 0)
            if not (LAST - KEEP < y <= LAST):
                continue
            d = {}
            for i, v in enumerate(row.get("stats") or []):
                lab = labels[i] if i < len(labels) else ""
                k = MAP.get(names[i] if i < len(names) else "") or ABBR.get(lab)
                try:
                    if lab in ("FG", "FT", "3PT") and "-" in str(v):
                        m, a = (float(x) for x in str(v).split("-"))
                        pre = {"FG": "fg", "FT": "ft", "3PT": "tp"}[lab]
                        d[pre + "m"], d[pre + "a"] = m, a
                    elif k:
                        d[k] = float(v)
                except Exception:
                    pass
            if d.get("g") and (str(y) not in out or d["g"] > out[str(y)].get("g", 0)):
                d.pop("tpa", None)
                out[str(y)] = d
    return out


def main():
    p = os.path.join(RAW, "espn_rosters.json")
    ros = json.load(open(p)) if os.path.exists(p) else {}
    have = json.load(open(OUT)) if os.path.exists(OUT) else {}
    todo = [(n, v["id"]) for n, v in ros.items() if v.get("id") and n not in have]
    print("eski sezonlar eksik:", len(todo))
    got, err = 0, ""
    for n, pid in todo[:CAP]:
        try:
            r = requests.get(URL.format(pid), headers=H, timeout=15)
            if r.status_code == 404:
                have[n] = {}; continue
            r.raise_for_status()
            have[n] = seasons(r.json())
            got += bool(have[n])
        except Exception as e:
            err = str(e)[:160]
        time.sleep(0.12)
    print("alındı:", got, "hata:", err)
    if got or not os.path.exists(OUT):
        json.dump(have, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    season_ranks(have)


def season_ranks(car):
    """K52 (Serhat 3 Kas): every older season ranked on its own pool (the site's per-game method, events.ranks_tot), not on
    last season's scale. Pool = players in career.json (today's NBA players): retired players are missing, so older seasons'
    pools are a little thinner (2022-23 ≈ 260 players) — good enough for "where did he finish that year".
    Çıktı: data/nba/career_ranks.json = {oyuncu: {"2025": {rank, v, z: {cat: z}}}}."""
    sys.path.insert(0, os.path.join(ROOT, "collectors"))
    from events import ranks_tot
    K = ["min", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta"]
    out = {}
    for y in sorted({y for v in car.values() for y in (v or {})}):
        tot = {n: {"gp": v[y]["g"], **{k: (v[y].get(k) or 0) * v[y]["g"] for k in K}} for n, v in car.items() if (v or {}).get(y, {}).get("g")}
        for n, q in ranks_tot(tot, z=True).items():
            out.setdefault(n, {})[y] = {"rank": q["rank"], "v": q["v"], "of": len(tot), "z": q["z"]}
    json.dump(out, open(os.path.join(ROOT, "data", "nba", "career_ranks.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("sezon sıraları:", len(out), "oyuncu")


if __name__ == "__main__":
    main()
