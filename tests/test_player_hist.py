"""F84 (Serhat 9 Kas, D1 + V1 + H2 + H3): oyuncu kartının geçmişi kodla (site/player_hist.py) — hafta satırı, görüş dönemleri, sebep."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site"))
import player_hist as PH

N = {"lg": {"fg": .47, "ft": .78}, **{k: [1.0, 1.0] for k in ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")}}
NORMS = {1: {"season": {"pg": N}}, 2: {"season": {"pg": N}}}
WEEKS = [{"week": 1, "start": "2026-10-20", "end": "2026-10-25"}, {"week": 2, "start": "2026-10-26", "end": "2026-11-01"}]


def _r(name, date, gid, team="DET", played=True, starter=True, mn=27, dnp=""):
    return dict(gid=gid, date=date, team=team, opp="LAL", name=name, starter=starter, played=played, dnp=dnp, min=mn if played else 0,
                pts=10, reb=8, ast=1, stl=1, blk=1, tpm=0, fgm=4, fga=8, ftm=2, fta=3, tov=1)


def _box():
    rows = []
    for k, d in enumerate(("2026-10-21", "2026-10-23", "2026-10-25")):   # week 1: 3 team games, Reed bench 15 min
        rows.append(_r("Reed", d, f"g{k}", starter=False, mn=15)); rows.append(_r("Other", d, f"g{k}"))
    for k, d in enumerate(("2026-10-27", "2026-10-29", "2026-10-31")):   # week 2: starts at 28 min, misses one (coach's decision)
        rows.append(_r("Reed", d, f"h{k}", mn=28, played=k < 2, dnp="" if k < 2 else "COACH'S DECISION")); rows.append(_r("Other", d, f"h{k}"))
    return rows


def _st():
    return {"Reed": {"at": "2026-10-28T20:00:00Z", "rv": 11, "role": "borrowed", "tier": "Top 60", "ros": "150+", "change_why": "Duren hurt",
                     "now_why": "Starting center while Duren is out; a backup after.",
                     "history": [{"at": "2026-10-28T08:00:00Z", "rv": 11, "tier": "150+"},           # a view that lasted 12 hours: no period
                                 {"at": "2026-10-22T08:00:00Z", "rv": 10, "tier": "160+", "now_why": "Backup at 15 minutes."}]}}


def test_week_rows_and_periods(monkeypatch):
    monkeypatch.setattr(PH, "_box", _box)
    monkeypatch.setattr(PH, "_load", lambda p, d: {"players": {}} if p.endswith("news.json") else d)
    r = PH.build(WEEKS, NORMS, _st(), today="2026-11-01")
    w1, w2 = r["wk"]["Reed"]
    assert w1[:4] == [1, 3, 3, 15] and w1[5] == 6   # 160+ (v10) read as 150+ (v11 index 6)
    assert w2[:4] == [2, 2, 3, 28] and w2[6] == 6 and w2[5] == 3   # the view moved 150+ → Top 60 in week 2
    assert w2[7][0] == "missed 1 (DNP-CD)"   # the first note: the missed game and why
    assert any(x.startswith("started 2 of 2 (Week 1: 0 of 3)") for x in w2[7]) and len(w2[7]) <= 2
    assert w2[8] == "Duren hurt"
    P = r["vper"]["Reed"]   # newest first; the 12-hour 150+ view is not a period
    assert [p[2] for p in P] == [3, 6] and P[0][0] == "2026-10-28" and P[0][1] == "" and P[0][3] == "Duren hurt"
    assert P[1][3] == "Backup at 15 minutes."
    assert r["cw"]["Reed|2026-10-28T20:00:00Z"] == "Duren hurt"
    assert [w[0] for w in r["lwk"]][:2] == [1, 2]


def test_short_why():
    assert PH.short_why({"change_why": "Duren hurt"}) == "Duren hurt"
    assert PH.short_why({"now_why": "Starting center at 27 minutes while Duren is out; a 14-minute backup after."}) == "Starting center at 27 minutes while Duren is out"
    assert len(PH.short_why({"now_why": "x " * 80})) <= 60
