"""KR-91 (21 Ara 2026): kademe Claude'un yargısı, formül referans; K865 büyük sıçrama senaryosu; K866 ros review'u."""
import inspect
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("collectors", "lib", "tools"):
    sys.path.insert(0, os.path.join(ROOT, d))

import check_takes as C  # noqa: E402
import events  # noqa: E402


def _v(tier, p):
    return {"rv": 99, "at": "2026-12-21T10:00:00Z", "ros": "150+",
            "scenarios": [{"dir": "up", "tier": tier, "if": "if he keeps starting", "p": p}]}


def test_k865_jump_hata():
    out = C.check_v121("Charles Bassey", _v("Top 35", "possible"), {}, "possible: he started")
    assert any(x[0] == "HATA" and x[1] == "k865_jump" for x in out)


def test_k865_long_shot_and_small_jump_ok():
    assert not [x for x in C.check_v121("X", _v("Top 35", "long shot"), {}, "long shot") if x[1] == "k865_jump"]
    assert not [x for x in C.check_v121("X", _v("Top 60", "possible"), {}, "possible") if x[1] == "k865_jump"]


def test_senaryo_check_never_fails():
    import senaryo
    src = inspect.getsource(senaryo.check)
    assert "return 0" in src and 'print(f"HATA' not in src


def test_events_no_mandatory_tier_from_line():
    src = inspect.getsource(events)
    assert "write the tier from the line" not in src
    assert "k866:" in src and "K804/KR-91" in src
