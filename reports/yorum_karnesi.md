# Claude görüş karnesi: 2026-11-16

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 188 | 0 | 2.99 | 29% | 72/76/40 | 43/129/16 |
| v8 | 288 | 245 | 0 | 3.36 | 42% | 69/135/41 | 43/185/17 |
| v9 | 389 | 345 | 0 | 3.37 | 43% | 80/215/48 | 36/280/25 |
| v10 | 664 | 526 | 0 | 3.32 | 38% | 109/339/72 | 80/373/67 |
| v11 | 632 | 381 | 2 | 4.13 | 66% | 132/237/12 | 141/235/5 |
| v12 | 652 | 33 | 0 | 4.09 | 61% | 15/16/2 | 19/12/2 |
| v13 | 431 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** Radar calls are too optimistic: 9 of 13 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** SELL HIGH calls are too optimistic: 9 of 15 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'q_template_open' fired 278 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 16 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_trigger_window' fired 6 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 60 | 34 | 15 | 8 | 6 | 4 / 2 |
| dan_x | 30 | 22 | 16 | 19 | 16 | 5 | 2 / 3 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #251 (Below 150) over 6 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #175 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #256 (Below 150) over 6 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #31 (Top 50) over 5 games, since it was written. Same as the no-AI guess.
- Paul Reed (v7, Rental · Top 75): Called Top 75. Played like #248 (Below 150) over 5 games, while the window lasts. Closer than the no-AI guess (Top 50).
