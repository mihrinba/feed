# Claude's Take — değerlendirme ve yapılacaklar

> **Durum (3 Kas akşam):** bu belge tarihsel değerlendirmedir; maddelerin çoğu yapıldı (oyuncu durum kaydı, etiket + kademe,
> `margin` / `pf`, sıra ve `rank.adjusted`, `seasons`, `check_takes.py`, karne, Take Tracker; G12 için B seçildi). Dan notlarının tavsiyeye
> girmesi (madde 6) **yapılmadı**: Dan'in görüşleri sadece karşılaştırma içindir. Şablon not ("Quick note") artık sitede yok.
> Geçerli talimat: `docs/claude_yorum.md`.

3 Kas 2026. Konu: `mihrinba/feed`'deki Claude yorumları (F22) — mevcut tasarımın açıkları ve Dan Besbris'in (Old Man Squad) 1–2 Kas bölümleriyle karşılaştırma.

## Mevcut durum (kısa)
- **Şablon not** (`collectors/events.py` → `auto_takes.json`, sitede "Quick note"): her maç/olay için veriden tek cümle.
- **Claude yorumu** (`docs/claude_yorum.md` talimatı → `advice.json`): `events.json`'daki olaylara 2–4 cümle. Girdi: sezon/son 3 ortalaması, son 6 maç dakikası + ilk 5, takım arkadaşı varken/yokken dakika, ESPN dönüş tahmini, haber başlıkları, ESPN % rostered.
- Zamanlama: sabah ~07:52, akşam ~18:52. 3 Kas itibarıyla 98 oyuncu yorumlu; 168 kadro oyuncusunun 75'i.
- Proje dokümanlarında (claude.ai projesi) Claude's Take hiç geçmiyor; hepsi draft araçları.

## 1. Tasarımdaki açıklar

### 1.1 Yorumlar ile tavsiye raporu birbirinden kopuk
- 2 Kas raporu **De'Andre Hunter** ve **Jalen Smith**'i AL dedi; ikisinin de yorumu yok.
- **McCain** yorumu "büyük rol haftalarca sürer" derken aynı gün rapor "McCain'i bırak" dedi.
- **Çözüm:** yorum kapsamı tarafsız bir listeden: tüm kadrolar + boştakilerde en yüksek değerli ~N oyuncu. Advisor adaylarını kapsama sokmak G12'yi deler (kimi hedeflediğimiz sızar).

### 1.2 Yorum geceye göre, oyuncuya dair kalıcı görüş yok
- Her yorum "bu gece kendi ortalamasına göre nasıldı" diye yazılıyor.
- Sonuç: **Siakam**'a "nothing changes" (Dan: ilk 100 dışında). **Wendell Carter**'a olumlu ("minutes should continue"); Dan: 25'ten 58'e düştü, 115'e iniyor.
- **Çözüm:** oyuncu başına **durum kaydı** (yeni dosya, ör. `player_state.json`):
  - şu anki 9-cat sıra,
  - beklenen sezon sonu sıra aralığı,
  - etiket: tut / yüksekken sat / düşükken al / akışla oynat / boş ver (G12 kararına bağlı, bkz. 3),
  - bu görüşü neyin değiştireceği.
  - Yeni yorum sadece bu durum değişince yazılır; "steady" maçlara her gece not yazılmaz.

### 1.3 Veri eksikleri
- **Maç farkı ve faul sayısı yok.** Mitchell/Harden/Mobley'nin aynı gece düşük dakikası (Cleveland farkla kazandı), Durant, LaVine, Mara'nın 28 dk'sı (farkla kaybedilen maç) için "no clear reason" denildi. Gerekli alanlar: `margin`, `pf`.
- **Sezon başından beri eksik olan oyuncunun etkisi görünmüyor.** Haliburton hiç oynamadığı için "o varken" karşılaştırması yok. Bu yüzden **Nembhard**'a "rolü değişmedi" dendi; Dan'e göre topu en çok kullananlardan biri oldu. Çözüm: yeni `data/nba/career.json` (F2) ile geçen sezona göre dakika/kullanım karşılaştırması.
- **Kalıcı mı, şans mı ayrımı yok.** Eklenmesi gerekenler: FG%/FT%'in kariyer ortalamasından sapması, steal/blok oranı, top kaybı. Örnekler: D. White 6 maçta 1 blok, Walter sezonda 3 TO, Camara ve Jabari Smith'in isabet serisi.
- **Sıra yok.** 9-cat sezon sırası (ve son 2 hafta) yoruma girmeli.

