# Claude görüş karnesi: 2026-12-22

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 195 | 3.24 | 38% | 78/85/34 | 31/134/32 |
| v8 | 288 | 256 | 255 | 3.61 | 50% | 76/145/35 | 32/192/32 |
| v9 | 389 | 362 | 362 | 3.57 | 48% | 76/231/52 | 32/278/47 |
| v10 | 664 | 591 | 584 | 3.73 | 51% | 133/377/72 | 76/416/90 |
| v11 | 633 | 571 | 548 | 4.21 | 68% | 157/361/39 | 112/407/38 |
| v12 | 652 | 566 | 507 | 4.44 | 76% | 215/320/22 | 192/344/21 |
| v13 | 2113 | 1475 | 811 | 4.36 | 73% | 509/883/68 | 453/982/25 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 76 times vs 69. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 103 times vs 77. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 9 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 85 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 68 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 36 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 48 | 37 | 10 | 4 / 6 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #205 (Below 150) over 18 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 22 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #57 (Top 75) over 22 games, since it was written. Same as the no-AI guess.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #111 (Top 125) over 20 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #168 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
