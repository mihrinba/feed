"""K879 (Serhat 26 Ara 18:06 / 18:08 "düzelt"): a free agent's label (ROSTER / BUBBLE / STREAM / WATCH / STASH) is set when Claude writes
the view; the events that end the role did not take it off (Ajay Mitchell ROSTER after a season-ending ACL, Bassey WATCH after Green
returned, Porzingis STASH after stepping away). Two data checks, shared by the site (site/build.py: the label is withheld) and
collectors/events.py (a review opens so Claude writes the new view):

- `gone(i, season_end)`  — ESPN entry: out for the season / stepping away / retiring, or a return date past the season's end
- `long_out(i, today, days=8)` — ESPN Out with a return date 8+ days ahead (a ROSTER / BUBBLE / STREAM / WATCH call is about now)
- `role_ended(n, v, by)` — the view's role rested on a teammate's absence (`deps` mate_out) and that teammate has played since the view
"""
import datetime as dt, re

GONE_RE = re.compile(r"remainder of the (?:season|campaign)|season-ending|out for the season|miss the (?:rest|remainder) of the season|"
                     r"stepping away|step away from basketball|retir(?:e|ing|ement) from|torn acl|acl tear", re.I)
NOW_LABELS = ("ROSTER", "BUBBLE", "STREAM", "WATCH")


def _d(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def gone(i, season_end=None):
    if not i:
        return False
    if GONE_RE.search((i.get("short") or "") + " " + (i.get("long") or "")):
        return True
    r = _d(i.get("return") or "")
    return bool(r and season_end and r > season_end)


def long_out(i, today, days=8):
    r = _d((i or {}).get("return") or "")
    return bool(i and i.get("status") == "Out" and r and (r - today).days >= days)


def role_ended(n, v, by):
    """→ the teammate whose return ended the role, or None. `by`: name → that player's box rows (date, played, min)."""
    at = str((v or {}).get("at") or "")[:10]
    if not at:
        return None
    for d in (v or {}).get("deps") or []:
        if isinstance(d, dict) and d.get("k") == "mate_out" and d.get("p") and d["p"] != n:
            if any(r["date"] > at and r.get("played", True) and (r.get("min") or 0) > 0 for r in by.get(d["p"]) or []):
                return d["p"]
    return None
