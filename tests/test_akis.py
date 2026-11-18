"""Görev akışı: karar kodu (tools/akis.py). Durum dosyası ve saat taklit edilir."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import akis as A

UTC = dt.timezone.utc


def run(mp, D, when, hafta=None, kadro=None, yapildi=()):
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
