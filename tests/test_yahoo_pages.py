"""Yahoo sayfa toplayıcısı (K285): saat çevirisi ve Transactions satırı ayrıştırma."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "collectors"))
import yahoo_pages as y

T = dt.date(2026, 11, 13)


def test_saat_abd_dogu_amsterdam():
    assert y.when("Nov 13, 4:19 am", T) == ("2026-11-13", "10:19")
    assert y.when("Nov 12, 8:42 pm", T) == ("2026-11-13", "02:42")     # gece yarısını geçer
    assert y.when("Nov 10,4:17 am", T) == ("2026-11-10", "10:17")       # FAB sekmesinde boşluksuz


def test_hafta_kurali_ve_ad():
    assert y.nsuf("Bobby Portis Jr.") == y.nsuf("Bobby Portis")
    N = y.Names()
    assert N.team(". s k y n e t") == "skynet" and N.team("Game Time Desicion") == "Game Time Decision"


def test_hareket_satiri():
    N = y.Names()
    p = sorted(N.ros["teams"]["Underwood"])[0]
    row = ('<table class="Table Tst-transaction-table"><tr><td><div class="Pbot-xs"><a href="x" target="sports">%s</a><h6>$3 Waiver</h6></div>'
           '<div class="Pbot-xs"><a href="x" target="sports">%s</a><h6>To Waivers</h6></div></td>'
           '<td><a class="Tst-team-name" href="x">Underwood</a><span class="F-timestamp">Nov 11, 4:17 am</span></td></tr></table>') % (p, p)
    m = y.parse_tx(row, N, T)
    assert [(x["type"], x.get("faab")) for x in m] == [("add", 3), ("drop", None)] and m[0]["date"] == "2026-11-11" and m[0]["time"] == "10:17"


def test_ad_yazimi_farki_ayni_hareket():
    assert y.norm("Dennis Schroder") == y.norm("Dennis Schröder")
