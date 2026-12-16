# Claude görüş karnesi: 2026-12-15

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 196 | 186 | 3.29 | 39% | 76/84/36 | 30/133/33 |
| v8 | 288 | 258 | 243 | 3.65 | 51% | 73/147/38 | 29/194/35 |
| v9 | 389 | 365 | 347 | 3.58 | 48% | 80/234/48 | 33/281/46 |
| v10 | 664 | 584 | 554 | 3.72 | 47% | 130/373/72 | 78/410/87 |
| v11 | 633 | 569 | 504 | 4.26 | 69% | 154/366/38 | 112/413/33 |
| v12 | 652 | 546 | 444 | 4.41 | 75% | 212/310/17 | 179/341/19 |
| v13 | 1784 | 1119 | 411 | 4.35 | 73% | 356/713/38 | 284/796/27 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 78 times vs 69. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 100 times vs 79. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 3 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 75 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 61 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 18 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 72 | 51 | 21 | 11 / 10 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #201 (Below 150) over 17 games, since it was written. Closer than the no-AI guess (Top 125).
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #16 (Top 25) over 18 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #61 (Top 75) over 18 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #160 (Below 150) over 11 games, since it was written. Same as the no-AI guess.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #127 (Top 150) over 16 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