### 1.4 Ligin formatı hesaba katılmıyor
- Lig: 14 takım × 12 kişi, haftalık kilitli ilk 10, haftada 3 ekleme. Tavsiye motoru bunu biliyor ve kısa dolgulara ALMA diyor, yorumlar bilmiyor.
- Gün gün sakatlıklarda ESPN'in "around Nov 2" tahmini ~20 yorumda gerçek bilgi gibi tekrarlanıyor. Day-to-day ya da dinlenme yokluğuna bağlı bir fırsata yorumda yer verilmesin ya da tek cümleyle "kısa süreli" denilsin.
- Talimata eklenecek: eşik "ilk 100" değil; ligde ~140 oyuncu başlıyor (bkz. 2.4).

### 1.5 Kalite
- **Hata:** Anthony Black (2 Kas) yorumu "dakikalar Suggs'a kayar" diyor; Suggs sakat (ESPN ~10 Kas).
- 1 Kas ve 2 Kas yorumlarının üslubu tutarsız ("Why:" etiketi, tire işaretleri, tek cümlelik notlar).
- **Çözüm:** yazım sonrası kontrol (ör. `advisor/` dışında, `collectors/` ya da `qa/` altında bir betik):
  - dakika kazanacağı söylenen biri sakatlık listesindeyse hata,
  - yorumdaki her rakam events.json'da var mı,
  - üslup kuralları (etiket yok, cümle sayısı).

### 1.6 Dan verisi bayatlıyor
- Rapor Jalen Smith'i Dan'in 29 Eki board'una dayanarak AL dedi. Dan cumartesi bölümünde Claxton'ın tam antrenmana çıktığını, Smith'in döneminin bitmiş olabileceğini söyledi. Hunter'a da açıkça ilgisiz.
- **Çözüm:** Dan bölüm dökümlerinden oyuncu bazlı, tarihli kısa görüşler çıkarılsın (ör. `data/nba/<sezon>/expert_notes.json`: oyuncu, tarih, görüş, beklenen sıra, etiket) ve `advisor/signals/expert.py`'ye tarihle azalan ağırlıkla girsin. Board tarihi eskiyse uyarı.
- Bu advisor'a girer; site okumaz (G12).

### 1.7 Doğru çıkıp çıkmadığına bakılmıyor
- **Çözüm:** haftalık yorum karnesi. 2 hafta önceki yorumun beklentisi ("rol Murray dönene kadar", "beklenen sıra 80–120") gerçekleşti mi. Raporda ya da `reports/`'ta tek bölüm.

## 2. Dan'e göre

### 2.1 Bizim daha iyi yaptıklarımız
- Dakika açıklaması daha kesin: kim yokken kaç dakika, rakamla, ESPN dönüş tarihiyle.
- Dan'le aynı sonuca vardığımız oyuncular: Ace Bailey (Jackson Jr. yokken ~6 hafta), Clingan (faul sorunu, düşükken alınır), Beringer (Gobert oynamazsa), Queta, McCain'in düşük isabeti.
- Sebep veride yoksa uydurmuyoruz.

### 2.2 Eksiklerimiz
- **Sıra dili:** Dan şu anki sırayı ve sezonun kalanını söylüyor. Örnek: Lendeborg 9-cat 67., 8-cat 38.; Dan'e göre sezon boyu ilk 75, şimdi ilk 50'den biriyle takas edilebilir.
- **Piyasa açısı:** yüksekken satılacaklar (Camara, Jabari Smith, Kamara, Sengun), düşükken alınacaklar (Clingan, Trey Murphy, Naz Reid 9-cat), Mara (al ve takasa sok).
- **Takımın niyeti:** Fears'ı takım dokunulmaz görüyor; Dejounte Murray takas söylentisi; Ware ilk 5 dakikası alırsa ikinci tur oyuncusu olabilir. Biz Ware için sadece "watch minutes" dedik.
- **Takvim:** Steph arka arkaya maçlarda dinleniyor, GSW'nin bir sonraki arka arkaya maçı 18–19 Kas; Brooklyn önümüzdeki 14 günde 5 maç oynuyor.

