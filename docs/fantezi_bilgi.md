# Fantezi bilgisi — genel ilkeler ve ölçümler (birikir)

Serhat 5 Kas 2026: "fanteziye dair genel bilgilerin olduğu bir dosya: oyuncu tipine göre neler değişir, usage takımı nasıl etkiler,
hangi kategoriler kariyer ortalamasına döner ve hangi koşulda, dönmüyorsa ne değişmiştir, hangi kategoride varyans yüksek, hangi
kategori tepede yüksek ve aşağıda bulunmaz. Her yıl biraz değişir, birikmeli."

**Kim okur:** Claude yorum görevi (her çalıştırmada, `docs/claude_yorum.md` v10), sabah raporu, haftalık öz değerlendirme, draft hazırlığı.
**Nasıl birikir:** üstteki **ilkeler** kısa ve kalıcıdır; her biri altındaki ölçüme dayanır. Her sezon sonunda (Nisan) `python3
tools/fantezi_olcum.py <sezon>` koşar ve çıktısı en alta yeni bir **"Ölçümler: <sezon>"** bölümü olarak eklenir (eskiler silinmez).
Yeni ölçüm bir ilkeyi değiştirirse ilke güncellenir ve altına tarihli not düşülür ("2026-27: blok kararlılığı düştü, …"). Sezon içinde
öğrenilen bir ders (haftalık öz değerlendirme, karne) genel bir ilkeyse buraya da yazılır, oyuncuya özelse oyuncu dosyasına.

Sayılar aksi yazılmadıkça 2025-26 normal sezonundan; 2024-25 aynı yöntemle ikinci kontrol (aşağıda "Ölçümler"). "Kademe" = 9 kategori maç başı değerde
Top 10 / 25 / 50 / 80 / 120 / 160 basamakları; bir kademe ≈ 1.0–1.5 z (bkz. `data/nba/player_history.json` → `tiers`).

## 1. Lig bağlamı (ilkelerin hepsi buna göre okunur)
- 14 takım × 10 başlangıç = **~140 oyuncu oynuyor**; yedek seviyesi (boşta her zaman bulunan) ~150–170. sıra. Bir oyuncunun değeri
  bu çizgiye göre: 130. ile 170. arasındaki fark küçük, 25. ile 60. arasındaki fark büyük.
- **Haftalık kilit:** Pazartesi kilitlenir. Gün gün fırsat (tek maçlık yokluk, dinlenme) işe yaramaz; önemli olan **en az bir hafta**
  süren rol. Bu yüzden ödünç rolün süresi ve dönen oyuncunun sakatlık geçmişi kararın yarısıdır.
- 9 kategori, eşleşme (H2H): bir hafta ~3–4 maç. Oynak kategori (blok, steal) haftadan haftaya sallanır; kararlı kategori (ribaund,
  sayı, asist) haftayı taşır.

## 2. Hangi kategori döner, hangisi kalır (en önemli bölüm)
Ölçüm (§1, §2; iki sezon): ilk 15 maçta geçen sezondan belirgin sapan oyuncularda, sezonun kalanında sapmanın kalan kısmı:

| kategori | sapmanın kalan kısmı (25-26 / 24-25) | ilk 15 maç ↔ kalan korelasyon | kalan sezon için ağırlık: ilk 15 / geçen sezon (25-26; 24-25) |
|---|---|---|---|
| steal | **%22 / %48** | 0.62 / 0.67 | 0.26 / 0.49; 0.29 / 0.57 |
| blok | %29 / %36 | 0.87 / 0.88 | 0.37 / 0.50; 0.39 / 0.53 |
| FG% | **%31 / %40** | 0.72 / 0.70 | 0.30 / 0.59; 0.28 / 0.49 |
| FT% | %41 / %32 | 0.64 / 0.65 | 0.29 / 0.63; 0.27 / 0.53 |
| TO | %51 / %40 | 0.77 / 0.84 | 0.43 / 0.40; 0.42 / 0.46 |
| ribaund | %49 / %46 | 0.94 / 0.94 | 0.52 / 0.46; 0.55 / 0.42 |
| sayı | %61 / %46 | 0.86 / 0.89 | 0.58 / 0.28; 0.49 / 0.41 |
| asist | %60 / %59 | 0.92 / 0.93 | 0.64 / 0.36; 0.52 / 0.39 |
| üçlük | **%67 / %64** | 0.86 / 0.88 | 0.44 / 0.49; 0.43 / 0.52 |

Okunuşu:
- **Steal, FG%, blok, FT%: büyük ölçüde döner.** 15 maçlık sıcak steal'in yarısından fazlası (bir sezon ~4/5'i), sıcak FG% ve FT%'nin ~2/3'ü gider. Bu kategorilerde
  kalan sezonu **geçen sezon** (ve kariyer) daha iyi tahmin eder: ağırlık kabaca 1/3 bu sezon, 2/3 geçmiş. Sıcak steal / FG ile
  şişen sıra, adıyla söylenmiş sürdürülemez sayıdır (kural v10-4).
