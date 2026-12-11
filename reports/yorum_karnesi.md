# Claude görüş karnesi: 2026-12-10

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 194 | 181 | 3.25 | 32% | 69/85/40 | 27/131/36 |
| v8 | 288 | 258 | 233 | 3.62 | 45% | 67/150/41 | 26/194/38 |
| v9 | 389 | 364 | 333 | 3.58 | 46% | 73/233/55 | 33/279/47 |
| v10 | 664 | 585 | 533 | 3.72 | 50% | 130/376/72 | 79/413/86 |
| v11 | 633 | 567 | 479 | 4.26 | 69% | 164/365/31 | 108/417/35 |
| v12 | 652 | 537 | 376 | 4.41 | 75% | 207/303/23 | 173/334/26 |
| v13 | 1550 | 953 | 166 | 4.29 | 71% | 293/612/40 | 223/692/30 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 77 times vs 70. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 102 times vs 78. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 8 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **high** On Stash, the luck-adjusted rank alone beat our tier 5 times vs 1. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'k555_schedule' fired 58 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 40 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 11 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 121 | 101 | 68 | 27 | 13 / 14 |
| dan_x | 30 | 26 | 20 | 1 | 1 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #203 (Below 150) over 16 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #201 (Below 150) over 14 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #18 (Top 25) over 16 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #65 (Top 75) over 16 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #157 (Below 150) over 9 games, since it was written. Same as the no-AI guess.
