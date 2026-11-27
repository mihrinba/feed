"""Görev akışı: karar kodu (tools/akis.py). Durum dosyası ve saat taklit edilir."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import akis as A

UTC = dt.timezone.utc


def run(mp, D, when, hafta=None, kadro=None, yapildi=(), gece=None):
    mp.setattr(A, "gece_maclari", lambda n: gece)
    mp.setattr(A, "durum", lambda: D)
    mp.setattr(A, "now", lambda: when)
    mp.setattr(A, "hafta", lambda: hafta or {"no": 4, "son_biten": 3})
    mp.setattr(A, "kadro", lambda: kadro or {"hash": "k1", "yahoo_ok": True})
    mp.setattr(A, "rontgen_yapildi", lambda h: h in yapildi)
    return {(x["adim"], x["ne"]) for x in A.karar()}


def test_yorumlar_yeni_veriyle_baslar_ayni_veriyle_baslamaz(monkeypatch):
    t = dt.datetime(2026, 11, 14, 6, 40, tzinfo=UTC)          # 07:40 Amsterdam
    H = {"son_bitis": "2026-11-14T06:31:00Z", "veri_saati": "2026-11-14T06:31:00Z", "olaylar": {"sayi": 40, "zorunlu": 5}}
    done = {"sabah_raporu": {"son_bitis": "2026-11-14T06:35:00Z", "kadro_hash": "k1"}, "iyilestirme": {"hafta": 3}, "rontgen": {"hafta": 3}}
    assert ("yorumlar", "baslat") in run(monkeypatch, {"hat": H, "adimlar": dict(done)}, t)
    assert ("yorumlar", "baslat") not in run(monkeypatch, {"hat": H, "adimlar": {**done, "yorumlar": {"girdi_veri_saati": H["veri_saati"], "durum": "ok"}}}, t)
    assert ("yorumlar", "baslat") not in run(monkeypatch, {"hat": {**H, "olaylar": {"sayi": 0}}, "adimlar": dict(done)}, t)
    # şef az önce başlattı, iz henüz yok → yeniden başlatılmaz
    assert ("yorumlar", "baslat") not in run(monkeypatch, {"hat": H, "adimlar": {**done, "yorumlar": {"son_baslatma": "2026-11-14T06:33:00Z"}}}, t)


def test_yorumlar_parti_kalan_olay_varsa_devam_eder(monkeypatch):      # KR-61
    t = dt.datetime(2026, 11, 14, 6, 40, tzinfo=UTC)
    H = {"son_bitis": "2026-11-14T06:31:00Z", "veri_saati": "2026-11-14T06:31:00Z", "olaylar": {"sayi": 300, "zorunlu": 5}}
    done = {"sabah_raporu": {"son_bitis": "2026-11-14T06:35:00Z", "kadro_hash": "k1"}, "iyilestirme": {"hafta": 3}, "rontgen": {"hafta": 3}}
    y = {"girdi_veri_saati": H["veri_saati"], "durum": "ok", "son_bitis": "2026-11-14T06:50:00Z"}
    assert ("yorumlar", "baslat") in run(monkeypatch, {"hat": H, "adimlar": {**done, "yorumlar": {**y, "kalan": 247}}}, t)
    assert ("yorumlar", "baslat") not in run(monkeypatch, {"hat": H, "adimlar": {**done, "yorumlar": {**y, "kalan": 0}}}, t)


def test_sabah_raporu_gunde_bir_kez(monkeypatch):
    t = dt.datetime(2026, 11, 14, 6, 40, tzinfo=UTC)
    H = {"son_bitis": "2026-11-14T06:31:00Z", "veri_saati": "2026-11-14T06:31:00Z", "olaylar": {"sayi": 0}}
    assert ("sabah_raporu", "baslat") in run(monkeypatch, {"hat": H, "adimlar": {"sabah_raporu": {"son_bitis": "2026-11-13T07:15:00Z"}}}, t)
    bugun = {"sabah_raporu": {"son_bitis": "2026-11-14T06:36:00Z", "kadro_hash": "k1"}}
    assert ("sabah_raporu", "baslat") not in run(monkeypatch, {"hat": H, "adimlar": bugun}, t)
    assert ("sabah_raporu", "baslat") in run(monkeypatch, {"hat": H, "adimlar": bugun}, t, kadro={"hash": "k2", "yahoo_ok": True})   # waiver'dan önce kadro değişti
    aksam = dt.datetime(2026, 11, 14, 17, 40, tzinfo=UTC)
    assert ("sabah_raporu", "baslat") not in run(monkeypatch, {"hat": {**H, "son_bitis": "2026-11-14T17:30:00Z"}, "adimlar": {}}, aksam)


def test_hafta_bitince_ve_bayat_hat(monkeypatch):
    pzt = dt.datetime(2026, 11, 16, 12, 30, tzinfo=UTC)       # Pazartesi 13:30 Amsterdam
    H = {"son_bitis": "2026-11-16T10:40:00Z", "veri_saati": "2026-11-16T10:40:00Z", "olaylar": {"sayi": 0}}
    k = run(monkeypatch, {"hat": H, "adimlar": {"iyilestirme": {"hafta": 3}, "rontgen": {"hafta": 3}}}, pzt, hafta={"no": 4, "son_biten": 4})
    # 16 Kas: iyileştirme durdu (config trigger boş); röntgen yalnız son hafta final olunca (W4 final değilken W3 yeniden hatırlatılmaz)
    assert ("iyilestirme", "baslat") not in k and ("rontgen", "haber") in k
    assert ("rontgen", "haber") not in run(monkeypatch, {"hat": H, "adimlar": {"rontgen": {"hafta": 2}}}, pzt, hafta={"no": 4, "son_biten": 3, "durum": "bitti_sonuc_bekliyor"})
    assert ("rontgen", "haber") in run(monkeypatch, {"hat": H, "adimlar": {"rontgen": {"hafta": 3}}}, pzt, hafta={"no": 5, "son_biten": 4, "durum": "suruyor"})
    k = run(monkeypatch, {"hat": H, "adimlar": {"iyilestirme": {"hafta": 4}, "rontgen": {"hafta": 4}}}, pzt, hafta={"no": 5, "son_biten": 4})
    assert not {x for x in k if x[0] in ("iyilestirme", "rontgen")}
    gec = dt.datetime(2026, 11, 16, 19, 0, tzinfo=UTC)
    assert ("hat", "hat_iste") in run(monkeypatch, {"hat": H, "adimlar": {}}, gec)
    assert ("kadro", "haber") in run(monkeypatch, {"hat": H, "adimlar": {}}, pzt, kadro={"hash": "k1", "yahoo_ok": False})


def test_rontgen_bir_kez_ve_yapildiysa_hic(monkeypatch):
    """Serhat 18 Kas 18:49: W4 röntgeni pazartesi yapıldı ama şef çarşamba yine "hazırlanabilir" dedi (durum.json işlenmemişti)."""
    H = {"son_bitis": "2026-11-18T15:53:00Z", "veri_saati": "2026-11-18T15:53:00Z", "olaylar": {"sayi": 0, "zorunlu": 0}}
    car = dt.datetime(2026, 11, 18, 17, 40, tzinfo=UTC)
    W = {"no": 5, "son_biten": 4, "durum": "suruyor"}
    assert ("rontgen", "haber") in run(monkeypatch, {"hat": H, "adimlar": {"rontgen": {"hafta": 3}}}, car, hafta=W)
    assert ("rontgen", "haber") not in run(monkeypatch, {"hat": H, "adimlar": {"rontgen": {"hafta": 3}}}, car, hafta=W, yapildi=(4,))
    assert ("rontgen", "haber") not in run(monkeypatch, {"hat": H, "adimlar": {"rontgen": {"hafta": 3}}, "rontgen_bildirilen": 4}, car, hafta=W)


def test_gece_maclari_bitince_hat_ve_yorum_k598(monkeypatch):
    """K598 (Serhat 23 Kas): sabah verisi maçlar bitince gelsin; erken bittiyse yorumlar da erken."""
    son = dt.datetime(2026, 11, 23, 1, 30, tzinfo=UTC)          # son maç 02:30 Amsterdam
    G = {"son": son, "bitis": son + A.MAC_SURESI, "bitmemis": 7, "sayi": 7}
    H = {"son_bitis": "2026-11-22T22:18:00Z", "veri_saati": "2026-11-22T22:18:00Z", "olaylar": {"sayi": 0}}
    done = {"sabah_raporu": {"son_bitis": "2026-11-22T07:15:00Z", "kadro_hash": "k1"}, "yorumlar": {"girdi_veri_saati": H["veri_saati"], "durum": "ok"}}
    erken = dt.datetime(2026, 11, 23, 4, 40, tzinfo=UTC)          # 05:40 Amsterdam
    k = run(monkeypatch, {"hat": H, "adimlar": dict(done)}, erken, gece=G)
    assert ("hat", "hat_iste") in k and ("yorumlar", "baslat") in k
    # maçlar sürüyor (son maç 04:00'te başladı): hat istenmez, bayat kuralı da beklemez
    son2 = dt.datetime(2026, 11, 23, 3, 0, tzinfo=UTC)
    G2 = {"son": son2, "bitis": son2 + A.MAC_SURESI, "bitmemis": 10, "sayi": 10}
    k = run(monkeypatch, {"hat": H, "adimlar": dict(done)}, dt.datetime(2026, 11, 23, 5, 10, tzinfo=UTC), gece=G2)
    assert ("hat", "hat_iste") not in k and ("yorumlar", "baslat") not in k
    # hat maçlardan sonra çalıştı, hepsi bitmiş → yeniden istenmez; bir maç bitmemişse (uzatma) bir kez daha
    H2 = {**H, "son_bitis": "2026-11-23T04:50:00Z", "veri_saati": "2026-11-23T04:50:00Z"}
    d2 = {**done, "yorumlar": {"girdi_veri_saati": H2["veri_saati"], "durum": "ok"}}
    t = dt.datetime(2026, 11, 23, 5, 40, tzinfo=UTC)
    assert ("hat", "hat_iste") not in run(monkeypatch, {"hat": H2, "adimlar": d2}, t, gece={**G, "bitmemis": 0})
    assert ("hat", "hat_iste") in run(monkeypatch, {"hat": H2, "adimlar": d2}, t, gece={**G, "bitmemis": 1})
    # akşam maçı sürerken (hafta sonu 19:00 maçı, 18:40 şef) hat istenmez
    ak = dt.datetime(2026, 11, 21, 18, 0, tzinfo=UTC)
    Ga = {"son": ak, "bitis": ak + A.MAC_SURESI, "bitmemis": 1, "sayi": 1}
    Ha = {"son_bitis": "2026-11-21T14:00:00Z", "veri_saati": "2026-11-21T14:00:00Z", "olaylar": {"sayi": 0}}
    run(monkeypatch, {"hat": Ha, "adimlar": {}}, dt.datetime(2026, 11, 21, 18, 40, tzinfo=UTC), gece=Ga)
    assert not any("gece" in x["neden"] for x in A.karar())   # akşam hattı başka nedenle (bayat / Yahoo) istenebilir


def test_gece_maclari_onbellekten(monkeypatch, tmp_path):
    import json
    raw = tmp_path / "raw"; raw.mkdir()
    (raw / "espn_schedule_cache.json").write_text(json.dumps({"20261122": [
        {"at": "2026-11-22T23:00Z", "done": True}, {"at": "2026-11-23T01:30Z", "done": False}],
        "20261123": [{"at": "2026-11-24T00:00Z", "done": False}]}))
    monkeypatch.setattr(A, "NBA_SEASON", str(tmp_path))
    g = A.gece_maclari(dt.datetime(2026, 11, 23, 5, 0, tzinfo=UTC))
    assert g["sayi"] == 2 and g["bitmemis"] == 1 and g["son"] == dt.datetime(2026, 11, 23, 1, 30, tzinfo=UTC)