- **Sayı, asist, üçlük: çoğu kalır** (yarısından fazlası, iki sezonda da). Bunlar **rol** kategorisi: dakika × kullanım × şut seçimi.
  Bu sezonki ilk 15 maç en az geçen sezon kadar söyler (sayı 0.58'e 0.28 ve 0.49'a 0.41). Rol değiştiyse (dakika, ilk 5, kullanım) yeni seviye büyük ölçüde gerçektir.
  Üçlük artışının %67'si kaldı: üçlük **deneme** sayısı roldür ve kalır; **isabet** (3P%) döner. Artış denemeden geliyorsa kalır,
  isabetten geliyorsa döner.
- **Ribaund: en kararlısı (0.94) ama dakikaya bağlı.** Dakika başı ribaund bir beceridir ve neredeyse hiç değişmez; toplam ribaund
  dakikayla gelir. Ribaund artışı dakika artışı değilse (ör. diğer uzun yokken), o uzun dönünce gider.
- **TO kullanımla gelir:** top kaybı ve asist birlikte artar; asist artışı kalıyorsa TO artışı da kalır.

**Ne zaman dönmez (bir şey değişmiştir):**
- **Şut profili değişti:** şutlarının daha büyük kısmı üçlük olan oyuncunun FG%'si kariyerine dönmez, aşağıda kalır (§6, 2025-26,
  geçen sezonun gerçek üçlük denemeleriyle: şutlarının üçlük payı 8+ puan artanlarda FG% ortalama **−2.7 puan**, 3–8 puan artanlarda −0.4,
  aynı kalanlarda 0, payı 3+ puan azalanlarda **+2.1**; ör. Okongwu, Drummond, Camara: açık alana çıkan uzun / forvetler).
  Tersine, üçlüğü azalıp pota altına giren oyuncuda yüksek FG% kalıcıdır (Sarr, Kyshawn George). Önce şut profiline bak (`fga`, `tpm`, üçlük payı),
  sonra "kariyerine döner" de.
- **Rol değişti:** yedekten ilk 5'e geçen ya da kullanımı 2+ artan oyuncunun sayı / asist / üçlüğü yeni seviyede kalır; isabeti
  (yaratılan şut arttıysa) biraz düşebilir.
- **Mekanik / sağlık:** FT% sapması bilek / el sakatlığıyla, yeni şut mekaniğiyle (haberlerde) ya da çok düşük denemeyle (maçta <1.5 FTA,
  her yıl oynar) açıklanıyorsa ayrı düşün. Genç oyuncunun FT%'si yıllar içinde gerçekten yükselebilir (birkaç puan, sıçrama değil).
- **Yaş:** 32+ oyuncuda steal / blok / dakika düşüşü genelde kalıcıdır (geri dönmesini bekleme); 20–23 yaşta asist / üçlük artışı
  çoğu zaman gerçektir.

## 2b. Yaş eğrisi: beklenen seviye (OD15, 8 Kas; `lib/expected.py`, ctx.expected)
Ölçüm: `career_ranks.json`'ta art arda iki sezonu olan oyuncular (2022-23 → 2025-26, en az birinde ilk 250, doğum tarihi ESPN kadrodan; 786 çift).
Aynı oyuncunun maç başı değer farkı (`v`, kademe başına ≈ 0.15 v) ve sıra farkı, ikinci sezondaki yaşa göre medyan:

| yaş | çift | medyan Δv | ≈ kademe | 15+ sıra yükselen | 15+ sıra düşen |
|---|---|---|---|---|---|
| 19–22 | 124 | +0.11 | +0.7 yukarı | %48 | %28 |
| 23–25 | 239 | +0.04 | +0.3 yukarı | %38 | %39 |
| 26–28 | 212 | −0.01 | 0 | %27 | %44 |
| 29–30 | 90 | −0.01 | 0 | %28 | %48 |
| 31–32 | 61 | −0.05 | −0.3 aşağı | %26 | %48 |
| 33+ | 60 | −0.11 | −0.7 aşağı | %10 | %52 |

(Sıra farkı havuz büyüdüğü için biraz şişkin: 2023'te 260, 2026'da 444 oyuncu sıralı; değer farkı daha güvenilir. Düşenler arasında
sakatlık / maç kaybı da var: yaşlıda maç kaçırma payı ayrıca artar.)
**Beklenen seviye** (`ctx.expected`): son üç tamamlanmış sezonun (20+ maç) kademeleri ağırlıklı (yeni 3, sonra 2, 1) + yukarıdaki yaş
kayması → bir kademe (`tier`) ve eğri (`rising` ≤25 / `peak` 26–30 / `declining` 31+). Tek bir geçen sezon değil: Powell 74 → 83'te
(33 yaş) beklenen bir alt kademedir; genç oyuncuda geçen sezondan bir kademe yukarısı "sürpriz" değildir.

