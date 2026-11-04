import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "collectors"))
import player_facts as pf  # noqa: E402
import check_takes as ct  # noqa: E402


def row(g, d, t, o, n, mn, pts=10, st=False, played=True, dnp=""):
    return {"gid": g, "date": d, "team": t, "opp": o, "name": n, "starter": st, "played": played, "dnp": dnp, "min": mn, "pts": pts,
            "reb": 2, "ast": 1, "stl": 0, "blk": 0, "tpm": 1, "fgm": 4, "fga": 9, "ftm": 1, "fta": 2, "tov": 1}


def test_opportunity_when_a_starter_sits():
    R = []
    for i, d in enumerate(["2026-10-21", "2026-10-23", "2026-10-25", "2026-10-27", "2026-10-29"]):
        g = f"g{i}"
        star_in = i < 3
        if star_in:
            R.append(row(g, d, "IND", "BOS", "Star", 34, pts=25, st=True))
        else:
            R.append(row(g, d, "IND", "BOS", "Star", 0, pts=0, played=False, dnp="LEFT HAMSTRING"))
        R.append(row(g, d, "IND", "BOS", "Backup", 30 if not star_in else 12))
        R.append(row(g, d, "BOS", "IND", "Opp", 30, pts=40 if i == 0 else 10))
    F = pf.facts(R)
    o = F["Backup"]["opportunity"][0]
    assert o["without"] == "Star" and o["games"] == 2 and o["min"] == [12.0, 30.0]
    assert F["Star"]["dnp"]["counts"] == {"Left hamstring": 2}
    assert "2026-10" in F["Backup"]["months"]


def test_dossier_checks_only_v8():
    assert ct.check_dossier({"rv": 7, "story": "Short."}, None) == []
    bad = ct.check_dossier({"rv": 8, "story": "One. Two.", "log": [{"date": "2026-11-02", "kind": "party", "text": "x"}]}, {"opportunity": [1]})
    assert any("story" in m for m in bad) and any("log" in m for m in bad) and any("opportunity" in m for m in bad)
    ok = ct.check_dossier({"rv": 8, "story": "A. B. C.", "profile": {"role": "bench"}, "log": [{"date": "2026-11-02", "kind": "role", "text": "First start."}],
                           "opportunity": [{"when": "Star out", "again": "starts"}]}, {"opportunity": [1]})
    assert ok == []
