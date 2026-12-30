# Takas değerlendirmesi: kontrol listesi

Serhat bir takas sorduğunda bu listeye göre bak. Listeyi Serhat 4 Ara 2026'da istedi: "bir takasa bakılırken nelere dikkat edilmeli … başka sorularımda buna göre bakarsın".
Yeni bir ders çıkarsa buraya ekle, tarihini ve hangi takasta çıktığını yaz.

## 1. Değeri neyle ölçüyoruz
- **Sezonun kalanı projeksiyonu** (`data/nba/2026-27/proj_week.json` → `players[n].ros`: `pg`, `g`, `rank`). Maç başı değeri, kalan maç sayısıyla çarp.
- **Sezon ortalaması tek başına ölçü değildir.** 4 Ara'da Herro + Diabate ↔ Jabari + Bridges önerildi, çünkü sezon ortalamasıyla bizim için +0.69 görünüyordu. Projeksiyonla ölçünce 2.01 verip 0.12 alıyorduk. Jabari kariyer yılını oynuyor, Herro kariyerinin altında; projeksiyon ikisini de kendi seviyesine döndürüyor.
- **İki değeri de göster:**
  - standart 9 kategori: karşı tarafın ve piyasanın gözündeki değer;
  - bizim ağırlıklar (`advisor/strategy.json`: AST 0, STL 0.8, TOV 0.5).
- **Bu sezonu kariyerle karşılaştır.** Bu sezon kariyerinin belirgin üstündeyse büyük ihtimalle aşağı döner; altındaysa yukarı.

## 2. Rolün sağlamlığı ve takımın durumu
- **İyi takımın iyi oyuncusu ile kötü takımda dakika toplayan oyuncu aynı şey değildir.** Kötü bir takımda 30 küsur dakika alarak iyi görünen oyuncu (4 Ara örneği: Diabate) şu durumlarda dakikasını kaybeder:
  - takım takas yapar;
  - takım gençlere şans vermek ister;
  - takım tanka girer.
- **Nereye gitse iyi oynayacak bir oyuncuyu, ortalaması eşit olsa bile daha değerli say.** Bunun işaretleri:
  - verimli şut;
  - kariyer boyunca aynı çizgi;
  - rolün kendisine ait olması, takım arkadaşının yokluğundan gelmemesi (görüşte `role` ve `deps`).
- **Takımın durumunu kontrol et:**
  - puan durumu ve tank riski;
  - NBA takas tarihi (15 Ara'dan sonra takaslar açılıyor, Şubat'ta son tarih);
  - aynı pozisyonda dönen ya da gelecek oyuncular.
- **Ödünç rol, dönem bitince değerini kaybeder.** Rolü bir takım arkadaşının yokluğundan geliyorsa (Bassey: Curry, Bones: Ball ve Edwards) değer yalnız o dönem için geçerli.

## 3. Playoff fikstürü
- Takasla gelen oyuncunun NBA takımının bizim playoff haftalarımızdaki maç sayısına bak (`data/nba/2026-27/raw/espn_schedule_cache.json`). Aynı değerdeki iki oyuncudan playoff haftalarında daha çok maçı olan önde.
- Playoff: Hafta 19–21 (W19 QF 8–14 Mar, W20 SF 15–21 Mar, W21 Final 22–28 Mar; `data/league/2026-27/settings.json → playoff_weeks`).

