# Claude görüş karnesi: 2026-12-10

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 194 | 182 | 3.26 | 31% | 71/83/40 | 26/131/37 |
| v8 | 288 | 258 | 234 | 3.62 | 45% | 69/148/41 | 25/194/39 |
| v9 | 389 | 364 | 334 | 3.59 | 47% | 76/233/52 | 33/279/47 |
| v10 | 664 | 587 | 533 | 3.74 | 50% | 130/376/72 | 77/413/88 |
| v11 | 633 | 567 | 482 | 4.26 | 70% | 160/369/31 | 112/414/34 |
| v12 | 652 | 538 | 392 | 4.4 | 75% | 211/301/22 | 176/332/26 |
| v13 | 1602 | 963 | 198 | 4.32 | 72% | 298/623/34 | 225/701/29 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 80 times vs 67. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 103 times vs 77. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 8 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **high** On Stash, the luck-adjusted rank alone beat our tier 5 times vs 1. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'k555_schedule' fired 71 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 44 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 11 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 121 | 100 | 65 | 26 | 14 / 12 |
| dan_x | 30 | 26 | 20 | 1 | 1 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #204 (Below 150) over 16 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #206 (Below 150) over 15 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #18 (Top 25) over 16 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #65 (Top 75) over 16 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #161 (Below 150) over 9 games, since it was written. Same as the no-AI guess.
