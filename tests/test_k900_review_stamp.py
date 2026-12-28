"""K900 (Serhat 28 Ara, Holmgren): a review that returns no view still dates the view and its outlook."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import event_chunks as EC


def test_review_without_view_dates_the_view(tmp_path, monkeypatch):
    d = tmp_path / "d"; d.mkdir(); out = tmp_path / "o"; out.mkdir()
    old = {"tier": "Top 35", "outlook": "Out until Jan 2.", "at": "2026-12-17T07:10:48Z", "outlook_at": "2026-12-17T07:10:24Z"}
    for name, obj in (("advice.json", {"players": {}, "teams": {}}), ("player_state.json", {"players": {"Chet Holmgren": old}}),
                      ("player_notes.json", {"players": {}}), ("team_notes.json", {"teams": {}})):
        (d / name).write_text(json.dumps(obj))
    (out / "in_1.json").write_text(json.dumps({"events": [{"id": "review:Chet Holmgren:2026-12-26", "kind": "review", "player": "Chet Holmgren"}]}))
    (out / "out_1.json").write_text(json.dumps({"rules": 13, "players": {"Chet Holmgren": {"take": {"id": "review:Chet Holmgren:2026-12-26", "kind": "review", "text": "Still out."}}}}))
    monkeypatch.setattr(EC, "D", str(d))
    EC.merge(str(out))
    v = json.loads((d / "player_state.json").read_text())["players"]["Chet Holmgren"]
    assert v["at"] > "2026-12-17" and v["outlook_at"] == v["at"] and v["tier"] == "Top 35"
