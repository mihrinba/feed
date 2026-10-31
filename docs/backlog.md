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
| F10 | P2 | **Oyuncu kartı: canlı maç vurgusu.** **Serhat (31 Eki): iki seçeneği de beğenmedi; sadece o an maçının canlı olduğunu belirten bir şey yeter** (ör. bantta küçük yeşil "● LIVE · Q3 4:12" etiketi; istatistik kutusu yok). Oyuncunun o an maçı varsa kartın üstünde (THIS WEEK kutularının üstünde ya da maç günlüğünün başında) belirgin bir canlı satır: "LIVE · ORL 88–92 TOR · Q3 4:12", yanında oyuncunun o geceki istatistikleri (dakika, PTS/REB/AST, FG/FT made/att), canlı veriyle güncellenen; küçük yeşil nokta. Maç günlüğündeki o günün satırı da (bugün "—" görünüyor) canlı değerlerle dolsun ve hafif vurgulansın. Maç başlamadıysa saat ("tonight 01:00"), bittiyse "Final". Veri: tarayıcının zaten çektiği ESPN scoreboard / box score. | açık | K13 ile aynı canlı veri yolu | — |
| F11 | P3 | **Games sekmesi → "NBA" sekmesi; içine NBA puan durumu.** Sekme adı "NBA" olsun, içinde iki görünüm: Games (bugünkü maçlar, şimdiki ekran) \| Standings (Doğu / Batı konferans sıralaması: W-L, %, GB, son 10, seri; belki play-in çizgisi). Takıma basınca o takımın maçları / bizim ligde o takımdan kimler var. Veri: ESPN standings (tarayıcıdan ya da hatta günde bir). Sekme çubuğuna yeni sekme eklenmiyor (yer yok), Games'in yerine geçiyor; ilk açılış Games. Lig puan durumu (League → Standings) ile karışmaması için başlık net olmalı. **Serhat seçti (31 Eki): A** — sekme adı NBA, üstte Games \| Standings anahtarı; Standings'te Doğu / Batı alt alta, play-in çizgisi. | açık | — | — |
| F16 | P2 | **Players → maç → Games.** Oyuncu listesinde (Today görünümü; satırın altındaki maç bilgisi "@ POR · Q2 2:03") maça basınca Games sekmesinde o maç açılsın (o günün maçları, seçili maç açık). Oyuncu kartının kendisi isme basınca açılmaya devam eder (G5: tek dokunma hedefi — maç bilgisi ayrı bir hedef olacaksa ayrıştırılmalı). | açık | — | — |
| F9 | P2 | **Oyuncunun draft geçmişi.** **Serhat seçti (31 Eki): A** — fiyata basınca altında küçük kutu, her sezon bir satır (yıl, takım, $). Oyuncu kartında DRAFT kutusundaki fiyata (ör. "$18") basınca o oyuncunun ligdeki draft geçmişi açılsın: her sezon hangi takım kaç $'a aldı (2026, 2025, 2024…), belki küçük fiyat çizgisi. Veri: lig draft geçmişi (proje dokümanı `04_DRAFT_GECMISI`, `2026_Draft_Tablosu.xlsx`) → repoya `data/league/draft_history.json` olarak alınmalı; isim eşleştirmesi (B. Portis gibi) kontrol edilecek. Draft edilmemiş sezon "—". | açık | draft geçmişi verisi | — |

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
