# Site tasarım kuralları (gereksinimler)

Serhat'ın istekleri ve nedenleri. Siteye dokunan her değişiklik bunlara uymalı; çakışma varsa **önce** sorulur ve kural
burada güncellenir. `R` kimlikli kurallar `qa/run.py` ile her değişiklikte otomatik denetlenir; `G` kurallarına Claude
görüntülerden bakar.

## Otomatik denetlenen (qa/run.py)
| Kimlik | Kural | Neden / vaka |
|---|---|---|
| R1 | Hiçbir ekranda yatay taşma yok. | Telefonda sağa kayan sayfa. |
| R2 | Düğme, sekme ve sütun başlığı yazısı kesilmez (… ile kısaltma hariç). | "Per game stats" / arama kutusu kesikti. |
| R3 | 6 sekmelik menü her ekranda görünür (takım sayfası ve oyuncu kartı hariç). | iPad'de My team / League / Players'ta menü kayboldu. |
| R4 | Telefonda tablo satırlarında isim, sayılar (ve konum / sıra) aynı satırda hizalı; ikinci satır ismin altında. Players hariç (S11: sayılar alt satırda). | Matchups, Games, Standings. |
| R5 | Telefonda Standings, Team stats ve açık eşleşmenin oyuncu tablosu (Total dahil) kaydırmadan sığar. | "liste sığmıyor". |
| R6 | Telefonda sekme ve anahtar düğmeleri en az 30 px yüksek. | Dokunma hedefi. |
| R7 | Yenileyince düzen değişmez (Haram). | Haram yenilemede boy değiştiriyordu (dvh → svh). |
| R8 | Sekme değişince üst menü yerinde kalır. | "standings moves arası top bar oynak". |
| R9 | Aynı cihazda bütün anahtarlar aynı boyda (±3 px). | Anahtarlar tek tip. |
| R10 | Hiçbir ekranda JavaScript hatası yok. | "takımlar açılmıyor". |
| R11 | Geniş ekranda (≥1080) Matchups: soldaki maç listesi ile sağdaki panel aynı hizada biter. | Alt çizgiler hizalı (iPad düzeltmesi bozmuştu). |
| R13 | Bir listede seçilen öğe büyümez / küçülmez (geniş Games listesi). | "games'e tıklayınca seçilen büyüyor". |
| R14 | Tablolarda hayalet sütun yok (satırın son hücresi tablonun sağ kenarına kadar gider). | Games box score sağında boşluk; takım sayfasında Rank ortaya kaydı. |
| R15 | Moves: açılan kaybeden teklif listesi kesilmez (hepsi görünür, gerekirse alt satıra geçer). | "outbidler sığmıyor". |
| R16 | Haram "vs each team": bütün satırlar aynı boyda, rakibinin satırı da (vurgu boy değiştirmez). | iPad'de Roosters satırı ızgarayı bozdu. |
| R12 | Standings (≥700, tablo karttan darsa): hafta anahtarı tablonun sol kenarında, Haram anahtarı tablonun sağ kenarında. | "en solda olması saçma". |

