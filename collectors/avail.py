"""K876 (Serhat 26 Ara 03:23 / 03:26): sakatlık raporundaki oyuncunun kısa vadeli oynama olasılığı — tür ve seyir.

Uzun sakatlıkta ESPN'in dönüş tarihi esas (ondan çok sapılmaz). Bu modül yalnız ESPN'in olasılık vermediği kısa pencereyi
ayarlar: day-to-day / questionable, gün gün Out, Q'dan Out'a düşen, önceden çoklu maç açıklanan; sayım ESPN'in dönüş tarihindeki
ilk maçtan (tarih yoksa sıradaki maçtan) başlar. Tablo `config/avail.json` (`tools/avail_calib.py` geçmiş rapor + box'tan kurar).

- `kind_of(entry)`  → concussion / illness / rest / soft / joint / other (ESPN metnindeki parantezden, yoksa metinden)
- `state_of(entry, prev)` → dtd / doubtful / out_next / out_down / out_multi / out_far (None = raporda değil)
- `out_days(entry, games)` → yorumun adını verdiği maç günleri ("out for Saturday's game", "both ends of the back-to-back")
- `factors(entry, prev)` → [p1, p2, p3]: ESPN dönüş tarihindeki (yoksa sıradaki) ilk 3 maçın oynama olasılığı
"""
import datetime as dt, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ["concussion", "illness", "rest", "soft", "joint", "other"]
STATES = ["dtd", "doubtful", "out_next", "out_down", "out_multi", "out_far"]
STATES_K = ["dtd_0", "dtd_1", "doubtful", "out_next_1", "out_next_2", "out_down_1", "out_down_2", "out_multi_1", "out_multi_2", "out_far"]

_KIND_RE = [
    ("concussion", r"concuss|head injury|head \(|\(head\)|protocol"),
    ("illness", r"illness|sick|flu|personal|family|bereave|birth|virus|gastro|migraine|non-covid"),
    ("rest", r"\brest\b|management|load|maintenance|back-to-back"),
    ("soft", r"hamstring|calf|groin|quad|adductor|thigh|abdominal|oblique|achilles|hip flexor|strain|pull"),
    ("joint", r"ankle|knee|foot|toe|heel|wrist|hand|finger|thumb|shoulder|back|hip|elbow|neck|rib|plantar|sprain|bone|fracture|tendin"),
]
MULTI_RE = re.compile(r"\b(both (?:games|ends|halves)|at least (?:the )?(?:next |two|three|a few|several) |"
                      r"re-?evaluat|next (?:two|three|four|few|several) (?:games|contests)|(?:two|three|four|several|multiple) (?:more )?(?:games|contests)|"
                      r"weeks?\b|remainder|indefinitely|extended)", re.I)
DAYS = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6}
# Serhat 27 Ara 21:43 (SGA "will miss … his next chance to suit up will arrive Tuesday" → Tuesday read as out): the weekday must follow the
# verb closely (≤ 40 characters, no comma) with no return words between ("next chance", "return", "back", "suit up", "available")
OUT_DAY_RE = re.compile(r"\b(?:out|miss(?:es|ing)?|sit(?:ting)? out|ruled out|won'?t play|will not play|not play)\b(?:(?!next chance|suit up|return|back|available|cleared)[^.,]){0,40}?\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)'?s?\b", re.I)


def kind_of(e):
    t = ((e or {}).get("short") or "") + " " + ((e or {}).get("long") or "")
    m = re.search(r"\(([^)]{2,60})\)", (e or {}).get("short") or "")
    for src in ([m.group(1)] if m else []) + [t]:
        for k, rx in _KIND_RE:
            if re.search(rx, src, re.I):
                return k
    return "other"


def _call(e):
    m = re.search(r"\b(questionable|doubtful|probable|available|game-time decision|out)\b", (e or {}).get("short") or "", re.I)
    return (m.group(1).lower() if m else "")


def state_of(e, prev=None, today=None):
    """prev = the same player's entry in the previous day's report (None = not on it)."""
    if not e:
        return None
    c0 = _call(e)
    if c0 in ("probable", "available"):
        return None                   # expected to play: no short-window discount
    if e.get("status") == "Out" and c0 in ("questionable", "game-time decision"):
        return "dtd"                  # ESPN still says Out, its comment already says questionable (DiVincenzo 25 Ara)
    if e.get("status") == "Out":
        ret, d0 = e.get("return"), today or (dt.date.fromisoformat(e["date"][:10]) if e.get("date") else None)
        if ret and d0 and (dt.date.fromisoformat(ret[:10]) - d0).days > 7:
            return "out_far"
        if MULTI_RE.search((e.get("short") or "") + " " + (e.get("long") or "")):
            return "out_multi"
        if prev and prev.get("status") != "Out":
            return "out_down"
        return "out_next"
    c = _call(e)
    if c == "doubtful":
        return "doubtful"
    if c == "out":            # Day-To-Day with an "out for X's game" comment → a day-by-day Out
        return "out_down" if prev and prev.get("status") != "Out" and _call(prev) != "out" else "out_next"
    return "dtd"


