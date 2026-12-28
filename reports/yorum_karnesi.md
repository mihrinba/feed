# Claude görüş karnesi: 2026-12-27

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 196 | 3.18 | 34% | 76/84/37 | 30/133/34 |
| v8 | 288 | 259 | 258 | 3.54 | 46% | 74/147/38 | 31/194/34 |
| v9 | 389 | 367 | 367 | 3.59 | 49% | 76/235/53 | 34/283/45 |
| v10 | 664 | 597 | 597 | 3.76 | 52% | 145/381/62 | 81/423/84 |
| v11 | 633 | 575 | 570 | 4.26 | 70% | 160/367/34 | 113/411/37 |
| v12 | 652 | 561 | 535 | 4.47 | 76% | 211/319/22 | 174/357/21 |
| v13 | 2352 | 1681 | 1038 | 4.36 | 72% | 611/992/63 | 525/1114/27 |

## Öneriler (otomatik)

- **high** On -, the luck-adjusted rank alone beat our tier 101 times vs 78. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 16 times vs 6. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 9 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 5 of 8 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 102 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 83 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 30 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 36 | 31 | 6 | 2 / 4 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #204 (Below 150) over 21 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #22 (Top 25) over 25 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #68 (Top 75) over 25 games, since it was written. Same as the no-AI guess.
- Anthony Black (v7, Fade · Top 150): Called Top 150. Played like #67 (Top 75) over 23 games, since it was written. The no-AI guess (Top 125) was closer.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #163 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
