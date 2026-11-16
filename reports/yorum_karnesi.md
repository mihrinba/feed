# Claude görüş karnesi: 2026-11-15

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 185 | 0 | 2.96 | 28% | 69/76/40 | 41/126/18 |
| v8 | 288 | 239 | 0 | 3.31 | 41% | 66/132/41 | 41/179/19 |
| v9 | 389 | 332 | 0 | 3.36 | 41% | 81/206/43 | 37/270/23 |
| v10 | 664 | 495 | 0 | 3.24 | 37% | 109/315/68 | 72/353/67 |
| v11 | 632 | 261 | 2 | 4.16 | 67% | 97/158/6 | 99/159/3 |
| v12 | 652 | 9 | 0 | 4.78 | 89% | 5/4/0 | 5/4/0 |
| v13 | 347 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** Radar calls are too optimistic: 9 of 13 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **high** On Radar, the luck-adjusted rank alone beat our tier 7 times vs 0. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** SELL HIGH calls are too optimistic: 5 of 7 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'q_template_open' fired 431 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 13 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_trigger_window' fired 5 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 59 | 31 | 15 | 7 | 6 | 4 / 2 |
| dan_x | 30 | 19 | 14 | 17 | 13 | 6 | 3 / 3 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #225 (Below 150) over 5 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #179 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #239 (Below 150) over 5 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #34 (Top 50) over 5 games, since it was written. Same as the no-AI guess.
- Paul Reed (v7, Rental · Top 75): Called Top 75. Played like #245 (Below 150) over 5 games, while the window lasts. Closer than the no-AI guess (Top 50).
