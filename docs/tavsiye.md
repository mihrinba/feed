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
- **Boştakilere bakarken önce rol değişimi, sıra değil (Serhat 25 Ara 14:42):** aday listesi kısa pencere sırasına (son 14 gün #) göre değil, rolü değişen oyuncuya göre kurulur: dakika artışı (önce → şimdi), ilk beşe giriş, rolü açan sakatlık ve onun süresi (kim, ne zaman dönüyor; oynayacağı haftayı kapsıyor mu), kalıcılık (geçici dolgu mu, rotasyon değişikliği mi). Kısa pencere sırası sürdürülemez istatistikle şişer (Carter Bryant: birkaç maçlık yüksek top çalma, FT %62 → 14 gün #132); sıra en sonda, rolün üretimi doğrulayan olgu olarak kullanılır. Sohbette waiver tavsiyesi de bu sırayla: rol değişimi → süresi → oynayacağı haftanın maç sayısı → kategori uyumu.
- **Kadro kaynağı elle güncelleniyor** (Yahoo API onayı bekleniyor): `rosters.json` sadece Transactions ekranı
  işlenince `updated` alır. Yahoo'da add/drop gelecek haftadan geçerli; takım ekranları bu haftayı gösterir.

## Görüşe dayalı karar (F15, Serhat 8 Kas; 9 Kas akşam ilk paket)

Al / bırak taslağı artık **Claude'un görüş arşivinden** (`player_state.json`: `ros` / `ros_range`, `now_range` / `tier` + `window_end`,
`scenarios`, `role`, `return`; etiket `lib/tiers.label`) çıkar; eski sinyal puanları ve sabit eşikler (20 dk aday eşiği, ESPN Out elemesi,
`max_moves: 2`, marj → $1/3/6, `explain.verdict`) kaldırıldı. Sinyaller ve hesaplar (maç sayısı, kategori karşılaştırması, pozisyon, kalan hak,
FAAB, lineup) sadece olgu ve Underwood'a uygulama. Taslak karar değil, Claude'un sabah raporunda vereceği kararın girdisidir.
Kod: `lib/view_value.py` (oynayacağı haftanın değeri; `collectors/team_advice.py` de aynısını kullanır), `advisor/pool.py`.

