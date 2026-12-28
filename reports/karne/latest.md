# Karne (KR-73) — 2026-12-28

Her katman: ölçü, referans ve eğilim. Tasarım: `docs/iyilestirme_sistemi.md`.

## L1 Projeksiyon · L4 Eşleşme tahmini (biten haftalar)

| hafta | maç hatası / oyuncu | sayı hatası / oyuncu | kategori kazananı | Brier (0.25 = yazı tura) | %50–62 → tuttu | %62–85 → tuttu | %85+ → tuttu | beklenen skor hatası |
|---|---|---|---|---|---|---|---|---|
| W5 | 0.49 | 13.12 | 49/63 (%78) | 0.1326 | %69 (13) | %79 (19) | %93 (27) | 1.02 |
| W6 | 0.43 | 11.61 | 41/63 (%65) | 0.2185 | %59 (17) | %64 (25) | %80 (20) | 1.31 |
| W7 | 0.56 | 15.56 | 40/63 (%63) | 0.2494 | %43 (14) | %72 (25) | %67 (24) | 1.62 |
| W8 | 0.55 | 14.66 | 48/63 (%76) | 0.1617 | %79 (14) | %71 (34) | %100 (13) | 1.21 |

**Sapma ayrıştırması (F223):** projeksiyon hatasının nedenleri; düzeltme yalnız kalıcı nedenlerde (maç, dakika, rol), isabet ve savunma şanstır.

| hafta | maç | dakika | rol | isabet | savunma | düzeltilebilir |
|---|---|---|---|---|---|---|
| W5 | %28 | %14 | %19 | %16 | %23 | %61 |
| W6 | %26 | %16 | %21 | %17 | %20 | %63 |
| W7 | %26 | %19 | %18 | %15 | %22 | %63 |
| W8 | %30 | %15 | %20 | %16 | %21 | %64 |

## L2 Görüş (kural sürümüne göre; take_eval)


| kural sürümü | ölçülen | isabet | naive'den iyi / aynı / kötü | iyimser / kötümser (iki uçlu bant) | kötümser (alt ucu 150+) |
|---|---|---|---|---|---|
| v10 | 597 | %52 | 145 / 381 / 62 | 146 / 96 | 42 |
| v11 | 575 | %70 | 160 / 367 / 34 | 69 / 58 | 43 |
| v12 | 561 | %76 | 211 / 319 / 22 | 71 / 32 | 30 |
| v13 | 1676 | %72 | 607 / 992 / 62 | 177 / 126 | 167 |

## L3 Etiket (B seti; ayar = tek sıradaki kesitler, saklı = çift sıradaki)

| set | kesitler | etiket isabeti | toplam değerle (F222) | sezon sırası (referans) | kaçan (etiketsiz → ≤ 100) |
|---|---|---|---|---|---|
| tümü | ölçülmedi: freezegun yok; L3 haftalık iyileştirme turunda ölçülür | | | |

## Kararlılık (F222; son 14 gün, görüş kademesi)

- Yazılan görüş: **1051**; kademe ya da ROS değişen: **92** (%9); değişip geri dönen (flip-flop): **10** — Brayden Burries, Collin Murray-Boyles, Daniel Gafford, Derrick Jones Jr., Derrick White, Josh Giddey, Khaman Maluach, Onyeka Okongwu

## Maliyet (F222; yorum çalışmaları, take_runs)

| hafta | çalışma | olay | not | görüş | girdi token | çıktı token | dakika | not başına token |
|---|---|---|---|---|---|---|---|---|
| 2026-H49 | 24 | 933 | 434 | 454 | 9.31 M | 987 k | 1030 | 12 k |
| 2026-H50 | 25 | 652 | 364 | 324 | 5.35 M | 694 k | 640 | 9 k |
| 2026-H51 | 27 | 920 | 606 | 502 | 7.81 M | 884 k | 893 | 8 k |
| 2026-H52 | 27 | 786 | 580 | 451 | 7.41 M | 923 k | 872 | 8 k |

## A · Geçen sezonlarda bu ay (Ara) — yönlendirme

| sezon | ρ sezon sırası | ρ son 14 | Top 150 isabeti (sezon sırası) | sıcak seri dönüşü | sınır 120–180 → Top 150 | oynama (ilk 150) |
|---|---|---|---|---|---|---|
| 2024-25 | 0.66 | 0.56 | %73 | 0.83 | %50 | %83 |
| 2025-26 | 0.65 | 0.56 | %74 | 0.76 | %48 | %79 |

## Henüz ölçülmeyenler (plan §7)
- L5 tetikler, L7 tavsiye, L8 oynama olasılığı kalibrasyonu. L6 vaka seti: `tests/cases/` (haftalık turda, talimat değişince).

