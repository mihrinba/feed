# Claude görüş karnesi: 2026-12-15

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 196 | 186 | 3.27 | 37% | 76/84/36 | 29/133/34 |
| v8 | 288 | 258 | 243 | 3.63 | 50% | 73/147/38 | 27/194/37 |
| v9 | 389 | 365 | 347 | 3.58 | 48% | 80/234/48 | 33/281/46 |
| v10 | 664 | 584 | 554 | 3.72 | 47% | 129/373/73 | 78/410/87 |
| v11 | 633 | 569 | 504 | 4.25 | 69% | 154/366/38 | 111/414/33 |
| v12 | 652 | 546 | 443 | 4.41 | 75% | 212/310/17 | 180/340/19 |
| v13 | 1773 | 1111 | 400 | 4.35 | 73% | 354/707/38 | 285/789/25 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 78 times vs 69. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 100 times vs 79. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **high** On Stash, the luck-adjusted rank alone beat our tier 5 times vs 1. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'k555_schedule' fired 76 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 57 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 16 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 124 | 72 | 50 | 21 | 11 / 10 |
| dan_x | 30 | 26 | 20 | 1 | 1 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #203 (Below 150) over 16 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #16 (Top 25) over 18 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #61 (Top 75) over 18 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #161 (Below 150) over 11 games, since it was written. Same as the no-AI guess.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #129 (Top 150) over 16 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
