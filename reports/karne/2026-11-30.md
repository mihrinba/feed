# Karne (KR-73) — 2026-11-30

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
| v10 | 578 | %39 | 127 / 379 / 66 | 171 / 180 |
| v11 | 538 | %70 | 189 / 331 / 17 | 65 / 97 |
| v12 | 441 | %63 | 198 / 217 / 26 | 86 / 77 |
| v13 | 118 | %64 | 40 / 70 / 8 | 16 / 26 |

## L3 Etiket (B seti; ayar = tek sıradaki kesitler, saklı = çift sıradaki)

| set | kesitler | etiket isabeti | toplam değerle (F222) | sezon sırası (referans) | kaçan (etiketsiz → ≤ 100) |
|---|---|---|---|---|---|
| ayar | 11-10, 11-16 | **199/267 (%75)** | 193/267 (%72) | 194/267 (%73) | 15 |
| saklı | 11-13, 11-19 | **210/276 (%76)** | 198/276 (%72) | 201/276 (%73) | 15 |

## Kararlılık (F222; son 14 gün, görüş kademesi)

- Yazılan görüş: **1388**; kademe ya da ROS değişen: **159** (%11); değişip geri dönen (flip-flop): **31** — Aday Mara, Andrew Wiggins, Anfernee Simons, Anthony Black, Anthony Davis, Ausar Thompson, Austin Reaves, Bones Hyland

## Maliyet (F222; yorum çalışmaları, take_runs)

| hafta | çalışma | olay | not | görüş | girdi token | çıktı token | dakika | not başına token |
|---|---|---|---|---|---|---|---|---|
| 2026-H46 | 15 | 976 | 943 | 378 | 15.19 M | 2524 k | 678 | 13 k |
| 2026-H47 | 23 | 1763 | 1726 | 843 | 37.28 M | 3037 k | 430 | 16 k |
| 2026-H48 | 29 | 1462 | 1078 | 559 | 28.40 M | 2353 k | 834 | 19 k |
| 2026-H49 | 2 | 221 | 18 | 38 | 0.72 M | 105 k | 105 | 15 k |

## A · Geçen sezonlarda bu ay (Kas) — yönlendirme

| sezon | ρ sezon sırası | ρ son 14 | Top 150 isabeti (sezon sırası) | sıcak seri dönüşü | sınır 120–180 → Top 150 | oynama (ilk 150) |
|---|---|---|---|---|---|---|
| 2024-25 | 0.67 | 0.61 | %74 | 0.69 | %52 | %80 |
| 2025-26 | 0.60 | 0.58 | %72 | 0.71 | %46 | %78 |

## Henüz ölçülmeyenler (plan §7)
- L5 tetikler, L7 tavsiye, L8 oynama olasılığı kalibrasyonu. L6 vaka seti: `tests/cases/` (haftalık turda, talimat değişince).

