"""Yahoo verisi gelene kadar siteyi denemek için ÖRNEK haftalık takım toplamları üretir (gerçek değil).
Takım adları data/league/<sezon>/rosters.json'dan. 4 kesinleşmiş hafta + 1 devam eden hafta.
    python site/mock.py   → data/league/<sezon>/sources/mock/weeks/W1..W5.json
"""
import json, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, PREV_LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, BOX, SEASON  # noqa: E402  sezon klasörleri
OUT = os.path.join(LEAGUE, "sources", "mock", "weeks")
PER_GAME = {"pts": 15.5, "reb": 6.0, "ast": 3.6, "stl": 1.0, "blk": 0.65, "tpm": 1.75, "fga": 12.3, "fta": 3.6, "tov": 1.8}
FG, FT = 0.475, 0.79


def main(seed=7):
    rnd = random.Random(seed)
    teams = sorted(json.load(open(os.path.join(LEAGUE, "rosters.json")))["teams"])
    style = {t: {k: rnd.gauss(1, 0.08) for k in list(PER_GAME) + ["fg", "ft"]} for t in teams}
    os.makedirs(OUT, exist_ok=True)
    weeks = [("2026-10-20", "2026-10-25"), ("2026-10-26", "2026-11-01"), ("2026-11-02", "2026-11-08"),
             ("2026-11-09", "2026-11-15"), ("2026-11-16", "2026-11-22")]
    for i, (s, e) in enumerate(weeks, 1):
        final = i < len(weeks)
        tot = {}
        for t in teams:
            gp = round(rnd.gauss(34, 3) * (1 if final else 0.55))
            st, row = style[t], {"gp": gp}
            for k, pg in PER_GAME.items():
                row[k] = round(pg * gp * st[k] * rnd.gauss(1, 0.07))
            row["fgm"] = round(row["fga"] * min(0.56, FG * (st["fg"] ** 0.3) * rnd.gauss(1, 0.025)))
            row["ftm"] = round(row["fta"] * min(0.93, FT * (st["ft"] ** 0.3) * rnd.gauss(1, 0.03)))
            tot[t] = row
        pool = teams[:]
        rnd.shuffle(pool)
        matchups = [[pool[j], pool[j + 1]] for j in range(0, len(pool), 2)]
        json.dump({"week": i, "start": s, "end": e, "final": final, "sample": True, "teams": tot, "matchups": matchups},
                  open(os.path.join(OUT, f"W{i}.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{len(weeks)} örnek hafta → {OUT}")


if __name__ == "__main__":
    main()
