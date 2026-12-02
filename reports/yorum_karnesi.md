# Claude görüş karnesi: 2026-12-01

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 194 | 169 | 3.22 | 32% | 67/84/43 | 28/132/34 |
| v8 | 288 | 257 | 216 | 3.56 | 44% | 62/149/46 | 25/195/37 |
| v9 | 389 | 366 | 307 | 3.55 | 49% | 73/235/55 | 35/281/45 |
| v10 | 664 | 579 | 480 | 3.7 | 49% | 127/372/73 | 83/407/82 |
| v11 | 633 | 566 | 350 | 4.31 | 70% | 183/356/21 | 136/399/25 |
| v12 | 652 | 532 | 72 | 4.31 | 70% | 203/305/21 | 164/344/21 |
| v13 | 1243 | 651 | 13 | 4.27 | 71% | 202/422/22 | 175/450/21 |

## Öneriler (otomatik)

- **high** On -, the luck-adjusted rank alone beat our tier 99 times vs 81. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 10 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Rental calls are too optimistic: 14 of 27 measured played below the tier. → Lower the default tier for Rental by one unless the take names the reason.
- **mid** Lint 'q_internal' fired 187 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'k555_schedule' fired 127 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 64 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 130 | 84 | 64 | 44 | 17 | 7 / 10 |
| dan_x | 30 | 26 | 20 | 9 | 7 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #163 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #211 (Below 150) over 12 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #21 (Top 25) over 13 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #81 (Top 100) over 13 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #145 (Top 150) over 8 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
