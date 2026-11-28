# Karne (KR-73) — 2026-11-28

Her katman: ölçü, referans ve eğilim. Tasarım: `docs/iyilestirme_sistemi.md`.

## L1 Projeksiyon · L4 Eşleşme tahmini (biten haftalar)

| hafta | maç hatası / oyuncu | sayı hatası / oyuncu | kategori kazananı | Brier (0.25 = yazı tura) | %50–62 → tuttu | %62–85 → tuttu | %85+ → tuttu | beklenen skor hatası |
|---|---|---|---|---|---|---|---|---|
| W5 | 0.49 | 13.12 | 49/63 (%78) | 0.1326 | %69 (13) | %79 (19) | %93 (27) | 1.02 |

## L2 Görüş (kural sürümüne göre; take_eval)

| kural sürümü | ölçülen | isabet | naive'den iyi / aynı / kötü | iyimser / kötümser |
|---|---|---|---|---|
| v10 | 578 | %39 | 127 / 379 / 66 | 171 / 180 |
| v11 | 538 | %70 | 189 / 331 / 17 | 65 / 97 |
| v12 | 441 | %63 | 198 / 217 / 26 | 86 / 77 |
| v13 | 118 | %64 | 40 / 70 / 8 | 16 / 26 |

## L3 Etiket (B seti; ayar = tek sıradaki kesitler, saklı = çift sıradaki)

| set | kesitler | etiket isabeti | sezon sırası (referans) | kaçan (etiketsiz → ≤ 100) |
|---|---|---|---|---|
| ayar | 11-10, 11-16 | **208/280 (%74)** | 202/280 (%72) | 15 |
| saklı | 11-13 | **109/135 (%81)** | 98/135 (%73) | 7 |

## A · Geçen sezonlarda bu ay (Kas) — yönlendirme

| sezon | ρ sezon sırası | ρ son 14 | Top 150 isabeti (sezon sırası) | sıcak seri dönüşü | sınır 120–180 → Top 150 | oynama (ilk 150) |
|---|---|---|---|---|---|---|
| 2024-25 | 0.67 | 0.61 | %74 | 0.69 | %52 | %80 |
| 2025-26 | 0.60 | 0.58 | %72 | 0.71 | %46 | %78 |

## Henüz ölçülmeyenler (plan §7)
- L5 tetikler, L6 yorum vaka seti, L7 tavsiye, L8 oynama olasılığı kalibrasyonu.

