# Claude görüş karnesi: 2026-12-01

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 194 | 169 | 3.28 | 35% | 70/85/39 | 30/132/32 |
| v8 | 288 | 257 | 216 | 3.61 | 47% | 66/150/41 | 28/195/34 |
| v9 | 389 | 366 | 307 | 3.55 | 49% | 74/235/54 | 34/281/46 |
| v10 | 664 | 581 | 480 | 3.71 | 49% | 124/374/76 | 78/409/87 |
| v11 | 633 | 567 | 362 | 4.32 | 70% | 179/361/21 | 131/405/25 |
| v12 | 652 | 534 | 87 | 4.32 | 70% | 202/307/22 | 162/347/22 |
| v13 | 1273 | 667 | 13 | 4.28 | 72% | 207/432/23 | 178/462/22 |

## Öneriler (otomatik)

- **high** On -, the luck-adjusted rank alone beat our tier 103 times vs 77. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 10 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **mid** Lint 'q_internal' fired 187 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'k555_schedule' fired 137 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 78 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 136 | 86 | 70 | 47 | 20 | 8 / 12 |
| dan_x | 30 | 26 | 20 | 9 | 7 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #163 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #212 (Below 150) over 12 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #20 (Top 25) over 13 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #81 (Top 100) over 13 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #146 (Top 150) over 8 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
