# Claude görüş karnesi: 2026-12-13

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 192 | 186 | 3.28 | 33% | 72/83/37 | 27/129/36 |
| v8 | 288 | 254 | 240 | 3.64 | 47% | 70/146/38 | 26/190/38 |
| v9 | 389 | 360 | 343 | 3.59 | 48% | 77/231/49 | 31/276/48 |
| v10 | 664 | 588 | 544 | 3.75 | 51% | 133/377/69 | 75/414/90 |
| v11 | 633 | 567 | 493 | 4.25 | 69% | 156/365/35 | 108/414/34 |
| v12 | 652 | 541 | 430 | 4.41 | 75% | 205/311/18 | 174/340/20 |
| v13 | 1712 | 1036 | 305 | 4.37 | 74% | 329/661/34 | 253/746/25 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 79 times vs 68. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 105 times vs 74. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 16 times vs 6. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **high** On Stash, the luck-adjusted rank alone beat our tier 5 times vs 1. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'k555_schedule' fired 77 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 54 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 18 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 124 | 76 | 51 | 22 | 12 / 10 |
| dan_x | 30 | 26 | 20 | 1 | 1 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 17 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #63 (Top 75) over 17 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #158 (Below 150) over 10 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #152 (Below 150) over 12 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #121 (Top 125) over 16 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
