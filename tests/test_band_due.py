"""K695: a view whose band the season rank has left for a week is due for review (Rollins: #223 with ROS Top 100–150)."""
import datetime as dt, os, sys
import events as E  # noqa: E402

T = dt.date(2026, 11, 25)
V = {"ros_range": ["Top 100", "Top 150"], "ros": "Top 150", "at": "2026-11-22T06:59:09Z"}
R = lambda r: {"rank": r, "gp": 15}


def test_below_for_a_week():
    assert "below" in E.band_due("Ryan Rollins", V, R(223), R(229), T)


def test_only_today_is_not_enough():
    assert E.band_due("x", V, R(223), R(150), T) is None


def test_fresh_view_waits():
    assert E.band_due("x", {**V, "at": "2026-11-24T06:00:00Z"}, R(223), R(229), T) is None


def test_window_uses_now_band():
    v = {**V, "now_range": ["Top 60", "Top 100"], "window_end": "2026-12-13"}
    assert E.band_due("x", v, R(105), R(108), T) is None          # 10 places of slack; inside the ROS band too, and the window's band is the one that counts
    assert "above" in E.band_due("x", v, R(20), R(22), T)
    assert "below" in E.band_due("x", v, R(130), R(140), T)          # inside the ROS band, below the window's


def test_out_and_short_seasons_skip():
    assert E.band_due("x", {**V, "role": "out"}, R(223), R(229), T) is None
    assert E.band_due("x", V, {"rank": 223, "gp": 5}, R(229), T) is None
