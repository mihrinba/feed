# Lig sitesi

Tek HTML dosyası (`site/template.html`), veri içine gömülü (`site/build.py` → `site/out/index.html` + `data.json`).
Sunucu yok; canlı kısım ziyaretçinin tarayıcısında ESPN'den çekilir.

## Ekranlar
Üst bar: logo + takım seçimi · ikonlar (koyu tema, ısı renkleri, açıklama, veri durumu). Sekmeler masaüstünde üstte,
telefonda altta; telefonda sayfa içeriği sağa/sola kaydırılınca sekme değişir, hafta kutusu kaydırılınca hafta değişir.
Bir hafta, ilk maçı oynanana kadar League/Haram'a girmez (0–0 hafta herkese 4,5 vermesin).

Alt menü 5 sekme. Her sekmenin tepesinde aynı boyda (54px) bir kutu var: Matchups/League/Haram'da hafta kutusu,
Games'te gün kutusu, Players'ta araç çubuğu; sekme değiştirince sayfa zıplamaz.

- **Matchups** — 7 eşleşme; kadroda boş yer (N EMPTY) / sakat (N OUT) uyarısı; masaüstünde kategori kutuları + iki kadro tablosu.
  Gelecek haftalar (schedule.json) normal eşleşme ekranı olarak açılır (sıfırlar + maç sayıları).
- **Games** — seçili günün NBA maçları (‹ › ya da kaydırarak gün değişir, ESPN'den tarayıcıda çekilir); maça basınca
  sadece lig oyuncularının box skoru. Oyun günü 16:00 Amsterdam'da döner.
- **League** — Standings / Week N / Season / Points; hepsi tepedeki seçili haftaya göre (o haftadan sonraki puan durumu,
  o haftanın istatistikleri, o haftaya kadar sezon). Standings'te takım başlığında Points | W–L–T (kazanılan kategori).
- **Haram** — seçili takımın herkese karşı sonucu (grid), kategori başına geçtiği takım sayısı.
- **Players** — maç başı istatistik, Mine, arama; oyuncuya basınca oyuncu kartı (kimde, draft $, waiver, sıra, değer, game log).
- Draft & Waiver ve My Team kodda duruyor ama gizli.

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