## 3. Oynaklık: hangi kategori maçtan maça / haftadan haftaya sallanır (§3)
| kategori | maç cv | hafta cv | hiç üretmediği maç |
|---|---|---|---|
| blok | 1.49 | 0.77 | %65 |
| steal | 1.02 | 0.54 | %38 |
| üçlük | 0.78 | 0.45 | %19 |
| TO | 0.74 | 0.40 | %16 |
| asist | 0.58 | 0.34 | %5 |
| ribaund | 0.50 | 0.27 | %2 |
| sayı | 0.44 | 0.24 | %0 |
FG% haftalık sd ~7.5 puan, FT% ~14 puan (oyuncu başına; takım toplamında daha az).
- Tek gecenin blok / steal'i bilgi değildir; "big night" notu bunlara dayanıyorsa "dikkate alma" de. Bir haftalık blok ortalaması bile
  ±%77 oynar: **iki hafta** görmeden blok seviyesi değişti deme.
- Sayı ve ribaund tek gecede bile anlamlıdır (oynaklığı düşük); büyük sayı gecesi + dakika artışı rol işaretidir.

## 4. Kıtlık: neyi aşağıda bulamazsın (§4)
Kategorinin kendi sıralamasında 10. oyuncu / 140. oyuncu oranı: **blok 3.3×** (1.53 → 0.47), asist 2.7×, sayı 2.2×, ribaund 2.2×,
üçlük 2.1×, steal 1.8×.
- **Blok en kıt** (iki sezonda 3.2–3.3×): elit blok birkaç uzunda toplanır; boştaki listede 1+ blok yapan, 25+ dakika oynayan uzun nadirdir. Blok getiren
  ödünç rol (yedek uzun ilk 5'e çıktı) bu yüzden diğer ödünç rollerden değerlidir.
- **Asist tepede:** asist taşıyan oyuncu az ve pahalı; 140. sırada asist 2.7'ye iner. Oyun kurucu sakatlandığında yedek oyun kurucunun
  asisti (kullanım boşluğu) kısa süreli ama değerli.
- **Steal, üçlük, ribaund yaygın:** boşta bulunur; bu kategorilerde tek başına öne çıkan oyuncu kadro çizgisini zor geçer.
- **FT% ve sayı ilk 25'te yoğun** (ilk 140'ın değerinin %46'sı ilk 25'te): yüksek hacimli iyi FT atıcısı yıldızdır; aşağıda FT% katkısı
  hacimsiz olduğu için küçük. FG% ise yaygın (ilk 25'in payı %20): verimli uzun boşta bulunur.
- TO tepedeki oyuncuların bedelidir (ilk 25'in payı %2): yıldızın yüksek TO'su sıra düşürür ama değerini taşır; düşük TO tek başına
  değer yaratmaz (yorumda "TO neredeyse sıfır" sırayı şişiriyorsa söyle).

## 5. Kullanım (usage) ve takım: biri yokken ne olur (§5)
- 24+ dk oynayan bir takım arkadaşı yokken kalanlar ortalama **+2 dk** alır ve 9-kategori değerleri ~+0.7 z artar (yarım kademe).
  **Yüksek kullanımlı** (36 dakikada 25+ şut / atış / top kaybı) bir yıldız yokken: +2.5 dk, kullanım +2.1, asist +0.4 / 36, değer +0.84.
- **Verim düşmedi:** kullanımı artan oyuncunun isabeti ortalamada değişmedi (TS −0.8 puan yıldız yokken, genel eğim ~0). "Fazla şut =
  kötü isabet" kalıbına güvenme; kim olduğuna bak (kendi şutunu yaratan mı, servis edilen mi).
- **Kazanç dağılır:** yıldızın 34 dakikası 3–4 oyuncuya bölünür; tek oyuncuya +8 dk ancak aynı mevkide, rotasyonda doğrudan yedeği olan
  oyuncuda. Bağlantıyı `with_without` göstermeden kurma (yorum kuralları: bağlantı kanıtı).
- **Kim neyi alır:** top taşıyan yokken asist ve TO bir sonraki top taşıyana; uzun yokken ribaund / blok yedek uzuna (dakikayla);
  skorer yokken şutlar herkese dağılır, en çok kendi şutunu yaratabilen ikinciye.
- **Dönüş yönü:** yıldız dönünce yedeğin dakikası düşer; ödünç rolün değeri dönüş tarihine ve dönenin sakatlık geçmişine bağlıdır (§7).

## 6. Oyuncu tipine göre
- **Top taşıyan guard (ilk opsiyon):** sayı, asist, üçlük, FT; bedeli TO, çoğu zaman FG%. Değeri rolde, kararlı. Sıcak başlangıçta
  sorulacak tek şey isabet (FG / FT kariyerine döner).
- **3&D kanat:** üçlük + steal, düşük kullanım. Değeri en kırılgan tip: steal döner (%22 kalır), 3P% döner; dakika 30'un altına inerse
  kadro çizgisinin altına düşer. Sıcak steal ile Top 80'e çıkan 3&D'ye ROS iyimserliği verme.
- **Pota uzunu (rim runner):** FG%, ribaund, blok; FT% ve TO bedeli düşük, FT% zayıfsa FT punt. Değeri dakikaya bağlı ve dakika başı
  çok kararlı: ilk 5'te 28+ dk = Top 80 civarı sık, yedekken 18 dk = 160+. **İlk 5 / dakika her şeydir;** rol değişmeden sıçrama yok.
- **Üçlük atan uzun (stretch big):** üçlük + blok = en kıt ikili; her ikisini 1+ yapan uzun her zaman takip edilir. Şut profili
  açıldıkça FG% düşer (§2).
- **Oyun kurucu forvet / point forward:** asist + ribaund + steal; çok kategorili, kararlı.
- **Yedek skorer (microwave):** sayı / üçlük, savunma kategorileri boş; ilk 5'te bile değeri sınırlı, sıra genelde 120–160.
- **Savunma uzmanı:** steal / blok dakika başı yüksek ama dakika oynak; 25+ dakika garanti değilse yüksek değer tutmaz.
- **Çaylak / ikinci yıl:** kullanım yüksek, verim düşük; sezon içinde gelişir (özellikle All-Star sonrası). Kötü takımda Mart–Nisan
  dakikası artar (§9). Erken kötü FG% kısmen kalır (gerçek gelişim yavaş).
- **33+ veteran:** dakika yönetimi, arka arkaya ikinci gün dinlenme, uzun sakatlık dönüşü yavaş; sezon sonunda play-off takımı onu korur.

## 7. Sakatlık
- **Dönüş rampası (§7):** 5+ maç kaçıran oyuncu dönüşte 1. maçta eski dakikasının ~%80'ini, 2.'de ~%84, 3.'de ~%93, 5.'de ~%95
  oynar; 10. maçta tam. İlk 5 maçın değeri yokluk öncesinden ~0.7–1.0 z düşük (5–14 maçlık yoklukta), 15+ maçlık yoklukta ~1.8–1.9 z (bir
  kademeden fazla; iki sezonda da aynı). Uzun yokluktan dönen oyuncunun **dönüş haftası** bir kademe aşağı yazılır; ROS (oynadığı maçlarda) değişmez.
- **Tekrar (§8):** geçen sezon 25+ maç kaçıranların **yarısı** ertesi sezon da 25+ kaçırdı (iki sezonda %50 / %51; 10'dan az kaçıranlarda %26–29). Sakatlık
  geçmişi tahmin gücü taşır: ödünç rolde dönen oyuncunun geçmişi (`ctx.history.career` maç sayıları, `absences`) upside ihtimalini
  yükseltir (kural v10-3).
- **Sakatlık türü:** yumuşak doku (hamstring, baldır, kasık) tekrarlar ve sık "1–2 hafta" denip uzar; ayak bileği burkulması genelde
  1–3 hafta; sırt ağrısı belirsiz, tekrarlar; diz (menisküs, bağ) ve ayak (kemik) uzun. "Day-to-day" bir haftayı aşabilir.
  Haberde "re-evaluated in 2 weeks" = en erken 2 hafta.
- **Maç içi sakatlık:** oyundan çıkan, dönmeyen oyuncunun ertesi günkü raporu gelmeden yorum: ne biliniyor, benzer sakatlıkta geçmişte
  kaç maç kaçırdı (`absences`), kim kazanır.

## 8. Takvim, dinlenme, fark açık maç
- **Fark açık maç (§10):** 28+ dk oynayan ilk 5 oyuncusu 20+ farkla biten maçta ~5 dk az oynar (28.2'ye 33.5). Tek gecelik düşük
  dakika + büyük fark = rol kaybı değil. Bunun tersi: yedeğin blowout'taki dakikası rol değil.
- **Arka arkaya ikinci gün (§10):** ilk 25'teki oyuncular neredeyse hiç dinlenmedi (%0.4); dinlenme sakatlık geçmişi olan veteranlarda
  ve yönetilen oyuncularda (ör. diz yönetimi). Oyuncu bazında `ctx.history.seasons.<s>.rest` bak.
- **Sezon sonu (§9, son ~20 gün):** kötü takımlarda gençlerin dakikası artar (24 oyuncu 5+ dk arttı; az bilinen isimler), yıldızlar
  "kapatılır"; iyi takımlarda yıldızlar dinlenir (2025-26: 16 oyuncu 38 maç; 2024-25: 27 oyuncu 70 maç kaçırdı). Mart'tan sonra: tank eden takımın genci, play-off'u
  garantileyen takımın yıldızına tercih edilebilir. Gelecek yılın draftı için bu dönem ayrıca not edilir (oyuncu dosyası `arc`, `draft`).

## 9. Sıcak / soğuk başlangıç için kontrol listesi
Bir oyuncu sırasının çok üstünde ya da altındaysa sırayla:
1. **Dakika / ilk 5 / kullanım değişti mi?** (`ctx.history.seasons.<bu sezon>.role_changes`, `usage36`) Değiştiyse sayı / asist /
   üçlüğün yeni seviyesi büyük ölçüde gerçek.
2. **Hangi kategoriler sapıyor?** Steal, FG%, blok, FT% sapması çoğunlukla döner (§2); sayı, asist, üçlük denemesi kalır.
3. **Şut profili değişti mi?** Üçlük payı arttıysa FG% kariyerine dönmez.
4. **Takım arkadaşı durumu:** kim yok, ne zaman döner, sakatlık geçmişi ne (`with_without`, `teams.injuries`).
5. **Fark açık maç, rakip, tek gece:** gece notunda önce bunu ele.
6. **Geçen sezonların en iyisi neydi?** (`career`) Rolü büyümemiş oyuncu son üç sezonun en iyisinin bir kademe üstüne nadiren çıkar
   (kural v10-2); gerçek rolde 7+ maç üreten de kademesinin altına itilmez (kural v10-1).

## Ders ve not geçmişi (tarihli; ilke değiştiren her şey)
- 5 Kas 2026: dosya açıldı; ilkeler 2025-26 ölçümleriyle (aşağıda). BBM / Dan karşılaştırmasında orta bölgeyi sıkıştırdığımız
  görüldü (üreteni aşağı, düşük tavanlıyı yukarı); §2 ve §9 bunun panzehiri.

---

## Ölçümler: 2025-26 (normal sezon, 1236 maç, `tools/fantezi_olcum.py`)

### 1. Kategori kararlılığı (ilk 15 maç → sezonun kalanı; 40+ maç, 15+ dk: 303 oyuncu)
Korelasyon yüksekse ilk haftalara güvenilir; düşükse kalan sezonu en çok geçen sezon belirler. Ağırlıklar: kalan sezonu (ilk 15 maç, geçen sezon) ile tahmin eden doğrusal modelin katsayıları (dakika başı; isabet için oran).

| kategori | ilk 15 ↔ kalan (korelasyon) | geçen sezon ↔ kalan | ağırlık: ilk 15 | ağırlık: geçen sezon |
|---|---|---|---|---|
| fg | 0.72 | 0.79 | 0.3 | 0.59 |
| ft | 0.64 | 0.77 | 0.29 | 0.63 |
| pts | 0.86 | 0.79 | 0.58 | 0.28 |
| reb | 0.94 | 0.94 | 0.52 | 0.46 |
| ast | 0.92 | 0.87 | 0.64 | 0.36 |
| stl | 0.62 | 0.69 | 0.26 | 0.49 |
| blk | 0.87 | 0.89 | 0.37 | 0.5 |
| tpm | 0.86 | 0.86 | 0.44 | 0.49 |
| tov | 0.77 | 0.75 | 0.43 | 0.4 |

### 2. Sapmanın ne kadarı kalıyor (ilk 15 maçta geçen sezondan sapanlar; kalan sezonda sapmanın yüzde kaçı sürdü)
| kategori | eşik | oyuncu | ilk 15'te ortalama sapma | kalanda ortalama sapma | kalan oran |
|---|---|---|---|---|---|
| ft | 5% | 81 | 10.2% | 3.7% | 41% |
| fg | 4% | 109 | 7.8% | 2.5% | 31% |
| tpm | 40% (dakika başı) | 49 | +0.97/36 | +0.56/36 | 67% |
| stl | 40% (dakika başı) | 69 | +0.72/36 | +0.16/36 | 22% |
| blk | 40% (dakika başı) | 99 | +0.45/36 | +0.16/36 | 29% |
| tov | 40% (dakika başı) | 69 | +0.99/36 | +0.49/36 | 51% |
| ast | 40% (dakika başı) | 40 | +1.63/36 | +1.00/36 | 60% |
| reb | 25% (dakika başı) | 49 | +1.81/36 | +0.89/36 | 49% |
| pts | 25% (dakika başı) | 54 | +5.77/36 | +3.69/36 | 61% |

### 3. Oynaklık (25+ dk ortalaması olan, 40+ maç; medyan değerler)
Maç cv = maçtan maça standart sapma / ortalama. Hafta cv = Pazartesi–Pazar haftalık ortalamaların cv'si (haftalık eşleşmede hissedilen). "Sıfır maç" = o kategoride hiç üretmediği maç oranı.

| kategori | maç cv | hafta cv | sıfır maç |
|---|---|---|---|
| pts | 0.44 | 0.24 | 0% |
| reb | 0.50 | 0.27 | 2% |
| ast | 0.58 | 0.34 | 5% |
| stl | 1.02 | 0.54 | 38% |
| blk | 1.49 | 0.77 | 65% |
| tpm | 0.78 | 0.45 | 19% |
| tov | 0.74 | 0.40 | 16% |
| fg% | – | haftalık sd 7.5% | – |
| ft% | – | haftalık sd 13.8% | – |

### 4. Kıtlık (30+ maç: 412 oyuncu)
Kategorinin kendi sıralamasında 10. / 25. / 50. / 100. / 140. oyuncunun maç başı değeri (isabet: z, hacimle) ve 10. / 140. oranı: oran büyükse kategori tepede yoğun, aşağıda bulunmaz. Son sütun: genel sırada ilk 140'ın kategori z toplamının yüzde kaçı ilk 25'te.

| kategori | #10 | #25 | #50 | #100 | #140 | #10 / #140 | ilk 25'in payı (ilk 140 içinde) |
|---|---|---|---|---|---|---|---|
| fg | +1.37z | +0.88z | +0.52z | +0.21z | +0.06z | – | 20% |
| ft | +0.91z | +0.52z | +0.30z | +0.14z | +0.07z | – | 46% |
| pts | 26.9 | 22.2 | 18.8 | 14.3 | 12.2 | 2.2× | 46% |
| reb | 9.9 | 8.3 | 6.7 | 5.3 | 4.5 | 2.2× | 24% |
| ast | 7.2 | 5.9 | 4.8 | 3.3 | 2.7 | 2.7× | 38% |
| stl | 1.62 | 1.42 | 1.21 | 1.00 | 0.89 | 1.8× | 36% |
| blk | 1.53 | 1.15 | 0.89 | 0.62 | 0.47 | 3.3× | 25% |
| tpm | 3.14 | 2.72 | 2.36 | 1.82 | 1.50 | 2.1× | 35% |
| tov | 0.3 | 0.4 | 0.5 | 0.7 | 0.8 | – | 2% |
(TO küçükten büyüğe: 10. en az top kaybeden. TO'nun ilk 25'teki payı küçük: tepedeki oyuncular topu çok kullanır, TO onların bedelidir.)

### 5. Kullanım: 24+ dk oynayan takım arkadaşı yokken (en az 3 maç yok, 3 maç var; 15+ dk oynayanlar)
| durum | çift | dakika | kullanım/36 | TS | FG% | asist/36 | 9-cat değer |
|---|---|---|---|---|---|---|---|
| diğerleri yokken | 1734 | +2.1 | +0.7 | -0.1 puan | -0.1 puan | +0.14 | +0.66 |
| yüksek kullanımlı (25+) yokken | 265 | +2.5 | +2.1 | -0.8 puan | -0.3 puan | +0.40 | +0.84 |

Kullanım ↔ isabet: kullanım/36 1 artınca TS ortalama +0.19 puan değişiyor (n=1999).

### 6. Şutlarının daha büyük kısmı üçlük olunca FG% (geçen sezona göre; 300+ FGA, geçen sezon 5+ FGA/maç)
- üçlük payı +8 puan ve üstü: 24 oyuncu, FG% ortalama -2.7 puan (ör. Onyeka Okongwu, Ja'Kobe Walter, Andre Drummond, Toumani Camara)
- +3 ile +8 arası: 45 oyuncu, FG% ortalama -0.4 puan
- aynı (±3): 78 oyuncu, FG% ortalama -0.0 puan
- azaldı (−3 ve altı): 65 oyuncu, FG% ortalama +2.1 puan (ör. Cody Williams, Payton Pritchard, Kyshawn George, Alex Sarr)

### 7. Sakatlık dönüşü (5+ maçlık yokluk, öncesinde 10+ maç ve 20+ dk)
| dönüşten sonra maç | dakika (öncekinin %'si, medyan) | oyuncu |
|---|---|---|
| 1. | 80% | 132 |
| 2. | 84% | 131 |
| 3. | 93% | 124 |
| 5. | 95% | 117 |
| 10. | 100% | 94 |

İlk 5 maçın 9-cat değeri, yokluk öncesine göre: 5–14 maçlık yoklukta -0.96 (n=89), 15+ maçlıkta -1.83 (n=28) (bir kademe ≈ 1.0–1.5).

### 8. Geçen sezon çok maç kaçıran bu sezon da kaçırıyor mu
| grup | oyuncu | bu sezon kaçırılan maç (medyan) | 25+ kaçıran oranı |
|---|---|---|---|
| 10'dan az kaçırdı | 68 | 14 | 29% |
| 10–24 kaçırdı | 87 | 18 | 39% |
| geçen sezon 25+ maç kaçırdı | 72 | 24 | 50% |
| son iki sezon 25+ kaçırdı | 25 | 23 | 48% |
(Takas / serbest oyuncu geçişi kaçırılan maç gibi sayılır; kaba ölçü.)

### 9. Sezon sonu (son 20 gün, 2026-03-23 sonrası) — en kötü 8 ve en iyi 8 takım
- en kötü 8 takım: son 20 günde dakikası 5+ artan 24 oyuncu (Dwight Powell, Moussa Cisse, Ben Saraf, Jalen Wilson, Drake Powell, Josh Minott, John Konchar, Anthony Gill), 5+ düşen 4 (Nic Claxton, Noah Clowney, Khris Middleton, Bilal Coulibaly); 30+ dk oynayanlar bu dönemde toplam 23 maç kaçırdı (5 oyuncu).
- en iyi 8 takım: son 20 günde dakikası 5+ artan 6 oyuncu (Brooks Barnhizer, Carter Bryant, Jalen Duren, Branden Carlson, Baylor Scheierman, Daniss Jenkins), 5+ düşen 10 (Isaiah Hartenstein, Luguentz Dort, Aaron Wiggins, Miles McBride, Cade Cunningham, Isaiah Stewart, Nikola Vucevic, Spencer Jones); 30+ dk oynayanlar bu dönemde toplam 38 maç kaçırdı (16 oyuncu).

### 10. Fark açık maç ve arka arkaya ikinci gün
- 28+ dk oynayan ilk 5 oyuncusu 20+ farklı maçta ortalama 28.2 dk, 10 ve altı farklı maçta 33.5 dk (-5.3). Haftada bir blowout ≈ o hafta dakika başı üretimde bu kadar kayıp.
- Arka arkaya ikinci günde (ilk gün oynadıysa) sakatlık dışı sebeple oturma oranı: ilk 25 0.4% (239 çift), 26–80 2.2% (598 çift), 81–160 2.1% (780 çift), 160+ 8.1% (2278 çift)

---

## Ölçümler: 2024-25 (normal sezon, 1234 maç, `tools/fantezi_olcum.py`)

### 1. Kategori kararlılığı (ilk 15 maç → sezonun kalanı; 40+ maç, 15+ dk: 293 oyuncu)
Korelasyon yüksekse ilk haftalara güvenilir; düşükse kalan sezonu en çok geçen sezon belirler. Ağırlıklar: kalan sezonu (ilk 15 maç, geçen sezon) ile tahmin eden doğrusal modelin katsayıları (dakika başı; isabet için oran).

| kategori | ilk 15 ↔ kalan (korelasyon) | geçen sezon ↔ kalan | ağırlık: ilk 15 | ağırlık: geçen sezon |
|---|---|---|---|---|
| fg | 0.7 | 0.77 | 0.28 | 0.49 |
| ft | 0.65 | 0.72 | 0.27 | 0.53 |
| pts | 0.89 | 0.87 | 0.49 | 0.41 |
| reb | 0.94 | 0.92 | 0.55 | 0.42 |
| ast | 0.93 | 0.91 | 0.52 | 0.39 |
| stl | 0.67 | 0.72 | 0.29 | 0.57 |
| blk | 0.88 | 0.9 | 0.39 | 0.53 |
| tpm | 0.88 | 0.89 | 0.43 | 0.52 |
| tov | 0.84 | 0.83 | 0.42 | 0.46 |

### 2. Sapmanın ne kadarı kalıyor (ilk 15 maçta geçen sezondan sapanlar; kalan sezonda sapmanın yüzde kaçı sürdü)
| kategori | eşik | oyuncu | ilk 15'te ortalama sapma | kalanda ortalama sapma | kalan oran |
|---|---|---|---|---|---|
| ft | 5% | 62 | 10.7% | 3.4% | 32% |
| fg | 4% | 97 | 8.0% | 3.0% | 40% |
| tpm | 40% (dakika başı) | 49 | +0.96/36 | +0.54/36 | 64% |
| stl | 40% (dakika başı) | 66 | +0.65/36 | +0.27/36 | 48% |
| blk | 40% (dakika başı) | 87 | +0.37/36 | +0.15/36 | 36% |
| tov | 40% (dakika başı) | 36 | +0.97/36 | +0.41/36 | 40% |
| ast | 40% (dakika başı) | 29 | +1.64/36 | +0.86/36 | 59% |
| reb | 25% (dakika başı) | 38 | +2.36/36 | +1.09/36 | 46% |
| pts | 25% (dakika başı) | 34 | +5.26/36 | +2.42/36 | 46% |

### 3. Oynaklık (25+ dk ortalaması olan, 40+ maç; medyan değerler)
Maç cv = maçtan maça standart sapma / ortalama. Hafta cv = Pazartesi–Pazar haftalık ortalamaların cv'si (haftalık eşleşmede hissedilen). "Sıfır maç" = o kategoride hiç üretmediği maç oranı.

| kategori | maç cv | hafta cv | sıfır maç |
|---|---|---|---|
| pts | 0.44 | 0.25 | 0% |
| reb | 0.51 | 0.27 | 1% |
| ast | 0.59 | 0.33 | 5% |
| stl | 1.02 | 0.54 | 39% |
| blk | 1.50 | 0.81 | 64% |
| tpm | 0.78 | 0.42 | 19% |
| tov | 0.75 | 0.40 | 17% |
| fg% | – | haftalık sd 7.1% | – |
| ft% | – | haftalık sd 14.3% | – |

### 4. Kıtlık (30+ maç: 412 oyuncu)
Kategorinin kendi sıralamasında 10. / 25. / 50. / 100. / 140. oyuncunun maç başı değeri (isabet: z, hacimle) ve 10. / 140. oranı: oran büyükse kategori tepede yoğun, aşağıda bulunmaz. Son sütun: genel sırada ilk 140'ın kategori z toplamının yüzde kaçı ilk 25'te.

| kategori | #10 | #25 | #50 | #100 | #140 | #10 / #140 | ilk 25'in payı (ilk 140 içinde) |
|---|---|---|---|---|---|---|---|
| fg | +1.52z | +0.91z | +0.54z | +0.17z | +0.04z | – | 29% |
| ft | +0.70z | +0.48z | +0.25z | +0.11z | +0.07z | – | 32% |
| pts | 25.8 | 23.5 | 19.2 | 14.4 | 11.7 | 2.2× | 42% |
| reb | 10.7 | 8.4 | 7.0 | 5.3 | 4.5 | 2.4× | 35% |
| ast | 7.4 | 5.9 | 4.8 | 3.4 | 2.5 | 2.9× | 37% |
| stl | 1.68 | 1.46 | 1.22 | 0.99 | 0.89 | 1.9× | 32% |
| blk | 1.56 | 1.19 | 0.91 | 0.60 | 0.49 | 3.2× | 27% |
| tpm | 3.24 | 2.85 | 2.34 | 1.85 | 1.63 | 2.0× | 29% |
| tov | 0.2 | 0.3 | 0.5 | 0.6 | 0.8 | – | 2% |
(TO küçükten büyüğe: 10. en az top kaybeden. TO'nun ilk 25'teki payı küçük: tepedeki oyuncular topu çok kullanır, TO onların bedelidir.)

### 5. Kullanım: 24+ dk oynayan takım arkadaşı yokken (en az 3 maç yok, 3 maç var; 15+ dk oynayanlar)
| durum | çift | dakika | kullanım/36 | TS | FG% | asist/36 | 9-cat değer |
|---|---|---|---|---|---|---|---|
| diğerleri yokken | 1971 | +1.9 | +0.6 | -0.0 puan | -0.1 puan | +0.12 | +0.62 |
| yüksek kullanımlı (25+) yokken | 207 | +2.7 | +2.0 | -0.1 puan | -0.3 puan | +0.52 | +0.85 |

Kullanım ↔ isabet: kullanım/36 1 artınca TS ortalama +0.12 puan değişiyor (n=2178).

### 6. Şutlarının daha büyük kısmı üçlük olunca FG% (geçen sezona göre; 300+ FGA, geçen sezon 5+ FGA/maç) — 2023-24 maç maç verisi yok: geçen sezonun üçlük payı "isabetli üçlük / %36" vekiliyle, kaba
- üçlük payı +8 puan ve üstü: 35 oyuncu, FG% ortalama -1.1 puan (ör. Aaron Gordon, Jusuf Nurkic, Kyle Anderson, Brice Sensabaugh)
- +3 ile +8 arası: 41 oyuncu, FG% ortalama -1.4 puan
- aynı (±3): 59 oyuncu, FG% ortalama -0.5 puan
- azaldı (−3 ve altı): 64 oyuncu, FG% ortalama -0.2 puan (ör. Isaiah Stewart, Luke Kennard, Trey Murphy III, Cason Wallace)

### 7. Sakatlık dönüşü (5+ maçlık yokluk, öncesinde 10+ maç ve 20+ dk)
| dönüşten sonra maç | dakika (öncekinin %'si, medyan) | oyuncu |
|---|---|---|
| 1. | 82% | 119 |
| 2. | 85% | 118 |
| 3. | 94% | 113 |
| 5. | 96% | 105 |
| 10. | 98% | 86 |

İlk 5 maçın 9-cat değeri, yokluk öncesine göre: 5–14 maçlık yoklukta -0.70 (n=94), 15+ maçlıkta -1.93 (n=11) (bir kademe ≈ 1.0–1.5).

### 8. Geçen sezon çok maç kaçıran bu sezon da kaçırıyor mu
| grup | oyuncu | bu sezon kaçırılan maç (medyan) | 25+ kaçıran oranı |
|---|---|---|---|
| 10'dan az kaçırdı | 81 | 12 | 26% |
| 10–24 kaçırdı | 72 | 18 | 28% |
| geçen sezon 25+ maç kaçırdı | 51 | 25 | 51% |
| son iki sezon 25+ kaçırdı | 14 | 24 | 50% |
(Takas / serbest oyuncu geçişi kaçırılan maç gibi sayılır; kaba ölçü.)

### 9. Sezon sonu (son 20 gün, 2025-03-24 sonrası) — en kötü 8 ve en iyi 8 takım
- en kötü 8 takım: son 20 günde dakikası 5+ artan 27 oyuncu (Adem Bona, Jeff Dowtin Jr., Ricky Council IV, Seth Curry, Jeremiah Robinson-Earl, Antonio Reeves, Brice Sensabaugh, Jaden Springer), 5+ düşen 5 (Cameron Johnson, Jordan Poole, Kyshawn George, Josh Green, Richaun Holmes); 30+ dk oynayanlar bu dönemde toplam 22 maç kaçırdı (5 oyuncu).
- en iyi 8 takım: son 20 günde dakikası 5+ artan 14 oyuncu (Cameron Payne, Tyler Kolek, Delon Wright, Tristan Thompson, Jaylon Tyson, Craig Porter Jr., Jock Landale, Baylor Scheierman), 5+ düşen 9 (Jaylen Brown, Ben Simmons, Dillon Brooks, Jalen Green, Javonte Green, Amir Coffey, Julian Strawther, Drew Eubanks); 30+ dk oynayanlar bu dönemde toplam 70 maç kaçırdı (27 oyuncu).

### 10. Fark açık maç ve arka arkaya ikinci gün
- 28+ dk oynayan ilk 5 oyuncusu 20+ farklı maçta ortalama 29.1 dk, 10 ve altı farklı maçta 34.3 dk (-5.2). Haftada bir blowout ≈ o hafta dakika başı üretimde bu kadar kayıp.
- Arka arkaya ikinci günde (ilk gün oynadıysa) sakatlık dışı sebeple oturma oranı: ilk 25 1.2% (259 çift), 26–80 2.7% (597 çift), 81–160 1.5% (801 çift), 160+ 9.7% (2277 çift)