def out_days(e, games, today):
    """K875: the game days the comment names as missed — "out for Saturday's game" → the next Saturday game on / after today;
    "both ends of the back-to-back" → the next two games if they are on consecutive days. Only for an entry written in the last 2 days."""
    if not e:
        return []
    try:
        wrote = dt.date.fromisoformat((e.get("date") or "")[:10])
    except ValueError:
        return []
    if (today - wrote).days > 2:
        return []
    t = (e.get("short") or "") + " " + (e.get("long") or "")
    up = sorted(g for g in games if g >= today)
    out = set()
    allg = sorted(games)
    for m in OUT_DAY_RE.finditer(t):
        wd = DAYS[m.group(1).lower()]
        # K873: ESPN re-dates an unchanged comment — the named game is the team's game on that weekday nearest the comment's date;
        # if that one is already played, the comment is stale and names nothing to come
        c = sorted((g for g in allg if g.weekday() == wd and abs((g - wrote).days) <= 7), key=lambda g: (abs((g - wrote).days), -g.toordinal()))
        if c and c[0] >= today:
            out.add(c[0])
        elif c:
            return []      # Serhat 27 Ara 18:44: the comment names a game already played — stale, its back-to-back words too
    if re.search(r"\b(both ends of|both games of|entire) (?:the |this |a )?back-to-back", t, re.I) and len(up) >= 2 and (up[1] - up[0]).days == 1:
        out.update(up[:2])
    elif re.search(r"first half of (?:the |this |a |charlotte's |its |their |\w+'s )?(?:upcoming )?back-to-back", t, re.I) and up:
        out.add(up[0])
    return sorted(out)


_TABLE = None


def table():
    global _TABLE
    if _TABLE is None:
        p = os.path.join(ROOT, "config/avail.json")
        _TABLE = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    return _TABLE


def keyed(st, missed):
    """Serhat 27 Ara 22:19 (SGA 2.4 / 4 next week for one sprained-ankle game): the games already missed by the window's start split each
    state — a one-game absence comes back far more often than a stint (out_next: 58 / 66 / 68 % vs 24 / 41 / 49 %); a day-to-day who has
    already missed games is close to back (72 %), one not yet missing is a coin flip (41 %)."""
    if missed is None or st in (None, "doubtful", "out_far"):
        return st
    if st == "dtd":
        return st + ("_0" if missed == 0 else "_1")
    return st + ("_1" if missed <= 1 else "_2")


# K913 (Serhat 29 Ara 12:11 / 12:43): several weeks out, 2+ games already missed (out_multi_2): ESPN's date is a guess that keeps sliding
# (Banchero five weeks in a row, Knueppel, Cunningham, F. Wagner, J. Johnson …). The calibrated table starts its window at ESPN's date and
# counted every slid date as a fresh "return day" (0.37 a game); fitted on W5–W8 the games after the date were played 5 of 23 (0.22), and on
# W9 (9 cases, untouched) the squared games error fell 17.3 → 2.4. The whole week after the date counts with this chance.
MULTI_SLIP = {"state": "out_multi_2", "p": 0.22, "games": 7}


def factors(e, prev=None, today=None, missed=None, mpg=None):
    st = state_of(e, prev, today)
    if not st:
        return None, None, []
    T, kd, ks = table(), kind_of(e), keyed(st, missed)
    K, A = T.get("kinds") or {}, T.get("all") or {}
    f = list((K.get(kd) or {}).get(ks) or A.get(ks) or (K.get(kd) or {}).get(st) or A.get(st) or [])
    orr = (T.get("mpg_or") or {}).get("32+" if (mpg or 0) >= 32 else "25-32" if (mpg or 0) >= 25 else "<25") if mpg else None
    if orr:                                   # minutes: heavy-minute starters come back sooner (odds ratio, calib)
        f = [round(min(.97, (p / (1 - p) * o) / (1 + p / (1 - p) * o)), 3) if 0 < p < 1 else p for p, o in zip(f, orr + [1] * len(f))]
        for i in range(1, len(f)):
            f[i] = max(f[i], f[i - 1])        # a later game is never less likely
    if ks == MULTI_SLIP["state"]:             # K913: ESPN's date slides — the week after it, not the table's return-day rate
        f = [MULTI_SLIP["p"]] * MULTI_SLIP["games"]
    return ks, kd, f
