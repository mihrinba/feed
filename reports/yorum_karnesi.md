# Claude görüş karnesi: 2026-11-15

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 181 | 0 | 2.92 | 27% | 65/75/41 | 38/125/18 |
| v8 | 288 | 234 | 0 | 3.26 | 39% | 62/130/42 | 38/177/19 |
| v9 | 389 | 312 | 0 | 3.32 | 41% | 73/194/43 | 31/258/21 |
| v10 | 664 | 439 | 0 | 3.26 | 40% | 104/280/52 | 64/320/52 |
| v11 | 632 | 112 | 2 | 4.11 | 65% | 43/69/0 | 40/72/0 |
| v12 | 652 | 2 | 0 | 5.0 | 100% | 1/1/0 | 2/0/0 |

## Öneriler (otomatik)

- **high** Radar calls are too optimistic: 9 of 13 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 0. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** ROSTER calls are too cautious: 7 of 9 played above the tier. → Check whether ROSTER tiers lean on old seasons too much.
- **mid** Lint 'q_template_open' fired 959 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_opener' fired 91 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_compare' fired 54 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 50 | 25 | 15 | 8 | 5 | 2 / 3 |
| dan_x | 30 | 10 | 6 | 10 | 8 | 2 | 0 / 2 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #216 (Below 150) over 5 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #181 (Below 150) over 6 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #231 (Below 150) over 5 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #33 (Top 50) over 5 games, since it was written. Same as the no-AI guess.
- Paul Reed (v7, Rental · Top 75): Called Top 75. Played like #236 (Below 150) over 5 games, while the window lasts. Closer than the no-AI guess (Top 50).
