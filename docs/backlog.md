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
| F3 | P2 | **Maç canlıyken Today kendiliğinden açılsın.** Eşleşmede (Matchups) o gece sahada oyuncu varken açılış görünümü Week total değil Today olsun; maçlar bitince / ertesi gün yine Week total. Kişi elle Week total'e geçerse o gece öyle kalır. (Players'taki Season \| Today için de aynı mı? — Serhat'a sorulacak.) | açık | — | — |
| F5 | P2 | **My team / takım sayfası: Season \| Today anahtarı.** Kadro tablosunun başlığında ("ROSTER · season per game" yerine) bir anahtar: Season = bugünkü sezon ortalamaları, Today = o gecenin istatistikleri (Players'taki Today gibi: maç satırı, dakika, tam sayılar; oynamayanlar silik, maçı başlamamışsa saati). Takım sayfasında (başka takımlar) da aynı anahtar. F3 ile birlikte düşünülebilir (maç canlıysa Today açılsın mı?). | açık | F3 ile ilişkili | — |
| F6 | P2 | **Takım sayfası: gelecek haftanın rakibi.** Üstteki bantta (Record · Matchups · This week yanında) "Next week vs Y. Bloods" gibi; rakibe basınca o eşleşme açılır. Veri hazır: bütün sezonun fikstürü `schedule.json`'da (W3–W18, 30 Eki). Belki rakibin kaydı / sırası da küçük yazıyla. Dar ekranda sığması kontrol edilecek. | açık | — | — |
| F8 | P2 | **Oyuncu kartında sağa / sola kaydırma: listedeki sonraki / önceki oyuncu.** Bir listeden (Players, takım kadrosu, Matchups / Games box score, Compare…) açılan kartta parmakla sola kaydırınca listedeki bir sonraki oyuncu, sağa kaydırınca bir öncekisi açılır; sıra listenin o anki sırası (sıralama / filtre / arama dahil). Geniş ekranda klavye ← / → ve kartın kenarında küçük ‹ › okları. Dikkat: kart içindeki yatay kaydırılan tablolar (maç günlüğü) ve sekme kaydırmasıyla (sayfa arası swipe) çakışmamalı; aşağı çekip kapatma da korunur. | açık | — | — |
| F10 | P2 | **Oyuncu kartı: canlı maç vurgusu.** Oyuncunun o an maçı varsa kartın üstünde (THIS WEEK kutularının üstünde ya da maç günlüğünün başında) belirgin bir canlı satır: "LIVE · ORL 88–92 TOR · Q3 4:12", yanında oyuncunun o geceki istatistikleri (dakika, PTS/REB/AST, FG/FT made/att), canlı veriyle güncellenen; küçük yeşil nokta. Maç günlüğündeki o günün satırı da (bugün "—" görünüyor) canlı değerlerle dolsun ve hafif vurgulansın. Maç başlamadıysa saat ("tonight 01:00"), bittiyse "Final". Veri: tarayıcının zaten çektiği ESPN scoreboard / box score. | açık | K13 ile aynı canlı veri yolu | — |
| F11 | P3 | **Games sekmesi → "NBA" sekmesi; içine NBA puan durumu.** Sekme adı "NBA" olsun, içinde iki görünüm: Games (bugünkü maçlar, şimdiki ekran) \| Standings (Doğu / Batı konferans sıralaması: W-L, %, GB, son 10, seri; belki play-in çizgisi). Takıma basınca o takımın maçları / bizim ligde o takımdan kimler var. Veri: ESPN standings (tarayıcıdan ya da hatta günde bir). Sekme çubuğuna yeni sekme eklenmiyor (yer yok), Games'in yerine geçiyor; ilk açılış Games. Lig puan durumu (League → Standings) ile karışmaması için başlık net olmalı. | açık | — | — |
| F12 | P3 | **Alt sekme çubuğu: ikonlar daha büyük.** Telefonda alttaki sekme ikonları küçük; büyütülmüş hali denensin (ör. ikon ~22 → 26–28 px, etiket aynı ya da biraz küçük, çubuk yüksekliği gerekirse birkaç px artar). Önce telefon ve iPad'de önce/sonra görüntüsüyle karar; seçilen sekmenin vurgusu ve güvenli alan (iPhone alt çizgisi) korunacak. Sekme adları değişirse (F11 "NBA") birlikte bakılır. | açık | F11 ile birlikte bakılabilir | — |
| F13 | P2 | **Herkesin kalan waiver bütçesi (FAAB) tek yerde.** 14 takım, kalan $ (100'den harcanan düşülür), harcanan, bu hafta kalan ekleme hakkı (3'ten); kalan $'a göre sıralı, küçük çubuk. Yer: League menüsünde "Budgets" ya da Moves'un üstünde özet şerit (karar verilecek). Veri: transactions.json'daki kazanan teklifler; FAAB'ı bilinmeyen hamleler (K7, ör. Brooks) "?" ile işaretlenir, toplam "en az" diye gösterilir. Yahoo'nun gösterdiği kalan bütçeyle bir kez karşılaştırılmalı (ekran görüntüsü). | açık | K7 (eksik FAAB verisi) | — |
| F9 | P2 | **Oyuncunun draft geçmişi.** Oyuncu kartında DRAFT kutusundaki fiyata (ör. "$18") basınca o oyuncunun ligdeki draft geçmişi açılsın: her sezon hangi takım kaç $'a aldı (2026, 2025, 2024…), belki küçük fiyat çizgisi. Veri: lig draft geçmişi (proje dokümanı `04_DRAFT_GECMISI`, `2026_Draft_Tablosu.xlsx`) → repoya `data/league/draft_history.json` olarak alınmalı; isim eşleştirmesi (B. Portis gibi) kontrol edilecek. Draft edilmemiş sezon "—". | açık | draft geçmişi verisi | — |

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
| K7 | P3 | Veri: Hayes'in kaybeden teklifleri (outbids) veride yok; Wonderkid'in Dillon Brooks alımının FAAB'ı ve tarihi bilinmiyor (30 Eki, Kuzma bırakıldı). GTD'nin 13 oyuncusu doğru çıktı (Beal IL'de). | açık | Yahoo Transactions ekran görüntüsü | — |
| K9 | P2 | **Telefonda canlı takip (Matchups / Games box score): FG ve FT'de deneme sayısı yok** (sadece yüzde) → oyuncunun gecesi tam anlaşılmıyor (.500 = 1/2 mi 6/12 mi). Eklersek sığmıyor; tasarım çözümü gerekiyor (ör. yüzdenin altında küçük 6/12, ya da sadece canlı maçta made/att). | açık | — | — |
| K11 | P3 | **Matchups kategori çubukları tutarsız ölçekleniyor.** Değerler doğru (kontrol: SRTKLR FG .474 = 99/209, TEKGERÇEK .511 = 134/262; PTS 276–348 de doğru). Ama çubuk FG% / FT%'de sabit ölçekle (.05 fark = dolu), sayılarda ise tam bir haftanın lig ortalamasına göre çiziliyor; hafta ortasında sayı farkları küçük, yüzde farkları büyük görünüyor (.037 FG farkı neredeyse dolu çubuk, 72 sayı farkı yarım). Öneri: hepsi aynı ölçüyle — farkın lig içindeki haftalık yayılıma (projeksiyonda kullanılan `weekSpread`) oranı, hafta ilerleyişine göre. | açık | — | — |
| K12 | P2 | **Gelecek hafta görünümü (Week 3) Underwood'a "1 EMPTY" diyor**, oysa Yahoo'da 10 başlangıç yeri dolu (30 Eki ekran görüntüsü). Kilitlenmemiş hafta güncel kadrodan (rosters.json) tahmin ediliyor; pozisyon uygunluğu ya da IL'den dönen Holmgren yüzünden bir yer boş sayılıyor olabilir. Bakılacak; Pazartesi kilitten sonra W3.json gerçek lineup'ı yazınca kendiliğinden düzelir. Ayrıca telefonda bu listede birleşik "EMPTY \| OUT" etiketi büyük görünüyor (geniş ekran düzeltmesi `wip-compare`'de; telefon için de kontrol). | açık | — | — |
| K13 | P1 | **Sakatlık / haber bilgisi gecikmeli.** Obi Toppin Cuma 15:51 ET'de (21:51 bizim saat) "out" ilan edildi, sitede yok. Sebep: sakatlıklar ve haberler sadece hatta çekiliyor — hat günde 5 kez, hepsi sabah / öğlen (06:10–07:30 ve 11:30); akşam maç öncesi hiç çalışmıyor. Çözüm (Actions dakikası harcamadan): canlı skorlar gibi **tarayıcı çeksin** — sayfa açılınca ve maç günü birkaç dakikada bir ESPN'in açık sakatlık listesi (`site.api.espn.com/.../nba/injuries`), oyuncu kartı açılınca o oyuncunun son haberleri. Önce tarayıcıdan erişimin (CORS) çalıştığı denenecek; çalışmazsa yedek: akşam maç öncesi (ör. 22:00 ve 00:00 bizim saat) iki kısa hat çalışması (~2 dk/gün). | açık | — | — |
| K14 | P2 | **Oyuncu kartı maç günlüğü: oynamadığı maçlar görünmüyor.** Banchero 23/10 MIN'den sonra sakat; takımının 23–30 Ekim arasındaki maçları günlükte hiç yok, 23/10'dan 30/10'a atlıyor (31 Eki ekran görüntüsü). İstenen: takımın bütün maçları listelensin, oynamadığı maçlar "—" çizgili satır olarak (30/10 TOR satırı gibi; tarih / rakip normal, değerler —). Kaynak: takım fikstürü (ESPN takım takvimi) ile oyuncunun maç günlüğünü birleştirmek; günlükte olmayan maç = DNP. İsteğe bağlı: satırın sonunda küçük "OUT" / "DNP" etiketi. | açık | — | — |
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
