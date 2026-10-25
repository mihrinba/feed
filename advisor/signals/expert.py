"""Uzman görüşü: Dan Besbris'in Injury Replacement 'Burger' Board'u ve Streaming Calendar'ı."""
from core import Evidence, NameIndex


def compute(ctx):
    out = {}
    dan = ctx.dan or {}
    board = NameIndex({b["name"]: b for b in dan.get("board", []) if not b.get("struck")})
    green = set((dan.get("calendar", {}).get(str(ctx.cur_week + 1)) or {}).get("green", []))
    for k, p in ctx.players.items():
        evs = []
        b = board.get(p["name"])
        if b:
            if b["category"] == "Graduates":
                evs.append(Evidence("expert", 2.0, "Dan: 'Graduate' (artık kalıcı değerli)"))
            elif b["burgers"]:
                note = f", {b['note']}" if b["note"] else ""
                evs.append(Evidence("expert", 0.7 * b["burgers"], f"Dan: {b['burgers']} burger{note}"))
            elif b["fries"]:
                evs.append(Evidence("expert", 0.3, "Dan: takvim oyunu (french fries)"))
        if p["team"] in green and p["owner"] == "FA":
            evs.append(Evidence("expert", 0.4, "Dan'in takviminde gelecek hafta yeşil takım"))
        if evs:
            out[k] = evs
    return out
