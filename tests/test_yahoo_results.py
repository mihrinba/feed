"""F209 / K602 (Serhat 23 Kas): Yahoo'nun kendi hafta sonuçları lig ana sayfasından; sonuç Yahoo'nunki."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "collectors")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "site"))
import yahoo_results as R, yahoo_pages as YP, haram as H


def test_parse_home_w5():
    ms, final = R.parse_home(open(os.path.join(os.path.dirname(__file__), "data", "yahoo_home_w5.html"), encoding="utf-8").read(), YP.Names())
    assert final and len(ms) == 7
    d = {m["a"]: (m["aw"], m["bw"], m["t"], m["b"]) for m in ms}
    assert d["Nevermind"] == (5, 3, 1, "TEKGERÇEK") and d["Underwood"] == (3, 5, 1, "Young Bloods")


def test_exact_percentage_decides():
    a = {"fgm": 10, "fga": 20, "ftm": 55, "fta": 73, "tpm": 0, "pts": 0, "reb": 0, "ast": 0, "stl": 0, "blk": 0, "tov": 0}
    b = {**a, "ftm": 64, "fta": 85}
    assert H.cat_outcomes(a, b)[1] == "G"     # .7534 > .7529: Yahoo gives the category, no tie at three decimals
