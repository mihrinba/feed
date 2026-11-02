import events


def g(**k):
    d = {"min": 27.0, "pts": 8.0, "reb": 8.0, "ast": 1.0, "stl": 0.0, "blk": 2.0, "tpm": 0, "tov": 1.0,
         "fgm": 4, "fga": 9, "ftm": 0, "fta": 0, "starter": True}
    d.update(k)
    return d


def test_last_name():
    assert events.last_name("Larry Nance Jr.") == "Nance"
    assert events.last_name("Tristan da Silva") == "da Silva"
    assert events.last_name("Luka Doncic") == "Doncic"


def test_auto_game_explains_minutes_with_absent_teammate():
    e = {"player": "Neemias Queta"}
    wo = [{"teammate": "Mitchell Robinson", "with": 19.6, "without": 27.0, "games_without": 1}]
    inj = [{"name": "Mitchell Robinson", "status": "Out", "return": "2026-11-02"}]
    t = events.auto_game(e, ["minutes 27 vs 19.6 avg"], g(), {"min": 19.6}, wo, inj)
    assert "27.0 minutes (19.6 with him)" in t and "around Nov 2" in t and "2 blk" in t


def test_auto_game_no_reason_and_steady():
    e = {"player": "Tristan da Silva"}
    assert "No clear reason in the data" in events.auto_game(e, ["big night"], g(min=35.0), {"min": 27.6}, [], [])
    assert "no change in role" in events.auto_game(e, ["steady"], g(), {"min": 26.0}, [], [])
