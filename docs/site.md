# Lig sitesi

Tek HTML dosyası (`site/template.html`), veri içine gömülü (`site/build.py` → `site/out/index.html` + `data.json`).
Sunucu yok; canlı kısım ziyaretçinin tarayıcısında ESPN'den çekilir.

## Ekranlar
Üst bar: logo + takım seçimi · ikonlar (koyu tema, ısı renkleri, açıklama, veri durumu). Sekmeler masaüstünde üstte,
telefonda altta; telefonda sayfa içeriği sağa/sola kaydırılınca sekme değişir, hafta kutusu kaydırılınca hafta değişir.
Bir hafta, ilk maçı oynanana kadar Standings/Haram/Team Stats'a girmez (0–0 hafta herkese 4,5 vermesin).

- **My Team** (takım seçiliyse açılış) — bu haftanın skoru, kategori başına şu an / tahmini final / kazanma şansı
  (kalan maç × oyuncunun maç başı ortalaması; belirsizlik = biten haftalardaki takım toplamlarının dağılımı),
  sezon özeti (sıra, puan, W–L–T, haram, hafta sonuçları), gelecek haftanın rakibi ve maç sayısı, kadro
  (kalan maç, sezon değeri, draft fiyatı).
- **Matchups** — 7 eşleşme; masaüstünde kategori kutuları + iki kadro tablosu. Week 2'den sonraki haftalar
  (schedule.json) önizleme: maç sayıları ve şimdiki kadrolar.
- **Standings** — toplam puan, önceki haftalar, son hafta, sezon haramı; ▲▼ son haftadaki sıra değişimi.
- **Team Stats** — Week / Season / Points; her kategoride ilk 3 yeşil, son 3 kırmızı.
- **Haram** — seçili takımın herkese karşı sonucu (grid), kategori başına geçtiği takım sayısı, ligin haram sıralaması.
- **Players** — sezon toplamı / maç başı, istatistik / z-score (en iyi 168 NBA oyuncusu havuzu), arama, ilk 50.
- **Draft & Waiver** — en iyi draft kelepirleri, en büyük hayal kırıklıkları, en iyi waiver alımları
  (waiver değeri sadece alındıktan sonraki performanstan).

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
