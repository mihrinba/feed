# Set A · geçen sezonlar ay ay (KR-73) — 2026-11-28

Soru: bir günden sonraki 14 günün maç başı sırasını ne tahmin ediyor? ρ = sıra korelasyonu (1 = mükemmel), isabet = "Top 150 içinde / dışında" doğru mu. Oyuncular: o güne kadar sezon sırası ilk 250, dönemde 3+ maç.

## 2024-25 (20 kesit)

| ay | ρ sezon | ρ son 14 | ρ son 5 | ρ karışım | isabet sezon | isabet son 14 | isabet karışım | sıcak seri dönüşü | soğuk seri dönüşü | sınır (120–180) Top 150'ye | oynama (ilk 150) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Kas | 0.67 | 0.61 | 0.59 | 0.67 | 0.74 | 0.71 | 0.74 | 0.69 | 0.89 | 0.52 | 0.80 |
| Ara | 0.66 | 0.56 | 0.56 | 0.66 | 0.73 | 0.71 | 0.73 | 0.83 | 0.84 | 0.50 | 0.83 |
| Oca | 0.68 | 0.59 | 0.58 | 0.68 | 0.77 | 0.71 | 0.77 | 0.60 | 0.82 | 0.54 | 0.77 |
| Şub | 0.64 | 0.51 | 0.55 | 0.64 | 0.76 | 0.71 | 0.76 | 0.76 | 0.82 | 0.46 | 0.75 |
| Mar | 0.61 | 0.54 | 0.53 | 0.63 | 0.70 | 0.67 | 0.71 | 0.56 | 0.80 | 0.49 | 0.68 |

## 2025-26 (20 kesit)

| ay | ρ sezon | ρ son 14 | ρ son 5 | ρ karışım | isabet sezon | isabet son 14 | isabet karışım | sıcak seri dönüşü | soğuk seri dönüşü | sınır (120–180) Top 150'ye | oynama (ilk 150) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Kas | 0.60 | 0.58 | 0.55 | 0.61 | 0.72 | 0.70 | 0.72 | 0.71 | 0.45 | 0.46 | 0.78 |
| Ara | 0.65 | 0.56 | 0.54 | 0.66 | 0.74 | 0.70 | 0.74 | 0.76 | 0.83 | 0.48 | 0.79 |
| Oca | 0.65 | 0.52 | 0.51 | 0.65 | 0.73 | 0.69 | 0.75 | 0.73 | 0.87 | 0.55 | 0.76 |
| Şub | 0.52 | 0.43 | 0.40 | 0.54 | 0.67 | 0.65 | 0.68 | 0.57 | 0.68 | 0.49 | 0.74 |
| Mar | 0.60 | 0.50 | 0.50 | 0.60 | 0.69 | 0.67 | 0.70 | 0.84 | 0.81 | 0.58 | 0.67 |

## Okuma

- **Sıcak / soğuk seri dönüşü:** 0 = son 14 günün sırası kaldı, 1 = sezon sırasına tamamen döndü, 0.5 = yarı yolda. Kuralımız (KR-41 gri bölge, form) son 14'e ne kadar ağırlık veriyorsa bu sayı ona yol gösterir.
- **Sınır:** sezon sırası 120–180 olan bir oyuncunun sonraki 14 günde Top 150'de olma olasılığı (BUBBLE'ın gerçek anlamı).
- **Oynama:** ilk 150'nin takvimdeki maçlarının kaçını oynadığı; ay ilerledikçe düşüyorsa (dinlenme, tank) maç oranı kuralı (KR-66) aya göre ayarlanmalı.
- Bu set görüşleri (L2) ölçmez; yalnız box'a dayanan varsayımları.

