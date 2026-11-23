# Görev akışı: saate göre değil, verinin hazır olmasına göre

Serhat 14 Kas 2026 (öneri: Project › `sezon/ORKESTRASYON_ONERI.md`). Durum: **kuru mod** (şef yalnız raporluyor; `config/akis.json` → `mod`).

## Parçalar
- **Durum dosyası `data/durum.json`:** hat her çalışmanın sonunda yazar (`tools/akis.py hat`): veri saati, son box score günü, bekleyen olay
  sayısı, kadro özeti, hafta. Her görev işini bitirince izini bırakır (`tools/akis.py iz <adım>`): hangi veriyle çalıştığı.
- **Karar kodda:** `tools/akis.py karar` şimdi neyin başlatılması gerektiğini ve nedenini söyler (yapay zekâ yok, test edilir).
- **Şef görev** (`docs/gorevler/sef.md`): kararı okur, log yazar, hat ister; başka görevi tetiklemez — yorum görevi kendi saatinde şefin kararını okur (K389, 17 Kas).
- **Ayarlar `config/akis.json`:** mod, adımların görev kimlikleri, bekleme süreleri.

## Olaylar ve adımlar
```
OLAY: kadro değişti        (Yahoo sayfa toplayıcısı: yahoo_pages.yml, günde 3 + haftalık kilit; rosters.json / transactions.json)
  → bir sonraki hat veriyi işler (toplayıcı hattan önce çalışır); yeni hafta lineup'ında hattı kendisi başlatır
  → sabah raporu: rapordan sonra ve waiver'dan (09:00) önce kadro değiştiyse bir kez daha

OLAY: gece maçları bitti   (K598, 23 Kas: son maçın tip-off'u + 2 s 20 dk; ESPN takvim önbelleği). Şef 05:40 / 06:40 / 07:40'ta bakar:
  → maç sürüyorsa bekle (sabah hattı istenmez); bittiyse ve hat ondan önce çalıştıysa hat istenir VE yorumlar başlatılır
    (yorum görevi :47'de hattın bitmesini bekler); son hatta biten olmayan maç kaldıysa (uzatma) bir sonraki şef bir kez daha ister
  GitHub'ın sabah zamanlamaları kaldırıldı (~8 saat gecikiyordu); sabah verisini yalnız şef ister.

OLAY: hat bitti            (gece maçlarından sonra ~05:45–07:50; öğlen ve akşam; projeksiyon ve olay tespiti hattın içinde)
  1. yorumlar              ← bekleyen olay var VE bu veriyle henüz yazılmadı
  2. sabah_raporu          ← günde bir kez, sabah hattı bittikten sonra (07:00–12:00)
     (1 ve 2 birbirini beklemez; rapor yorumların o anki hâlini okur)

OLAY: hafta bitti          (hafta dosyası final)
  1. iyilestirme           ← o hafta için tur yapılmadıysa (Pzt–Çar, 12:00'den sonra)
  1. rontgen               ← haber: "röntgen hazırlanabilir" (sohbette üretilir; WhatsApp'a gönderme elle)
  → iyileştirme turu kural terfi ettirirse yorum görevini kendisi başlatır (eskisi gibi)
  → projeksiyon değerlendirmesi: Salı sabah raporunun içinde (docs/gorevler/projeksiyon_degerlendirme.md)

HER ZAMAN: hat 7 saatten eskiyse (06:00–24:00) → hat istenir (data/run_request.txt)
           Yahoo toplayıcısı okuyamadıysa → haber
```
Aynı adım aynı girdiyle iki kez çalışmaz: adım başlarken `tools/akis.py gerek <adım>` (3 = zaten yapıldı), şef bir adımı başlatınca
`tools/akis.py baslat <adım>` (45 dakika "çalışıyor" sayılır).

## Geçiş
1. (14 Kas) Durum dosyası, karar kodu, görevlerde iz; şef **kuru modda**: ne başlatacağını yazar, başlatmaz. Mevcut saatler duruyor.
2. Serhat log'a bakar (`reports/akis_log.jsonl`); kararlar doğruysa `config/akis.json` → `"mod": "gercek"`.
3. Gerçek moda geçince (15 Kas 2026, Serhat: "şefi aktive edelim") şef başlatır; yorum, sabah raporu ve haftalık iyileştirme görevlerinin kendi saatleri yedek olarak kalır: her biri başlarken `tools/akis.py gerek <adım>` ile aynı işin bugün / bu veriyle yapılıp yapılmadığına bakar, yapıldıysa yazmadan biter.
4. `sezon/SISTEM.md` ve `docs/mimari.md` güncellenir.

## Açık sorulara cevaplar
- **GitHub Actions bir görevi doğrudan başlatabiliyor mu?** Bu oturumdan görünen bir yol yok (görevleri yalnız bir Claude oturumu
  başlatabiliyor); o yüzden şef birkaç saatte bir bakar. Yol açılırsa hat bitince şefi kendisi çağırır, şefin saatleri azalır.
- **Tahmin:** projeksiyon artık hattın içinde, her çalışmada (F102); ayrı adım değil.
- **Şef ne zaman mesaj atar:** yalnız bir şey başlattığında ya da bir sorun olduğunda (kuru modda: başlatacak olduğunda).
