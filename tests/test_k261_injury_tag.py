"""K261 (Serhat 10 Kas): ESPN Day-To-Day / questionable oyuncu Out sayılmaz (Markkanen "0 GP · O").
Etiket notun söylediğinden gelir; kalan maçı yalnız gerçekten Out olan düşer (site/build.py → espn_tag / is_out, template → espTag)."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "site"))
from build import espn_tag, is_out, injured_out  # noqa: E402
import build  # noqa: E402

MARKKANEN = {"name": "Lauri Markkanen", "status": "Day-To-Day", "short": "Markkanen (wrist) is questionable for Tuesday's game against Miami.", "return": "2026-11-10"}


def test_questionable_day_to_day_is_q_not_out():
    assert espn_tag(MARKKANEN) == "Q" and not is_out(MARKKANEN)


def test_out_status_with_questionable_note_is_not_out():   # ESPN upgrades the note before the status
    i = dict(MARKKANEN, status="Out")
    assert espn_tag(i) == "Q" and not is_out(i)


def test_really_out_stays_out():
    i = {"name": "X", "status": "Out", "short": "X (knee) is out for Wednesday's game and questionable for Friday."}
    assert espn_tag(i) == "O" and is_out(i)
    assert espn_tag({"name": "Y", "status": "Out", "short": "Y underwent surgery."}) == "O"


def test_other_tags():
    assert espn_tag({"status": "Day-To-Day", "short": "He is doubtful for Monday."}) == "D"
    assert espn_tag({"status": "Day-To-Day", "short": "He is probable for Monday."}) == "P"
    assert espn_tag({"status": "Day-To-Day", "short": "He is a game-time decision."}) == "GTD"
    assert espn_tag({"status": "Day-To-Day", "short": "He was held out Sunday."}) == "DTD"
    assert espn_tag({"status": "Suspension", "short": ""}) == "SUSP"


def test_injured_out_skips_questionable(tmp_path, monkeypatch):
    raw = tmp_path / "raw"; raw.mkdir()
    (raw / "espn_injuries.json").write_text(json.dumps([MARKKANEN, {"name": "Chet Holmgren", "status": "Out", "short": "Holmgren is out for Friday's game.", "return": "2099-12-06"}]))
    monkeypatch.setattr(build, "RAW", str(raw))
    weeks = [{"final": False, "lineups": {"Underwood": [{"player": "Lauri Markkanen"}, {"player": "Chet Holmgren"}]}}]
    assert injured_out(weeks) == ["Chet Holmgren"]
    assert build.injury_status(weeks) == {"Lauri Markkanen": "Q", "Chet Holmgren": "O"}


def test_browser_uses_the_same_rule():
    t = open(os.path.join(ROOT, "site", "template.html"), encoding="utf-8").read()
    assert "inj[n] = espTag(x, it.shortComment, it.longComment)" in t and "if (inj[n] === 'O' && LNAMES.has(n)) out.add(n)" in t and "r0 <= nbaDay()" in t
    assert re.search(r"const espTag = .*questionable", t, re.S)


def test_k449_in_game_exit_is_not_out():
    """K449 (Caruso, 19 Kas): "won't return to Wednesday's game" + long note "questionable for Friday" → Q; no word → DTD."""
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import build
    i = {"status": "Out", "short": "Caruso won't return to Wednesday's game against the Hawks due to right hip soreness.", "long": "For now, Caruso should be considered questionable for Friday's meeting."}
    assert build.espn_tag(i) == "Q" and not build.is_out(i)
    assert build.espn_tag({**i, "long": "He exited early."}) == "DTD"
    assert build.espn_tag({"status": "Out", "short": "X is out for Friday's game.", "long": ""}) == "O"


def test_k871_out_past_its_return_is_dtd(tmp_path, monkeypatch):
    raw = tmp_path / "raw"; raw.mkdir()
    (raw / "espn_injuries.json").write_text(json.dumps([{"name": "Alex Caruso", "status": "Out", "short": "Caruso (ankle) has been ruled out for Tuesday's game against Detroit.", "return": "2000-01-01"}]))
    monkeypatch.setattr(build, "RAW", str(raw))
    monkeypatch.setattr(build, "_box", lambda: [])
    weeks = [{"final": False, "lineups": {"Underwood": [{"player": "Alex Caruso"}]}}]
    assert injured_out(weeks) == []
    assert build.injury_status(weeks) == {"Alex Caruso": "DTD"}


def test_k870_na_dropped_when_he_played(monkeypatch):
    import datetime as dt
    d = dt.date.today().isoformat()
    monkeypatch.setattr(build, "_box", lambda: [{"name": "Kevin Porter Jr.", "played": True, "date": d}])
    weeks = [{"final": False, "start": d, "end": d, "inactive": ["Kevin Porter Jr.", "Someone Else"], "lineups": {}}]
    assert build.na_list(weeks) == ["Someone Else"]
