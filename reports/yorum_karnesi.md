# Claude görüş karnesi: 2026-12-05

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 193 | 174 | 3.27 | 33% | 71/83/39 | 30/130/33 |
| v8 | 288 | 256 | 225 | 3.62 | 46% | 68/147/41 | 29/192/35 |
| v9 | 389 | 363 | 322 | 3.6 | 47% | 75/233/52 | 34/278/46 |
| v10 | 664 | 584 | 514 | 3.73 | 50% | 128/375/74 | 79/411/87 |
| v11 | 633 | 552 | 432 | 4.28 | 71% | 169/352/26 | 119/398/30 |
| v12 | 652 | 523 | 232 | 4.37 | 73% | 192/305/22 | 168/331/20 |
| v13 | 1438 | 820 | 51 | 4.3 | 72% | 237/539/36 | 194/594/24 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 77 times vs 70. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 102 times vs 79. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 8 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 3 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 110 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_internal' fired 92 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 80 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 168 | 108 | 92 | 61 | 27 | 12 / 15 |
| dan_x | 30 | 26 | 20 | 3 | 3 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #206 (Below 150) over 15 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #218 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #18 (Top 25) over 15 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #70 (Top 75) over 15 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #153 (Below 150) over 8 games, since it was written. Same as the no-AI guess.
