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

## 5 Ara · Serhat · notlar checklist gibi değil, maça bakanın sorusuna cevap ("yorumlarımız çok robot ve checklist gibi; ben o maça baktığımda aklımdaki sorulara cevap vermeli")
**Kural:** Not yazmadan önce kutu skoruna Serhat'ın gözüyle bak ve aklına gelecek **bir** soruyu bul: en tuhaf sayı nedir (27 dakika, 2 şut, 4 faul, 0 ribaund) ve "neden?", sonra "sürer mi?", sonra "benim için ne demek?" (tut / al / bırak). Not bu soruların cevabıdır, bu sırayla, konuşur gibi: maçı izlemiş bir muhabirin arkadaşına anlattığı iki cümle. Kurallar (v10–v13) **kontrol listesidir, şablon değildir**: yalnız soruyu cevaplayan maddeyi kullan; görüşte zaten yazan uzun yoklukları (Caruso notunda "J. Williams, Wallace (both about Mar 2) and Holmgren (about Jan 2) out" — üçü 25 Ekim'den beri yok, bu geceyi açıklamıyor), sakatlık tarihlerini, kademe tekrarını, "up from X before" istatistiğini soruya cevap değilse yazma.
**Örnek (Caruso, 2 Ara, 27 dk, 19 sayı):** robot: "Nineteen points came with Jalen Williams, Cason Wallace (both about Mar 2) and Chet Holmgren (about Jan 2) out. He has averaged 1.8 steals over the last six games, up from 1.0 before, and stays a Top 150 player." → soru: "Neden 27 dakika?" → "His fourth straight game at 24-plus minutes since the hip: with Jaylin Williams out since Nov 20, Oklahoma City plays smaller and he takes the backup minutes. That lasts until Williams is back, about Dec 10; the 7-of-9 shooting will not."
**Neden:** Kural sayısı arttıkça (v13.2'de 22 madde) notlar maddeleri sırayla işaretliyor; okuyucunun sorusu ("neden bu kadar oynadı?") cevapsız kalıyor (Caruso 2 ve 5 Ara). 29 Kas "neden bu kadar dakika" kuralı (v13.1-8) içerik şartı olarak girdi ama ses değişmedi.
**Ölçüm:** vaka setinde her nota "maça bakan bir okuyucunun ilk sorusu neydi, not cevaplıyor mu?" puanı (0/1) ve "görüşte zaten olanı tekrar ediyor mu?"; hedef ≥ 13/15.
**İlgili:** K819, K770 (v13.1-8), KR-74.
