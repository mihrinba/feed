"""K575 (Serhat 22 Kas): Yahoo's two-week matchups — W7 30 Nov–13 Dec, W17 15–28 Feb; playoffs W19–W21 8–28 Mar."""
import datetime as dt, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from weeks import Calendar  # noqa: E402

D = dt.date.fromisoformat
C = Calendar.from_settings(json.load(open(os.path.join(ROOT, "data/league/2026-27/settings.json"), encoding="utf-8")))


def test_yahoo_weeks():
    want = {1: ("2026-10-20", "2026-10-25"), 6: ("2026-11-23", "2026-11-29"), 7: ("2026-11-30", "2026-12-13"),
            8: ("2026-12-14", "2026-12-20"), 9: ("2026-12-21", "2026-12-27"), 17: ("2027-02-15", "2027-02-28"),
            19: ("2027-03-08", "2027-03-14"), 21: ("2027-03-22", "2027-03-28")}
    for w, (a, b) in want.items():
        assert C.week_range(w) == (D(a), D(b)), w
        assert C.week_of(D(a)) == w and C.week_of(D(b)) == w


def test_plain_calendar_unchanged():
    c = Calendar(D("2026-10-20"), D("2026-10-25"))
    assert c.week_range(7) == (D("2026-11-30"), D("2026-12-06")) and c.week_of(D("2026-12-07")) == 8