## 4. Kategori uyumu
- Takım kategori sıralarını **kadronun tamamının maç başı ortalamasından** hesapla (Serhat 10 Ara 13:20: "Pazartesi kadrosu diyince çok yanıltıcı oluyor, 12-13 oyuncunun per game ortalaması"): her takımın kadrosundaki bütün oyuncular **IL dahil** (Serhat 10 Ara 13:21: "IL de olsun, kaç oyuncu varsa toplam o sayıya bölelim"), ROS maç başı çizgisi, toplam / oyuncu sayısı; FG% / FT% isabet ve deneme toplamından. Lineup seçiminden bağımsız, haftadan haftaya oynamaz; takas ve "iyi miyim" sorusu bununla.
  - Gelecek haftanın eşleşmesi ayrı bir soru: o zaman iki takımın kilitli ilk 10'u ve o haftanın maç sayısı (sitedeki eşleşme tahmini).
  - "Her takımın kâğıt üstündeki en iyi 10'u" ya da Pazartesi kadrosuyla sıralama verme (10 Ara: aynı ribaund için 9., 3. ve 6. çıktı; "iyi miyim kötü mü anlayamıyorum").
  - Cevap önce tek cümle: hangi kategorilerde iyiyiz (ilk 5), hangilerinde kötüyüz (son 5); sonra tablo.
  - Geçmiş haftaların toplamlarını kullanma; o kadrolar takaslardan önceki kadrolar (4 Ara: "bizim toplamlara bakıyorsun ama bir sürü takas yaptık").
