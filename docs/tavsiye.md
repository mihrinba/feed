# Tavsiye motoru — gereksinimler ve karar kuralları

Bu belge `advisor/` kodunun **neden** böyle davrandığını kaydeder. Bir kuralı değiştirmeden önce buraya bak:
her kuralın yanında onu doğuran gerçek vaka var. Yeni kural eklerken ya da birini değiştirirken bu belgeyi
de güncelle (tarih + vaka + neden). Kodun nasıl çalıştığı için `docs/hat.md`, veri için `docs/veri.md`.

## Genel gereksinimler (Serhat'ın istekleri)

- **Rapor Serhat'ın kararını kolaylaştırır, onun yerine karar vermez.** Her önerinin gerekçesi sade cümleyle
  yazılır; algoritmanın AL dediğini Claude raporda önermiyorsa nedenini tek satırla söyler.
- **Strateji:** AST punt. Güçlü kategoriler PTS, REB, 3PM, FT%, ayrıca BLK ve FG%. Ağırlıklar `strategy.json`.
- **Haftalık kilitli lineup:** 10 kişi hafta boyu sabit, Pazartesi kilitlenir. Bu hafta alınan oyuncu ancak
  gelecek hafta oynar. Bu yüzden kısa süreli sakatlık dolguları neredeyse hiç işe yaramaz.
- **Kısa ve tekrarsız rapor:** gereksiz cümle yok, aynı sakatlık her gün tekrar sayılmaz, sadece boştakiler ayrıntılı.
- **Kadro kaynağı elle güncelleniyor** (Yahoo API onayı bekleniyor): `rosters.json` sadece Transactions ekranı
  işlenince `updated` alır. Yahoo'da add/drop gelecek haftadan geçerli; takım ekranları bu haftayı gösterir.

## Karar kuralları

### Değer (model.py)
| Kural | Neden / vaka |
|---|---|
| Sezon verisi az iken BBM projeksiyonu ön bilgi olarak karışır (`prior_games`). | Sezon başında 2–3 maçlık şans gecesi aşırı ağırlık almasın. |
| Projeksiyon, oyuncunun **bu sezonki dakikasına ölçeklenir** (oran 0.7–1.4). | 26 Eki: Toppin 23–25 dk oynarken 20 dk'lık eski projeksiyonla değerlendirilip bırakma sırasına girdi. |
| Maç içinde sakatlanıp yarıda bıraktığı **her** maç ortalamalardan ve dakika trendinden çıkar: dakika < diğer maçlarının medyanının yarısı **ve** takımının bir sonraki maçını kaçırmış (son maçıysa: şu an sakatlık listesinde). Oyuncu dönüp sakatlık listesinden çıksa da o maç elenmiş kalır; "kaçırdığı maç" sayılmaz. | 27 Eki: Markkanen 6 dk sonra bileğinden çıktı; algoritma onu "dakikası düştü" deyip bırakma sırasında 1. yaptı. 28 Eki: ertesi gün Jazz oynamayınca kural devre dışı kaldı. 2 Kas: Markkanen döndü, sakatlık listesinden çıktı, 6 dk'lık maç yine ortalamaya girip onu bırakma sırasının başına koydu. |
| Sahiplik = aktif kadro **+ IL**. Rakibin IL'deki oyuncusu rakip tahminine girmez. | 29 Eki: IL'deki Holmgren "boşta" sanılıp aday listesine girdi. |
| İsim eşleştirme: tam isim; yoksa "baş harf + soyad" yedeği **sadece bir taraf kısaltmaysa ya da biri ötekinin önekiyse** (A. Wiggins ↔ Andrew, Nic ↔ Nicolas). | 28 Eki: Aaron Wiggins'in diz sakatlığı Andrew Wiggins'e yazıldı. |
| Faulle kısalan maç (5+ PF) dakika trendine girmez. | Ware 6 faulle 14 dk oynadı; rol düşüşü sanıldı. |

