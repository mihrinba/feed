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


def is_week_start(d):
    """d is the first day of a fantasy week (the lineup locks that day). Without a calendar: Monday."""
    c = _cal()
    if c and d > c.week1_end:
        return c.week_range(c.week_of(d))[0] == d
    return d.weekday() == 0
