"""Sakatlık durumu (ESPN). Uzun sakatlık büyük eksi; gün gün durum küçük eksi."""
from core import Evidence, NameIndex
from signals.opportunity import _is_long


def is_rest(i):
    """ESPN kaydı sakatlık değil dinlenme mi: kısa notta "(rest)" / "resting" / "load management" (uzun metindeki "rest of the season" sayılmaz)."""
    import re
    t = (i.get("short") or "").lower()
    return bool(re.search(r"\(rest\)|\bresting\b|load management|\brest day\b", t))


def compute(ctx):
    out = {}
    ix = NameIndex({i["name"]: i for i in ctx.injuries})
    horizon = ctx.cal.week_range(ctx.cur_week + 1)[1]
    for k, p in ctx.players.items():
        i = ix.get(p["name"])
        if not i:
            continue
        st = i["status"].lower()
        note = (i["short"] or i["long"])[:110]
        if is_rest(i):     # K223 (8 Kas, RWIII): dinlenme sakatlık değildir; ne eleme ne IL sebebi
            out[k] = [Evidence("injury", 0.0, f"dinlenme (sakatlık değil): {note}", ["rest"])]
            continue
        if st == "out":
            if _is_long(i, horizon):
                out[k] = [Evidence("injury", -4.0, f"uzun süre yok: {note}", ["injury", "injury_long"])]
            else:
                out[k] = [Evidence("injury", -1.5, f"Out: {note}", ["injury"])]
        elif st == "doubtful":
            out[k] = [Evidence("injury", -1.0, f"Doubtful: {note}", ["injury"])]
        elif st in ("day-to-day", "questionable"):
            out[k] = [Evidence("injury", -0.3, f"gün gün: {note}", ["injury_minor"])]
    return out
