import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from core import norm


def test_players_db():
    ps = json.load(open(os.path.join(ROOT, "data", "nba", "players.json"), encoding="utf-8"))["players"]
    assert len(ps) > 300
    keys = [norm(p["name"]) for p in ps]
    assert len(keys) == len(set(keys))
    assert all(p["mid"] and p["short"] for p in ps)