### IL yeri (decide.py)
| Kural | Neden / vaka |
|---|---|
| IL yeri boşsa ve kadromda Out (Yahoo O/INJ) bir oyuncu varsa → **önce "IL'e koy" öner**; açılan yerle yapılan ekleme kimseyi bırakmaz. | 27 Eki: Holmgren Out iken algoritma ve Claude, McCain için Ellis/Wiggins'i bıraktırmaya çalıştı; Serhat Holmgren'i IL'e koyup yer açtı. Bırakma kararı ertelenir: başka sakatlık çıkabilir, bırakılacak adam netleşir. |
| Boş kadro yeri (IL'dekiler hariç aktif kadro < 12) varsa hamleler "kimseyi bırakma" olarak önerilir; IL'deki oyuncu bırakma sırasına ve lineup'a girmez. | Aynı vaka. |
| Weekly ligde IL hamlesi de gelecek haftadan geçerli: bu haftanın kilitli kadrosu aynen oynar (IL'e konan oyuncu bu hafta sayılmaya devam eder). Bu yüzden IL'e koymanın bu haftaya maliyeti yok. | Serhat, 27 Eki. |
| **Kadro donması:** IL'deki oyuncu IL-uygun olmaktan çıktığı an (Out → oynuyor/DTD) Yahoo başka hiçbir işleme (waiver, add/drop) izin vermez; önce onu aktif etmek, yani birini bırakmak gerekir. Rapor bunu ESPN dönüş tarihiyle birlikte söyler: "ek hamleleri X tarihinden önce yap". Ayrıca Pazar'a kadar aktif edilmezse gelecek hafta IL'de kalır, oynamaz. | Holmgren'in dönüşü 28 Eki: o günden sonra Bamba/Portis gibi bir hamle için önce Holmgren'i aktif edip birini bırakmak gerekecek. |
| IL'deki oyuncu artık Out değilse uyarı: kadro donuk; aktif etmek için birini bırak (aday: bırakma sırasının başı). | Erteleme bitince kararı zamanında vermek için. |

### Bırakma sırası ve tutma skoru (decide.py)
| Kural | Neden / vaka |
|---|---|
| Tutma skoruna **gelecek haftanın maç sayısı girmez**; maç sayısı sadece lineup seçiminde, bir kez sayılır. | 26 Eki: maç sayısı hem tutma skorunda hem lineup'ta sayılıyordu; 4 maçlı Ellis 3 maçlı Toppin'in önüne geçti. |
| Day-To-Day küçük eksi (−0.3); bırakma sebebi değildir. | Kısa süreli sakatlık yıldız oyuncuyu bıraktırmamalı. |

### Boştaki oyuncu kararı (explain.verdict)
| Kural | Neden / vaka |
|---|---|
| Açılan dakikalar, gelecek hafta başlamadan dönen bir eksikten geliyorsa → **ALMA**. | Haftalık lineup: dolguyu ancak eksik döndükten sonra oynatabiliriz. |
| Bu kontrol **düzenli ilk 5 oyuncusuna da** uygulanır: fazla dakikası geçici eksikten geliyorsa normal rolüyle değerlendirilir. | 26 Eki: KCP, Edgecombe yokken 31 dk; "zaten ilk 5" diye kontrol atlanıp AL çıktı. |
| Dakika artışı son 2–3 maça yayılmışsa da o maçlarda kimin eksik olduğuna bakılır (sadece sakatlık listesindekiler; takas vb. sayılmaz). | 27 Eki: Dean Wade'in artışı Embiid/Edgecombe/Barlow yokluğundandı ama son maçta oynamadığı için kontrol atlanmıştı. |
| Sadece son maçtaki isabet (dakika normal) → **BEKLE**, 2–3 maç daha gör. | Tek gecelik şans; rol değişmedi. |
| Sadece diğer liglerdeki sahiplik artışı → radara girmez / BEKLE. | Piyasa tek başına sebep değil; maçı olmayan oyuncu (Tyson) radara girmişti. |
| Güçlü kategorilerimizden (PTS, REB, 3PM, FT%, BLK, FG%) **hiçbirinde kazanç yoksa AL değil BEKLE**; sadece TO/STL kazancı yetmez. | 26–27 Eki: Traore, Stirtz, Kenrich Williams genel skorla AL çıktı ama bize somut katkıları yoktu. |
| Dakika artışı / ilk beşe giriş, **yeni dakikasındaki üretimi hâlâ zayıfsa** (son 3 maç değeri < −2.5; kadrodaki pivot Hayes ≈ −1) %30'a düşer; uzun açıkta yeni dakika bonusu da yeni dakikadaki değeri negatifse küçük kalır (taban 1.5 kaldırıldı). | 30 Eki – 2 Kas: Kenrich Williams 21 dk'da 7 sayı FG %35 ile rol + fırsat sinyalleriyle her gün AL çıktı. |
| "En az 2 maç gör" kuralı Pzt–Per esneyebilir (SPEKÜLATİF AL); Cuma–Pazar esnemez. | Hafta sonu alınan oyuncu kilitten önce yeterince görülemez. |

### Fırsat (signals/opportunity.py)
| Kural | Neden / vaka |
|---|---|
| Önemli oyuncu (26+ dk) Out/Doubtful iken takım arkadaşının dakikası ölçülür ("X yokken Y dk, normalde Z"). | Dakika artışının nedenini (geçici mi kalıcı mı) ayırmak için. |
| Pozisyon yakınlığı: G↔F ve F↔C dakikaları birbirine geçer; G ile C ayrı. **Saf pivot (sadece C) sadece pivot/F-C açığından pay alır**, kanat açığından almaz. | 27 Eki: Jalen Williams "F", McCain "G" kayıtlı olduğu için J-Dub'ın sezonluk açığı McCain'e hiç bağlanmadı. 1 Kas: Edwards (kanat, veride "F") açığı Gobert'in yedeği pivot Beringer'e bağlandı. |
| Uzun açıkta (dönüş gelecek haftadan sonra) oyuncu **yeni dakikasıyla** değerlendirilir; sadece normal dakikası 15+ olan rotasyon oyuncusu için (az dakikalı yedeği 3 katına ölçeklemek yanıltır). | McCain 20 → 30 dk; eski dakikasıyla değeri olduğundan düşük görünüyordu. |
| "Yokken" maçlarında yakın pozisyonda, gelecek haftadan önce dönecek başka bir rotasyon oyuncusu (18+ dk) da yoksa, dakika artışı ona da ait olabilir → fırsat **geçici** sayılır (`confounded`). | 28 Eki: Bamba'nın 29 dk'sı Jackson Jr.'ın sakatlığından değil, Hayes'in omuz sakatlığından geliyordu; Hayes dönünce Bamba yine oynamaz. |
| Yayılmış dakika artışı kontrolünde, eksik oyuncu sakatlık listesinden çıkmışsa **zaten dönmüş** sayılır. | 28 Eki: Ausar döndükten sonra Jenkins hâlâ "dakikası arttı" diye öne çıkıyordu. |
| Bir eksik, oyuncunun dakika artışını ancak **o eksiğin oynadığı en son maçta dakikası normaline yakınsa** açıklar (son maç dolgusunda da, yayılmış artışta da); eksik oynarken de dakikası yüksekse artış onun yokluğundan değildir. | 28 Eki: Eason, Smart oynarken de 27 dk aldı; algoritma "Smart dönüyor" deyip ALMA dedi, radara da girmedi. |
| **Beklenen fırsat:** önemli bir oyuncunun uzun yokluğu açıklandı ama henüz onsuz maç yok → aynı takımda yakın pozisyonda, 15+ dk oynayan en fazla 2 boştaki oyuncu radara girer. Hafta başı ve zaten 20+ dk oynuyorsa SPEKÜLATİF AL, yoksa BEKLE (onsuz ilk maçı gör). | 28 Eki: Edwards'ın ameliyat haberi geldi; Shannon Jr.'ın "yokken" verisi olmadığı için radara girmedi, GTD aynı gün $12'ye aldı. |
| Uzun açığı olan (ve kendisi sakat olmayan), o maçlarda **20+ dk** alan oyuncu radarda **her zaman öncelikli**; 8 kişilik sınırda elenmez. | 27 Eki: gecenin en önemli hareketi (McCain ilk 5'e girdi) radara giremedi. |

### Lineup (decide.py)
| Kural | Neden / vaka |
|---|---|
| **Pazartesi sabahı** önerilen lineup BU haftanındır (o gün kilitlenir); Salı–Pazar gelecek haftanın. | 26 Eki: Pazartesi raporu gelecek haftanın lineup'ını verdi. |
| Lineup, rakibin muhtemel ilk 10'una karşı **kategori kazanma olasılığını** en çok artıran 10 kişiyle seçilir (punt kategorisi sayılmaz). | Serhat: rakibin güçlü/zayıf yanını hesaba kat. Rahat önde olunan kategoriye ek oyuncu koymak boşa; çekişmeli kategoriler belirleyici. |
| Sakatlık yastığı: %60 normal hafta + %40 "ilk 10'dan biri haftayı tamamen kaçırırsa" senaryoları (`lineup_risk`). | Kilitli haftada yedek giremez; ince farkla önde olunan kategorilere yastık gerekir. |
| Lineup ve tahmin **beklenen maç sayısıyla** hesaplanır: Out/Doubtful/Suspension → dönüş tarihinden sonraki maçların %80'i (tarih yoksa %30); Day-To-Day ve takımının son 2 maçını kaçırmış → yarısı; sadece Day-To-Day → %85. | 2 Kas: belinden 2 maç kaçıran Toppin (DTD) 3 tam maçla kilitli ilk 10'a girdi; Allen yedekte kaldı. |
| Raporda yedeklerin de maç sayısı yazılır; en yakın alternatif (değiş-tokuş ve kategori etkisi) gösterilir. | Serhat kararı kendisi verebilsin. |

### Dan'in board'u
| Kural | Neden / vaka |
|---|---|
| "A, B" gibi çok isimli satırlar isimlere bölünüp ayrı eşleşir. | "PJ Washington, Zaccharie Risacher" satırı ikisi de sahipliyken "FA" görünüyordu. |
| Board başlığındaki tarih ("Updated 08/17") güvenilmez; Dan içeriği güncelliyor ama başlığa dokunmuyor. | 25 Eki: içerik güncelken "eski" sanıldı. |

| **6 Kas: board karar puanına girmez** (`signals/__init__.py` → `EXPERT_INPUT = False`); taslakta "sadece kontrol" başlığıyla görünür. | Serhat 5 Kas: "BBM ve Dan hep kontrol için; input olamaz". Ayrıca 2 Kas'tan beri `expert.py` çöküyordu (K18: döngü değişkeni decay ağırlığını eziyordu), yani fiilen zaten girmiyordu. |

### Eşleşme durumu (decide.py)
| Kural | Neden / vaka |
|---|---|
| Eşleşme satırında oynanan maçın yanında **kalan maç** (kilitli ilk 10, bugünden hafta sonuna) da yazılır. | 30 Eki: 16–20 oynanan maçtan "4 maç eksiğimiz var" sonucu çıkarıldı; kalan maç aslında 14–13'tü. |
| "Bu hafta" durumu haftanın **kilitli ilk 10'uyla** ve gerçek maç satırlarıyla (sakatlıkla yarıda kalanlar dahil) hesaplanır; kilitli lineup yoksa kadroyla. | 30 Eki: şu anki 12 kişilik kadroyla hesaplandı; PTS'de önde, FG%'de geride görünüyordu, gerçekte tam tersi. |

### Sakatlık haberleri (decide.py, run.py)
| Kural | Neden / vaka |
|---|---|
| Günlük karşılaştırma kaydı (snapshots/<gün>.json) günün **ilk** çalışmasında yazılır; aynı gün sonraki çalışmalar ezmez. | 28 Eki: Jackson Jr. MCL ve Edwards ameliyat haberleri 27 Eki öğlen çıktı, öğlen çalışması kaydı ezdi; ertesi sabah "değişiklik yok" göründü. |
| Durum aynı kalıp haber metni değişirse (teşhis, süre) de "güncellenen" sayılır. | Kawhi Out'tu, "birkaç hafta yok" haberi durum değişmeden geldi. |
| **Önemli haber** (26+ dk oynayan oyuncu, dönüşü 2+ hafta sonra ya da torn/surgery/weeks…) kimin oyuncusu olursa olsun gösterilir; rakip takımsa yanına yazılır; dakika açılan boştakiler (yakın pozisyon) listelenir. | 28 Eki: haftanın rakibi TEKGERÇEK'in Edwards'ı 2 ay yok ve rapor bunu göstermedi. |

## Rapor kontrol listesi

Her rapor üretildiğinde iki kontrol yapılır:

**1. Otomatik (`advisor/checks.py`, her hat çalışmasında):** sonuç `reports/brief.md` sonunda "Kontrol" bölümü,
`brief.json → checks` ve GitHub Actions uyarısı olarak çıkar. Yeni bir kural eklenince kontrol edilebiliyorsa buraya da eklenir.

| Kod | Kural |
|---|---|
| `alim_bosta` | Önerilen her alım boşta (hiçbir takımda / IL'de değil). |
| `birakma_kadroda` | Bırakılan oyuncu aktif kadromda; IL'deki bırakılmaz. |
| `il_once` | IL yeri boşken ve Out oyuncu varken önce IL önerilir. |
| `al_kazanc` | AL kararı güçlü kategorilerimizden (PTS, REB, 3PM, FT%, BLK, FG%) en az birinde kazanç getiriyor. |
| `birakma_sakatlik` | Bırakma sırasının başı kısa süreli sakatlık (gün gün / maç içi) yüzünden orada değil. |
| `lineup_haftasi` | Pazartesi sabahı önerilen lineup o haftanın. |
| `onemli_sakatlik` | Önemli sakatlık haberleri (26+ dk, uzun süre yok) yeni/değiştiyse raporda. |
| `uzun_firsat_radarda` | Uzun süreli açıkta 20+ dk alan boştaki oyuncu radarda değerlendirildi. |
| `ust_aday_radarda` | Boştaki en yüksek skorlu 5 aday raporun radarında görünüyor (ALMA olsa bile, "ALMA en fazla 2" sınırına takılmaz) (radara girmeyen yüksek skorlu aday = bir kural onu yanlışlıkla eliyor olabilir). |
| `lineup_il` | Lineup'ta IL'deki oyuncu yok. |
| `lineup_musait` | İlk 10'da haftayı tamamen kaçırması beklenen oyuncu yok (yedekte maçı olan varken). |

**2. Claude (rapor göndermeden önce):** otomatik kontrolde ❌ varsa nedenini raporda söyle. Ayrıca elle bak:
- Kadro tazeliği: `updated`/`processed` son waiver'dan sonra mı? Önerdiğin herkes boşta mı?
- Ekleme önermeden önce: boş yer var mı, IL ile yer açılabilir mi; IL'deki oyuncunun dönüşüyle kadro donacak mı?
- Kalan ekleme hakkı ve FAAB'a göre hamle sayısı kısaltıldı mı?
- Kadromdaki oyuncu hakkında olumsuz bir şey söylüyorsan o maçın haberine baktın mı (faul, maç içi sakatlık, fark)?
- Algoritmanın AL dediğini önermiyorsan nedenini yazdın mı?
- Bırakma kararında algoritmanın ilk sırasını olduğu gibi almadın, ilk 2–3 adayı (lineup haftasına etki, uzun vade, taşıdığı tek kategori) karşılaştırdın mı? Fark küçükse uzun vadeli değeri düşük olanı bırak (30 Eki: Wiggins/Toppin).
- Rapordaki her sayıyı ve sonucu veriden doğruladın mı (eşleşme kilitli ilk 10 ile; oynanan ve kalan maç)?
- Sadece radara değil, `reports/detail.md` → boştaki ilk ~8 adaya da baktın mı? Radarda olmayan yüksek skorlu biri varsa nedenini kontrol et (28 Eki: Eason 4. sıradaydı, radarda yoktu).
- Önemli sakatlık haberleri (rakiplerin dahil) ve kime dakika açtığı raporda mı?
- Pazartesi: bu haftanın lineup'ı; Cuma–Pazar: gelecek haftanınki; yedeklerin maç sayısı ve rakibe göre yorum var mı?
- Rapordaki her cümle yeni bilgi ya da karar veriyor mu (lüzumsuz cümle yok)?

## Vakalar (yanlış giden tavsiyeler ve dersi)
- **Jalen Smith ve De'Andre Hunter (2 Kas raporu: ikisi de AL).** Smith'in gerekçesi Dan'in 29 Eki board'uydu; Dan cumartesi bölümünde
  Claxton'ın tam antrenmana çıktığını, Smith'in döneminin bitebileceğini söyledi. Hunter'a da açıkça ilgisizdi. İkisinin de Claude yorumu yoktu.
  **Ders:** board tarihi eskiyse (3+ gün) Dan sinyalinin ağırlığı günde %15 azalır (en az %25; `advisor/signals/expert.py`) ve raporda uyarı çıkar;
  board'a dayanan her AL için son bölümde / haberde fikir değişmiş mi bakılır. AL denen oyuncunun güncel bir görüşü (`player_state.json`) yoksa
  raporda bunu söyle (F37).
- **McCain (2 Kas).** Yorum "büyük rol haftalarca sürer" derken rapor "bırak" dedi. Rapor ile site yorumu çelişirse raporda nedenini yaz
  (takıma özel: kadro dengesi, punt; ya da yorum yanlış).

- **Santi Aldama (6 Kas raporu: taslakta yoktu).** Bu sezon henüz oynamamış, o akşam dönüşüne Probable bir rotasyon oyuncusu; aday
  filtresi 0 maçlık oyuncuyu ancak 26+ dk projeksiyonla ya da Dan'in board'uyla alıyordu. **Ders (K19):** sakatlık raporunda olan (Out /
  Doubtful değil) ya da fırsatı olan 0 maçlık oyuncu, projeksiyonu 16+ dk ise aday.
- **Tre Jones (6 Kas).** Dakikası artan saf asist oyuncusu rol / piyasa bonusuyla öne çıktı; AST punt'ta bize bir şey katmaz. **Ders (K20):**
  rol / piyasa / fırsat sinyallerinin pozitif puanı, oyuncunun pozitif z'sinin punt kategoriden gelen payı kadar küçülür (`decide.punt_damp`).

## Bilinen sınırlar / açık konular
- Rakibin gerçek lineup'ı bilinmiyor; skora göre en iyi 10 varsayılıyor.
- Rakibin sakatlıkları lineup tahmininde maç sayısından düşülmüyor.
- Kalan ekleme hakkı ve FAAB 6 Kas'tan beri taslağın başında (K24, `render.adds_left`, transactions.json'dan); dosyaya işlenmemiş
  hamleler sayılmaz (Yahoo API yok), o yüzden "hamle kaydı … tarihine kadar" yazar.
