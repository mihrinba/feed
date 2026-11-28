# Kural değerlendirmesi (F219) — 2026-11-28

Kesitler: 2026-11-10, 2026-11-13, 2026-11-16 · ufuk 14 gün · doğru = TUT etiketinde dönemde 3+ maç ve sıra ≤ 150, AT'ta değil.

| | TUT isabet | AT isabet | toplam | naive (sezon sırası) | BUBBLE | WATCH | kaçan (etiketsiz, ≤ 100) | BUY LOW | SELL HIGH |
|---|---|---|---|---|---|---|---|---|---|
| şimdi | 278/402 (69%) | 39/58 (67%) | **317/460 (69%)** | 324/460 (70%) | 35 | 1 | 22 | 17/17 (100%) | 15/19 (79%) |

## Kesit başına

| kesit | gerçek (–) | TUT | AT | naive | kaçan |
|---|---|---|---|---|---|
| 2026-11-10 | 2026-11-23 | 83/121 (69%) | 12/18 (67%) | 103/139 (74%) | Kelly Oubre Jr., Caleb Martin, De'Andre Hunter, Daniss Jenkins, Quentin Grimes |
| 2026-11-13 | 2026-11-26 | 97/134 (72%) | 12/16 (75%) | 105/150 (70%) | Kenrich Williams, Kelly Oubre Jr., Caleb Martin, De'Andre Hunter, Jalen Green, Quentin Grimes |
| 2026-11-16 | 2026-11-27 | 98/147 (67%) | 15/24 (62%) | 116/171 (68%) | Kenrich Williams, Jalen Slawson, Caleb Martin, Brice Sensabaugh, De'Andre Hunter, Ja'Kobe Walter |

Bilinen sınırlar: kesitte sakatlık listesi ve haftalık projeksiyon (gp_rate) yok; görüşün history'sinde deps / proj yok (KR-65 rol kanıtı ve dakika kuralları kesitte eksik çalışabilir). Mutlak isabetten çok iki kod sürümünün farkı güvenilirdir.
