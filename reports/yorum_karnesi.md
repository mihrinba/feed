# Claude görüş karnesi: 2026-11-22

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 195 | 42 | 3.02 | 32% | 79/78/38 | 47/134/14 |
| v8 | 288 | 257 | 62 | 3.36 | 43% | 76/142/39 | 47/195/15 |
| v9 | 389 | 364 | 73 | 3.32 | 40% | 82/228/52 | 35/296/29 |
| v10 | 664 | 575 | 28 | 3.38 | 38% | 121/377/71 | 85/413/71 |
| v11 | 632 | 529 | 6 | 4.21 | 69% | 190/324/15 | 178/344/7 |
| v12 | 652 | 413 | 4 | 3.99 | 60% | 178/209/26 | 157/236/20 |
| v13 | 811 | 88 | 0 | 3.94 | 56% | 31/49/8 | 31/52/5 |

## Öneriler (otomatik)

- **high** Radar calls are too optimistic: 9 of 13 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **high** On Radar, the luck-adjusted rank alone beat our tier 7 times vs 0. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Rental calls are too optimistic: 14 of 27 measured played below the tier. → Lower the default tier for Rental by one unless the take names the reason.
- **high** SELL HIGH calls are too optimistic: 25 of 45 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'no_return_date' fired 51 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 35 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 26 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 124 | 70 | 40 | 12 | 6 | 4 | 3 / 1 |
| dan_x | 30 | 26 | 20 | 18 | 11 | 4 | 4 / 0 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #210 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #131 (Top 150) over 10 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #206 (Below 150) over 10 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #201 (Below 150) over 9 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #25 (Top 25) over 9 games, since it was written. Same as the no-AI guess.
