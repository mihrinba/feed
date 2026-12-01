# Claude görüş karnesi: 2026-11-30

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 194 | 162 | 3.23 | 32% | 69/84/41 | 28/132/34 |
| v8 | 288 | 257 | 210 | 3.57 | 45% | 64/149/44 | 25/195/37 |
| v9 | 389 | 366 | 297 | 3.54 | 48% | 73/235/55 | 35/281/45 |
| v10 | 664 | 576 | 454 | 3.68 | 48% | 126/368/75 | 81/404/84 |
| v11 | 633 | 562 | 326 | 4.32 | 71% | 188/354/16 | 137/398/23 |
| v12 | 652 | 528 | 58 | 4.31 | 69% | 203/301/21 | 174/330/21 |
| v13 | 1239 | 591 | 11 | 4.21 | 69% | 188/379/19 | 168/399/19 |

## Öneriler (otomatik)

- **high** On -, the luck-adjusted rank alone beat our tier 101 times vs 79. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 10 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Rental calls are too optimistic: 14 of 27 measured played below the tier. → Lower the default tier for Rental by one unless the take names the reason.
- **mid** Lint 'q_internal' fired 196 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'k555_schedule' fired 133 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 80 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 116 | 72 | 50 | 34 | 15 | 5 / 10 |
| dan_x | 30 | 26 | 20 | 9 | 7 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #164 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #209 (Below 150) over 12 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #23 (Top 25) over 13 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #81 (Top 100) over 13 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #147 (Top 150) over 8 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
