# Claude görüş karnesi: 2026-12-16

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 187 | 3.24 | 38% | 77/86/34 | 31/134/32 |
| v8 | 288 | 259 | 245 | 3.62 | 51% | 75/149/35 | 31/195/33 |
| v9 | 389 | 366 | 351 | 3.58 | 48% | 75/235/53 | 31/282/48 |
| v10 | 664 | 590 | 565 | 3.73 | 48% | 135/376/70 | 77/415/89 |
| v11 | 633 | 561 | 515 | 4.22 | 69% | 153/362/35 | 113/403/34 |
| v12 | 652 | 561 | 458 | 4.39 | 76% | 215/320/19 | 182/351/21 |
| v13 | 1787 | 1219 | 509 | 4.33 | 72% | 398/764/45 | 330/854/23 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 77 times vs 70. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 105 times vs 75. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 4 of 7 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 72 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 54 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 18 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 72 | 51 | 21 | 11 / 10 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #17 (Top 25) over 19 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #59 (Top 75) over 19 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #165 (Below 150) over 12 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #130 (Top 150) over 14 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
- Robert Williams III (v7, Lock · Top 125): Called Top 125. Played like #177 (Below 150) over 15 games, since it was written. The no-AI guess (Top 150) was closer.
