# Görev: haftalık iyileştirme turu (KR-73, KR-74; Serhat 28 Kas 23:32)

**Önce: `docs/gorevler/ortak.md`** (kopyayı güncelle, mesaj biçimi). Tasarım: `docs/iyilestirme_sistemi.md`.

Her Salı 00:47 (Pazartesi gecesi) (Amsterdam). Amaç: haftanın karnesini çıkarmak, en zayıf ölçülerden **genel** kural hipotezi üretmek, hafta boyunca
biriken yorum kuralı adaylarını (KR-74) vaka setinden geçirip etkin talimata almak. Ucuz kalır: karne düz Python; Claude yalnız okur ve yazar.

## 1. Karne
Önce L3 için (K844): `pip install --break-system-packages freezegun` ve `git fetch -q --unshallow` (klon sığsa; hat karnesi L3'ü artık "ölçülmedi" diye geçer, sayı turda çıkar). Sonra `python3 tools/karne.py` (hat yazdıysa `reports/karne/latest.md` bugünün tarihini taşır; yine de yeniden koşmak saniyeler sürer).
Ayın ilk turunda ayrıca `python3 tools/sezon_testi.py` (geçen sezonların o ayı).

## 2. Teşhis: en zayıf 3 ölçü
Karnede referansın gerisinde kalan ya da geçen haftaya göre kötüleşen ölçüleri bul (L1 projeksiyon, L2 görüş, L3 etiket ayar / saklı, L4
kalibrasyon). Her biri için **neden**: hangi kural ya da varsayım (veriyle göster: hangi kesit, kaç oyuncu, hangi durum). Oyuncu adı örnek
olabilir ama hipotez **genel kural** olur (KR-72 f). Gürültü bandının içindeki farklar hipotez değildir (`docs/iyilestirme_sistemi.md` §5).

## 3. Hipotezleri yaz
- Kod / eşik / etiket kuralı (L1, L3, L4, L5, L8) → `docs/backlog.md`, "İyileştirme kuyruğu" maddesi: hipotez, kanıt (karne satırı), nasıl
  ölçülecek (`tools/eval_rules.py --before`, `tools/proj_eval.py --backtest`, `tools/sezon_testi.py`), beklenen etki. Numara: en büyük K'nin bir
  fazlası; `python3 tools/backlog_check.py`. Kodu bu turda **değiştirme**: değişiklik Serhat'la, kapıdan geçerek yapılır.
- Yorum kuralı (L2, L6) → `docs/claude_yorum_aday.md`'ye aday (o dosyanın biçimiyle).
- **Denetim (Serhat 29 Ara 03:32):** durum hücresinde `denetim: Serhat bekliyor` yazan maddeye **dokunma** (metin, durum, numara); Serhat kontrol edene kadar
  öyle kalır. Denetimin notu (`**Denetim …**`) yeni hipotez yazarken okunur: itiraz edilen hesap yöntemi tekrarlanmaz. Denetim: `docs/gorevler/denetim.md` (Salı 09:17).

## 4. Adaylar → vaka seti → sürüm (KR-74)
`docs/claude_yorum_aday.md`'de aday yoksa bu adımı atla.
- **Vaka seti yoksa** (`tests/cases/vaka.json` yok; planın 6. adımı): adayları **terfi ettirme**; mesajda "N aday bekliyor, vaka seti hazır değil".
- Vaka seti var (30 Kas): `tests/cases/README.md`'deki koşuyu uygula (aday kurallarla vakalara görüş yazdır, kabul ölçütleriyle puanla). Kapı: önceki
  sürümün geçtiği hiçbir vaka bozulmaz ve adayın hedeflediği vakalar geçer. Geçen adaylar `docs/claude_yorum.md`'ye taşınır (kural sürümü:
  tek tek görüşleri yeniden yazdırmak gerekmiyorsa ek sürüm, ör. v13.2; Sürüm geçmişi satırı), aday dosyasından silinir. Kalan aday kalır, nedeni yazılır.
- `docs/kararlar.md`'deki bir kararla çelişen aday terfi etmez: mesajda "KR-n ile çelişiyor, Serhat'ın kararı gerekir".

## 5. Kaydet
`python3 -m pytest -q` geçmeli. Tek commit: `reports/karne/`, backlog, aday / talimat değişiklikleri (oturumun Co-Authored-By / Claude-Session
satırları); `git pull -q --rebase && git push -q`. **`data/run_request.txt` yazma**, hattı çalıştırma.

## 6. Mesaj (SendUserMessage, Türkçe, en çok 8 satır)
- Karne: her katmanın bu haftaki ölçüsü referansla (tek satır her biri; değişmeyeni "aynı" diye geç).
- En zayıf 3 ölçü ve hipotezler (backlog numarasıyla).
- Adaylar: kaç aday, vaka seti sonucu, hangisi etkin oldu / bekliyor.

Değişebilecek dosyalar: `reports/karne/`, `docs/backlog.md`, `docs/claude_yorum_aday.md`, `docs/claude_yorum.md` (yalnız 4. adım),
`tests/cases/` (yalnız sonuç). Kod, site, config, workflow, Yahoo dosyaları: dokunma.
