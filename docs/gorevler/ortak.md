# Bütün zamanlanmış görevler için ortak kurallar (K331, Serhat 15 Kas 19:21: "yap")

Her görev (şef, sabah raporu, yorumlar, iyileştirme turu (`docs/gorevler/iyilestirme.md`), turun denetimi (`docs/gorevler/denetim.md`), röntgen önerisi, projeksiyon değerlendirmesi) kendi talimatından **önce** bunu uygular.

## 1. Kopyayı güncelle (ilk adım)
Görevin çalıştığı ortamdaki eski klon ayrışabiliyor ("yerel main 50 commit ayrışmış", 15 Kas) ve gözetimsiz oturum onu sıfırlamaya
izin alamıyor (17 Kas, K388). Bu yüzden **eski klasöre hiç dokunulmaz**: her çalıştırma GitHub'dan yeni, boş bir klasöre sığ klon açar ve yalnız orada çalışır:

    D=/home/claude/feed-run-$(date +%Y%m%d%H%M%S) && git clone -q --depth 50 https://github.com/mihrinba/feed "$D" && cd "$D"

(Görevin kendi metni bunu zaten yaptırıyorsa tekrar etme.) Hiçbir şey silinmez, sıfırlanmaz. Eski klon, ayrışma, yedek dal, "dokunmadım" gibi
şeyler **hiçbir mesajda anılmaz**. Commit'ten önce her zaman `git pull -q --rebase`.

## 2. Mesaj biçimi (Serhat: "ben bunu gördüğümde olay ne anlayamıyorum; keşke bana planı ve ne yaptığını kısaca yazsa")
Mesaj gönderen görev (SendUserMessage) en çok 3 satır, sade Türkçe yazar (Plan / Yaptım / Sıradaki):
- **Plan:** ne yapacaktı ve neden (tek cümle).
- **Yaptım:** ne başlattı / ne yazdı / ne değişti (tek cümle; "şunu başlattım çünkü …").
- **Sıradaki:** Şef'in kendi planı: `python3 tools/akis.py plan` çıktısının "Sıradaki" satırı (veri ne zaman gelecek, yorumlar ne zaman,
  sabah raporu ne zaman, hafta değerlendirmesi ne zaman). Serhat 15 Kas 19:25: "haftanın planı" derken **Şef'in kendi planını** kastetti
  (bugün ne çalıştı, sırada ne var), fantezi haftasını değil. Şef mesajında "Plan" satırına `plan` çıktısının "Bugün" satırı da kısaltılarak girebilir.

Yazılmaz: dosya adları (durum.json, akis_log.jsonl …), UTC saatleri, dal / commit / push bilgisi, "kuru / gerçek mod" gibi iç terimler,
araç adları. Bunlar gerekiyorsa görev izine / uzun sürüme gider. Sabah raporunun kısa raporu kendi biçimiyle gider (sabah_raporu.md §7);
ondan sonra görev başka metin yazmaz.

## 3. Fantezi haftasının özeti: `reports/hafta_plani.md` (yan ürün; Şef mesajına girmez) (Serhat 15 Kas 19:19: "o kadar update'ten sonra en son ne yapmıştık unutuyorum")
Sabah raporu her sabah yazar (yeniden, kısa; en çok ~15 satır). İlk satır tek satırlık özet. Sonra:
- **Bu hafta:** rakip, durum (önde / geride kategoriler), kalan ekleme hakkı ve FAAB.
- **Verilen kararlar:** bu hafta kim alındı / bırakıldı / IL'e kondu ve tek cümle neden (transactions.json + sabah raporları).
- **Pazartesi kilidine kadar:** yapılacaklar (diziliş, sakat dönüşleri, bekleyen teklif).
- **İzlenecekler:** dönüş tarihleri, rol değişikliği beklenenler.
Serhat sohbette "hafta planı" derse bu dosya okunur ve kısaca anlatılır.
