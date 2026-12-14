# Claude görüş karnesi: 2026-12-13

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 192 | 185 | 3.28 | 34% | 71/83/38 | 28/129/35 |
| v8 | 288 | 254 | 238 | 3.64 | 47% | 69/146/39 | 27/190/37 |
| v9 | 389 | 360 | 341 | 3.59 | 48% | 76/231/50 | 32/276/47 |
| v10 | 664 | 588 | 544 | 3.76 | 51% | 133/377/69 | 76/414/89 |
| v11 | 633 | 564 | 493 | 4.25 | 69% | 157/364/34 | 110/411/34 |
| v12 | 652 | 537 | 427 | 4.42 | 76% | 210/305/17 | 178/334/20 |
| v13 | 1679 | 1026 | 293 | 4.38 | 74% | 328/657/32 | 252/740/25 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 76 times vs 71. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 104 times vs 75. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 16 times vs 6. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **high** On Stash, the luck-adjusted rank alone beat our tier 5 times vs 1. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'k555_schedule' fired 71 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 45 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 18 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 124 | 79 | 54 | 22 | 12 / 10 |
| dan_x | 30 | 26 | 20 | 1 | 1 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #201 (Below 150) over 16 games, since it was written. Closer than the no-AI guess (Top 125).
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 17 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #60 (Top 75) over 17 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #151 (Below 150) over 10 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #151 (Below 150) over 12 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
