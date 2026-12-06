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

## 2 Ara · Dan (panic list) — TERFİ ETTİ 2 Ara (Serhat 18:11 "hemen", KR-74 istisnası): `docs/claude_yorum.md` v13.2 kural 11–17; vaka seti 10/15 → 15/15, kapı açık.

## 5 Ara · Serhat · notlar checklist gibi değil, maça bakanın sorusuna cevap — TERFİ ETTİ 5 Ara (Serhat 17:52 "etkinleştir", KR-74 istisnası): `docs/claude_yorum.md` en üstte "Ses" kutusu (v13.2-24); vaka seti 7 Ara turunda koşar.

## 6 Ara · Dan (5 Ara add/drop/hold) · ilk start gecesi yukarı senaryo — TERFİ ETTİ 6 Ara (Serhat 02:51, KR-74 istisnası): `docs/claude_yorum.md` v13.2-25 (K823 trigger ile birlikte)
**Kural:** Bir oyuncu ilk kez ilk beşe çıktığında ya da ortalamasının çok üstünde dakika aldığında görüş "tek maç rol yapmaz" diyebilir, ama koşulu **yukarı senaryo** olarak yazar: `{"dir":"up","tier":<senaryo.py ile o dakikadaki kademe>,"if":"25+ min as starter"}`. Bir sonraki maçlarda koşul tutarsa senaryo ulaşıldı izlemesi (K733) not açar; etiket KR-86 ile WATCH olur.
**Neden:** Maluach (3 Ara): 26 dk ile ilk start, görüş 150+ ve senaryosuz kaldı; Dan "al" dedi, Serhat 3 Ara "en azından watch olmalı" dedi. Senaryo olmayınca ne etiket ne izleme çalışıyor.
**Ölçüm:** vaka setinde ilk start / dakika sıçraması olaylarında senaryo yazılma oranı. **İlgili:** K822, KR-86, K733.