### 2.3 Ters yöne gittiğimiz yorumlar
| Oyuncu | Bizim yorum | Dan |
|---|---|---|
| Hachimura | en iyi gecesi, yeni normali değil | isabeti normale dönerse her gece böyle oynar; kadroda olmalı |
| Wendell Carter Jr. | dakika sürer, ribaund/steal değerli | düşüşte, ~115'e iner; şimdi ilk 90'dan biriyle değiş |
| Ja'Kobe Walter | rol haftalarca sürer | top kaybı neredeyse sıfır olduğu için şişkin; kullanımı düşük, ~100'e iner |
| Saddiq Bey | rolden bağımsız istikrarlı sayıcı | iyi fantezi oyuncusu değil |
| Scoot Henderson | sayısı ve steal'i artar | asisti 2'ye düşmüş, gerçek oyun kurucu değil; 9-cat'te Holiday daha iyi |
| Kris Dunn | 7 steal tekrar etmez | her formatta tut |

### 2.4 Fazlalıklar
- "Steady" maçlara yazılan "normal night" notları.
- Maç istatistiğini cümleyle tekrar etmek.
- Gün gün sakatlıklar üzerine dönüş tahminleri.

### 2.5 Dan'den almamamız gerekenler
- Tek günlük oynatmalar (Steph dinlenirken Melton): haftalık kilitte işe yaramaz.
- Roto / 8-cat / points ayrımları.
- Dan'in "ilk 100" eşikleri: bizde 14 × 10 = 140 başlayan var. Dan'in 90–140 dediği Mara bizde başlatılabilir bir pivot; "al ve takasa sok" bizde "al ve tut" olabilir.

## 3. Karar bekleyen: G12 kapsamı
G12 (`docs/tasarim.md`): "Site herkese eşit: `advisor/` ve `strategy.json` okunmaz; tavsiye, strateji siteye girmez." `docs/claude_yorum.md` de kesin "al / bırak" demeyi yasaklıyor.

Soru: herkese aynı yazılan "yüksekken sat / düşükken al" yorumu siteye girebilir mi?
- **A. Kuralı daralt:** yasak olan, bir takıma özel ya da advisor'dan gelen tavsiye. Genel piyasa yorumu serbest.
- **B. Kuralı koru (önerilen):** yorum yalnız beklentiyi söyler ("şu an 15., sezon için beklenen 80–120"), al-sat kararı okuyana kalır. Al-sat önerisi sadece Serhat'ın raporunda.

Seçime göre `docs/tasarim.md` (G12) ve `docs/claude_yorum.md` güncellenecek.

## 4. Yapılacaklar (öncelik sırasıyla)
1. **events.py'ye veri ekle:** `margin`, `pf`, 9-cat sezon sırası (+ son 2 hafta), `career.json`'dan geçen sezonla karşılaştırma (dakika, kullanım, FG%/FT%), şans göstergeleri (FG%/FT% sapması, steal/blok oranı, TO).
2. **Oyuncu durum kaydı** (`player_state.json`) + yorumu sadece durum değişince yazma; "steady" maçlarda not yok ya da şablon not yeter.
3. **Yorum kapsamı:** tüm kadrolar + boştakilerde en değerli N oyuncu, haftada en az bir güncel görüş. Advisor adayları kullanılmaz (G12).
4. **`docs/claude_yorum.md` güncelle:**
   - lig formatı (haftalık kilit, 14 × 10 başlayan),
   - gün gün yokluklar kısa geçilir,
   - beklenen sıra aralığı zorunlu,
   - sabit üslup,
   - G12 kararına göre etiket dili.
5. **Yazım sonrası kontrol:** sakat takım arkadaşı, veride olmayan rakam, üslup.
6. **Dan notları:** dökümlerden `expert_notes.json` → `advisor/signals/expert.py` (tarihle azalan ağırlık). Board tarihi eskiyse uyarı. Jalen Smith ve Hunter vakası `docs/tavsiye.md`'ye vaka olarak yazılsın.
7. **Haftalık yorum karnesi.**
8. **Hemen düzelt:** Anthony Black 2 Kas yorumundaki "Suggs'a kayar" hatası.

İlgili dosyalar: `docs/claude_yorum.md`, `collectors/events.py`, `data/nba/2026-27/{events,advice,auto_takes}.json`, `advisor/signals/expert.py`, `docs/tavsiye.md`, `docs/tasarim.md` (G12), `docs/backlog.md` (F22 altına maddeler).
