"""Uzman görüşü: Dan Besbris'in Injury Replacement 'Burger' Board'u ve Streaming Calendar'ı."""
import datetime as dt, re
from core import Evidence, NameIndex

def board_age(dan, today):
    """Days since Dan's board was updated ('(Updated 10/29/26 @ 11am PT)'); None if unknown."""
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", (dan or {}).get("board_updated", ""))
    if not m:
        return None
    y = int(m.group(3)); y = y + 2000 if y < 100 else y
    try:
        return (today - dt.date(y, int(m.group(1)), int(m.group(2)))).days
    except ValueError:
        return None


def decay(age):
    """F37 1.6: a stale board counts less (full weight for 3 days, then -15% a day, floor 25%) — Jalen Smith case, 2 Nov."""
    return 1.0 if age is None or age <= 3 else max(.25, 1 - .15 * (age - 3))


def compute(ctx):
    out = {}
    dan = ctx.dan or {}
    age = board_age(dan, ctx.today)
    k = decay(age)
    old = f" (board {age} gün önce)" if age is not None and age > 3 else ""
    board = NameIndex({b["name"]: b for b in dan.get("board", []) if not b.get("struck")})
    green = set((dan.get("calendar", {}).get(str(ctx.cur_week + 1)) or {}).get("green", []))
    for pk, p in ctx.players.items():   # K18 (6 Kas): döngü değişkeni eskiden k'ydı ve decay ağırlığını (k) eziyordu → TypeError, sinyal hiç çalışmadı
        evs = []
        b = board.get(p["name"])
        if b:
            if b["category"] == "Graduates":
                evs.append(Evidence("expert", 2.0 * k, f"Dan: 'Graduate' (artık kalıcı değerli){old}"))
            elif b["burgers"]:
                note = f", {b['note']}" if b["note"] else ""
                evs.append(Evidence("expert", 0.7 * b["burgers"] * k, f"Dan: {b['burgers']} burger{note}{old}"))
            elif b["fries"]:
                evs.append(Evidence("expert", 0.3 * k, f"Dan: takvim oyunu (french fries){old}"))
        if p["team"] in green and p["owner"] == "FA":
            evs.append(Evidence("expert", 0.4, "Dan'in takviminde gelecek hafta yeşil takım"))
        if evs:
            out[pk] = evs
    return out
