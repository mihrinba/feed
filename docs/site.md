# Lig sitesi

Tek HTML dosyası (`site/template.html`), veri içine gömülü (`site/build.py` → `site/out/index.html` + `data.json`).
Sunucu yok; canlı kısım ziyaretçinin tarayıcısında ESPN'den çekilir.

## Ekranlar
Üst bar: logo + takım seçimi · ikonlar (koyu tema, ısı renkleri, açıklama, veri durumu). 6 sekme: telefonda (≤699 px) altta
sabit menü, tablette (700–1079 px) üst kartın içinde, geniş ekranda (≥1080 px) üstte sezon / hafta kutusuyla yan yana.
iPad dikeyde içerik %14 büyütülür (`zoom`). Bir hafta, ilk maçı oynanana kadar League/Haram'a girmez.

- **My team** — takım sayfası (aşağıda), seçili takım için.
- **Matchups** — 7 eşleşme; açılan eşleşme kendi kartında. Ortadaki skor = kategori karşılaştırması (çubuk: farkın
  normal bir haftaya göre büyüklüğü), takım adına basınca o takımın oyuncu tablosu (This week | Today). Görünüm değişince
  turuncu çizgi kayar. Gelecek haftalar (schedule.json) sıfırlar + maç sayılarıyla açılır.
- **Games** — seçili günün NBA maçları (ESPN, tarayıcıda). You / Opp etiketleri oyuncunun oynadığı takımın altında.
  Maça basınca box score: starter'lar normal, bench soluk; senin oyuncun lacivert şerit + zemin, rakibininki gri şerit + zemin.
  Maç başlamadan sadece senin ve rakibinin oyuncuları listelenir.
- **League** — Standings | Team stats | Moves (geniş ekranda "Transactions").
  - *Standings:* Yahoo gibi W-L-T (kazanılan kategori), GB, bu haftanın W–L sütunu; Completed | Incl. W2 anahtarı,
    Haram aç/kapa. Geniş ekranda sezon kategori puanları da.
  - *Team stats:* ‹ Week N › (ortaya basınca hafta listesi) | Season | Points.
  - *Moves:* tarih-saat başlıklı zaman akışı; takım · + alınan · − bırakılan · $.
  Satıra basınca takım sayfası açılır.
- **Haram** — seçili takımın herkese karşı sonucu (grid), kategori başına geçtiği takım sayısı, lig haram sırası.
  Tablet dikeyde telefon düzeni kullanılır.
- **Players** — maç başı istatistik, All / Mine / FA, arama; oyuncuya basınca oyuncu kartı.

**Takım sayfası** (Standings / Team stats / Moves satırından tam ekran, Back ve Android geri tuşu kapatır):
sıra + W-L-T + hangi haftaların sayıldığı + lidere fark, bu haftanın skoru; kategori sırası (sezon toplamları, 1 = en iyi);
gelecek haftanın kadrosu (slot, foto, gelecek hafta maç sayısı, maç başı sıra); FAAB kalan + bu haftaki ekleme hakkı, son
waiver hareketleri. Geniş ekranda iki sütun (solda özet, sağda kadro).

**Oyuncu kartı** (alttan açılır; aşağı çekince kapanır): kulüp rengi bant (sahibi, sakatlık, sıra, ESPN fotoğrafı),
bu hafta / gelecek hafta maç sayısı, draft ya da waiver $, sezon ortalamaları, son 5 maç (ilk satır sıradaki maç).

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
- Yeşil = iyi/kazandı, kırmızı = kötü/kaybetti. Lacivert = senin (satır şeridi, etiket). Turuncu = seçili (sekme alt çizgisi) ve vurgu.
- Anahtarlar tek tip: tam genişlikte iki/üç parçalı düğme (`.pseg` görünümü); aç/kapa için anahtar (`.tgl`).
- Satırlarda isim, sayılar ve konum aynı satırda; ikinci satır (takım · GP) ismin altında.
- Telefonda (390×~750) ana listeler kaydırmasız sığmalı; açık eşleşmenin oyuncu tablosu Total satırıyla birlikte.
- Koyu tema renkleri `:root[data-theme="dark"]` altında.

## Hafta Röntgeni
`site/rontgen/facts.py --week N` (hesap, JSON) → Claude içerik seçer → `site/rontgen/render.py content.json out.png` (1080 px resim).
