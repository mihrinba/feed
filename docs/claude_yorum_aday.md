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
**Durum (8 Ara turu):** bekliyor, neden aynı: `ctx.recent_notes` hâlâ `collectors/events.py`'de yok.
**Durum (15 Ara turu):** bekliyor, neden aynı (`collectors/events.py`'de `recent_notes` yok; vaka setinde sınanamaz).
**Durum (22 Ara turu):** bekliyor, neden aynı (`recent_notes` hâlâ `collectors/events.py`'de yok).
**Kod (22 Ara, Serhat "iyileştirme turu sonuçlarını hallet"):** `ctx.recent_notes` eklendi (son 3 not: tarih, tür, metnin ilk 600 harfi, soru; en yenisi önce). Sıradaki turda vaka setinde sınanabilir; kapıdan geçerse etkin talimata taşınır.
**Durum (29 Ara turu):** bekliyor. Alan artık olay bilgisinde (Aralık girdilerinde 441 olay, 438'inde dolu, 434'ünde 3 not), ama vaka setinin 15 vakasının girdisi 22 Ara'dan önce kaydedildi: hiçbirinin ctx'inde `recent_notes` yok, hedef (tekrar / çelişki) vaka yok, kapı sınanamaz. Turun yetkisi `tests/cases/`'te yalnız sonuç; vaka eklemek Serhat'la. Aday vaka girdileri (recent_notes dolu, 22 Ara): `injury:Jabari Smith Jr.:2026-12-22`, `status:Caleb Wilson:2026-12-22:265582`; ölçüt: önceki notun koşulunu tuttu / tutmadı diye anıyor mu, aynı cümleyi tekrar ediyor mu.

## 29 Kas · Serhat · maç notu önce "neden bu kadar dakika" — TERFİ ETTİ 1 Ara (K770): `docs/claude_yorum.md` v13.1-8, içerik şartı (konum serbest, KR-18 bozulmaz); vaka kapısı 1 Ara turunda açıktı.

## 2 Ara · Dan (panic list) — TERFİ ETTİ 2 Ara (Serhat 18:11 "hemen", KR-74 istisnası): `docs/claude_yorum.md` v13.2 kural 11–17; vaka seti 10/15 → 15/15, kapı açık.

## 5 Ara · Serhat · notlar checklist gibi değil, maça bakanın sorusuna cevap — TERFİ ETTİ 5 Ara (Serhat 17:52 "etkinleştir", KR-74 istisnası): `docs/claude_yorum.md` en üstte "Ses" kutusu (v13.2-24); vaka seti 8 Ara turunda koştu: 15/15, 2 Ara sürümünün geçtiği hiçbir vaka bozulmadı (`reports/vaka/2026-12-08/`; yazan ve puanlayan aynı oturum, bağımsız hakem değil).

## 6 Ara · Dan (5 Ara add/drop/hold) · ilk start gecesi yukarı senaryo — TERFİ ETTİ 6 Ara (Serhat 02:51, KR-74 istisnası): `docs/claude_yorum.md` v13.2-25 (K823 trigger ile birlikte)
**Kural:** Bir oyuncu ilk kez ilk beşe çıktığında ya da ortalamasının çok üstünde dakika aldığında görüş "tek maç rol yapmaz" diyebilir, ama koşulu **yukarı senaryo** olarak yazar: `{"dir":"up","tier":<senaryo.py ile o dakikadaki kademe>,"if":"25+ min as starter"}`. Bir sonraki maçlarda koşul tutarsa senaryo ulaşıldı izlemesi (K733) not açar; etiket KR-86 ile WATCH olur.
**Neden:** Maluach (3 Ara): 26 dk ile ilk start, görüş 150+ ve senaryosuz kaldı; Dan "al" dedi, Serhat 3 Ara "en azından watch olmalı" dedi. Senaryo olmayınca ne etiket ne izleme çalışıyor.
**Ölçüm:** vaka setinde ilk start / dakika sıçraması olaylarında senaryo yazılma oranı. **İlgili:** K822, KR-86, K733.

## 8 Ara · karne (L2) · üst kademede iki kademelik bandın alt ucu
**Kural (kural 9'un, OD23, eki):** ROS ya da dönem bandı Top 20 – Top 35 ya da Top 35 – Top 60 yazılacaksa alt uç bir kademe daha aşağı iner (Top 20 – Top 60, Top 35 – Top 100).
İki kademede kalması için rol, dakika ve son iki sezonun kademesi aynı olmalı; nedeni görüşün `proj.why` alanına yazılır. `ros` kademesi yine çizgiden gelir (KR-32), yalnız bant değişir.
**Neden:** v13'te bu iki bantla yazılan 65 ölçülmüş görüşün (26 oyuncu) 14'ü bandın içinde kaldı; 45'i bandın altında, 6'sı üstünde oynadı. Oyuncu bazında önyüklemeyle
net iyimserlik +0.33 – +0.83 (0 = dengeli). Alt uç bir kademe inseydi 33'ü içeride olurdu; geniş bant her zaman daha çok tutar, kanıt olan şey hatanın tek yönlü olması.
Üç kademelik bantlar (Top 20 – 60, Top 35 – 100) 22'de 16. Görüş burada da sezon sırasından iyi (Top 20 / 35 / 60 kademelerinde 63 iyi, 14 kötü): kademeyi sezon sırasına çekmek çözüm değil.
Sınır: ölçümlerin çoğu geçici (4–9 maç).
**Ölçüm:** take_eval, v13 görüşleri bant bant (içeride / altında / üstünde); ileri testte iyimser – kötümser farkı küçülmeli. Yan etki: `ros_range` BUY LOW / SELL HIGH sınırını ve
KR-84 / KR-85 incelemelerini etkiler, `tools/eval_rules.py` ile bakılır.
**Durum (8 Ara turu):** bekliyor. Vaka setinde Top 20 / Top 35 bandı yazılan bir durum yok, hedef vaka olmadan kapı sınanamaz; önce böyle bir vaka eklenmeli. **İlgili:** OD23, KR-32, KR-84.
**Durum (15 Ara turu):** bekliyor, neden aynı (vaka setinde hâlâ Top 20 / Top 35 bandı yazılan durum yok, 15 vaka). Karne kanıtı güçlendi: v13'te Top 20 – Top 35 bandıyla ölçülen 38 görüşün 24'ü bandın altında, 6'sı üstünde; Top 35 – Top 60'ta 18'in 11'i altında, 1'i üstünde (K855). Hedef vaka eklenince kapı koşulur.
**Durum (22 Ara turu):** bekliyor, neden aynı (vaka setinde 15 vaka, Top 20 / Top 35 bandı yazılan durum yok); kapı koşulamadı.
**Durum (29 Ara turu):** bekliyor, kapı koşulamadı (hedef vaka yok). Kanıt **zayıfladı**: v13'te Top 20 – Top 35 bandı 58 ölçülen görüş (13 oyuncu): içeride 25, altında 24, üstünde 9; oyuncu önyüklemesiyle net iyimserlik +0,26 (−0,11 … +0,60), yalnız kesinleşenler (32) +0,28 (−0,09 … +0,63). Top 35 – Top 60: 37 (12 oyuncu), 16 / 13 / 8, net +0,14 (−0,27 … +0,53). İkisi de artık gürültü bandının içinde (8 Ara: +0,33 … +0,83). Top 60 – Top 100'de de aynı (167, net +0,20, −0,03 … +0,44; kesinleşenlerde +0,01). Bir tur daha bandın içinde kalırsa aday düşürülmeli.
