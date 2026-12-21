# Claude görüş karnesi: 2026-12-20

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 193 | 3.24 | 37% | 76/85/36 | 30/134/33 |
| v8 | 288 | 257 | 250 | 3.61 | 50% | 73/146/38 | 31/193/33 |
| v9 | 389 | 363 | 359 | 3.58 | 48% | 77/233/50 | 33/279/46 |
| v10 | 664 | 588 | 579 | 3.74 | 51% | 140/376/63 | 76/413/90 |
| v11 | 633 | 572 | 540 | 4.22 | 67% | 151/367/43 | 110/413/38 |
| v12 | 652 | 563 | 498 | 4.4 | 75% | 210/323/23 | 189/345/22 |
| v13 | 2034 | 1412 | 732 | 4.37 | 73% | 479/860/61 | 433/945/22 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 76 times vs 69. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 105 times vs 75. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 8 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 6 of 9 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 78 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 64 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_trigger_window' fired 21 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 54 | 40 | 13 | 6 / 7 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #23 (Top 25) over 21 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #60 (Top 75) over 21 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #155 (Below 150) over 14 games, since it was written. Same as the no-AI guess.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #111 (Top 125) over 19 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #167 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
