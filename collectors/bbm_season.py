"""Geçmiş sezon (ör. 2025-26) oyuncu ortalamaları: Basketball Monster 'Player Rankings' dışa aktarımından.
Girdi : data/nba/<sezon>/bbm_player_rankings.xls (BBM'nin kendi dosyası, olduğu gibi saklanır)
Çıktı : data/nba/<sezon>/season.json — oyuncu başına maç, dakika, maç başı 9 kategori, ve BİZİM yöntemimizle
        z-score / değer / sıra (maç başı; havuz = değeri en yüksek 168 oyuncu, iki geçiş; FG%/FT% = isabet − lig% × deneme).
BBM'nin kendi Value / Rank'ı da saklanır ama site bizimkini kullanır (bu sezonun sıralamasıyla aynı ölçü).
Kullanım: python3 collectors/bbm_season.py 2025-26"""
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, PREV_LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, BOX, SEASON  # noqa: E402  sezon klasörleri
K = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")


def read(path):
    import xlrd
    s = xlrd.open_workbook(path).sheet_by_index(0)
    h = s.row_values(0)
    out = []
    for i in range(1, s.nrows):
        r = dict(zip(h, s.row_values(i)))
        if not r.get("Name") or not r.get("g"):
            continue
        g = float(r["g"])
        out.append({"name": r["Name"], "team": r["Team"], "pos": r["Pos"], "g": int(g), "min": float(r["m/g"]),
                    "pts": float(r["p/g"]), "tpm": float(r["3/g"]), "reb": float(r["r/g"]), "ast": float(r["a/g"]),
                    "stl": float(r["s/g"]), "blk": float(r["b/g"]), "tov": float(r["to/g"]),
                    "fga": float(r["fga/g"]), "fgm": float(r["fg%"]) * float(r["fga/g"]),
                    "fta": float(r["fta/g"]), "ftm": float(r["ft%"]) * float(r["fta/g"]),
                    "bbm": {"rank": int(r["Rank"]), "value": round(float(r["Value"]), 3)}})
    return out


def zs(players, top=168):
    def norms(pool):
        lg = {"fg": sum(p["fgm"] for p in pool) / sum(p["fga"] for p in pool), "ft": sum(p["ftm"] for p in pool) / sum(p["fta"] for p in pool)}
        R = [raw(p, lg) for p in pool]
        ent = {"lg": lg}
        for c in K:
            v = [r[c] for r in R]; m = sum(v) / len(v)
            ent[c] = (m, math.sqrt(sum((x - m) ** 2 for x in v) / len(v)) or 1)
        return ent

    def raw(p, lg):
        return {"fg": p["fgm"] - lg["fg"] * p["fga"], "ft": p["ftm"] - lg["ft"] * p["fta"], "tov": -p["tov"],
                **{c: p[c] for c in ("tpm", "pts", "reb", "ast", "stl", "blk")}}

    def val(p, ent):
        r = raw(p, ent["lg"]); return {c: (r[c] - ent[c][0]) / ent[c][1] for c in K}

    pool = players
    for _ in range(2):                         # like Basketball Monster: pick the top N, recompute the norms on them, pick again
        ent = norms(pool)
        pool = sorted(players, key=lambda p: -sum(val(p, ent).values()))[:top]
    ent = norms(pool)
    for p in players:
        z = val(p, ent); p["z"] = {c: round(z[c], 3) for c in K}; p["value"] = round(sum(z.values()) / len(K), 3)
    for i, p in enumerate(sorted(players, key=lambda p: -p["value"])):
        p["rank"] = i + 1
    return {"pool": top, "lg": {k: round(v, 4) for k, v in ent["lg"].items()}}


def main(season):
    d = os.path.join(NBA, season)
    players = read(os.path.join(d, "bbm_player_rankings.xls"))
    meta = zs(players)
    out = {"season": season, "source": "Basketball Monster Player Rankings export (per game, regular season)",
           "players_in_file": len(players), **meta,
           "players": {p["name"]: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items() if k != "name"} for p in players}}
    json.dump(out, open(os.path.join(d, "season.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{season}: {len(players)} oyuncu → season.json")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025-26")
