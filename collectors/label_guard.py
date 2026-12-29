"""K879 (Serhat 26 Ara 18:06 / 18:08 "düzelt"): a free agent's label (ROSTER / BUBBLE / STREAM / WATCH / STASH) is set when Claude writes
the view; the events that end the role did not take it off (Ajay Mitchell ROSTER after a season-ending ACL, Bassey WATCH after Green
returned, Porzingis STASH after stepping away). Two data checks, shared by the site (site/build.py: the label is withheld) and
collectors/events.py (a review opens so Claude writes the new view):

- `gone(i, season_end)`  — ESPN entry: out for the season / stepping away / retiring, or a return date past the season's end
- `long_out(i, today, days=8)` — ESPN Out with a return date 8+ days ahead (a ROSTER / BUBBLE / STREAM / WATCH call is about now)
- `role_ended(n, v, by)` — the view's role rested on a teammate's absence (`deps` mate_out) and that teammate has played since the view
- `short_hurt(n, v, i, pj, by, today)` — K914: a borrowed role (a teammate's absence) for a player who is himself hurt (Out, or day-to-day
  and missed his last game), with fewer than 6 expected games from the next lock to the teammate's return → ROSTER / BUBBLE become WATCH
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


SHORT_MIN_GAMES = 6        # K914: about two full lineup weeks (no backtest yet: Serhat 29 Ara, Hyland)


def short_window_games(pj, back):
    """K914: expected games (the projection's per-day chance, his own injury included) from the next lineup week (the current week is
    locked) to the day before the teammate's return."""
    back = str(back or "")[:10]
    if not back:
        return None
    g = 0.0
    for k in ("next", "next2", "next3", "next4", "next5", "next6", "next7"):
        for d in (pj or {}).get(k, {}).get("days") or []:
            if str(d[0])[:10] < back:
                g += float(d[1] or 0)
    return g


def short_hurt(n, v, i, pj, by, today, min_games=SHORT_MIN_GAMES):
    """K914 (Serhat 29 Ara 12:36, Bones Hyland: "ROSTER until Jan 18" while he was out ~Dec 31 with an ankle, 4 of 5 games missed — about
    5 games usable in W11–W12 before Edwards returned): → True when the role is borrowed, he is on the report himself (Out, or day-to-day
    and missed his last game) and the usable window holds fewer than `min_games` expected games."""
    if not i or i.get("status") not in ("Out", "Day-To-Day"):
        return False
    mate = ((pj or {}).get("ros") or {}).get("mate") or {}
    back = mate.get("back")
    if not back or not ((v or {}).get("role") == "borrowed" or mate.get("p")):
        return False
    # Out on the report, or day-to-day and he missed his last game (Hyland: out 4 of 5, one game in between — "has not played in 7 days"
    # was too strict)
    rows = sorted(by.get(n) or [], key=lambda r: str(r.get("date")))
    if i.get("status") != "Out" and rows and rows[-1].get("played", True) and (rows[-1].get("min") or 0) > 0:
        return False
    g = short_window_games(pj, back)
    return g is not None and g < min_games
