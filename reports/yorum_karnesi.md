# Claude görüş karnesi: 2026-12-17

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 189 | 3.24 | 38% | 77/85/35 | 31/134/32 |
| v8 | 288 | 259 | 247 | 3.63 | 51% | 75/148/36 | 31/195/33 |
| v9 | 389 | 366 | 353 | 3.58 | 48% | 76/235/52 | 32/282/47 |
| v10 | 664 | 590 | 566 | 3.73 | 48% | 134/376/71 | 76/415/90 |
| v11 | 633 | 565 | 521 | 4.21 | 69% | 152/367/35 | 110/410/34 |
| v12 | 652 | 561 | 465 | 4.4 | 76% | 212/323/19 | 179/354/21 |
| v13 | 1870 | 1258 | 538 | 4.35 | 72% | 424/778/44 | 360/864/22 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 78 times vs 69. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 104 times vs 76. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 4 of 7 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 86 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 62 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 22 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 68 | 50 | 19 | 9 / 10 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 19 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #59 (Top 75) over 19 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #166 (Below 150) over 12 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #129 (Top 150) over 14 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #130 (Top 150) over 17 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
