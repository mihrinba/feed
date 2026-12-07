# Claude görüş karnesi: 2026-12-06

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 193 | 177 | 3.31 | 34% | 73/84/36 | 30/130/33 |
| v8 | 288 | 256 | 228 | 3.65 | 46% | 70/148/38 | 29/192/35 |
| v9 | 389 | 363 | 328 | 3.62 | 49% | 78/233/49 | 34/278/46 |
| v10 | 664 | 586 | 516 | 3.72 | 49% | 132/375/70 | 78/411/88 |
| v11 | 633 | 557 | 446 | 4.28 | 70% | 170/353/27 | 112/405/33 |
| v12 | 652 | 528 | 287 | 4.38 | 73% | 196/306/22 | 166/335/23 |
| v13 | 1490 | 860 | 86 | 4.29 | 70% | 255/563/34 | 206/618/28 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 77 times vs 70. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 103 times vs 78. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 10 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 3 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 108 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 80 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_internal' fired 60 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 176 | 111 | 97 | 64 | 26 | 10 / 16 |
| dan_x | 30 | 26 | 20 | 3 | 3 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #126 (Top 150) over 15 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #206 (Below 150) over 15 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #201 (Below 150) over 14 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #18 (Top 25) over 15 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #71 (Top 75) over 15 games, since it was written. Same as the no-AI guess.
