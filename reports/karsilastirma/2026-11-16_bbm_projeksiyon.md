# BBM ROS projeksiyonu ↔ bizim projeksiyon (v4), kategori bazında — 16 Kas 2026

Kaynak: Serhat'ın gönderdiği BBM_Projections_4.xls (252 oyuncu, maç başı ROS). Eşleşen 236. Karşılaştırma dakika başına (per 36) yapıldı: dakika farkı ile oran farkı ayrı.

## Genel
- Sistematik sapma yok: per 36 ortalama fark PTS +0.06, REB +0.13, AST −0.03, STL +0.05, BLK +0.03, TOV +0.07, 3PM −0.02; FG% / FT% ±0.003.
- Dakika: ortalama −1.1 (biz biraz düşük), medyan mutlak fark 1 dk.

## Büyük ayrışmalar ve kim haklı (oyuncunun kendi geçmişiyle)
| Oyuncu | Kat. | Biz / BBM (per 36) | Geçmiş (per 36: 24-25 · 25-26 · bu sezon) | Hüküm |
|---|---|---|---|---|
| Cameron Boozer (rookie) | TOV | 3.44 → **2.98** / 2.19 | — · — · 3.44 | Biz hatalıydık: geçmişi olmayan oyuncu hiç çekilmiyordu. Düzeltildi (pozisyon lig oranına çekme). |
| K. Towns | 3PM | 2.14 / 1.64 | 2.04 · 1.81 · 2.30 | Biz: BBM bütün sezonlarının altında. |
| Kel'el Ware | 3PM | 1.76 / 2.62 | 0.89 · 1.94 · 1.27 | Biz: BBM bütün sezonlarının üstünde. |
| L. Markkanen | 3PM | 3.48 / 2.40 | 3.37 · 2.87 · 4.23 | Biz. |
| Jakob Poeltl | PTS | 15.0 / 9.6 | 17.6 · 15.4 · 13.2 | Oran bizde doğru; fark dakikada (20 / 25: yedeğe düştü mü — izlenecek). |
| Christian Braun | STL | 1.51 / 1.10 | 1.14 · 0.77 · 2.33 | Açık: BBM kariyerine daha çok çekiyor. 29 Kas'ta bakılacak. |
| Franz Wagner | AST | 4.6 / 5.9 (ROS) | 5.0 · 4.0 · 8.1 | BBM haklıya yakın: Banchero yokken oyun kurucu. `proj.trust` yazıldı (AST / TOV / hacim, 25 Eki'den beri): kısa vadeli AST 6.6 → 7.6. ROS'u Banchero'nun dönüşü belirliyor. |
| John Collins | PTS | 17.2 / 15.4 | 22.4 · 18.0 · 14.3 | BBM'e yakın: yeni takım (LAC → DET). `proj.trust` (hacim, ribaund). |
| Ausar Thompson | AST | 4.2 / 6.3 | 3.6 · 4.3 · 6.6 | Açık: 11 maç; rol değişimi kanıtı yok (Cunningham sağlam). İzlenecek. |
| Jeremiah Fears | AST | 4.8 / 6.8 | — · 4.8 · 6.4 | Bizimki Murray'nin dönüşünü (~20 Kas) hesaba katıyor; BBM katmıyor olabilir. |
| Tristan da Silva | 3PM | 2.2 / 3.3 | 1.8 · 2.3 · 4.0 | Fark çoğunlukla dakika (Banchero dönünce yedek). |
| Jaxson Hayes | BLK | 1.6 / 2.0 | 1.7 · 1.6 · 2.0 | Fark çoğunlukla dakika (17.5 / 23: Nurkic dönünce yedek). v4 ile 24 dk'da 0.90 → 1.15. |

## Underwood ve ilgili 10 oyuncu (maç başı, biz / BBM)
Reaves, Herro, Powell, Towns, Collins, Ware, R. Williams III, Huerter, LaVine, Goodwin: kategorilerin çoğu ±%10 içinde. Ayrışanlar yukarıda (Towns 3PM, Ware 3PM, Collins PTS); Huerter'in dakikası 20 / 23 (Duren dönünce yedek nişancı).

## Yapılanlar
- v4 (KR-33): tek kural, oyuncu başına ağırlık yok; backtest v2'den iyi (PTS 3.67 / 3.71, REB 1.28 / 1.31, kategori kazananı 137 / 135 maç).
- Geçmişi olmayan oyuncu pozisyonunun lig oranına çekiliyor (k × 0.5).
- Wagner ve Collins'e `proj.trust`.
