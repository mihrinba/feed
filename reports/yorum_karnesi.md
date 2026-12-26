# Claude görüş karnesi: 2026-12-25

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 196 | 195 | 3.22 | 37% | 77/84/35 | 31/133/32 |
| v8 | 288 | 258 | 257 | 3.59 | 49% | 75/147/36 | 32/194/32 |
| v9 | 389 | 365 | 365 | 3.55 | 47% | 77/234/51 | 33/281/46 |
| v10 | 664 | 591 | 591 | 3.71 | 49% | 139/377/66 | 75/417/90 |
| v11 | 633 | 577 | 558 | 4.24 | 69% | 160/369/34 | 112/415/36 |
| v12 | 652 | 566 | 520 | 4.42 | 75% | 214/323/20 | 184/352/21 |
| v13 | 2193 | 1565 | 908 | 4.33 | 72% | 565/931/54 | 500/1026/24 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 77 times vs 68. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 102 times vs 77. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 9 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 5 of 8 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 84 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 72 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 32 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 43 | 34 | 9 | 4 / 5 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 23 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #61 (Top 75) over 23 games, since it was written. Same as the no-AI guess.
- Robert Williams III (v7, Lock · Top 125): Called Top 125. Played like #177 (Below 150) over 19 games, since it was written. The no-AI guess (Top 150) was closer.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #109 (Top 125) over 21 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #167 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
