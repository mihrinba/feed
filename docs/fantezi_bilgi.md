# Fantezi bilgisi — genel ilkeler ve ölçümler (birikir)

Serhat 5 Kas 2026: "fanteziye dair genel bilgilerin olduğu bir dosya: oyuncu tipine göre neler değişir, usage takımı nasıl etkiler,
hangi kategoriler kariyer ortalamasına döner ve hangi koşulda, dönmüyorsa ne değişmiştir, hangi kategoride varyans yüksek, hangi
kategori tepede yüksek ve aşağıda bulunmaz. Her yıl biraz değişir, birikmeli."

**Kim okur:** Claude yorum görevi (her çalıştırmada, `docs/claude_yorum.md` v10), sabah raporu, haftalık öz değerlendirme, draft hazırlığı.
**Nasıl birikir:** üstteki **ilkeler** kısa ve kalıcıdır; her biri altındaki ölçüme dayanır. Her sezon sonunda (Nisan) `python3
tools/fantezi_olcum.py <sezon>` koşar ve çıktısı en alta yeni bir **"Ölçümler: <sezon>"** bölümü olarak eklenir (eskiler silinmez).
Yeni ölçüm bir ilkeyi değiştirirse ilke güncellenir ve altına tarihli not düşülür ("2026-27: blok kararlılığı düştü, …"). Sezon içinde
öğrenilen bir ders (haftalık öz değerlendirme, karne) genel bir ilkeyse buraya da yazılır, oyuncuya özelse oyuncu dosyasına.

Sayılar aksi yazılmadıkça 2025-26 normal sezonundan (aşağıda "Ölçümler: 2025-26"). "Kademe" = 9 kategori maç başı değerde
Top 10 / 25 / 50 / 80 / 120 / 160 basamakları; bir kademe ≈ 1.0–1.5 z (bkz. `data/nba/player_history.json` → `tiers`).

## 1. Lig bağlamı (ilkelerin hepsi buna göre okunur)
- 14 takım × 10 başlangıç = **~140 oyuncu oynuyor**; yedek seviyesi (boşta her zaman bulunan) ~150–170. sıra. Bir oyuncunun değeri
  bu çizgiye göre: 130. ile 170. arasındaki fark küçük, 25. ile 60. arasındaki fark büyük.
- **Haftalık kilit:** Pazartesi kilitlenir. Gün gün fırsat (tek maçlık yokluk, dinlenme) işe yaramaz; önemli olan **en az bir hafta**
  süren rol. Bu yüzden ödünç rolün süresi ve dönen oyuncunun sakatlık geçmişi kararın yarısıdır.
- 9 kategori, eşleşme (H2H): bir hafta ~3–4 maç. Oynak kategori (blok, steal) haftadan haftaya sallanır; kararlı kategori (ribaund,
  sayı, asist) haftayı taşır.

## 2. Hangi kategori döner, hangisi kalır (en önemli bölüm)
Ölçüm (§1, §2): ilk 15 maçta geçen sezondan belirgin sapan oyuncularda, sezonun kalanında sapmanın kalan kısmı:

| kategori | sapmanın kalan kısmı | ilk 15 maç ↔ kalan korelasyon | kalan sezon için ağırlık (ilk 15 / geçen sezon) |
|---|---|---|---|
| steal | **%22** | 0.62 | 0.26 / 0.49 |
| blok | %29 | 0.87 | 0.37 / 0.50 |
| FG% | **%31** | 0.72 | 0.30 / 0.59 |
| FT% | %41 | 0.64 | 0.29 / 0.63 |
| ribaund | %49 | 0.94 | 0.52 / 0.46 |
| TO | %51 | 0.77 | 0.43 / 0.40 |
| asist | %60 | 0.92 | 0.64 / 0.36 |
| sayı | %61 | 0.86 | 0.58 / 0.28 |
| üçlük | **%67** | 0.86 | 0.44 / 0.49 |

