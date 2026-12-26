# Claude görüş karnesi: 2026-12-25

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 196 | 195 | 3.22 | 35% | 76/84/36 | 30/133/33 |
| v8 | 288 | 258 | 257 | 3.59 | 48% | 74/147/37 | 31/194/33 |
| v9 | 389 | 365 | 365 | 3.56 | 48% | 77/234/51 | 33/281/46 |
| v10 | 664 | 591 | 591 | 3.72 | 49% | 140/377/65 | 76/416/90 |
| v11 | 633 | 578 | 559 | 4.24 | 69% | 159/371/34 | 109/417/38 |
| v12 | 652 | 567 | 522 | 4.43 | 76% | 212/326/20 | 185/352/21 |
| v13 | 2222 | 1575 | 914 | 4.33 | 72% | 573/933/54 | 503/1033/24 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 76 times vs 69. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 105 times vs 75. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 9 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 5 of 8 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 85 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 74 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 32 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 40 | 33 | 8 | 3 / 5 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 23 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #61 (Top 75) over 23 games, since it was written. Same as the no-AI guess.
- Jared McCain (v7, None · Below 150): Called Below 150. Played like #99 (Top 100) over 24 games, since it was written. Same as the no-AI guess.
- Robert Williams III (v7, Lock · Top 125): Called Top 125. Played like #176 (Below 150) over 19 games, since it was written. The no-AI guess (Top 150) was closer.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #110 (Top 125) over 21 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
