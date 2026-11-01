# Backlog — özellikler ve bilinen sorunlar

Serhat "known issues'a ekle" dediğinde iş hemen yapılmaz, buraya yazılır; sonra toplu halledilir.
Her satır: kimlik, öncelik (P1 en acil), durum, bağımlılık, dal (varsa). Bitince satır "Bitti" bölümüne taşınır (tarih + commit).
Henüz dev'e alınmamış bir özelliğin dalındaki hata, o özelliğin altına yazılır (ya da `bağlı: F1` ile işaretlenir).

Durum: `açık` · `dalda` (düzeltme bir dalda hazır, dev'e alınmadı) · `dev'de` (Serhat bakacak) · `bitti`

## 1. Özellikler

| # | Öncelik | Özellik | Durum | Bağımlılık | Dal |
|---|---|---|---|---|---|
| K10 | Canlı değişim: sadece sayının rengi (kutu yok) | 31 Eki 2026 (dev) | `329a8b4` |
| K1 | Week görünümü: GP düz, adın önünde yeşil nokta | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K16 | Yenileyince eski skor yok (son canlı durum saklanıyor; yoksa skor soluk) | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F7 | Takım sayfası: This week → bu haftanın eşleşmesi | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F4 | Standings: sıra değişimi ▲/▼ sıranın altında | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K8 | Koyu tema: çok koyu takım rengine açık çerçeve | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F1 | P1 | **Compare ekranı** (S22): 2–4 oyuncu. Oyuncu kartında küçük "⇄ Compare" → "Compare … with" seçici (arama, Same position / FA / My team / Everyone); Players'ta seçim modu + alttaki "Compare ›" çubuğu; telefonda 2 oyuncu = head to head, 3–4 ve geniş ekranda tablo + çizgi profili (Shape); Season \| Last 14 days. Takas etkisi ve kalan maçlar yok (Serhat istemedi). Test kuralları R31–R32. | dalda | B1 (test takılıyor) | `wip-compare` |
| F2 | P2 | **Oyuncu kartı: eski sezonlar** (Kyrie dahil). Önceki sezonların sırası (rank) da gösterilsin; daha eski sezonlar (2024-25 ve öncesi) da gelsin. Sorun: yer yok, tablo daha kalabalık olursa okunmaz → ayrı tasarım gerekiyor (ör. sezon satırına dokununca açılan detay, ya da sezon seçici). Maketle başlanacak. **Tasarım kararı (Serhat, 31 Eki):** tablo yine 2 sezonla açılır; altında küçük "More" → basınca kalan sezonlar aynı tabloda açılır ("Less" ile kapanır), sezon sırası (rank) da bu açılan satırlarda. **Ek (31 Eki): son sezonu boş olan oyuncu** — Kyrie Irving 2025-26'da hiç oynamadı (ACL; `espn_avgs.json`'da kaydı boş), kartta sadece 26-27 satırı var. İstenen: "25-26 · did not play" silik satır + oynadığı son sezon (24-25) gösterilsin; en azından bir önceki oynanmış sezon her zaman görünsün. İlk iş olarak bu kısım ayrıca (tasarım beklemeden) yapılabilir. | açık | eski sezon verisi (BBM/ESPN) | — |
| F8 | P2 | **Oyuncu kartında sağa / sola kaydırma: listedeki sonraki / önceki oyuncu.** Bir listeden (Players, takım kadrosu, Matchups / Games box score, Compare…) açılan kartta parmakla sola kaydırınca listedeki bir sonraki oyuncu, sağa kaydırınca bir öncekisi açılır; sıra listenin o anki sırası (sıralama / filtre / arama dahil). Geniş ekranda klavye ← / → ve kartın kenarında küçük ‹ › okları. Dikkat: kart içindeki yatay kaydırılan tablolar (maç günlüğü) ve sekme kaydırmasıyla (sayfa arası swipe) çakışmamalı; aşağı çekip kapatma da korunur. | açık | — | — |
| F11 | P3 | **Games sekmesi → "NBA" sekmesi; içine NBA puan durumu.** Sekme adı "NBA" olsun, içinde iki görünüm: Games (bugünkü maçlar, şimdiki ekran) \| Standings (Doğu / Batı konferans sıralaması: W-L, %, GB, son 10, seri; belki play-in çizgisi). Takıma basınca o takımın maçları / bizim ligde o takımdan kimler var. Veri: ESPN standings (tarayıcıdan ya da hatta günde bir). Sekme çubuğuna yeni sekme eklenmiyor (yer yok), Games'in yerine geçiyor; ilk açılış Games. Lig puan durumu (League → Standings) ile karışmaması için başlık net olmalı. **Serhat seçti (31 Eki): A** — sekme adı NBA, üstte Games \| Standings anahtarı; Standings'te Doğu / Batı alt alta, play-in çizgisi. | açık | — | — |
| F18 | P2 | **Oyuncu kartı: kaydırınca üst kısım küçülsün (Yahoo gibi).** Kart aşağı kaydırılınca renkli bant (foto, sıra, takım, bilgiler) daralıp ince bir şerit olsun: solda kısa ad ("S. HENDERSON"), sağda ×; şerit hep üstte kalır. Yukarı dönünce bant geri açılır. Telefon öncelikli; aşağı çekip kapatma (S10) ve F8 kaydırmalarıyla çakışmamalı. (31 Eki Yahoo ekran görüntüsü.) | açık | — | — |
| F21 | P2 | **Games: tarih seçme.** Gün kutusunda sadece ‹ › ile gün gün gidiliyor; ortadaki tarihe basınca küçük bir takvim / gün listesi açılsın (bu hafta ve geçmiş haftalar, maç olan günler işaretli; bugün vurgulu), seçilen günün maçları açılsın. League'deki hafta listesine benzer. | açık | — | — |
| F22 | P1 | **Claude yorumları (olaylara göre; Serhat onayladı, 1 Kas).** Okuyucunun sorusu: "Bu benim kararımı (al / tut / oynat) değiştirir mi, ne kadar süreyle?" → her yorum 4 soruya cevap verir, kısa: (1) **Ne oldu** — tek satır, rakamla; (2) **Neden** — kim yok / kim döndü / rol değişikliği; o oyuncu varken / yokken dakikası; ilk 5 geçmişi; sebep yoksa bunu dürüstçe söyler ("verimizde sebep yok"); (3) **Ne kadar sürer** — eksiklerin ESPN dönüş *tahmini* + son haber, o süredeki maç sayısı; (4) **Fantezide ne demek** — hangi kategoriler, hangi koşulda biter, neye bakmalı. Bağlantılar önemli (ör. Allen ↔ Knueppel'in dönüşü, Matkovic ↔ Missi). **Veri:** box score, sezon / son 3 maç, takım arkadaşlarının sakatlığı (ESPN return + short/long), varken / yokken dakika, starter geçmişi, gelecek hafta programı; ESPN % rostered sadece değişim süresi doğrulanınca. **Akış:** (a) hatta olay tespiti (Python): kayda değer maçlar (dakika ±6, ortalamadan çok iyi / kötü, ilk 5'e girme / çıkma; lig kadroları + öne çıkan FA'lar), yeni Out → etkilenen takım arkadaşları (yokken dakikası artanlar, aynı pozisyon), takım değişikliği → `events.json` + her olay için bağlam paketi; (b) zamanlanmış Claude görevi (Serhat'ın aboneliği; ~08:00 gece maçları, ~19:00 maç öncesi sakatlıklar) yorumları yazar → `advice.json`, push; (c) sitede kartta "Claude's take" (en yeni 2; tür: game / injury / trade; zaman), istenirse günün yorum akışı (Mine / League / FA). İngilizce (site dili); herkese aynı, kişisel strateji / claim bilgisi yok (G12 genişler: "genel oyuncu yorumu serbest"). RotoWire analizine sadece bağlantı. 1 Kas deneme: Allen, Bey, Matkovic, Markkanen, Simons, Thybulle, Wagner, Collins, Beringer, Coulibaly (Serhat formatı onayladı). | açık | — | — |
| F23 | P1 | **Oyuncunun waiver'dan eklenme miktarı (Yahoo "Adds" / % rostered).** Yahoo'daki gibi: oyuncu kartında ve Players'ta kaç ligde son günlerde eklendiği (adds, ör. "+2.1K adds") ve sahiplik yüzdesi + değişimi; sıcak oyuncu hemen görülsün. Yahoo bağlantısı gelince Yahoo'nun sayısı. **Ara çözüm (şimdi yapılabilir):** ESPN sahiplik verisi zaten hatta çekiliyor (`espn_ownership.json`: % rostered + günlük değişim) → kartta "Rostered 34% (+12%)" ve Players'ta değişime göre sıralama / küçük ▲. | açık | Yahoo API (ara çözüm: yok) | — |
| F24 | P2 | **Oyuncu kartı, maç günlüğü: maç sonucu.** Her maçın sonucu görünsün (W 112–95 / L 90–112; canlıda skor). Tasarım gerekiyor: telefonda sütun yeri yok (Date · Opp · 10 sütun). Seçenekler görselle sunulacak (ör. rakibin yanında küçük W/L harfi + skor alt satırda; tarihe ince W/L rengi; ayrı dar "Res" sütunu; satıra dokununca). Veri: pipeline `days/*.json` skorları + ESPN (geçmiş maçlar). | açık | tasarım | — |
| F19 | P3 | **Draft history grafikle denensin.** Oyuncu kartındaki Draft history (şimdi her sezon bir satır, F9 A) çubuk grafik olarak da denensin (31 Eki maketindeki B: sezon sezon fiyat çubukları, altında yıl · takım). Önce görsel, Serhat seçince yapılır. | açık | — | — |
| F17 | P2 | **Başka sekmeye götüren dokunuşta geçiş animasyonu.** Bir yere basıp başka menüye gidince (takım sayfasından Matchups'a, oyuncudan Games'e, This week → eşleşme…) ekran "lök" diye değişiyor, insan bir an afallıyor. Kısa bir geçiş (kayma / solma, ~180 ms, sekme kaydırmasındaki gibi) ya da hedefin kısa vurgusu (açılan maçın bir an parlaması); alt menüde hedef sekmenin çizgisi kayarak gelsin. Hareketi azalt açıksa yok. | açık | — | — |

### F1'e bağlı hatalar / dalda hazır düzeltmeler

| # | Öncelik | Sorun | Durum | Dal |
|---|---|---|---|---|
| K10 | Canlı değişim: sadece sayının rengi (kutu yok) | 31 Eki 2026 (dev) | `329a8b4` |
| K1 | Week görünümü: GP düz, adın önünde yeşil nokta | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K16 | Yenileyince eski skor yok (son canlı durum saklanıyor; yoksa skor soluk) | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F7 | Takım sayfası: This week → bu haftanın eşleşmesi | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F4 | Standings: sıra değişimi ▲/▼ sıranın altında | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K8 | Koyu tema: çok koyu takım rengine açık çerçeve | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| B1 | P1 | **Yerel ekran testi iPad dikeyde `cmp4` (Players → 4 oyuncu seç → Compare ›) adımından sonra takılıyor**; tarayıcı kilitleniyor, sonraki bütün ekranlar "açılamadı" (R0). Tek başına denenince olmuyor. F1 dev'e alınmadan önce çözülmeli. | açık | `wip-compare` |
| B2 | P2 | Tam ekran testi çok yavaş: 5 cihaz × 2 tema × 20 ekran, önce + sonra ≈ 35 dk. Hedef: her değişiklikte sadece `--scope`'taki ekranlar (CLAUDE.md), tam koşu gün sonunda. `qa/run.py`'ye "sadece kapsam" modu. | açık | — |

## 2. Bilinen sorunlar

| # | Öncelik | Sorun | Durum | Bağımlılık | Dal |
|---|---|---|---|---|---|
| K10 | Canlı değişim: sadece sayının rengi (kutu yok) | 31 Eki 2026 (dev) | `329a8b4` |
| K1 | Week görünümü: GP düz, adın önünde yeşil nokta | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K16 | Yenileyince eski skor yok (son canlı durum saklanıyor; yoksa skor soluk) | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F7 | Takım sayfası: This week → bu haftanın eşleşmesi | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| F4 | Standings: sıra değişimi ▲/▼ sıranın altında | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K8 | Koyu tema: çok koyu takım rengine açık çerçeve | 31 Eki 2026 (dev) | `8e8cbe8`, `bbd64dc` |
| K2 | P2 | iPad dikey oyuncu kartı: sezon ortalaması ve maç günlüğü tabloları kartın %70'inde bitiyor, sağ boş (FGM/FGA sütunları gizli kalıyordu). Kural R33 eklendi. | dalda | F1 ile birlikte gelir | `wip-compare` |
| K3 | P2 | iPad dikey Players: alt satır iki kez yazılıyor ("SAS · Wonderkid C · SAS · Wonderkid"). Kural R34 eklendi. | dalda | F1 ile birlikte gelir | `wip-compare` |
| K4 | P3 | Moves: kendi hamlelerim belli değil → takım yuvarlağının etrafında ince turuncu halka (abartısız). | dalda | F1 ile birlikte gelir | `wip-compare` |
| K5 | P3 | Takım sayfası, koyu tema: kategori kaydırıcısının rayının ortası arka planla aynı renk. | dalda | F1 ile birlikte gelir | `wip-compare` |
| K6 | P3 | Players, iPad dikey: "⇄ Compare" düğmesi arama kutusunu sıkıştırıyordu → sadece "⇄". | dalda | F1'in parçası | `wip-compare` |
| K7 | P3 | Veri: 31 Eki Yahoo Transactions ekranlarıyla karşılaştırıldı: 25–31 Eki hamleleri birebir; SRTKLR'nin 31 Eki üç hamlesi eklendi; Hayes'in rakip teklifi yok (FAB Offers'ta kayıt yok); Brooks $0. **Yahoo API bağlanınca:** hamleler, FAAB'lar ve 2025 draftı oradan çekilip karşılaştırılacak. | açık | Yahoo API | — |
| K12 | P2 | **Gelecek hafta görünümü (Week 3) Underwood'a "1 EMPTY" diyor**, oysa Yahoo'da 10 başlangıç yeri dolu (30 Eki ekran görüntüsü). Kilitlenmemiş hafta güncel kadrodan (rosters.json) tahmin ediliyor; pozisyon uygunluğu ya da IL'den dönen Holmgren yüzünden bir yer boş sayılıyor olabilir. Bakılacak; Pazartesi kilitten sonra W3.json gerçek lineup'ı yazınca kendiliğinden düzelir. Ayrıca telefonda bu listede birleşik "EMPTY \| OUT" etiketi büyük görünüyor (geniş ekran düzeltmesi `wip-compare`'de; telefon için de kontrol). | açık | — | — |
| K15 | P2 | **Telefonda oyuncu kartı: yakınlaştırınca (pinch zoom) sağa kaydırılamıyor.** Sezon ortalaması / maç günlüğü tablosunu zoom'la büyütüp sağdaki TO'yu görmek için sola çekince kaymıyor; önce zoom'dan çıkmak gerekiyor (31 Eki ekran görüntüsü). Muhtemel sebep: kartın sola/sağa kaydırma hareketi (kapatma / sekme swipe'ı) ya da `touch-action` / `overflow` ayarı, zoom'lu sayfanın yatay kaydırmasını yutuyor. İstenen: zoom'luyken parmakla her yöne serbestçe gezilebilsin; ayrıca zoom'suz da bütün sütunlar (TO dahil) görünsün ya da tablo yatay kaydırılabilsin. F8 (kartta sağa/sola kaydırma) ile çakışmamalı: zoom açıkken swipe hareketleri devre dışı. | açık | F8 ile ilişkili | — |
| K19 | P2 | **Alt menüde seçili sekme daha belirgin olsun** (kontrast): şimdi sadece turuncu ikon + üstte ince çizgi; koyu temada özellikle zayıf. 31 Eki'de seçenekler gönderildi. | açık | — | — |
| K22 | P2 | **Oyuncu kartı, canlı maç: oynadığı dakika ve maçın dakikası net görünsün.** Maç günlüğündeki canlı satır yeşil ama maçın kaçıncı periyot / dakikada olduğu (Q3 4:12) yok, oyuncunun dakikası (MIN) da gözden kaçıyor. Öneri: canlı satırda tarihin yerinde (ya da yanında) yeşil "Q3 4:12", MIN hücresi kalın; dar telefonda tarih yerine saat yazılır (bant etiketi yok — F10). Veri: tarayıcının canlı ESPN box score'u (min) + scoreboard (detail). | açık | F10 ile ilgili | `dev` |
| K23 | P2 | **Matchups → Today: biten maçla süren / başlayacak maç aynı ağırlıkta.** Maçı bitmiş oyuncu (Final) ile maçı süren ya da henüz başlamamış oyuncu eşit dikkat çekiyor. Süren maç daha vurgulu olmalı (ör. sahadakiler tam renk + yeşil saat, bitenler hafif soluk / "Final" gri; başlamamışlar normal). Telefon ve geniş ekran (S8: başlamamış oyuncu silik değil kuralı korunur). | açık | — | — |
| K24 | P2 | **Players: aramadan oyuncuya girip geri gelince arama kutusundaki × kayboluyor.** Adımlar: Players → aramaya yaz → oyuncuya bas (kart) → geri. Kutuda yazı duruyor ama sağdaki temizleme (×) düğmesi görünmüyor; temizlemek için × gelmeli (yeniden çizimde × durumu kutudaki yazıya göre ayarlanmalı). | açık | — | — |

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
