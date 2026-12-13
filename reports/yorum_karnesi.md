# Claude görüş karnesi: 2026-12-12

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 192 | 183 | 3.28 | 34% | 71/84/37 | 27/130/35 |
| v8 | 288 | 254 | 236 | 3.63 | 47% | 69/147/38 | 26/191/37 |
| v9 | 389 | 360 | 338 | 3.61 | 49% | 75/231/51 | 31/276/48 |
| v10 | 664 | 587 | 539 | 3.78 | 51% | 133/376/69 | 80/413/85 |
| v11 | 633 | 561 | 486 | 4.26 | 69% | 160/361/31 | 108/410/34 |
| v12 | 652 | 532 | 418 | 4.43 | 76% | 209/298/20 | 179/328/20 |
| v13 | 1642 | 992 | 242 | 4.36 | 73% | 316/634/33 | 239/717/27 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 74 times vs 71. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 103 times vs 76. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 16 times vs 6. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **high** On Stash, the luck-adjusted rank alone beat our tier 5 times vs 1. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'k555_schedule' fired 68 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 48 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 14 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 123 | 94 | 65 | 24 | 13 / 11 |
| dan_x | 30 | 26 | 20 | 1 | 1 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #17 (Top 25) over 16 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #66 (Top 75) over 16 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #159 (Below 150) over 9 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #151 (Below 150) over 12 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #117 (Top 125) over 15 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
