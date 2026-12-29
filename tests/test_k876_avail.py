"""K873 / K875 / K876 (Serhat 25–26 Ara, Diabate): injury type, course, named out games and the stale re-dated comment."""
import datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from collectors import avail as AV  # noqa: E402

D = dt.date


def test_kind():
    assert AV.kind_of({"short": "Diabate (concussion) is out for Saturday's game."}) == "concussion"
    assert AV.kind_of({"short": "Lue said that Wagler is day-to-day due to groin soreness", "long": "Head coach ..."}) == "soft"
    assert AV.kind_of({"short": "X (personal) won't play Friday."}) == "illness"
    assert AV.kind_of({"short": "X (right ankle sprain) is out."}) == "joint"


def test_state_course():
    out = {"status": "Out", "short": "Diabate (concussion) has been ruled out for Saturday's game.", "date": "2026-12-25", "return": "2026-12-26"}
    assert AV.state_of(out, None, D(2026, 12, 25)) == "out_next"
    assert AV.state_of(out, {"status": "Day-To-Day", "short": "questionable"}, D(2026, 12, 25)) == "out_down"
    assert AV.state_of({**out, "short": "X will miss both games of the back-to-back."}, None, D(2026, 12, 25)) == "out_multi"
    assert AV.state_of({**out, "return": "2027-01-18"}, None, D(2026, 12, 25)) == "out_far"
    # ESPN still says Out, the comment already says questionable → day-to-day; probable → no discount
    assert AV.state_of({**out, "short": "DiVincenzo (Achilles) is listed as questionable for Friday's game."}, None, D(2026, 12, 25)) == "dtd"
    assert AV.state_of({"status": "Day-To-Day", "short": "X (knee) is probable for Friday."}) is None


def test_named_out_and_stale():
    games = [D(2026, 12, 23), D(2026, 12, 26), D(2026, 12, 27), D(2026, 12, 29), D(2026, 12, 30)]
    sat = {"status": "Out", "short": "Diabate (concussion) has been ruled out for Saturday's game against the Hawks.", "date": "2026-12-25"}
    assert AV.out_days(sat, games, D(2026, 12, 25)) == [D(2026, 12, 26)]
    # K873: Wednesday's comment re-dated to Friday names the game already played (23rd), not the 30th
    wed = {"status": "Day-To-Day", "short": "Diabate (concussion) is out for Wednesday's game against the Magic.", "date": "2026-12-25"}
    assert AV.out_days(wed, games, D(2026, 12, 25)) == []


def test_table_built():
    T = json.load(open(os.path.join(ROOT, "config/avail.json")))
    for st in AV.STATES_K:
        assert len(T["all"][st]) == 3 and all(0 < x < 1 for x in T["all"][st])
    for kd in AV.KINDS:
        for st in AV.STATES_K:
            f = T["kinds"][kd][st]
            assert f == sorted(f)          # a later game is never less likely


def test_site_uses_it():
    t = open(os.path.join(ROOT, "site/template.html"), encoding="utf-8").read()
    assert "function avNamed(" in t and "!avNamed(name).stale" in t and "avFactor(n, d)" in t
    assert re.search(r'"avail":\s*\{k:', open(os.path.join(ROOT, "site/build.py"), encoding="utf-8").read())


def test_stale_named_day_kills_b2b_words():
    games = [D(2026, 12, 26), D(2026, 12, 27), D(2026, 12, 29)]
    e = {"status": "Day-To-Day", "short": "Diabate (concussion) has been ruled out for Saturday's game against the Hawks.",
         "long": "Diabate will miss at least the first half of Charlotte's upcoming back-to-back set.", "date": "2026-12-27"}
    assert AV.out_days(e, games, D(2026, 12, 27)) == []


def test_zero_week_keeps_line_and_spent_call():
    p = open(os.path.join(ROOT, "collectors/projections.py"), encoding="utf-8").read()
    assert "pg = {**line(rate, pct, mm), \"min\": mm}" in p and "g.weekday() in wds" in p


def test_next_chance_weekday_is_not_out():
    e = {"status": "Out", "short": "Gilgeous-Alexander (ankle) has been ruled out for Sunday's game against the Rockets.",
         "long": "Gilgeous-Alexander will miss just his second game of the season due to a sprained right ankle, and his next chance to suit up will arrive Tuesday against the Bucks.",
         "date": "2026-12-26"}
    assert AV.out_days(e, [D(2026, 12, 27), D(2026, 12, 29), D(2026, 12, 31)], D(2026, 12, 27)) == [D(2026, 12, 27)]


def test_one_game_absence_vs_stint():
    T = json.load(open(os.path.join(ROOT, "config/avail.json")))
    assert T["all"]["out_next_1"][0] > T["all"]["out_next_2"][0] + 0.2       # SGA 27 Ara: a one-game absence comes back far more often
    assert AV.keyed("out_next", 1) == "out_next_1" and AV.keyed("out_next", 3) == "out_next_2" and AV.keyed("dtd", 0) == "dtd_0"


def test_k913_multi_week_slip():
    """K913: out_multi_2 (several weeks, 2+ missed) → 0.22 for the week after ESPN's date, not the table's return-day rate."""
    from collectors import avail as AV
    e = {"status": "Out", "short": "Banchero is expected to be sidelined for the next four-to-six weeks.", "return": "2026-11-22"}
    ks, kd, f = AV.factors(e, None, __import__("datetime").date(2026, 11, 17), 5, 34)
    assert ks == "out_multi_2" and f == [0.22] * 7
