# Lig sitesi

Tek HTML dosyası (`site/template.html`), veri içine gömülü (`site/build.py` → `site/out/index.html` + `data.json`).
Sunucu yok; canlı kısım ziyaretçinin tarayıcısında ESPN'den çekilir.

## Ekranlar
Üst bar: logo + takım seçimi · ikonlar (yenile, koyu tema, ısı renkleri, "How to read this page", veri durumu; telefonda dişli → Settings).
6 sekme: **My team · Matchups · NBA · League · Haram · Players**. Telefonda (≤699 px) altta sabit menü, tablette üst kartın içinde,
geniş ekranda (≥1080 px) solda menü. Bir hafta, ilk maçı oynanana kadar League/Haram'a girmez. Her sekmenin kısa yardımı
şablondaki `HELP` (sekme / League bölümü başına; Claude's take ve etiketler `TAKEH`): ekran değişince o da güncellenir.

- **My team** — takım sayfası (aşağıda), seçili takım için.
- **Matchups** — 7 eşleşme; açılan eşleşme kendi kartında. Ortadaki skor = kategori karşılaştırması, takım adına basınca o takımın
  oyuncu tablosu (This week | Today). Gelecek haftalar (schedule.json) sıfırlar + maç sayılarıyla açılır.
- **NBA** — *Games:* seçili günün NBA maçları (ESPN, tarayıcıda); YOU / OPP etiketleri. Maça basınca box score (senin oyuncun lacivert,
  rakibininki gri), altında o maçın oyuncularına Claude yorumları (3 açık, gerisi "N more"). *Standings:* NBA sıralaması.
- **League** — Standings · Team stats · Transactions · Budgets (telefonda Transactions "Moves").
  - *Standings:* Yahoo gibi W–L–T (kategori), GB (lidere puan farkı), ▲▼ geçen haftaya göre, bu haftanın W–L'i (geniş ekranda altında
    "vs RAK"), geniş ekranda gelecek haftanın rakibi (W(sonraki), 3 harf), Haram sütunu; Completed | Incl. W# anahtarı; playoff çizgisi.
    Geniş ekranda Team stats ile aynı görünüm (F42, R51).
  - *Team stats:* ‹ Week N › (ortaya basınca hafta listesi) | Season | Points; ısı renkleri.
  - *Transactions:* tarih başlıklı defter: takım · IN / OUT · $ · kaybeden teklifler (Bids); IL hareketleri ayrı satır.
  - *Budgets:* takım başına kalan FAAB, çubuk, sezon hareketi, bu haftaki ekleme hakkı; Standings sırasıyla.
  Satıra basınca takım sayfası açılır.
- **Haram** — seçili takımın herkese karşı sonucu (grid), kategori başına geçtiği takım sayısı, lig haram sırası.
- **Players** — *Stats:* Season / Last 2 weeks / Last week / Today; *Show:* All / Mine / FA, arama; maç başı 9-cat, sıra ve v (ortalama z);
  isim altında sakatlık, Claude etiketi (kısa: `LOCK T50`, `150+`), GP. Altında sezonda hiç oynamamış sakatlar listesi.

**Takım sayfası** (My team ya da League satırından; Back ve Android geri tuşu kapatır): sıra + W-L-T + lidere fark; hafta kartları
(oynanan haftalar skor ve rakiple, bu hafta çerçeveli, gelecek haftalar kesikli; basınca o eşleşme); Category rank (sezon toplamları);
Roster (Season ya da gün gün ‹ Today ›) ve **News** düğmesi: takımın oyuncularının haber başlıkları ve Claude yorumları, en yenisi üstte,
son bakıştan sonra gelenler "new" (cihaz başına); FAAB kalan + bu haftaki ekleme hakkı; waiver hareketleri. Geniş ekranda iki sütun.

**Oyuncu kartı** (alttan açılır; aşağı çekince kapanır; ‹ › önceki / sonraki oyuncu): kulüp rengi bant (ad, NBA takımı · pozisyon,
maç başı sıra, sahibi, sakatlık, ESPN fotoğrafı); kutular: This week GP, Next week maç, Waiver / Draft $ ya da ESPN % rostered, ⇄ Compare;
**Claude's take**; News (son haber başlıkları, tarayıcı ESPN'den tazeler); Ownership (katlanır); Averages (Season / Last 7 / Last 14 days,
sıra ve v) + **More seasons** (geçen ve eski sezonlar, her biri o sezonki sırasıyla, K52); Games (sıradaki maç + son 2, "All N games").

**Claude's take** (F22; içerik `docs/claude_yorum.md`): etiket rozeti (`LOCK · Top 50 · season`, varsa `· upside 50`; Below 150 → `BELOW 150`, etiketsiz; Below 150 Radar / Fade gri, K76);
"N games since the newest take"; her yorumun üstünde dayanak satırı (build.py veriden yazar: maç satırı, sakatlık, haftalık tarama,
haber başlığı kaynağı ve zamanıyla, ör. `RotoWire · Nov 3 ↗`; takım notu); altında `CLAUDE · <tarih, saat> · <önce> · after BKN @ NYK ·
rules vN` ve güncel kural sürümüyle yazılmışsa **NEW**. Kadrodaki oyuncunun yorumu yoksa "No take yet" (K60). Şablon not (Quick note)
sitede gösterilmez.

## Hesaplar
- **Haram** = alınan puan − hak edilen puan. Hak edilen: o haftanın toplamlarıyla rastgele bir rakibe karşı
  ortalama kategori puanı. `site/haram.py` (Python, biten haftalar) ve şablondaki `weekTable()` (JS, süren hafta) aynı hesabı yapar.
- **Süren hafta** = kilitli ilk 10'un ESPN box score'ları: hattın yazdığı günler + tarayıcının çektiği bugün
  (ve hattın henüz yazmadığı günler). Yahoo ile 1–2 fark olabilir (istatistik düzeltmeleri).
- **GP** Yahoo gibi: oyuncu sahaya çıktıysa maç oynanmış sayılır, süren maç kalan maça ayrıca eklenmez;
  ESPN'de `Out` olan oyuncunun kalan maçları sayılmaz.
- **Oyun günü** Amsterdam 13:00'te döner (K26, tek anahtar `nbaDay()`): o saate kadar "Today" dünkü maçlardır.

## Canlı veri (tarayıcı)
- `site.api.espn.com/.../scoreboard` ve `/summary?event=` — biten maçın özeti bir kez çekilir, önbellekte tutulur.
- Süren maç varken dakikada bir, sadece başlamamış maç varken 5 dakikada bir, hepsi bitince durur; sekme arka plandayken çekmez.

## Tasarım kuralları
Hepsi `docs/tasarim.md`'de (G genel, S ekran, R ölçülebilir → `qa/run.py`). Siteye dokunan her değişiklikten önce oku (CLAUDE.md).

## Hafta Röntgeni
`site/rontgen/facts.py --week N` (hesap, JSON) → Claude içerik seçer → `site/rontgen/render.py content.json out.png` (1080 px resim).
