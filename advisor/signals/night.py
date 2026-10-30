"""Dün gece: tek maçlık büyük performans (ilgi çekici ama tek başına karar sebebi değil)."""
from core import Evidence, short_line, value


def compute(ctx):
    out = {}
    if not ctx.last_game_date:
        return out
    w8 = ctx.cfg["category_weights"]
    for k, p in ctx.players.items():
        r = next((r for r in p["rows"] if r["date"] == ctx.last_game_date), None)
        if not r:
            continue
        v = value(r, w8)
        exp = p.get("exp_min") or (p["proj"] or {}).get("min") or 0
        foul = r.get("pf", 0) >= 5 and (not exp or r["min"] <= exp - 6)   # faul yaptı VE dakikası gerçekten kısaldı
        foul_txt = f" — {int(r['pf'])} faul yaptı{', faulle oyundan atıldı' if r.get('pf', 0) >= 6 else ''}; düşük dakika rol değil faul kaynaklı" if foul else ""
        if v >= 3.0 or r["min"] >= 32 and p["owner"] == "FA":
            out[k] = [Evidence("night", 0.3, f"dün gece {'ilk 5' if r['starter'] else 'yedekten'}: {short_line(dict(r, gp=1, starts=0))} (maç değeri {v:+.1f})", ["notable"])]
        elif v <= -4.0 and p["owner"] == ctx.cfg["my_team"]:
            out[k] = [Evidence("night", 0.0 if foul else -0.2,
                               f"dün gece kötü: {short_line(dict(r, gp=1, starts=0))}{foul_txt}", ["notable"] + (["foul"] if foul else []))]
        elif foul and p["owner"] == ctx.cfg["my_team"]:
            out[k] = [Evidence("night", 0.0, f"dün gece{foul_txt}", ["notable", "foul"])]
    return out
