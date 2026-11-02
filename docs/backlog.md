# Backlog — özellikler ve bilinen sorunlar

Serhat "known issues'a ekle" dediğinde iş hemen yapılmaz, buraya yazılır; sonra toplu halledilir.
Her satır: kimlik, öncelik (P1 en acil), durum, bağımlılık, dal (varsa). Bitince satır "Bitti" bölümüne taşınır (tarih + commit).
Henüz dev'e alınmamış bir özelliğin dalındaki hata, o özelliğin altına yazılır (ya da `bağlı: F1` ile işaretlenir).

Durum: `açık` · `dalda` (düzeltme bir dalda hazır, dev'e alınmadı) · `dev'de` (Serhat bakacak) · `bitti`

## 1. Özellikler

| # | Öncelik | Özellik | Durum | Bağımlılık | Dal |
|---|---|---|---|---|---|
| F1 | P1 | **Compare ekranı** (S22): 2–4 oyuncu. Oyuncu kartında küçük "⇄ Compare" → "Compare … with" seçici (arama, Same position / FA / My team / Everyone); Players'ta seçim modu + alttaki "Compare ›" çubuğu; telefonda 2 oyuncu = head to head, 3–4 ve geniş ekranda tablo + çizgi profili (Shape); Season \| Last 14 days. Takas etkisi ve kalan maçlar yok (Serhat istemedi). Test kuralları R31–R32. | dev'de (2 oyuncu; 3–4 ve Players seçimi sonra) | — | — |
| F2 | P2 | **Oyuncu kartı: eski sezonlar** (Kyrie dahil). Önceki sezonların sırası (rank) da gösterilsin; daha eski sezonlar (2024-25 ve öncesi) da gelsin. Sorun: yer yok, tablo daha kalabalık olursa okunmaz → ayrı tasarım gerekiyor (ör. sezon satırına dokununca açılan detay, ya da sezon seçici). Maketle başlanacak. **Tasarım kararı (Serhat, 31 Eki):** tablo yine 2 sezonla açılır; altında küçük "More" → basınca kalan sezonlar aynı tabloda açılır ("Less" ile kapanır), sezon sırası (rank) da bu açılan satırlarda. **Ek (31 Eki): son sezonu boş olan oyuncu** — Kyrie Irving 2025-26'da hiç oynamadı (ACL; `espn_avgs.json`'da kaydı boş), kartta sadece 26-27 satırı var. İstenen: "25-26 · did not play" silik satır + oynadığı son sezon (24-25) gösterilsin; en azından bir önceki oynanmış sezon her zaman görünsün. İlk iş olarak bu kısım ayrıca (tasarım beklemeden) yapılabilir. | açık | eski sezon verisi (BBM/ESPN) | — |
| F8 | P2 | **Oyuncu kartında sağa / sola kaydırma: listedeki sonraki / önceki oyuncu.** Bir listeden (Players, takım kadrosu, Matchups / Games box score, Compare…) açılan kartta parmakla sola kaydırınca listedeki bir sonraki oyuncu, sağa kaydırınca bir öncekisi açılır; sıra listenin o anki sırası (sıralama / filtre / arama dahil). Geniş ekranda klavye ← / → ve kartın kenarında küçük ‹ › okları. Dikkat: kart içindeki yatay kaydırılan tablolar (maç günlüğü) ve sekme kaydırmasıyla (sayfa arası swipe) çakışmamalı; aşağı çekip kapatma da korunur. | dev'de | — | — |
| F11 | P3 | **Games sekmesi → "NBA" sekmesi; içine NBA puan durumu.** Sekme adı "NBA" olsun, içinde iki görünüm: Games (bugünkü maçlar, şimdiki ekran) \| Standings (Doğu / Batı konferans sıralaması: W-L, %, GB, son 10, seri; belki play-in çizgisi). Takıma basınca o takımın maçları / bizim ligde o takımdan kimler var. Veri: ESPN standings (tarayıcıdan ya da hatta günde bir). Sekme çubuğuna yeni sekme eklenmiyor (yer yok), Games'in yerine geçiyor; ilk açılış Games. Lig puan durumu (League → Standings) ile karışmaması için başlık net olmalı. **Serhat seçti (31 Eki): A** — sekme adı NBA, üstte Games \| Standings anahtarı; Standings'te Doğu / Batı alt alta, play-in çizgisi. | dev'de | — | — |
| F18 | P2 | **Oyuncu kartı: kaydırınca üst kısım küçülsün (Yahoo gibi).** Kart aşağı kaydırılınca renkli bant (foto, sıra, takım, bilgiler) daralıp ince bir şerit olsun: solda kısa ad ("S. HENDERSON"), sağda ×; şerit hep üstte kalır. Yukarı dönünce bant geri açılır. Telefon öncelikli; aşağı çekip kapatma (S10) ve F8 kaydırmalarıyla çakışmamalı. (31 Eki Yahoo ekran görüntüsü.) | dev'de | — | — |
| F22 | P1 | **Claude yorumları (olaylara göre; Serhat onayladı, 1 Kas).** Okuyucunun sorusu: "Bu benim kararımı (al / tut / oynat) değiştirir mi, ne kadar süreyle?" → her yorum 4 soruya cevap verir, kısa: (1) **Ne oldu** — tek satır, rakamla; (2) **Neden** — kim yok / kim döndü / rol değişikliği; o oyuncu varken / yokken dakikası; ilk 5 geçmişi; sebep yoksa bunu dürüstçe söyler ("verimizde sebep yok"); (3) **Ne kadar sürer** — eksiklerin ESPN dönüş *tahmini* + son haber, o süredeki maç sayısı; (4) **Fantezide ne demek** — hangi kategoriler, hangi koşulda biter, neye bakmalı. Bağlantılar önemli (ör. Allen ↔ Knueppel'in dönüşü, Matkovic ↔ Missi). **Veri:** box score, sezon / son 3 maç, takım arkadaşlarının sakatlığı (ESPN return + short/long), varken / yokken dakika, starter geçmişi, gelecek hafta programı; ESPN % rostered sadece değişim süresi doğrulanınca. **Akış:** (a) hatta olay tespiti (Python): kayda değer maçlar (dakika ±6, ortalamadan çok iyi / kötü, ilk 5'e girme / çıkma; lig kadroları + öne çıkan FA'lar), yeni Out → etkilenen takım arkadaşları (yokken dakikası artanlar, aynı pozisyon), takım değişikliği → `events.json` + her olay için bağlam paketi; (b) zamanlanmış Claude görevi (Serhat'ın aboneliği; ~08:00 gece maçları, ~19:00 maç öncesi sakatlıklar) yorumları yazar → `advice.json`, push; (c) sitede kartta "Claude's take" (en yeni 2; tür: game / injury / trade; zaman), istenirse günün yorum akışı (Mine / League / FA). İngilizce (site dili); herkese aynı, kişisel strateji / claim bilgisi yok (G12 genişler: "genel oyuncu yorumu serbest"). RotoWire analizine sadece bağlantı. 1 Kas deneme: Allen, Bey, Matkovic, Markkanen, Simons, Thybulle, Wagner, Collins, Beringer, Coulibaly (Serhat formatı onayladı). **Durum 1 Kas:** (a) `collectors/events.py` + hat adımı main'de; (b) zamanlanmış görev "MihriNBA Claude yorumları (F22)" her gün 07:52 / 18:52 Amsterdam, talimat `docs/claude_yorum.md`, ilk çalışma 23 yorum; (c) kart "Claude's take" dev'de. Kalan: günün yorum akışı (istenirse), sakatlık olaylarının ilk gerçek denemesi. | dev | — | — |
| F23 | P1 | **Oyuncunun waiver'dan eklenme miktarı (Yahoo "Adds" / % rostered).** Yahoo'daki gibi: oyuncu kartında ve Players'ta kaç ligde son günlerde eklendiği (adds, ör. "+2.1K adds") ve sahiplik yüzdesi + değişimi; sıcak oyuncu hemen görülsün. Yahoo bağlantısı gelince Yahoo'nun sayısı. **Ara çözüm (şimdi yapılabilir):** ESPN sahiplik verisi zaten hatta çekiliyor (`espn_ownership.json`: % rostered + günlük değişim) → kartta "Rostered 34% (+12%)" ve Players'ta değişime göre sıralama / küçük ▲. | dev'de | — | — |
| F24 | P2 | **Oyuncu kartı, maç günlüğü: maç sonucu.** Her maçın sonucu görünsün (W 112–95 / L 90–112; canlıda skor). Tasarım gerekiyor: telefonda sütun yeri yok (Date · Opp · 10 sütun). Seçenekler görselle sunulacak (ör. rakibin yanında küçük W/L harfi + skor alt satırda; tarihe ince W/L rengi; ayrı dar "Res" sütunu; satıra dokununca). Veri: pipeline `days/*.json` skorları + ESPN (geçmiş maçlar). | dev'de | — | — |
| F25 | P2 | ~~F27 ile karşılandı~~ **Kart: sezon sırası (rank) GP'nin yanında** — Season averages'ta "26-27 · 6 GP · #30" ve "25-26 · 51 GP · #42" (Serhat 1 Kas). Geçen sezonun sırası için 25-26 ortalamalarından z-skor hesabı gerekiyor (aynı havuz / aynı kategoriler; `prev_avgs` verisi). F2 ile ilişkili. | F27 ile karşılandı (dev) | 25-26 z-skor | — |
| F26 | P2 | **Geçmiş günlere gitmek: o günün kadrosuyla** (Serhat 1 Kas, takım sayfası Season \| Today ekran görüntüsü). Season ve Today yerine / yanında önceki günler (bugün, dün, önceki gün…) seçilebilsin; o gün kim kadrodaysa o görünsün: sonradan alınan oyuncu alındığı günden önce görünmez, bırakılan oyuncu bıraktığı güne kadar görünür. Veri: hamleler (`transactions.json` tarih + saat) ile kadroyu geriye doğru kurmak; maç satırları box score'dan. Ekranlar: takım sayfası (Season \| Today), muhtemelen Players → Today de. Tasarım (gün seçici) önce görselle. | dev'de (A, takım sayfası) | — | — |
| F27 | P1 | **Oyuncu kartı yeniden tasarım (N1', Serhat seçti ve "yap" dedi, 1 Kas).** Sitenin temasını izler; yuvarlak foto, Rank / This week / Week N / Compare kutuları, NEXT şeridi, Categories (Season / Last 7 / Last 14, 9 kategori + sıra, 25-26 satırı ve sırası — F25'i karşılar), Claude's take, Latest, Games (maç değeri = z-skor, Players Value ölçeği; DNP, canlı, sıradaki maç), Ownership kapalı satır; geniş ekranda iki sütun. Kural S10. | dev'de | — | — |
| F19 | P3 | **Draft history grafikle denensin.** Oyuncu kartındaki Draft history (şimdi her sezon bir satır, F9 A) çubuk grafik olarak da denensin (31 Eki maketindeki B: sezon sezon fiyat çubukları, altında yıl · takım). Önce görsel, Serhat seçince yapılır. | ertelendi (Serhat 2 Kas: şimdilik yok; yeni kartta Ownership kapalı) | — | — |
| F17 | P2 | **Başka sekmeye götüren dokunuşta geçiş animasyonu.** Bir yere basıp başka menüye gidince (takım sayfasından Matchups'a, oyuncudan Games'e, This week → eşleşme…) ekran "lök" diye değişiyor, insan bir an afallıyor. Kısa bir geçiş (kayma / solma, ~180 ms, sekme kaydırmasındaki gibi) ya da hedefin kısa vurgusu (açılan maçın bir an parlaması); alt menüde hedef sekmenin çizgisi kayarak gelsin. Hareketi azalt açıksa yok. | dev'de | — | — |

### F1'e bağlı hatalar / dalda hazır düzeltmeler

| # | Öncelik | Sorun | Durum | Dal |
|---|---|---|---|---|
| B1 | P1 | **Yerel ekran testi iPad dikeyde `cmp4` (Players → 4 oyuncu seç → Compare ›) adımından sonra takılıyor**; tarayıcı kilitleniyor, sonraki bütün ekranlar "açılamadı" (R0). Tek başına denenince olmuyor. F1 dev'e alınmadan önce çözülmeli. | gerek kalmadı (4 oyuncu yok) | — |
| B2 | P2 | Tam ekran testi çok yavaş: 5 cihaz × 2 tema × 20 ekran, önce + sonra ≈ 35 dk. Hedef: her değişiklikte sadece `--scope`'taki ekranlar (CLAUDE.md), tam koşu gün sonunda. `qa/run.py`'ye "sadece kapsam" modu. | açık | — |

## 2. Bilinen sorunlar

| # | Öncelik | Sorun | Durum | Bağımlılık | Dal |
|---|---|---|---|---|---|
| K2 | P2 | iPad dikey oyuncu kartı: sezon ortalaması ve maç günlüğü tabloları kartın %70'inde bitiyor, sağ boş (FGM/FGA sütunları gizli kalıyordu). Kural R33 eklendi. | dev'de | — | — |
| K3 | P2 | iPad dikey Players: alt satır iki kez yazılıyor ("SAS · Wonderkid C · SAS · Wonderkid"). Kural R34 eklendi. | dev'de | — | — |
| K4 | P3 | Moves: kendi hamlelerim belli değil → takım yuvarlağının etrafında ince turuncu halka (abartısız). | dev'de | — | — |
| K5 | P3 | Takım sayfası, koyu tema: kategori kaydırıcısının rayının ortası arka planla aynı renk. | dev'de | — | — |
| K6 | P3 | Players, iPad dikey: "⇄ Compare" düğmesi arama kutusunu sıkıştırıyordu → sadece "⇄". | gerek kalmadı (Players'ta Compare düğmesi yok) | — | — |
| K7 | P3 | Veri: 31 Eki Yahoo Transactions ekranlarıyla karşılaştırıldı: 25–31 Eki hamleleri birebir; SRTKLR'nin 31 Eki üç hamlesi eklendi; Hayes'in rakip teklifi yok (FAB Offers'ta kayıt yok); Brooks $0. **Yahoo API bağlanınca:** hamleler, FAAB'lar ve 2025 draftı oradan çekilip karşılaştırılacak. | açık | Yahoo API | — |
| K12 | P2 | **Gelecek hafta görünümü (Week 3) Underwood'a "1 EMPTY" diyor**, oysa Yahoo'da 10 başlangıç yeri dolu (30 Eki ekran görüntüsü). Kilitlenmemiş hafta güncel kadrodan (rosters.json) tahmin ediliyor; pozisyon uygunluğu ya da IL'den dönen Holmgren yüzünden bir yer boş sayılıyor olabilir. Bakılacak; Pazartesi kilitten sonra W3.json gerçek lineup'ı yazınca kendiliğinden düzelir. Ayrıca telefonda bu listede birleşik "EMPTY \| OUT" etiketi büyük görünüyor (geniş ekran düzeltmesi `wip-compare`'de; telefon için de kontrol). | dev'de: kadrodan düşen starter'ın yerine en iyi uygun yedek (sezon maç başı değeri) önizlemede otomatik girer; gerçek kilitli lineup için hafta dosyası (ekran görüntüsü / Yahoo API) | — | — |
| K15 | P2 | **Telefonda oyuncu kartı: yakınlaştırınca (pinch zoom) sağa kaydırılamıyor.** Sezon ortalaması / maç günlüğü tablosunu zoom'la büyütüp sağdaki TO'yu görmek için sola çekince kaymıyor; önce zoom'dan çıkmak gerekiyor (31 Eki ekran görüntüsü). Muhtemel sebep: kartın sola/sağa kaydırma hareketi (kapatma / sekme swipe'ı) ya da `touch-action` / `overflow` ayarı, zoom'lu sayfanın yatay kaydırmasını yutuyor. İstenen: zoom'luyken parmakla her yöne serbestçe gezilebilsin; ayrıca zoom'suz da bütün sütunlar (TO dahil) görünsün ya da tablo yatay kaydırılabilsin. F8 (kartta sağa/sola kaydırma) ile çakışmamalı: zoom açıkken swipe hareketleri devre dışı. | dev'de (cihazda denenmeli) | F8 ile ilişkili | — |
| K19 | P2 | **Alt menüde seçili sekme daha belirgin olsun** (kontrast): şimdi sadece turuncu ikon + üstte ince çizgi; koyu temada özellikle zayıf. 31 Eki'de seçenekler gönderildi. | iptal: ilk hale dönüldü (Serhat 1 Kas) | — | — |
| K25 | P2 | **Players → Adds sıralaması tuhaf** (1 Kas ekran görüntüsü): FA filtresi seçiliyken "Adds" ayrı bir sütun olsun, istatistiklerin solunda (FG'nin solunda), diğer sütunları kaydırmadan; alt satıra yazılmasın. Yüzde yerine adet ("+2.1K adds") olabilir → ESPN'de adet yok, Yahoo bağlanınca adet; o zamana kadar ne gösterileceğine karar (yüzde puanı değişimi). | dev'de | Yahoo API (adet için) | — |
| K26 | P2 | **"Last night … tonight's games haven't started" yazısı kalksın**; Today'in hangi geceyi gösterdiği sabit bir saatte değişsin: her gün Avrupa saatiyle 13:00 (ne sabah erken ne akşam geç). O saate kadar dün gecenin maçları, sonra bu gecenin. Players → Today ve aynı mantığı kullanan her yer (Games varsayılan günü, takım sayfası Today) aynı saati kullanır. | dev'de | — | — |
| K27 | P2 | **Alt menüde seçili sekme (K19 A hap) çirkin** → ikonu ve yazıyı birlikte içine alan dikey bir dikdörtgen (menü yüksekliği boyunca) denensin; önce görsel. | iptal: ilk hale dönüldü (Serhat 1 Kas) | — | — |
| K28 | P3 | Kartta "History" başlığı → "Draft history". (Not: aynı bölümde bu sezonun waiver hamleleri de var; başlık ona göre seçilecek.) | dev'de → Ownership (A) ile değişti | — | — |
| K29 | P3 | Kart, maç günlüğü: W / L skorunda yeşil / kırmızı renge gerek yok (düz renk). | dev'de | — | — |
| K30 | P2 | **Kart tablolarında yazı tipi karışık, göz yoruyor**: üst satırdaki tarih / rakip (Inter) ile istatistikler (Oswald) farklı; sütun başlıkları (MIN, FG, FT…) çok silik; "next game" satırı da silik, başlık gibi duruyor. Tek bir düzen: tarih satırı ve sayılar uyumlu yazı tipiyle, başlıklar okunur, sıradaki maç satırı başlıktan ayırt edilir. | dev'de | — | — |
| K31 | P2 | **Matchups gelecek hafta: Chet Holmgren "0/4 GP"** görünüyor, oysa uzun süre (≈10 hafta) yok. Ne yapılacağına karar: OUT etiketiyle GP'si 0 sayılsın ("OUT · 0/4 GP") ya da ESPN dönüş tahminine göre o hafta oynamayacaksa maçları toplam GP'ye eklenmesin. | dev'de (ESPN dönüş tahmini hafta sonundan sonraysa 0 maç; hafta içinde dönüyorsa dönüşten sonraki maçlar) | — | — |
| K32 | P3 | Kartın bandındaki yeşil "▲ x% ROSTERED" etiketi kalksın (F23). | dev'de | — | — |
| K33 | P1 | **Takım sayfası gün gün: kadro kafa karıştırıyor** (Serhat 2 Kas). Gün görünümü o günün Yahoo kadrosunu gösteriyordu: hafta içinde alınan oyuncu (Pazartesi'ye kadar sayılmaz) kadroda, bırakılan yok; bu hafta dosyası yoksa herkes BN. ‹ › oklar Today'e basmadan görünmüyordu (dünü açmak zordu). Düzeltme: o haftanın lineup'ı, yeni alınan altta "counts from Week N", bırakılan silik "dropped", oklar hep görünür. Yeni Team tasarımına (F28) da aynı mantık. | dev'de | — | — |
| K34 | P1 | **Serhat 2 Kas (PC listesi):** kart ortada değil üstte; bant tüm kartı kaplasın; NBA maçları yüklenmiyor (ESPN gelmeyince boş → artık takvim / kendi box score'larımız); takım sayfasında bu haftanın ekleme hakkı görünmüyor (lineup dosyası gelmemiş hafta sayılmıyordu); Team stats'ta FGM/FGA/FTM/FTA gereksiz (sadece yüzde); Budgets'ta bu haftanın Adds'i yoktu; Haram liste altı boş (satırlar kartı doldurur); Matchups çipleri sıkışık → geniş ekranda 5 büyük çip, Haram'da da çipler; takım sayfasında renkli bant geri. | dev'de | — | — |
| K35 | P1 | **Serhat 2 Kas (mobil):** Matchups hafta çiplerinde sağa / sola kaydırma çalışmıyordu; Today yoktu (W3 dosyası yokken hafta canlı değildi → başlamış ama dosyası olmayan hafta önizleme lineup'ıyla kurulur, "lineups estimated"); kartta rank bantta en üstte, draft aşağıda, This week oynadığı / kaldı, Next week; "rank of 442" yok; 26-27 satırında rank; maç değeri "0.81v"; Compare üstü daha şık. | dev'de | — | — |
| F31 | P1 | **PC'de ana menü solda** (Serhat 2 Kas: geniş menü). ≥1280 ikon + ad, iPad yatay dar şerit, iPad dikey / telefon alt çubuk. NBA Games / Standings menüde. Kural S14. | dev'de | — | — |
| F28 | P1 | **Team ekranı yeni tasarım** (Serhat 2 Kas: üst kısım 3 "hafta kartları", Category rank eski kaydırıcılar, kadro kutular (kart gibi), waiver A "bütçe + liste"). Kural S6. | dev'de | — | — |
| F29 | P1 | **Matchups yeni tasarım** (Serhat 2 Kas: 1 "klasik + çubuk", üst bar A hafta çipleri; başkasının eşleşmesi takım renkleriyle). Kural S8. Geniş ekran (≥1080) panelinde sadece hafta çipleri değişti. | dev'de | — | — |
| F30 | P1 | **NBA yeni tasarım** (Serhat 2 Kas: Games A gün şeridi + YOU/OPP işaretli maç satırları, Standings A tek tablo, East/West anahtarı yok). Kural S9. | dev'de | — | — |

## 3. Hatırlatmalar

- `SITE_TOKEN` (mihrinba org, 60 gün) ~28 Aralık 2026'da bitiyor; 21 Aralık'ta hatırlatma kurulu. Bitince canlı ve dev yayını durur.

## Bitti

| # | Ne | Tarih | Commit |
|---|---|---|---|
| K10 | Canlı değişim: sadece sayının rengi (kutu yok) | 31 Eki 2026 (dev) | `329a8b4` |
| K1 | Week görünümü: GP düz, adın önünde yeşil nokta | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K16 | Yenileyince eski skor yok (son canlı durum saklanıyor; yoksa skor soluk) | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F7 | Takım sayfası: This week → bu haftanın eşleşmesi | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F4 | Standings: sıra değişimi ▲/▼ sıranın altında | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K8 | Koyu tema: çok koyu takım rengine açık çerçeve | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F12 | Alt sekme ikonları büyük (C: 28 px / iPad 30 px) | 31 Eki 2026 (dev) | `2a18581` |
| K13 | Sakatlıklar tarayıcıdan ESPN (açılış + canlı yenileme) | 31 Eki 2026 (dev) | `2a18581` |
| K14 | Maç günlüğünde oynamadığı maçlar çizgili satır | 31 Eki 2026 (dev) | `2a18581` |
| F3 | Matchups: maç canlıyken açılış Today | 31 Eki 2026 (dev) | `2a18581` |
| F6 | Takım sayfası: Next: gelecek haftanın rakibi | 31 Eki 2026 (dev) | `2a18581` |
| F13 | League → FAAB / Budgets | 31 Eki 2026 (dev) | `2a18581` |
| K17 | Moves: takım yuvarlağı takım sayfasını açar | 31 Eki 2026 (dev) | `0795eac` |
| K18 | League: kaydırma önce kendi bölümleri | 31 Eki 2026 (dev) | `0795eac` |
| K9 | Telefonda FG/FT altında isabet/deneme | 31 Eki 2026 (dev) | `0795eac` |
| K11 | Matchups çubukları tek ölçü | 31 Eki 2026 (dev) | `0795eac` |
| F14 | Takım sayfası üstü A (kısa bant, şerit, Record/This/Next) | 31 Eki 2026 (dev) | `0795eac` |
| F5 | Kadro: Season | Today | 31 Eki 2026 (dev) | `0795eac` |
| F9 | Oyuncu kartı: draft geçmişi (A) | 31 Eki 2026 (dev) | `ea31ef4` |
| F10 | Oyuncu kartı: LIVE etiketi | 31 Eki 2026 (dev) | `ea31ef4` |
| F16 | Players / kart: maç Games'te açılır | 31 Eki 2026 (dev) | `ea31ef4` |
| K21 | Kart → Games: oyuncunun takımı seçili | 1 Kas 2026 (dev) | — |
| K20 | Players: sakatlık etiketi (herkes) | 1 Kas 2026 (dev) | — |
| F20 | Kart: History (hamleler + draft) | 1 Kas 2026 (dev) | — |
| K24 | Players araması: kendi × düğmemiz | 1 Kas 2026 (dev) | — |
| K22 | Kart: canlı satırda maç saati, MIN kalın | 1 Kas 2026 (dev) | — |
| K23 | Matchups Today: süren maç öne, biten soluk | 1 Kas 2026 (dev) | — |
| F21 | Games: tarihe basınca gün listesi | 1 Kas 2026 (dev) | `0bab8c7` |
