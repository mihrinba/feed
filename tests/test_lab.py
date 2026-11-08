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


def test_v11_calls_measured_against_range(tmp_path, monkeypatch):
    """K195: a v11 view is measured against its range (ros_range, or now_range until window_end); older views keep the tier."""
    import tiers
    days = [f"2026-11-{d:02d}" for d in range(1, 10)]
    rows = []
    for i in range(40):                          # 40 players, player i scores 40 - i points → rank i + 1
        for d in days:
            r = row(f"P{i}", d)
            r.update(pts=40.0 - i, reb=5.0, ast=3.0)
            rows.append(r)
    box = tmp_path / "box.jsonl"
    box.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    takes = {
        "a": {"id": "a", "player": "P2", "at": "2026-11-01T06:00:00Z", "rv": 11,      # rank ~3: inside Top 10–20
              "view": {"rv": 11, "at": "2026-11-01T05:00:00Z", "role": "own", "ros": "Top 10", "tier": "Top 10", "ros_range": ["Top 10", "Top 20"]}},
        "b": {"id": "b", "player": "P30", "at": "2026-11-01T06:00:00Z", "rv": 11,     # rank ~31: one tier below Top 10–20
              "view": {"rv": 11, "at": "2026-11-01T05:00:00Z", "role": "own", "ros": "Top 20", "tier": "Top 20", "ros_range": ["Top 10", "Top 20"]}},
        "c": {"id": "c", "player": "P15", "at": "2026-11-01T06:00:00Z", "rv": 11,     # short-term range until Nov 6
              "view": {"rv": 11, "at": "2026-11-01T05:00:00Z", "role": "borrowed", "ros": "Top 60", "tier": "Top 20",
                       "ros_range": ["Top 35", "Top 60"], "now_range": ["Top 10", "Top 20"], "window_end": "2026-11-06",
                       "scenarios": [{"dir": "up", "tier": "Top 10", "if": "if x"}]}},
        "d": {"id": "d", "player": "P5", "at": "2026-11-01T06:00:00Z", "rv": 10,      # old scale: tier as before
              "view": {"rv": 10, "at": "2026-11-01T05:00:00Z", "role": "own", "ros": "Top 25", "tier": "Top 25"}},
    }
    monkeypatch.setattr(TE, "BOX", str(box))
    for k in ("OUT", "MD", "CAR", "STATE", "LINT"):
        monkeypatch.setattr(TE, k, str(tmp_path / (k + ".json")))
    monkeypatch.setattr(TE.takestore, "load_takes", lambda: takes)
    monkeypatch.setattr(TE.takestore, "load_evals", lambda: {})
    monkeypatch.setattr(TE.takestore, "append_evals", lambda xs: None)
    monkeypatch.setattr(TE.takestore, "load_experts", lambda: [])
    calls = TE.main()
    a, b, c, d = (calls[f"P{n}|2026-11-01T05:00:00Z"]["latest"] for n in (2, 30, 15, 5))
    assert a["range"] == ["Top 10", "Top 20"] and a["range_kind"] == "ros" and a["off"] == 0 and a["grade"] == 5
    assert b["off"] == tiers.off_tiers(b["rank"], {"ros_range": ["Top 10", "Top 20"]}) == 1 and b["dist"] == b["rank"] - 20
    assert "1 tier below the range" in b["verdict"]
    assert c["range_kind"] == "now" and c["end"] == "2026-11-05" and c["status"] == "final" and c["off"] == 0
    assert "ros" in c and c["ros"]["off"] == -1 and c["up_reached"] is False      # rest of season: played above Top 35–60
    assert "range" not in d and d["tier_actual"] == tiers.band(d["rank"], 10)
    S = json.load(open(TE.OUT))["summary"]
    assert "by_label" in S and "Lock" in S["by_tag"] and S["by_tag"]["Lock"]["calls"] == 1     # v11 calls only in by_label
    assert calls["P2|2026-11-01T05:00:00Z"].get("label") == "CORE"


def test_fill_v11_from_saved_versions():
    import tiers
    v = {"rv": 11, "at": "2026-11-08T07:02:55Z", "ros": "Top 35", "tier": "Top 35", "role": "own"}
    vs = [{"rv": 11, "at": "2026-11-08T07:02:37Z", "ros": "Top 35", "tier": "Top 35", "role": "own", "ros_range": ["Top 20", "Top 60"]},
          {"rv": 11, "at": "2026-11-09T07:00:00Z", "ros": "Top 35", "tier": "Top 35", "role": "own", "ros_range": ["Top 35", "Top 35"]}]
    assert tiers.fill_v11(v, vs)["ros_range"] == ["Top 20", "Top 60"]            # the later version is not the one it was written with
    assert "ros_range" not in tiers.fill_v11(dict(v, ros="Top 60"), vs)            # different view → nothing invented
    assert tiers.range_text({"ros_range": ["Top 20", "Top 60"]}) == "Top 20–60" and tiers.range_bounds({"ros_range": ["Top 150", "150+"]}) == (101, 9999)
