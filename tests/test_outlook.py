"""F100: durum metninin dayandığı olgular (deps) taze veriyle sınanır; bozulunca metin gizlenir."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "collectors"))
import events as E

T = dt.date(2026, 11, 16)   # KR-43: 4 days after the texts below (5+ days = outdated)
G = lambda d, m=30, s=True: {"date": d, "min": m, "starter": s, "played": True, "team": "DET"}
V = lambda deps, at="2026-11-12T07:00:00Z": {"at": at, "outlook": "Starts while Duren is out.", "deps": deps}


def chk(v, by=None, I=None, ros=None, today=T):
    return E.outlook_check("A B", v, by or {}, I or {}, ros or {}, today)


def test_metin_yoksa_kontrol_yok():
    assert chk({"at": "2026-11-12T07:00:00Z"}) is None


def test_takim_arkadasi_donunce_gizlenir():
    v = V([{"k": "mate_out", "p": "Jalen Duren"}])
    assert chk(v, {"Jalen Duren": [G("2026-11-10")]}) is None                       # metinden önceki maç sayılmaz
    assert chk(v, {"Jalen Duren": [G("2026-11-14")]}) == ("Jalen Duren returned on Nov 14", True)


def test_sakat_oyuncu_oynayinca_gizlenir():
    assert chk(V([{"k": "out"}]), {"A B": [G("2026-11-18")]}) == ("back on the court on Nov 18", True)
    assert chk(V([{"k": "out"}]), I={"A B": {"status": "Out", "date": "2026-11-19"}}) is None    # zaten "out" diyor


def test_ilk_bes_ve_dakika():
    v = V([{"k": "starter", "v": True}, {"k": "min", "lo": 28, "hi": 34}])
    assert chk(v, {"A B": [G("2026-11-13", 30, False)]}) is None                    # tek maç yetmez
    assert chk(v, {"A B": [G("2026-11-13", 30, False), G("2026-11-15", 30, False)]})[1] is True
    assert chk(v, {"A B": [G("2026-11-13", 20), G("2026-11-15", 22), G("2026-11-17", 21)]})[0].startswith("21 minutes")
    assert chk(v, {"A B": [G("2026-11-13", 26), G("2026-11-15", 27), G("2026-11-17", 29)]}) is None   # 3 dk pay


def test_yeni_out_haberi_ve_takas():
    assert chk(V([]), I={"A B": {"status": "Out", "date": "2026-11-15"}}) == ("listed out on Nov 15", True)
    assert chk(V([]), I={"A B": {"status": "Out", "date": "2026-11-11"}}) is None    # metin bunu biliyordu
    assert chk(V([{"k": "team", "v": "DET"}]), ros={"A B": {"team": "UTA"}}) == ("now with UTA", True)


def test_10_gunden_eski_metin_outdated_ama_gizlenmez():   # KR-71 (KR-43 was 5 days, before that 14)
    assert chk(V([]), today=dt.date(2026, 11, 22)) is None
    assert chk(V([]), today=dt.date(2026, 11, 23)) == ("outlook from Nov 12", False)
    assert chk(V([]), today=dt.date(2026, 11, 27)) == ("outlook from Nov 12", False)


def test_check_takes_durum_metni():
    import check_takes as C
    codes = lambda v: {c for _, c, _ in C.check_outlook("John Collins", v)}
    ok = {"rv": 12, "at": "2026-11-15T07:00:00Z", "role": "borrowed", "outlook": "Starts at center only because Jalen Duren is out. When Duren returns he goes back to the bench.",
          "deps": [{"k": "mate_out", "p": "Jalen Duren"}, {"k": "starter", "v": True}, {"k": "min", "lo": 28, "hi": 34}]}
    assert codes(ok) == set()
    assert "f100_date" in codes({**ok, "outlook": "Starts until Duren is back on Nov 28."})
    assert "f100_mate" in codes({**ok, "deps": [{"k": "starter", "v": True}]})
    assert "f100_out" in codes({**ok, "role": "out"})
    assert "f100_deps" in codes({**ok, "deps": [{"k": "form"}]})
    assert "f100_open" in codes({**ok, "outlook": "A Top 100 player while Jalen Duren is out."})
    assert codes({"rv": 12, "at": "2026-11-15T07:00:00Z"}) == {"f100_missing"} and codes({"rv": 12, "at": "2026-11-10T07:00:00Z"}) == set()


def test_k490_donem_sonu_arkadasin_donusu():   # K490: window_end vs the teammate's ESPN return
    import check_takes as C
    ps = {"Jaxson Hayes": {"window_end": "2026-12-04", "role": "borrowed", "deps": [{"k": "mate_out", "p": "Jusuf Nurkic"}]}}
    assert [c for _, c, _ in C.window_mate_return(ps, [{"name": "Jusuf Nurkic", "return": "2026-11-29"}])] == ["window_mate_return"]
    assert C.window_mate_return(ps, [{"name": "Jusuf Nurkic", "return": "2026-12-03"}]) == []
