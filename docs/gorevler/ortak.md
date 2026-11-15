# Bütün zamanlanmış görevler için ortak kurallar (K331, Serhat 15 Kas 19:21: "yap")

Her görev (şef, sabah raporu, yorumlar, iyileştirme turu, röntgen önerisi, projeksiyon değerlendirmesi) kendi talimatından **önce** bunu uygular.

## 1. Kopyayı güncelle (ilk adım)
Görevin çalıştığı ortamdaki klon eski kalabiliyor ("yerel main 50 commit ayrışmış", 15 Kas). İşe başlamadan:

    git fetch -q origin && git checkout -q -B main origin/main

Bu yalnız görevin kendi kopyasını GitHub'daki hâle getirir; GitHub'daki geçmişe dokunmaz. Ayrışma, yedek dal, "dokunmadım" gibi
şeyler **hiçbir mesajda anılmaz**. Commit'ten önce her zaman `git pull -q --rebase`.

## 2. Mesaj biçimi (Serhat: "ben bunu gördüğümde olay ne anlayamıyorum; keşke bana planı ve ne yaptığını kısaca yazsa")
Mesaj gönderen görev (SendUserMessage) en çok 3 satır, sade Türkçe yazar:
- **Plan:** ne yapacaktı ve neden (tek cümle).
- **Yaptım:** ne başlattı / ne yazdı / ne değişti (tek cümle; "şunu başlattım çünkü …").
- **Hafta:** `reports/hafta_plani.md`'nin ilk satırı (ör. "Young Bloods'a karşı · 2 ekleme hakkı · Pzt kilidi: Markkanen yedekte").

Yazılmaz: dosya adları (durum.json, akis_log.jsonl …), UTC saatleri, dal / commit / push bilgisi, "kuru / gerçek mod" gibi iç terimler,
araç adları. Bunlar gerekiyorsa görev izine / uzun sürüme gider. Sabah raporunun kısa raporu kendi biçimiyle gider (sabah_raporu.md §7);
ondan sonra görev başka metin yazmaz.

## 3. Haftanın planı: `reports/hafta_plani.md` (Serhat 15 Kas 19:19: "o kadar update'ten sonra en son ne yapmıştık unutuyorum")
Sabah raporu her sabah yazar (yeniden, kısa; en çok ~15 satır). İlk satır tek satırlık özet (Şef'in "Hafta" satırı). Sonra:
- **Bu hafta:** rakip, durum (önde / geride kategoriler), kalan ekleme hakkı ve FAAB.
- **Verilen kararlar:** bu hafta kim alındı / bırakıldı / IL'e kondu ve tek cümle neden (transactions.json + sabah raporları).
- **Pazartesi kilidine kadar:** yapılacaklar (diziliş, sakat dönüşleri, bekleyen teklif).
- **İzlenecekler:** dönüş tarihleri, rol değişikliği beklenenler.
Serhat sohbette "hafta planı" derse bu dosya okunur ve kısaca anlatılır.
