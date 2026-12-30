# Claude görüş karnesi: 2026-12-29

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 196 | 3.21 | 36% | 78/84/35 | 31/133/33 |
| v8 | 288 | 259 | 258 | 3.57 | 48% | 76/147/36 | 32/194/33 |
| v9 | 389 | 367 | 367 | 3.58 | 48% | 80/235/49 | 34/283/45 |
| v10 | 664 | 593 | 593 | 3.77 | 52% | 145/379/60 | 81/418/85 |
| v11 | 633 | 579 | 574 | 4.27 | 69% | 163/370/32 | 109/419/37 |
| v12 | 652 | 567 | 540 | 4.48 | 77% | 213/322/23 | 175/362/21 |
| v13 | 2437 | 1733 | 1144 | 4.38 | 73% | 623/1036/59 | 537/1154/27 |

## Öneriler (otomatik)

- **high** On -, the luck-adjusted rank alone beat our tier 99 times vs 81. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 16 times vs 6. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 9 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 5 of 8 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 72 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 66 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 18 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 32 | 27 | 6 | 2 / 4 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 25 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #70 (Top 75) over 25 games, since it was written. Same as the no-AI guess.
- Jaylen Brown (v7, Lock · Top 75): Called Top 75. Played like #126 (Top 150) over 14 games, since it was written. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #103 (Top 125) over 23 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #166 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
