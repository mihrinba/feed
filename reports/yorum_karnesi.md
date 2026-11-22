# Claude görüş karnesi: 2026-11-21

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 195 | 30 | 3.03 | 32% | 80/78/37 | 47/134/14 |
| v8 | 288 | 256 | 40 | 3.38 | 44% | 77/141/38 | 47/194/15 |
| v9 | 389 | 362 | 45 | 3.3 | 40% | 81/226/53 | 34/294/30 |
| v10 | 664 | 572 | 11 | 3.45 | 40% | 125/375/66 | 88/411/67 |
| v11 | 632 | 522 | 3 | 4.23 | 70% | 194/315/13 | 183/335/4 |
| v12 | 652 | 336 | 2 | 3.97 | 56% | 157/159/20 | 137/185/14 |
| v13 | 811 | 26 | 0 | 3.58 | 35% | 6/15/5 | 7/15/4 |

## Öneriler (otomatik)

- **high** Radar calls are too optimistic: 9 of 13 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **high** On Radar, the luck-adjusted rank alone beat our tier 7 times vs 0. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** SELL HIGH calls are too optimistic: 21 of 33 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'q_rotation_link' fired 35 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 26 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'no_return_date' fired 16 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 124 | 69 | 37 | 12 | 7 | 4 | 2 / 2 |
| dan_x | 30 | 26 | 19 | 18 | 12 | 4 | 3 / 1 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #208 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #149 (Top 150) over 9 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #244 (Below 150) over 8 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #37 (Top 50) over 8 games, since it was written. Same as the no-AI guess.
- Jared McCain (v7, None · Below 150): Called Below 150. Played like #93 (Top 100) over 9 games, since it was written. Same as the no-AI guess.
