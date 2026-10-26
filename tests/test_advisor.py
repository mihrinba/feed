import datetime as dt
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (os.path.join(ROOT, "advisor"), os.path.join(ROOT, "lib"), ROOT):
    sys.path.insert(0, p)

from core import Calendar           # noqa: E402
import model, run                   # noqa: E402

CAL = Calendar(dt.date(2026, 10, 20), dt.date(2026, 10, 25))


def test_lineup_week_monday_is_this_week():
    assert run.lineup_week(CAL, dt.date(2026, 10, 26)) == 2        # Pazartesi sabahı: kilitlenecek olan bu hafta
    assert run.lineup_week(CAL, dt.date(2026, 10, 27)) == 3        # Salı: gelecek hafta
    assert run.lineup_week(CAL, dt.date(2026, 10, 25)) == 2        # Pazar: gelecek hafta


def test_scale_proj_to_current_minutes():
    pr = {c: 1.0 for c in model.PROJ_COUNT}; pr["min"] = 20.0
    s = model.scale_proj(pr, {"min": 25.0})
    assert abs(s["pts"] - 1.25) < 1e-9 and abs(s["min"] - 25.0) < 1e-9
    assert abs(model.scale_proj(pr, {"min": 60.0})["pts"] - 1.4) < 1e-9   # üst sınır
