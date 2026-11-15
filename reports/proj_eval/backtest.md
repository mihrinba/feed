# Projeksiyon sürümleri: geriye dönük ölçüm

Her hafta, o haftanın ilk gününe kadarki maçlarla hesaplanan projeksiyon (o günkü sakatlık raporu ve Claude ayarı saklı değil: yalnız formül).
Evren: o hafta ligde ilk 10'da olan oyuncular. Hata = oyuncu başına ortalama mutlak hata.

## Haftalık toplam hatası
| sürüm | hafta | maç | PTS | REB | AST | TPM | STL | BLK | TOV | kategori kazananı |
|---|---|---|---|---|---|---|---|---|---|---|
| v1 | 2 | 0.32 | 16.8 | 6.14 | 5.02 | 2.82 | 2.19 | 1.55 | 2.93 | 40/63 |
| v1 | 3 | 0.24 | 15.56 | 5.4 | 4.8 | 2.51 | 1.84 | 1.45 | 2.9 | 42/63 |
| v2 | 2 | 0.49 | 14.56 | 5.38 | 4.09 | 2.46 | 1.61 | 1.33 | 2.57 | 43/63 |
| v2 | 3 | 0.45 | 15.08 | 5.23 | 4.36 | 2.41 | 1.57 | 1.23 | 2.55 | 46/63 |
| v3 | 2 | 0.49 | 14.37 | 5.83 | 4.56 | 2.46 | 1.63 | 1.39 | 2.55 | 41/63 |
| v3 | 3 | 0.45 | 14.9 | 5.42 | 4.49 | 2.41 | 1.56 | 1.34 | 2.62 | 44/63 |

## Oynanan maç başına hata (oran ve dakika kalitesi; yön parantezde)
| sürüm | PTS | REB | AST | TPM | STL | BLK | TOV | kategori kazananı |
|---|---|---|---|---|---|---|---|---|
| v1 | 4.13 (+0.55) | 1.46 (-0.01) | 1.24 (+0.00) | 0.76 (+0.02) | 0.56 (+0.07) | 0.44 (+0.04) | 0.78 (+0.06) | 82/126 |
| v2 | 3.95 (+0.81) | 1.35 (+0.11) | 1.13 (+0.12) | 0.71 (+0.05) | 0.48 (+0.01) | 0.39 (+0.05) | 0.69 (-0.03) | 89/126 |
| v3 | 3.90 (+0.76) | 1.45 (+0.05) | 1.21 (+0.00) | 0.71 (+0.06) | 0.48 (+0.02) | 0.41 (+0.04) | 0.71 (+0.00) | 85/126 |

Etkin sürüm: **v2**. Ölçüm: 2026-11-15.
