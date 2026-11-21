# Claude görüş karnesi: 2026-11-21

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 195 | 20 | 3.09 | 33% | 82/78/35 | 47/134/14 |
| v8 | 288 | 256 | 29 | 3.42 | 45% | 80/141/35 | 48/194/14 |
| v9 | 389 | 362 | 29 | 3.36 | 40% | 85/226/49 | 36/294/28 |
| v10 | 664 | 571 | 1 | 3.41 | 40% | 124/374/67 | 84/410/71 |
| v11 | 632 | 515 | 3 | 4.24 | 70% | 187/315/13 | 185/326/4 |
| v12 | 652 | 259 | 2 | 3.87 | 56% | 130/114/15 | 119/129/11 |
| v13 | 667 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** SELL HIGH calls are too optimistic: 16 of 26 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'q_rotation_link' fired 27 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 24 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'no_return_date' fired 23 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 68 | 38 | 11 | 6 | 4 | 2 / 2 |
| dan_x | 30 | 26 | 19 | 20 | 11 | 6 | 5 / 1 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #209 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #193 (Below 150) over 8 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #206 (Below 150) over 8 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #237 (Below 150) over 8 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #38 (Top 50) over 8 games, since it was written. Same as the no-AI guess.
