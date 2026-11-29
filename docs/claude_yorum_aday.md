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

## 29 Kas · Serhat · maç notu önce "neden bu kadar dakika" (Ware, 28 Kas @OKC)
**Kural:** Dakikası normalinden belirgin saptıysa (±6 dk ya da ilk beş / yedek değiştiyse) maç notunun **ilk cümlesi nedeni** söyler: o maçta kim
oynamadı / erken çıktı / faul sıkıntısı yaşadı / fark açıldı (`game_box`: takım arkadaşlarının o geceki ve normal dakikası, faulu). Neden bilinmiyorsa
"neden belli değil" der. Sonra bunun kalıcı olup olmadığı (rol mü, gecelik mi). İç atıflar yazılmaz: "we wanted", "the question", "the path",
"view" — okuyan dosyamızı bilmiyor; eşik varsa ne olduğunu söyle ("şutu geçen sezonki %53'e yaklaşıyor"). "Bir gece 31, her gece 30 değil"
gibi dolgu cümle yok.
**Neden:** Ware notu (29 Kas 05:55): 31 dakikanın nedeni Turner'ın 3. çeyrekte dizinden sakatlanıp dönmemesiydi (15 dk); notta hiç yok. Yerine
"past the 50% we wanted" (oyuncu dosyasındaki soru) ve "one night at 31 is not 30 a night" vardı. Serhat: "okuyanın ihtiyacı olan şey ne
oldu da bu adam bu kadar dakika oynadı".
**Ölçüm:** F223 kapsam puanı (asıl sapma nedeni anıldı mı); vaka seti: dakikası sapmış 10 maç notu. Kod tarafı (ayrı, backlog): takım arkadaşı
maçta sakatlanıp çıkınca (dakikası normalinin yarısı altında + sonra sakatlık haberi) bağlı oyuncular için gözden geçirme tetiği.
