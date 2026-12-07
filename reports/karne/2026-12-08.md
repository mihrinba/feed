# Karne (KR-73) — 2026-12-08

Her katman: ölçü, referans ve eğilim. Tasarım: `docs/iyilestirme_sistemi.md`.

## L1 Projeksiyon · L4 Eşleşme tahmini (biten haftalar)

| hafta | maç hatası / oyuncu | sayı hatası / oyuncu | kategori kazananı | Brier (0.25 = yazı tura) | %50–62 → tuttu | %62–85 → tuttu | %85+ → tuttu | beklenen skor hatası |
|---|---|---|---|---|---|---|---|---|
| W5 | 0.49 | 13.12 | 49/63 (%78) | 0.1326 | %69 (13) | %79 (19) | %93 (27) | 1.02 |
| W6 | 0.43 | 11.61 | 41/63 (%65) | 0.2185 | %59 (17) | %64 (25) | %80 (20) | 1.31 |

**Sapma ayrıştırması (F223):** projeksiyon hatasının nedenleri; düzeltme yalnız kalıcı nedenlerde (maç, dakika, rol), isabet ve savunma şanstır.

| hafta | maç | dakika | rol | isabet | savunma | düzeltilebilir |
|---|---|---|---|---|---|---|
| W5 | %28 | %14 | %19 | %16 | %23 | %61 |
| W6 | %26 | %16 | %21 | %17 | %20 | %63 |

## L2 Görüş (kural sürümüne göre; take_eval)


| kural sürümü | ölçülen | isabet | naive'den iyi / aynı / kötü | iyimser / kötümser |
|---|---|---|---|---|
| v10 | 586 | %49 | 132 / 375 / 70 | 143 / 153 |
| v11 | 557 | %70 | 170 / 353 / 27 | 70 / 99 |
| v12 | 528 | %73 | 196 / 306 / 22 | 74 / 70 |
| v13 | 860 | %70 | 255 / 563 / 34 | 99 / 157 |

## L3 Etiket (B seti; ayar = tek sıradaki kesitler, saklı = çift sıradaki)

| set | kesitler | etiket isabeti | toplam değerle (F222) | sezon sırası (referans) | kaçan (etiketsiz → ≤ 100) |
|---|---|---|---|---|---|
| ayar | 11-10, 11-16, 11-22 | **216/269 (%80)** | 214/269 (%80) | 208/269 (%77) | 15 |
| saklı | 11-13, 11-19, 11-25 | **229/283 (%81)** | 224/283 (%79) | 226/283 (%80) | 7 |

## Kararlılık (F222; son 14 gün, görüş kademesi)

- Yazılan görüş: **827**; kademe ya da ROS değişen: **108** (%13); değişip geri dönen (flip-flop): **11** — Anthony Black, Ausar Thompson, Buddy Hield, Daniel Gafford, Franz Wagner, Isaiah Hartenstein, Jordan Poole, Josh Giddey

## Maliyet (F222; yorum çalışmaları, take_runs)

| hafta | çalışma | olay | not | görüş | girdi token | çıktı token | dakika | not başına token |
|---|---|---|---|---|---|---|---|---|
| 2026-H47 | 23 | 1763 | 1726 | 843 | 37.28 M | 3037 k | 430 | 16 k |
| 2026-H48 | 29 | 1462 | 1078 | 559 | 28.40 M | 2353 k | 834 | 19 k |
| 2026-H49 | 24 | 933 | 434 | 454 | 9.31 M | 987 k | 1030 | 12 k |
| 2026-H50 | 4 | 78 | 60 | 34 | 1.24 M | 169 k | 113 | 15 k |

## A · Geçen sezonlarda bu ay (Ara) — yönlendirme

| sezon | ρ sezon sırası | ρ son 14 | Top 150 isabeti (sezon sırası) | sıcak seri dönüşü | sınır 120–180 → Top 150 | oynama (ilk 150) |
|---|---|---|---|---|---|---|
| 2024-25 | 0.66 | 0.56 | %73 | 0.83 | %50 | %83 |
| 2025-26 | 0.65 | 0.56 | %74 | 0.76 | %48 | %79 |

## Henüz ölçülmeyenler (plan §7)
- L5 tetikler, L7 tavsiye, L8 oynama olasılığı kalibrasyonu. L6 vaka seti: `tests/cases/` (haftalık turda, talimat değişince).

