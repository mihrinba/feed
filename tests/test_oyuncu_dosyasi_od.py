"""OD1–OD10 (6 Kas, podcast karşılaştırması): oyuncu dosyasına eklenen bilgi türleri."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
sys.path.insert(0, ROOT)
import player_history as PH  # noqa: E402
import team_context as TC  # noqa: E402
from collectors import espn  # noqa: E402


def shot(txt, typ="Jump Shot", made=None, aid="1", val=None):
    return {"shootingPlay": True, "type": {"text": typ}, "text": txt, "scoringPlay": bool(made), "scoreValue": val or 0,
            "participants": [{"athlete": {"id": aid}}]}


def test_shot_zones_by_distance_and_type():
    z = espn.shot_zones([
        shot("A makes driving layup", "Driving Layup Shot", True, val=2),
        shot("A misses 3-foot jumper"),
        shot("A misses 18-foot jumper"),
        shot("A makes 26-foot three point jumper", made=True, val=3),
        shot("A makes free throw 1 of 2", "Free Throw - 1 of 2", True, val=1),
        {"shootingPlay": False, "text": "A defensive rebound", "participants": [{"athlete": {"id": "1"}}]},
    ])
    assert z["1"] == {"rim": [1, 2], "mid": [0, 1], "three": [1, 1]}


def row(d, mn=30, fgm=5, fga=10, tpm=1, tpa=3, pf=2, **k):
    return {"date": d, "gid": d, "team": "AAA", "name": "X", "played": True, "min": mn, "pts": 12, "reb": 4, "ast": 3, "stl": 1, "blk": 0,
            "tpm": tpm, "tpa": tpa, "tov": 1, "fgm": fgm, "fga": fga, "ftm": 2, "fta": 2, "pf": pf, **k}


def test_late_months_show_a_shooting_decline():
    xs = [row(f"2025-1{m}-{d:02d}", fgm=5) for m in (0, 1, 2) for d in range(1, 9)] + \
         [row(f"2026-0{m}-{d:02d}", fgm=3) for m in (2, 3, 4) for d in range(1, 9)]
    e = PH.extras(xs, 30)
    assert e["late"]["fg"] == [0.5, 0.3]
    assert len(e["months"]) == 6
    assert e["fouls"]["pf36"] == 2.4


def test_line_has_three_point_attempts_only_when_rows_carry_them():
    assert PH.line([row("2026-11-01")])["tpa"] == 3
    r = row("2026-11-01"); r.pop("tpa")
    assert "tpa" not in PH.line([r])


def test_punt_values_rank_a_low_scorer_higher_without_points():
    def p(name, pts, ast):
        return [{**row(f"2026-11-0{i}"), "name": name, "pts": pts, "ast": ast} for i in range(1, 5)]
    R = p("Scorer", 25, 2) + p("Passer", 4, 9) + p("Mid", 14, 4)
    P = PH.punt_values(R)
    assert P["Passer"]["punt"]["pts"] < P["Passer"]["rank9"] or P["Passer"]["rank9"] == 1
    assert P["Passer"]["punt"]["ast"] == 3


def test_rest_boost_finds_the_teammate_whose_minutes_rise():
    R = []
    for i in range(1, 16):
        d = f"2026-11-{i:02d}"
        star_out = i % 3 == 0
        R.append({"gid": d, "date": d, "team": "AAA", "name": "Star", "played": not star_out, "min": 0 if star_out else 34, "dnp": "REST" if star_out else ""})
        R.append({"gid": d, "date": d, "team": "AAA", "name": "Backup", "played": True, "min": 28 if star_out else 18, "dnp": ""})
    rest, boost = TC.rest_patterns(R, {"Star": "AAA", "Backup": "AAA"}, "26-27")
    assert boost["AAA"][0][:2] == ["Star", "Backup"]
    assert boost["AAA"][0][2:4] == [18.0, 28.0]