Okunuşu:
- **Steal, FG%, blok, FT%: büyük ölçüde döner.** 15 maçlık sıcak steal'in ~4/5'i, sıcak FG%'nin ~2/3'ü gider. Bu kategorilerde
  kalan sezonu **geçen sezon** (ve kariyer) daha iyi tahmin eder: ağırlık kabaca 1/3 bu sezon, 2/3 geçmiş. Sıcak steal / FG ile
  şişen sıra, adıyla söylenmiş sürdürülemez sayıdır (kural v10-4).
- **Sayı, asist, üçlük: çoğu kalır.** Bunlar **rol** kategorisi: dakika × kullanım × şut seçimi. Bu sezonki ilk 15 maç geçen
  sezondan daha çok söyler (sayı 0.58'e 0.28). Rol değiştiyse (dakika, ilk 5, kullanım) yeni seviye büyük ölçüde gerçektir.
  Üçlük artışının %67'si kaldı: üçlük **deneme** sayısı roldür ve kalır; **isabet** (3P%) döner. Artış denemeden geliyorsa kalır,
  isabetten geliyorsa döner.
- **Ribaund: en kararlısı (0.94) ama dakikaya bağlı.** Dakika başı ribaund bir beceridir ve neredeyse hiç değişmez; toplam ribaund
  dakikayla gelir. Ribaund artışı dakika artışı değilse (ör. diğer uzun yokken), o uzun dönünce gider.
- **TO kullanımla gelir:** top kaybı ve asist birlikte artar; asist artışı kalıyorsa TO artışı da kalır.

**Ne zaman dönmez (bir şey değişmiştir):**
- **Şut profili değişti:** şutlarının daha büyük kısmı üçlük olan oyuncunun FG%'si kariyerine dönmez, aşağıda kalır (§6: üçlük payı
  +8 puan ve üstü artanlarda FG% ortalama −1.3 puan; ör. Okongwu, Clingan, Drummond: pivottan dörde ya da açık alana geçen uzunlar).
  Tersine, üçlüğü azalıp pota altına giren oyuncuda yüksek FG% kalıcı olabilir. Önce şut profiline bak (`fga`, `tpm`, üçlük payı),
  sonra "kariyerine döner" de.
- **Rol değişti:** yedekten ilk 5'e geçen ya da kullanımı 2+ artan oyuncunun sayı / asist / üçlüğü yeni seviyede kalır; isabeti
  (yaratılan şut arttıysa) biraz düşebilir.
- **Mekanik / sağlık:** FT% sapması bilek / el sakatlığıyla, yeni şut mekaniğiyle (haberlerde) ya da çok düşük denemeyle (maçta <1.5 FTA,
  her yıl oynar) açıklanıyorsa ayrı düşün. Genç oyuncunun FT%'si yıllar içinde gerçekten yükselebilir (birkaç puan, sıçrama değil).
- **Yaş:** 32+ oyuncuda steal / blok / dakika düşüşü genelde kalıcıdır (geri dönmesini bekleme); 20–23 yaşta asist / üçlük artışı
  çoğu zaman gerçektir.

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
- **Blok en kıt:** elit blok birkaç uzunda toplanır; boştaki listede 1+ blok yapan, 25+ dakika oynayan uzun nadirdir. Blok getiren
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
  oynar; 10. maçta tam. İlk 5 maçın değeri yokluk öncesinden ~1 z düşük (5–14 maçlık yoklukta), 15+ maçlık yoklukta ~1.8 z (bir
  kademeden fazla). Uzun yokluktan dönen oyuncunun **dönüş haftası** bir kademe aşağı yazılır; ROS (oynadığı maçlarda) değişmez.
- **Tekrar (§8):** geçen sezon 25+ maç kaçıranların yarısı bu sezon da 25+ kaçırdı (10'dan az kaçıranlarda bu oran %29). Sakatlık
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
  "kapatılır"; iyi takımlarda yıldızlar dinlenir (16 oyuncu 38 maç kaçırdı). Mart'tan sonra: tank eden takımın genci, play-off'u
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

