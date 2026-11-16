"""K368 (Serhat 16 Kas 15:38): a free agent's Watch that says "not worth" is Nobody; a Watch needs a dated / measurable trigger."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "collectors"))
import check_takes as c


def _codes(player, bottom):
    x = {"text": "A. B.", "rv": 13, "at": "2026-11-16T16:00:00Z", "verdict": "Watch", "bottom": bottom, "kind": "game", "id": "g:x"}
    return [(lv, k) for lv, k, _ in c.check_take(player, x, {}, {}, {}, view={}) if k == "k368_watch"]


def test_not_worth_watch_is_an_error():
    assert _codes("Test Player A", "Bench wing at about 19 minutes once Murray returns; not worth adding.") == [("HATA", "k368_watch")]


def test_watch_without_trigger_warns():
    assert _codes("Test Player A", "Only a long Towns absence would help.") == [("UYARI", "k368_watch")]


def test_dated_trigger_passes():
    assert _codes("Test Player A", "Starts until Leonard returns ~Nov 23; then 15 minutes.") == []