| Kural | Neden / vaka |
|---|---|
| **Oynayacağı hafta:** bugün (Amsterdam) yapılan ekleme bir sonraki Pazartesi'nin haftasında oynar (Pazartesi eklenen bir sonraki Pazartesi). Değer o haftaya göre. | Haftalık kilit. |
| Değer = ROS (en olası). Tarihli dönem o haftanın ilk 3 gününü kapsıyorsa ve ROS'tan iyiyse dönem kademesi. | STREAM / borrowed oyuncu (da Silva ~22 Kas) o hafta işe yarar. |
| **Dönem kilitten önce ya da hemen sonra bitiyorsa değer ROS** (K234). | 7 Kas: Alijah Martin `until Barnes returns ~Nov 9` iken AL denmişti. |
| **Planlı dakika sınırı / geçici düşüş (dönem ROS'tan kötü) rol küçülmesi değildir:** değer ROS; Kadrom'da "planlı dakika sınırı" notu, "dakikası düştü" uyarısı yerine (K224). Son görüş dönemi bırakmış ama ≤ 4 gün önceki görüşte süren dönem okunur. | 8–9 Kas: Aldama ameliyat dönüşü ~13 dk sınırla bırakma sırasının başındaydı (görüş ROS Top 150). |
| role out: dönüş (görüşün `return`'ü, yoksa ESPN) oynayacağı haftanın 3. gününden sonraysa o hafta 150+; yoksa ROS. Sakat ama ROS Top 100+ boştakiler "IL yeri gerekir" satırında, hamle değil. | Holmgren / Jalen Williams tipi. |
| **ESPN "(rest)" kaydı sakatlık değildir** (`signals/injury.is_rest`): ne eleme ne IL sebebi (K223). Dakika eşiği yok: görüşü olan her boştaki aday. | 8–9 Kas: RWIII (görüş Top 150, 16 dk) hem "Out (rest)" hem 20 dk eşiğiyle elendi. |
| **Fark açık maç (20+, `team_context` ile aynı) dakikası rol değişimi sayılmaz**: rol trendinden çıkar, radarda "çöp dakika olabilir" (K225). | 8 Kas: Stirtz'in 29 dk'sı 39 farkla biten maçtan; $3 AL almıştı. |
| Havuz sırası: oynayacağı hafta değeri → ROS → aralığın kötü ucu → Underwood'a uyum (AST punt ağırlıklı maç başı değer). | Kademe içinde bizim kategorilerimize uyan önce. |
| Bırakma sırası: en kötü hafta değeri önce (sonra ROS, aralığın iyi ucu, yukarı senaryo yokluğu, uyum). **CORE (ROS Top 60+) ve STASH bırakılmaz.** Görüşü olmayan sıranın sonunda. | Skill: CORE bırakma adayı yapılmaz. |
| Hamle: aday bırakılandan en az bir kademe iyi (o hafta), ya da eşit ama ROS'u iyi ("uzun vade"), ya da bırakılan 150+ iken adayın yukarı senaryosu ROS'undan ve bırakılandan 2+ kademe iyi (SPEKÜLATİF; Cuma–Pazar yok). | K237: v11'de spekülatif öneri sessizce hiç çıkmıyordu. |
| Güçlü kategorilerimizden (PTS, REB, 3PM, FT%, BLK, FG%) hiçbirinde kazanç yoksa hamle değil, havuzda nedeniyle kalır. Pozisyon dengesini bozan da. | 26–27 Eki kuralı (Traore / Stirtz) korunur. |
| **Hamle sayısı = bu haftanın kalan ekleme hakkı** (`transactions.json`, haftada 3). 0 ise "bugün hamle yok" ve sonraki eklemenin hangi hafta oynayacağı yazılır (K222). | 8 Kas: 3/3 kullanılmışken 2 AL önerildi. |
| Teklif: rekabet işareti (Dan'in board'u ya da ESPN sahiplik artışı) yoksa $1–3, varsa $6–8; kalan FAAB'ı aşmaz. Son tutar Claude'un (lig geçmişi `transactions.json → bids`). | Skill kuralı; marj → $ kaldırıldı. |
| Görüşe göre ilk 5 boştaki aday taslakta görünür; hamle olmayanın nedeni satırında yazılı (K235). | 9 Kas: da Silva en yüksek skorlu aday ama yalnız "izle"de. |
| Pozisyon: Yahoo uygunluğu (`rosters.json → positions`) yoksa BBM, yoksa ESPN tahmini; lineup satırında "†" ve "doğrulanmadı" (K226). | Towns, Allen, Powell, Coulibaly. |

Aşağıdaki "Bırakma sırası ve tutma skoru" ile "Boştaki oyuncu kararı (explain.verdict)" bölümleri **9 Kas'tan beri geçersiz** (tarih için
duruyor): tutma skoru yalnız lineup'ta beraberlik bozar ve rakibin muhtemel ilk 10'unu sıralar; verdict kodu silindi. "Fırsat" kuralları
olgu olarak (radar "Veride" satırı) yaşıyor.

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

### Bırakma sırası ve tutma skoru (decide.py) — 9 Kas: geçersiz (F15, yukarıda)
| Kural | Neden / vaka |
|---|---|
| Tutma skoruna **gelecek haftanın maç sayısı girmez**; maç sayısı sadece lineup seçiminde, bir kez sayılır. | 26 Eki: maç sayısı hem tutma skorunda hem lineup'ta sayılıyordu; 4 maçlı Ellis 3 maçlı Toppin'in önüne geçti. |
| Day-To-Day küçük eksi (−0.3); bırakma sebebi değildir. | Kısa süreli sakatlık yıldız oyuncuyu bıraktırmamalı. |

### Boştaki oyuncu kararı (explain.verdict) — 9 Kas: kaldırıldı (F15, yukarıda)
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
- **Kendisi sakat, ödünç rol, kısa pencere (K914, Serhat 29 Ara, Bones Hyland):** arkadaşının yokluğuyla gelen rolü olan serbest oyuncu kendisi de sakatsa (Out, ya da day-to-day ve son maçını kaçırmış) ve bir sonraki kilitten arkadaşın dönüşüne kadar beklenen maç < 6 ise ROSTER / BUBBLE değil WATCH + tetik ("döner ve iki maçta 20+ dk oynarsa al"). Site etiketi kendisi indirir (`label_guard.short_hurt`), events.py görüşü yeniden yazdırır.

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
| `ust_aday_taslakta` | (9 Kas, K235; eski `ust_aday_radarda`) Görüşe göre en iyi 5 boştaki aday taslakta (hamle ya da aday havuzu) ve hamle değilse nedeni yazılı. |
| `hak_siniri` | (K222) Hamle sayısı bu haftanın kalan ekleme hakkını aşmıyor. |
| `gorus_uyumu` | (F15) Bırakılan oyuncu CORE değil; alınanın görüşü var. |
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

- **Carter Bryant (25 Ara sohbet önerisi).** Boştakiler son 14 gün sırasıyla dizildi; Bryant'ın #132'si birkaç yüksek top çalma maçından (sürdürülemez). Serhat: "sıraya değil rol değişimi olabilecek adamlara odaklan". **Ders:** aday = rolü değişen (dakika, ilk beş, açılan rol ve süresi); sıra yalnız doğrulama.

## Bilinen sınırlar / açık konular
- Rakibin gerçek lineup'ı bilinmiyor; skora göre en iyi 10 varsayılıyor.
- Rakibin sakatlıkları lineup tahmininde maç sayısından düşülmüyor.
- Kalan ekleme hakkı ve FAAB 6 Kas'tan beri taslağın başında (K24, `render.adds_left`, transactions.json'dan); 9 Kas'tan beri hamle sayısını
  da sınırlar (K222). Dosyaya işlenmemiş hamleler sayılmaz (Yahoo API yok), o yüzden "hamle kaydı … tarihine kadar" yazar.
- Görüşü olmayan boştaki aday değildir (radarda "görüş yok" diye görünür); görüş eskiyse (tarih satırda) Claude haberle doğrular.
