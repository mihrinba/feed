# Claude görüş karnesi: 2026-12-19

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 196 | 192 | 3.28 | 38% | 76/86/34 | 30/134/32 |
| v8 | 288 | 256 | 250 | 3.64 | 51% | 74/147/35 | 31/193/32 |
| v9 | 389 | 363 | 358 | 3.58 | 48% | 77/232/51 | 32/279/47 |
| v10 | 664 | 594 | 574 | 3.73 | 49% | 138/380/67 | 73/419/93 |
| v11 | 633 | 569 | 535 | 4.22 | 67% | 148/369/41 | 116/407/35 |
| v12 | 652 | 557 | 490 | 4.41 | 76% | 210/318/22 | 186/343/21 |
| v13 | 1981 | 1369 | 664 | 4.38 | 73% | 462/835/60 | 418/917/22 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 76 times vs 69. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 108 times vs 72. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 4 of 7 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 92 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 74 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 25 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 55 | 41 | 13 | 6 / 7 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #18 (Top 25) over 20 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #64 (Top 75) over 20 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #170 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #116 (Top 125) over 18 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #163 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
