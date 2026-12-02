# Yorum talimatı · aday kurallar (KR-74)

Hafta içinde çıkan yorum kuralı önerileri burada birikir; etkin talimat `docs/claude_yorum.md` hafta içinde değişmez.
Pazartesi haftalık iyileştirme turu: karne → bu dosyadaki adaylar → vaka seti (D) bir parti → kapı → geçen adaylar etkin talimata taşınır, bu dosyadan silinir.

Biçim: `## <tarih> · <kaynak> · <kısa ad>` + kural metni + neden (hangi muhakeme kazandı, karne / veri) + ilgili KR / K.

(28 Kas'taki KR-72 kuralları KR-74'ten önce doğrudan etkin talimata girdi: v13.1.)

## 28 Kas · Serhat · son notlar olay bilgisinde
**Kural:** Bir oyuncunun olayına (maç, gözden geçirme, haber) son 2–3 notunun metni eklenir (`ctx.recent_notes`: tarih, tür, metin, hüküm).
Yeni not bunlarla çelişmez, aynı cümleyi tekrar etmez; önceki notta yazılan bir koşul ("28 dakikaya çıkarsa…") tuttu mu, tutmadı mı söylenir.
**Neden:** Önceki notların metni Claude'a gelmiyor; yalnız görüş, görüş geçmişi, oyuncu dosyası ve izleme kuralları geliyor. İzleme kuralına
çevrilmemiş koşul unutuluyor, aynı gözlem tekrar yazılabiliyor.
**Ölçüm:** vaka setinde tekrar ve çelişki sayısı; maliyet: olay başına en çok ~1.800 karakter. Kod: `collectors/events.py` ctx (kapıdan geçerse).
**Durum (1 Ara turu):** bekliyor. Kural `ctx.recent_notes`'a dayanıyor; bu alan olay bilgisinde henüz yok (vaka girdilerinde 0), o yüzden vaka setinde
sınanamadı. Önce events.py kodu (kapıdan geçerek), sonra bir tekrar / çelişki vakası (ör. K750 Ware / Turner) ile koşulur.

## 29 Kas · Serhat · maç notu önce "neden bu kadar dakika" — TERFİ ETTİ 1 Ara (K770): `docs/claude_yorum.md` v13.1-8, içerik şartı (konum serbest, KR-18 bozulmaz); vaka kapısı 1 Ara turunda açıktı.

## 2 Ara · Dan (panic list) · okur için yazım: kaldıraç, kuyruk, fiyat, tarih, jargon
**Kural adayları (rapor `reports/karsilastirma/2026-12-02-dan.md` "Nasıl söylüyoruz"):**
1. **Kaldıraç gözlenebilir olur:** yukarı / aşağı senaryo bir olay ya da sayıyla yazılır ("Davis yokken 28–30 dk → Top 65"; "FG %45'e dönerse Top 65"). "if his usage climbs", "more shots would lift him" gibi gözlenemeyen tetik yazılmaz.
2. **Kuyruk tekrarı yok:** maç notu değişmeyen kademeyi tekrar ederek bitmez ("Top 150 holds", "Nothing changes at Top 100"). Kademe değiştiyse ne değiştiğini söyler; değişmediyse ya hiç anmaz ya da neden bu gecenin sayının değiştirmediğini tek cümleyle söyler.
3. **BUY LOW / SELL HIGH fiyatı:** etiket alım / satım diyorsa Outlook ya da not bir karşılık bandı verir ("about a #80 player in return").
4. **Tarih kayması bir kez söylenir:** dönüş tahmini önceki notta yazılandan kaydıysa ilk cümlede "moved from Dec 2 to Dec 13" denir.
5. **Jargon yerine sonuç:** "usage 8.6 per 36" yerine "his smallest shot share of the season"; sayı gerekiyorsa sezonuyla karşılaştırılarak, tek kez.
**Neden:** Dan'in 10 oyunculuk bölümünde her hükmün fiyatı, kaldıracı, nedeni ve zamanı var; bizim notlarımızda rakamlar doğru ama okur için sonuç sona kalıyor ya da hiç yazılmıyor. Sarr'da Dan'in kaldıracı (Davis'siz 28–30 dk) bizim verimizle doğrulandı; bizimki ("kullanım artarsa") ölçülemiyor.
**Ölçüm:** vaka setinde (D) bu 10 oyuncunun son notları; kuyruk tekrarı ve gözlenemeyen tetik sayısı. İlgili: KR-72, K766, v13.1-8.