- Takastan sonra sıralarımızın nasıl değiştiğini göster: hangi kategoride kaç sıra kazanılıyor, kaç sıra kaybediliyor.
- **Tüm kadro ortalaması ilk 10'un yükünü gizleyebilir (16 Ara, Herro / Reaves ↔ az TO'lu guard).** Ortalamayla TO'da 4.'yüz, ama haftalık eşleşmelerde TO 3–4; çünkü TO'yu çok oynayan starter'lar yapıyor (Reaves 3,2, Towns 2,8, Herro 2,7), az dakikalı yedekler ortalamayı düşürüyor. Kategori sıralarının yanında gerçek haftalık sonucu da göster (hafta dosyalarındaki toplamlar, rakibe karşı G–M). TO çoğunlukla kullanım hacmidir: az TO'lu oyuncu genelde az sayı da demek; TO'yu değer kaybederek satın alma.
- **FG% ve FT% için hacim önemli.** Yüksek yüzdeyi çok atışla tutan bir oyuncu, düşük yüzdeli diğer oyuncuları dengeler (Serhat 4 Ara: Herro'nun FT'si, Austin'le birlikte). Takımın yüzdesini takastan önce ve sonra hesapla.
- **Tek kategoriye dayanan oyuncu risklidir.** Değerinin çoğu tek bir kategoriden geliyorsa, özellikle hafta hafta çok oynayan top çalmadan (Thybulle: +3.1 top çalma, diğer kategorilerde eksi), kötü bir haftada hiçbir şey vermez.

## 5. Sağlık
- Şu anki sakatlık ve tahmini dönüş tarihi (ESPN tahminleri kaynaksız, "~" ile yaz).
- Geçmişteki sakatlıklar ve sık maç kaçırma; maç sayısına yansıt.
- Bizim haftalık kilitli lineup'ımızda sakat oyuncu, döneceği haftaya kadar kadroda boş bir yerdir.

## 6. Kadro ve haftalık kilit
- **2'ye 1 takas:** bir oyuncuyu bırakmak gerekir. Bırakılacak oyuncunun değerini hesaba kat (Serhat: "Gillespie gibi sınırda çok adamım var, anlamı olmuyor").
- Lineup her pazartesi kilitlenir, iki haftalık eşleşmelerde de. Yeni oyuncu en erken bir sonraki pazartesi oynar; o haftanın maç sayısına bak.
- Pozisyon uygunluğu: 3G, 3F, 1C, 3UTIL; C yerini dolduracak kimse kalıyor mu?

## 7. Karşı taraf ve pazarlık
- Karşı takımın kategori sıralarından ihtiyacını çıkar. Zayıf kategorilerinin ağırlığını artır (0.6–1.4); kendi değerini o ağırlıkla hesapla.
- **İki taraf da kazanmalı**, yoksa takas olmaz. Karşı tarafın bizden çok kazandığı teklifte yanına ek iste.
- **Değerli varlığı ucuza satma.** Takas değerine (standart sıra) bak: Top 35'lik bir oyuncu Top 100'lük birine bire bir verilmez (Herro ↔ Jabari).
- **Karşı tarafın gözünden de adil olmalı (Serhat 4 Ara 15:38: "bu çok kötü onun için, önerilerin berbat").** İhtiyaç ağırlığı (0.6–1.4) karşı tarafın kazancını abartır: güçlü olduğu kategorileri neredeyse yok sayar, o yüzden Sabonis'i (#40) onun için az değerli gösterdi ve "Thybulle (#68) ↔ Jabari (#107) + Sabonis (#40)" teklifini "Erkan da kazanır" diye listeledim. İnsan sıralamaya ve standart değere bakar. Kural: karşı taraf standart değerde (ve sıralarda) belirgin kaybediyorsa o teklif listelenmez; her teklifte iki tarafın da standart değer farkını ve sıraları yan yana yaz.
- **Karşı tarafın düşük değer verdiği oyuncumuzu "ekstra" diye sunma.** Diabate bizim için +0.72, Erkan'ın kadrosu (ribaund 2., FG 3.) için yaklaşık sıfır.

## 8. Çıktı biçimi
- Bir tablo: teklif · bizim değerimiz · karşı tarafın değeri · bizim kategori sıralarımız (önce → sonra) · FT% ve FG%.
- Sonra kısa bir karar: yap / yapma / şu karşı teklifi ver. Gerekirse karşı tarafa gönderilecek tek satırlık mesaj.
- Hangi veriyle hesaplandığını tek satırda yaz: ROS projeksiyonu, kimler dahil, kimler sakat sayıldı.
- Dış kaynak (Dan) yalnız kontrol içindir, görüşü değiştirmez (KR-28).

## 9. Önümüzdeki haftaların en iyi lineup skoru (28 Ara, Towns ↔ Harper + Anunoby + Carter teklifi)
- 3'e 1 / 2'ye 1 takasta asıl ölçü: önümüzdeki 3 hafta için her takımın **en iyi kilitli 10'u** (pozisyon uygunluğu, `proj_week.json` haftalık `tot` = maç sayısı ve sakatlık dahil), rakibe karşı beklenen kategori ve kazanma ihtimali; takastan önce ve sonra. Kilitli haftayı (süren hafta) sayma.
- Gelen üçüncü oyuncu çoğu zaman yedekte kalır (Harper üç haftada da en iyi 10'a giremedi). Haftalık kilitli ligde derinlik az değer, yıldız çok değer.
- Kadro ortalamasıyla kategori sırası, kadrosu küçülen tarafta (boş yerler) yanıltıcı yükselir; o tarafın sırasını boş yer doldurulmuş gibi okuma.

## 10. Geçmiş haftalarda yerine koyma (30 Ara, Powell / LaVine / Allen / Diabate için takas adayı)
- Aday, oyuncunun ilk 10'da olduğu geçmiş haftalarda onun yerine konup gerçek box score'larla maç skoru yeniden hesaplanır (yapısal uyumun geçmişteki kanıtı). Yalnız yardımcı ölçü: hafta sayısı azsa (LaVine 3, Diabate 2) gürültü; asıl ölçü yine ROS değeri ve kategori sırası.
- Denge: ROS sırası ±20 ve standart değer farkı küçük; karşı taraf standart değerde belirgin kaybediyorsa (−0,3'ten kötü) ya da kategori sıraları çok bozuluyorsa listelenmez (Clingan: Emekli ribaund ve blokta 8'er sıra kaybeder).
- Ödünç rol (görüşte `role: borrowed`) adayda işaretlenir: değer o dönemle sınırlı (McDaniels, Camara, Spencer).

## Henüz eklenmeyenler
Serhat "başka bir sürü şey var" dedi. Yeni madde geldikçe buraya, tarihiyle yaz.
