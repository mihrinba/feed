"""Yahoo fantezi hafta takvimi (K575). Ağır bağımlılık yok: site, toplayıcılar ve tavsiye aynı hesabı kullanır."""
import datetime as dt
from dataclasses import dataclass, field


@dataclass
class Calendar:
    """Yahoo fantezi haftaları. Hafta 1 season_start–week1_end; sonra Pazartesi–Pazar, ama `long` içindeki haftalar daha uzun
    (K575, Serhat 22 Kas: Yahoo W7 30 Kas–13 Ara NBA Cup, W17 15–28 Şub All-Star = 14 gün). settings.json → long_weeks."""
    season_start: dt.date
    week1_end: dt.date
    long: dict = field(default_factory=dict)   # {hafta: gün sayısı}

    @classmethod
    def from_settings(cls, s):
        return cls(dt.date.fromisoformat(s["season_start"]), dt.date.fromisoformat(s["week1_end"]),
                   {int(k): int(v) for k, v in (s.get("long_weeks") or {}).items()})

    def week_range(self, w):
        if w <= 1:
            return self.season_start, self.week1_end
        a = self.week1_end + dt.timedelta(days=1)
        for k in range(2, w):
            a += dt.timedelta(days=self.long.get(k, 7))
        return a, a + dt.timedelta(days=self.long.get(w, 7) - 1)

    def week_of(self, d):
        if d < self.season_start:
            return 0
        if d <= self.week1_end:
            return 1
        w, a = 2, self.week1_end + dt.timedelta(days=1)
        while True:
            e = a + dt.timedelta(days=self.long.get(w, 7))
            if d < e:
                return w
            w, a = w + 1, e


def calendar(settings_path=None):
    """settings.json'dan Calendar (sezon klasörü varsayılan)."""
    import json as _json, os as _os
    if settings_path is None:
        from seasons import LEAGUE
        settings_path = _os.path.join(LEAGUE, "settings.json")
    return Calendar.from_settings(_json.load(open(settings_path, encoding="utf-8")))


_CAL = None


def _cal():
    global _CAL
    if _CAL is None:
        try:
            _CAL = calendar()
        except Exception:   # no settings (tests, another season): plain Monday–Sunday weeks
            _CAL = False
    return _CAL or None


def next_week(d):
    """(first day, last day) of the fantasy week after the one d falls in. Without a calendar: next Monday–Sunday."""
    c = _cal()
    if c and d >= c.season_start:
        return c.week_range(c.week_of(d) + 1)
    s = d + dt.timedelta(days=(7 - d.weekday()) % 7 or 7)
    return s, s + dt.timedelta(days=6)


def merge_segments(w):
    """K577 (Serhat 22 Kas): a two-week matchup can lock a second lineup on its second Monday (week file "segments": [{"from", "lineups"}]).
    Returns the week with one merged lineup per team — the latest lineup, plus anyone who started in an earlier part (still a starter, with
    "part": [first day, last day]) — and "seg_ranges": {player: [[from, to], …]} for every player whose starter days do not cover the whole
    week, so totals count a player only on the days he started. A week without segments comes back unchanged."""
    # K840: a slot Yahoo shows empty (player None, e.g. a dropped starter) is no player — the site counts the open slot itself (slotFill)
    clean = lambda L: {t: [s for s in sl if s.get("player")] for t, sl in (L or {}).items()}
    if any(not s.get("player") for L in [w.get("lineups")] + [g.get("lineups") for g in (w.get("segments") or [])] for sl in (L or {}).values() for s in sl):
        w = {**w, "lineups": clean(w.get("lineups"))} if w.get("lineups") else dict(w)
    segs = sorted([{**g, "lineups": clean(g.get("lineups"))} for g in (w.get("segments") or [])], key=lambda g: g["from"])
    if not segs or not w.get("lineups"):
        return w
    import datetime as _d
    day = lambda s: _d.date.fromisoformat(s)
    parts = [(w["start"], w["lineups"])] + [(g["from"], g["lineups"]) for g in segs]
    rng = []
    for i, (a, L) in enumerate(parts):
        b = (day(parts[i + 1][0]) - _d.timedelta(days=1)).isoformat() if i + 1 < len(parts) else w["end"]
        rng.append((a, b, L))
    started = {}
    for a, b, L in rng:
        for slots in L.values():
            for sl in slots:
                if sl.get("starter") and sl.get("pos") not in ("BN", "IL"):
                    started.setdefault(sl["player"], []).append([a, b])
    full = lambda r: len(r) == len(rng)
    last = rng[-1][2]
    merged = {}
    for t in set().union(*[set(L) for _, _, L in rng]):
        cur = [dict(sl) for sl in last.get(t, [])]
        have = {sl["player"] for sl in cur}
        for sl in cur:
            r = started.get(sl["player"])
            if r and not full(r):
                if not sl.get("starter") or sl.get("pos") in ("BN", "IL"):   # benched now, started before: his earlier slot
                    sl["pos"] = next((z["pos"] for _, _, L in rng for z in L.get(t, []) if z["player"] == sl["player"] and z.get("starter") and z.get("pos") not in ("BN", "IL")), sl["pos"])
                sl["starter"] = True; sl["part"] = [r[0][0], r[-1][1]]
        for a, b, L in rng[:-1]:
            for sl in L.get(t, []):
                p = sl["player"]
                if p in have or not sl.get("starter") or sl.get("pos") in ("BN", "IL"):
                    continue
                r = started[p]; x = dict(sl, starter=True, part=[r[0][0], r[-1][1]]); have.add(p)
                bi = next((i for i, z in enumerate(cur) if not z.get("starter") or z.get("pos") in ("BN", "IL")), len(cur)); cur.insert(bi, x)
        # K841 (Serhat 6 Ara 19:11, Emekli 1st wk: EMPTY Util, four G): the merged slot is the latest lineup's, but a player can sit in another
        # slot in an earlier part (Ty Jerome Util → G). "hpos": [[from, to, pos], …] when a part's slot differs, so a half shows its own slots
        for sl in cur:
            hp = [[a, b, z["pos"]] for a, b, L in rng for z in L.get(t, []) if z["player"] == sl["player"] and z.get("starter") and z.get("pos") not in ("BN", "IL")]
            if any(x[2] != sl.get("pos") for x in hp):
                sl["hpos"] = hp
        merged[t] = cur
    sr = {p: r for p, r in started.items() if not full(r)}
    return dict(w, lineups=merged, lineups0=w["lineups"], seg_ranges=sr)


def in_ranges(d, r):
    return not r or any(a <= d <= b for a, b in r)
