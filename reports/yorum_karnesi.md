# Claude görüş karnesi: 2026-12-30

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 196 | 3.22 | 36% | 78/85/34 | 31/133/33 |
| v8 | 288 | 259 | 258 | 3.57 | 48% | 76/148/35 | 32/194/33 |
| v9 | 389 | 367 | 367 | 3.61 | 49% | 81/235/48 | 35/283/44 |
| v10 | 664 | 595 | 595 | 3.78 | 52% | 147/379/60 | 77/420/89 |
| v11 | 633 | 581 | 576 | 4.29 | 71% | 160/373/34 | 108/424/35 |
| v12 | 652 | 570 | 546 | 4.51 | 79% | 210/328/23 | 179/361/21 |
| v13 | 2442 | 1759 | 1193 | 4.39 | 74% | 634/1045/65 | 551/1163/30 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 76 times vs 71. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 100 times vs 80. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 16 times vs 6. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 9 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 5 of 8 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 80 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 65 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 20 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 31 | 26 | 5 | 2 / 3 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 26 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #70 (Top 75) over 26 games, since it was written. Same as the no-AI guess.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #103 (Top 125) over 23 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #167 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
- Precious Achiuwa (v7, Fade · Top 150): Called Top 150. Played like #202 (Below 150) over 21 games, since it was written. Same as the no-AI guess.
