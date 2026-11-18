# Claude görüş karnesi: 2026-11-17

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 191 | 0 | 3.02 | 27% | 73/77/41 | 44/131/16 |
| v8 | 288 | 248 | 0 | 3.36 | 42% | 70/136/42 | 44/187/17 |
| v9 | 389 | 350 | 0 | 3.37 | 44% | 80/217/51 | 36/285/25 |
| v10 | 664 | 537 | 0 | 3.37 | 41% | 115/349/67 | 83/381/67 |
| v11 | 632 | 417 | 2 | 4.25 | 72% | 149/256/12 | 160/254/3 |
| v12 | 652 | 40 | 0 | 4.12 | 65% | 20/18/2 | 19/19/2 |
| v13 | 471 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** Radar calls are too optimistic: 9 of 13 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** SELL HIGH calls are too optimistic: 9 of 17 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'q_template_open' fired 82 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 17 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'no_return_date' fired 11 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 63 | 36 | 15 | 8 | 6 | 4 / 2 |
| dan_x | 30 | 23 | 18 | 20 | 16 | 5 | 3 / 2 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #252 (Below 150) over 6 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #171 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #257 (Below 150) over 6 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #31 (Top 50) over 6 games, since it was written. Same as the no-AI guess.
- Paul Reed (v7, Rental · Top 75): Called Top 75. Played like #182 (Below 150) over 6 games, while the window lasts. Closer than the no-AI guess (Top 50).