## Görsel (Claude görüntülere bakar)
| Kimlik | Kural |
|---|---|
| G1 | Renkler: yeşil = iyi / kazandı, kırmızı = kötü / kaybetti (istisna: Matchups kategori kazananı takım renginde, S8), lacivert = sen, turuncu = seçili ve vurgu. Siyah / gri farkı bir anlam taşır (ör. sıfır, yedek), değere göre rastgele değil. |
| G2 | Zıplama yok: hafta / sekme / görünüm değişince kutular aynı yerde, aynı boyda. Masaüstünde kaydırma çubuğunun yeri hep ayrılı (uzun / kısa sayfa arasında geçişte yana kayma yok). |
| G3 | Boşa yer yok, gereksiz yazı yok (başlık zaten belliyse tekrar yazılmaz). "Excel" görünümü yok: az çizgi, bant, hava. |
| G4 | Simetri ve hizalama: iki taraflı ekranlarda sol ve sağ aynı ölçüde; sütunlar ve alt çizgiler hizalı. |
| G5 | Tek dokunma hedefi: aynı satırda iki ayrı tıklanabilir şey olmaz (oyuncu adı ya da satır, ikisi birden değil). |
| G6 | Anahtarlar tek tip: tam genişlikte iki/üç parçalı düğme; aç/kapa için anahtar. |
| G7 | Açılan şey (eşleşme, maç) kendi kartında; iç içe hiyerarşi görüntüsü yok. |
| G8 | Telefonda isimler kısa (soyadı ya da baş harf); masaüstünde yer varsa uzun. |
| G9 | Games box score: starter'lar normal, bench soluk; senin ve rakibinin oyuncuları her zaman işaretli (şerit, zemin, kalın). |
| G10 | Etiketler neyi saydığını söyler ("incl. W2 (live)", "season totals", "thru W1") ama **bir ekranda bir kez**: bağlam başlığın altında yazılır, alt bölümlerde tekrar edilmez. |
| G11 | Telefonda ve masaüstünde aynı bilgi; düzen cihaza göre değişebilir (masaüstünde iki sütun, açılır pencere). |
| G13 | Seçim boyut değiştirmez: seçili sekme, maç, satır sadece renk / çizgi ile ayrılır. |
| G14 | Bir satırda isim ile sayılar aynı görsel ağırlıkta: geniş ekran tablolarında sayılar da Inter (Oswald'ın ince kalınlığı yok, daha kalın görünür); sadece senin / rakibinin satırı kalın. |
| G15 | Kategori sütun başlıkları her tabloda aynı: ince açık bant (üst ve alt çizgi), küçük kalın soluk büyük harf etiketler (takım sayfası Roster, Players, Matchups takım tablosu, Games box score). Sıralanan sütun turuncu. |
| G12 | Site herkese eşit: `advisor/` ve `strategy.json` okunmaz; tavsiye, strateji siteye girmez. |

## Ekran ekran istekler (Serhat'ın söyledikleri; değiştirmeden önce sorulur)
| Kimlik | Ekran | Kural |
|---|---|---|
| S1 | Standings | Yahoo gibi: #, Team, W-L-T, GB, bu haftanın W–L sütunu (beraberlik yazılmaz), isteğe bağlı Haram. Kategori puanları burada **yok** (Team stats → Points). Geniş ekranda tablo en çok 880 px, ortada, kart da tablo kadar (kart kenarı = tablo sınırı); kontroller tabloyla hizalı (R12). Telefonda satır yüksekliği aynı, yazılar küçük; W2 ve Haram ikincil (daha küçük, daha soluk). |
| S2 | Standings | Completed \| Incl. W2 anahtarı + Haram aç/kapa anahtarı (onay kutusu değil). |
| S3 | League | Standings / Team stats / Moves satırına basınca takım sayfası açılır. Ayrı Teams sekmesi yok. |
| S4 | Team stats | ‹ Week N › \| Season \| Points, tam genişlik anahtar (her ekranda Points dahil); ortaya basınca hafta listesi; Season'dayken hafta okları silik ama yerinde. Geniş ekranda 14 satır ekrana sığar. |
| S5 | Moves | Zaman akışı: tarih-saat başlığı bir kez; satır: takım · + alınan · − bırakılan · $ (tek satır, sığmazsa isim kısalır), hizalı sütunlar; kaybeden teklifler: geniş ekranda kendi sütununda tek satır (sığmazsa alt satıra geçer, kesilmez), iPad dikeyde satırın altında hep açık, küçük hap etiketler (takım kısaltması + $); geniş ekranda sıkı, tablo gibi (dar sabit sütunlar, satırlar arası ince çizgi, en çok 900 px, kart da o kadar, ortada), telefonda satır sonunda sayı rozeti, basınca satırın altında açılır (zaman çizgisindeki nokta ilk satırda kalır, kaymaz) ve hepsi görünür (sığmazsa alt satıra geçer, kesilmez; kapalı satır boyları eşit); kendi takımını vurgulama yok; oyuncu adı oyuncu kartını açar. |
| S6 | Takım sayfası | Başlık oyuncu kartı gibi renkli bant: her fantezi takımının uydurma sabit bir rengi var (`TCOLS`); bantta etiket yok; büyük harf tam takım adı, altında bağlam bir kez ("Season · incl. W2 (live)"), sağda isimle aynı satırda, ortası hizalı büyük sıra (#3; "In the standings", "of 14" yazısı yok). Bandın altında tek sırada ortalı üç blok, aralarında ince çizgi: Record (W-L-T) · ortada geniş "Matchups" (etiket, kutucuklar ve alt yazı "2-0 W-L" yandaki blokların etiket / sayı / alt yazı satırlarıyla aynı hizada, kutucuklar ortalı) (bütün haftalar yan yana W/L/T kutucuk + hafta no, bu hafta en sağda çerçeveli; basınca o haftanın o eşleşmesi Matchups'ta açılır; üstüne gelince "Week 2 (live) · 5–4 vs Roosters · leading"; çok hafta olunca yana kayar) · This week (skor + rakip). Behind / Leader burada yok (Standings'te). Kategori sırası (season totals) kadronun üstünde, çubuk grafik: uzun = iyi; üst üçte bir yeşil, alt üçte bir kırmızı (14 takımda 1–5 / 10–14; uçtaki ikişer koyu, diğerleri açık), kırmızıda çubuğun zemini de kırmızımsı (kısa çubuk da kırmızı okunur). Kart başlıkları (Category rank, Roster) koyu ve büyük harf, bağlam sağda soluk. Kadro = gelecek haftanın lineup'ı: slot, foto, isim, pozisyon · NBA takımı, maç başı sıra (#3) ismin hemen yanında küçük, sezonda oynadığı maç ("3 GP") alt satırda pozisyon · takımın yanında; ayrı sağ sütun yok (gelecek haftanın maç sayısı burada **yok**); "Week N roster" başlığı yok; kadro kartının başlığı Category rank gibi: "ROSTER  season per game"; altında kategori adları ince bir bantta, sayı sütunlarıyla hizalı ("Player" ve "Rank · GP" başlığı yok); oyuncunun sezon maç başı istatistikleri telefonda ismin altında ikinci satırda satırın sol kenarından başlayarak (Yahoo gibi), geniş ekranda aynı satırda (başlıklar bir kez). Bölüm başlıkları (Starters/Bench/IL) yok, kalın çizgi ayırır. FAAB kalan + haftalık ekleme hakkı solda, son 3 waiver hareketi sağda ("Show all"). |
| S7 | Takım sayfası | Telefonda tam ekran, sol üstte Back, Android geri tuşu kapatır. Geniş ekranda açılır pencere (dışına tıklayınca kapanır); iki sütun: solda dar özet, sağda geniş kadro (kadro daha çok yer kaplar). My team sekmesi kendi takımının sayfası. |
| S8 | Matchups | Açılan eşleşme kendi kartında (G7). Kategori görünümü takım tablolarıyla aynı ağırlıkta (büyük sayılar). Çubuk: farkın normal bir haftaya göre büyüklüğü (hafta başında küçük fark = kısa çubuk), önde olan takımın renginde. Takım renkleri (`TCOLS`) yeşil, kırmızı, turuncu olamaz (kazanma / kaybetme / seçim renkleriyle karışmasın); sadece takımı tanıtır: isim yanında küçük kare ve çubuk; Kategori görünümünde kazanan sayı **kazanan takımın renginde** (geniş ekranda o renkte hafif zemin), kaybeden gri; Serhat'ın isteği, G1'in Matchups istisnası. Koyu temada takım rengi açılarak yazılır (okunur). Takım tablosu: This week \| Today anahtarı, telefonda soyadı, iPad dikeyde büyük isim (16 px) ve sayılar (17 px), GP ismin sağında, Total satırı tek parça bant. Görünüm değişince turuncu çizgi kayar (kısa animasyon, hareketi azalt açıksa yok). Waiver moves satırı yok. |
| S9 | Games | You / Opp etiketleri oynadığı NBA takımının altında; sayılar **o haftanın kilitli kadrosuna** göre (bu hafta bırakılan oyuncu hâlâ senin, kutuda takımın yanında küçük "drop"; bu hafta alınan sayılmaz, kutuda takımın yanında küçük "W3"). iPad dikeyde maç listesinde NBA takımlarının tam adı. Maç başlamadan seçili takım görünümü yok; sadece senin ve rakibinin oyuncuları listelenir. Box score G9; başlıkta "Player" yazmaz (belli); oyuncunun altındaki küçük satır: starter'da o günkü pozisyon, bench'te Yahoo uygunluğu (F/C) · fantezi takımı (· W3 / · drop). |
| S10 | Oyuncu kartı | Kulüp rengi bant, sahibi etiketi, sakatlık tam kelime, büyük sıra, foto (yoksa kafa silueti; ön yükleme). Bu hafta / gelecek hafta maç sayısı, draft ya da waiver $ ve tarihi. Season averages + son 5 maç (ilk satır sıradaki maç, çizgili); tablolar aynı sütun düzeni; tarih metni sayılarla aynı hizada. Telefonda aşağı çekince kapanır. |
| S11 | Players | Telefonda iki satırlık üst bar (başlık + All/Mine/FA, altında tam genişlik arama); oyuncu satırı takım sayfası gibi iki satır: üstte sıra · foto · isim, altında küçük pozisyon · NBA takımı · fantezi takımı (FA) · GP; istatistikler alt satırda fotonun hizasından başlar (sıra sütununun altı boş), kategori bandıyla hizalı; satır sıkı (~66 px) (geniş ekranda tek satır); ismin solunda küçük yuvarlak foto (ESPN'den anlık, repoya kaydedilmez; yoksa kafa silueti), takım sayfasıyla aynı. |
| S12 | Haram | Tablet dikeyde telefon düzeni, ama yer kullanılır: büyük kareler (genişliği dolduran ızgara), takım adları 15 px; isim boyu görünen tabloya göre ölçülür (gizli tablo ve iPad büyütmesi ölçüyü bozmaz). Satırlar eşit (R16). Geniş ekranda üç kart ekran boyunda. |
| S14 | Üst menü (≥1080) | Ana sekmeler hep aynı yerde (R8). Barın sağ yarısı sekmeye göre değişir: Matchups / Haram hafta kutusu, Games gün kutusu, League alt sekmeleri (Standings \| Team stats \| Transactions + küçük "thru W2"), Players filtreleri (All / My / Free agents) + arama. Bu alt menüler sayfada ayrıca tekrar edilmez. Telefonda ve iPad dikeyde sekmeler altta (S15). |
| S15 | Alt menü | Telefonda ve iPad dikeyde (≤1079) 6 sekme ekranın altında, ikonlu; üstte sekme kartı yok (Games / Matchups gün-hafta kutusu üstte kalır). |
| S16 | Hafta / gün kutusu | iPad dikeyde başlık ve etiket yan yana ("Tue 27 Oct  LAST NIGHT", "Week 2  LIVE"), üst üste sıkışmaz; telefonda etiket başlığın altında. |
| S17 | Üst bar | Sağda yenile düğmesi (kurulu uygulamada çekip yenileme yok): sayfayı önbelleği atlayarak yeniden yükler. Dev etiketi lig adının yanında (düğmelerin üstüne binmez). |
| S13 | Genel | Koyu tema ve tüm cihazlar (Android, iPhone, iPad dikey/yatay, masaüstü) her değişiklikte denetlenir. iPad dikeyde içerik %14 büyük. PWA simgesi: canlı turuncu top, dev **yeşil top + turuncu DEV etiketi** (fark simgenin ortasında: Android simgenin kenarlarını kırpar); dev'in tema rengi yeşil, adı "Mihri DEV". Canlı ve dev ayrı uygulama: manifestte açık `scope` / `start_url` (`/mihrinba/`, `/mihrinba-dev/`) ve ayrı `id`; biri kuruluyken öbürü de kurulabilir. |

## Kararsız kalınca
3–5 seçenek, görüntü olarak; Serhat seçer.
