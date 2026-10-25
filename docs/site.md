# Lig sitesi

Tek HTML dosyası (`site/template.html`), veri içine gömülü (`site/build.py` → `site/out/index.html` + `data.json`).
Sunucu yok; canlı kısım ziyaretçinin tarayıcısında ESPN'den çekilir.

## Ekranlar
Üst bar: takım seçimi · **Week | Season** · ayarlar (koyu tema, League Stats renkleri, açıklama, veri durumu).

**Week** (‹ Week N › ile hafta seçilir)
- **Matchups** — 7 eşleşme. Dokununca kategori karşılaştırması; takım adına dokununca oyuncular
  (*Matchup Totals* = hafta, *Today's Stats* = bugün, canlı). `21/30 GP +2 live`: biten / toplam maç, +şu an süren.
- **Week Stats** — 14 takımın hafta toplamları; başlığa dokununca sıralanır; sütun başına iyi→kötü renk.
- **Haram** — seçili takımın o haftaki toplamlarıyla diğer 13 takımın her birine karşı sonucu (grid),
  kategori başına kaç takımı geçtiği (çubuklar), ortalama skoru (berabere yarım, toplam 9).

**Season**
- **Standings** — toplam puan (süren hafta "şu an bitseydi" diye dahil), son hafta puanı, sezon haramı,
  sıra yanında ▲▼ (son haftayla değişim; 1. hafta alfabetik başlangıca göre).
- **Team Stats** — sezon toplamları (FG/FT isabet ve denemelerin toplamından).

## Hesaplar
- **Haram** = alınan puan − hak edilen puan. Hak edilen: o haftanın toplamlarıyla rastgele bir rakibe karşı
  ortalama kategori puanı. `site/haram.py` (Python, biten haftalar) ve şablondaki `weekTable()` (JS, süren hafta) aynı hesabı yapar.
- **Süren hafta** = kilitli ilk 10'un ESPN box score'ları: hattın yazdığı günler + tarayıcının çektiği bugün
  (ve hattın henüz yazmadığı günler). Yahoo ile 1–2 fark olabilir (istatistik düzeltmeleri).
- **GP** Yahoo gibi: oyuncu sahaya çıktıysa maç oynanmış sayılır, süren maç kalan maça ayrıca eklenmez;
  ESPN'de `Out` olan oyuncunun kalan maçları sayılmaz.
- **Oyun günü** New York saatiyle 10:00'da (Amsterdam ~16:00) döner; dünkü maçlar sabah boyunca "Today" kalır.

## Canlı veri (tarayıcı)
- `site.api.espn.com/.../scoreboard` ve `/summary?event=` — biten maçın özeti bir kez çekilir, önbellekte tutulur.
- Süren maç varken dakikada bir, sadece başlamamış maç varken 5 dakikada bir, hepsi bitince durur; sekme arka plandayken çekmez.

## Tasarım kuralları (tutarlılık)
- İsimler Inter 700; sayılar Oswald (önemli sayı 600); sütun başlıkları küçük büyük harf, gri.
- Yeşil = iyi/kazandı, kırmızı = kötü/kaybetti. Turuncu = seçili (sekme alt çizgisi, kendi satırın).
- Telefonda (390×~750) her ekran kaydırmasız sığmalı; açık eşleşmenin oyuncu tablosu kapatma düğmesiyle birlikte.
- Koyu tema renkleri `:root[data-theme="dark"]` altında.

## Hafta Röntgeni
`site/rontgen/facts.py --week N` (hesap, JSON) → Claude içerik seçer → `site/rontgen/render.py content.json out.png` (1080 px resim).
