"""Yorum sistemi: değerlendirme motoru, arşiv, laboratuvar ve altın set (geriye dönük test: kontrol aracı kötüleşmesin)."""
import datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
import take_eval as TE  # noqa: E402
import lab  # noqa: E402
import check_takes as C  # noqa: E402


def row(name, date, team="TOR"):
    return {"name": name, "date": date, "team": team, "opp": "X", "gid": date + name, "played": True, "starter": True, "pf": 2,
            "min": 30.0, "pts": 15.0, "reb": 5.0, "ast": 3.0, "stl": 1.0, "blk": 0.0, "tpm": 1, "tov": 1.0, "fgm": 6, "fga": 12, "ftm": 2, "fta": 2}


def test_distance_and_grade():
    assert TE.dist(30, TE.TIER["Top 50"]) == 0 and TE.dist(60, TE.TIER["Top 50"]) == 10 and TE.dist(10, TE.TIER["Top 50"]) == 16
    assert [TE.grade(d) for d in (0, 12, 13, 25, 50, 51)] == [5, 4, 3, 3, 2, 1]
    assert TE.rng("Top 50", None) == (1, 50) and TE.rng("Top 50", 7) == (26, 50)    # v1 had 4 tiers


def test_window_of_by_tag():
    by = {"Barnes": [row("Barnes", d) for d in ("2026-11-03", "2026-11-05", "2026-11-07", "2026-11-09")],
          "Jakob Poeltl": [row("Jakob Poeltl", "2026-10-28"), row("Jakob Poeltl", "2026-11-06")]}
    r = {"player": "Barnes", "tag": "Rental", "window": "until Poeltl returns (ESPN ~Nov 20)", "at": "2026-11-03T08:00:00Z"}
    s, e, why = TE.window_of(r, by, "2026-11-09")
    assert (s, e) == ("2026-11-03", "2026-11-05") and "Poeltl returned" in why          # ends the day before he played again
    r2 = dict(r, window="until ~Nov 7 (2 bigs out)")
    assert TE.window_of(r2, by, "2026-11-09")[1] == "2026-11-06"
    st = {"player": "Jakob Poeltl", "tag": "Stash", "window": "from his return ~Nov 6", "at": "2026-11-01T08:00:00Z"}
    assert TE.window_of(st, by, "2026-11-09")[0] == "2026-11-06"
    sm = {"player": "Barnes", "tag": "Stream", "window": "next week: 4 games", "at": "2026-11-03T08:00:00Z"}
    assert TE.window_of(sm, by, "2026-11-20")[:2] == ("2026-11-09", "2026-11-15")


def test_calls_group_takes_with_the_same_view():
    v = {"tag": "Lock", "tier": "Top 50", "window": "rest of season", "rv": 7, "at": "2026-11-03T08:00:00Z"}
    log = {"a": {"id": "a", "player": "P", "at": "2026-11-03T08:00:00Z", "view": v},
           "b": {"id": "b", "player": "P", "at": "2026-11-03T18:00:00Z", "view": v},
           "c": {"id": "c", "player": "P", "at": "2026-11-04T08:00:00Z", "view": dict(v, tier="Top 75", at="2026-11-04T08:00:00Z")}}
    calls = TE.calls_from_log(log)
    assert len(calls) == 2 and calls["P|2026-11-03T08:00:00Z"]["takes"] == ["a", "b"]


def test_takestore_append_only(tmp_path, monkeypatch):
    import takestore as S
    monkeypatch.setattr(S, "TAKES", str(tmp_path / "takes"))
    S.append_takes([{"id": "x", "player": "P", "at": "2026-11-03T08:00:00Z", "text": "one"}])
    S.append_takes([{"id": "x", "player": "P", "at": "2026-12-01T08:00:00Z", "text": "two"}])
    t = S.load_takes()["x"]
    assert t["text"] == "two" and t["first_at"] == "2026-11-03T08:00:00Z"
    assert sorted(os.listdir(tmp_path / "takes")) == ["2026-11.jsonl", "2026-12.jsonl"]


def test_every_check_code_has_an_axis():
    import re
    src = open(os.path.join(ROOT, "collectors", "check_takes.py"), encoding="utf-8").read()
    codes = set(re.findall(r'add\("(?:HATA|UYARI)"(?: if [^,]+ else "UYARI")?, "(\w+)"', src)) | {"range", "long", "vague", "turn", "ruled_out"}
    assert codes <= set(C.AXIS)


def test_golden_regression_floor():
    """Geriye dönük test: kontrol aracı Serhat'ın notlarıyla uyumunda geriye gitmesin. Eşik bugünkü değer (3 Kas, v8 sıkılığı):
    kötü notlu 10 yorumdan 7 yakalanıyor, iyi notlu 12'den 4 yanlış alarm, dengeli isabet 0.683. İfade şikâyetlerinin hepsi yakalanıyor."""
    g = lab.golden(C.STRICT_V)
    assert g["balanced"] >= 0.68, g
    gs = lab.golden(C.STRICT_V, "style")
    assert gs["caught"] == gs["bad"], gs


def test_change_kind_reads_tags(tmp_path, monkeypatch):
    f = tmp_path / "aday.md"
    f.write_text("x\n## Sürüm geçmişi\n- v9 (4 Kas) [ifade]: kısa cümle\n- v8 (3 Kas) [ifade] [mantık]: …\n", encoding="utf-8")
    monkeypatch.setattr(lab, "CAND", str(f))
    assert lab.change_kind() == {"ifade"}
