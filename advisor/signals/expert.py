"""Uzman görüşü: Dan Besbris'in Injury Replacement 'Burger' Board'u ve Streaming Calendar'ı."""
import datetime as dt, json, os, re
from core import Evidence, NameIndex

try:
    from seasons import NBA_SEASON
    NOTES = os.path.join(NBA_SEASON, "expert_notes.json")
except Exception:      # tests / old layout
    NOTES = ""
DIRW = {"up": 0.9, "down": -0.9, "neutral": 0.0}


def notes(today, path=None):
    """F37 1.6: Dan's dated per-player views from his episodes (Claude writes them from the transcripts, docs/claude_yorum.md).
    Newest note per player; weight fades: full for 2 days, then -10% a day, gone after 12 days."""
    try:
        L = json.load(open(path or NOTES, encoding="utf-8")).get("notes") or []
    except Exception:
        return {}
    out = {}
    for n in sorted(L, key=lambda x: x.get("date", "")):
        try:
            age = (today - dt.date.fromisoformat(n["date"][:10])).days
        except Exception:
            continue
        k = 1.0 if age <= 2 else max(0.0, 1 - .1 * (age - 2))
        if k > 0 and n.get("player"):
            out[n["player"]] = (n, k, age)
    return out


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
    NT = NameIndex(notes(ctx.today))
    board = NameIndex({b["name"]: b for b in dan.get("board", []) if not b.get("struck")})
    green = set((dan.get("calendar", {}).get(str(ctx.cur_week + 1)) or {}).get("green", []))
    for k, p in ctx.players.items():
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
        nt = NT.get(p["name"])
        if nt:
            n, kk, a = nt
            w = DIRW.get(n.get("direction", "neutral"), 0.0) * kk
            evs.append(Evidence("expert", w, f"Dan (podcast {n['date'][5:]}, {a} gün önce): {n.get('view', '')[:140]}"
                                + (f" · {n['tier']}" if n.get("tier") else "")))
        if p["team"] in green and p["owner"] == "FA":
            evs.append(Evidence("expert", 0.4, "Dan'in takviminde gelecek hafta yeşil takım"))
        if evs:
            out[k] = evs
    return out
