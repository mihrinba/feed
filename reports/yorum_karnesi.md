# Claude görüş karnesi: 2026-11-19

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 191 | 0 | 3.05 | 31% | 78/78/35 | 45/131/15 |
| v8 | 288 | 251 | 0 | 3.41 | 44% | 75/140/36 | 45/190/16 |
| v9 | 389 | 356 | 0 | 3.35 | 40% | 80/225/49 | 36/289/27 |
| v10 | 664 | 561 | 0 | 3.37 | 39% | 120/369/66 | 84/401/70 |
| v11 | 632 | 486 | 2 | 4.22 | 71% | 185/292/9 | 173/310/3 |
| v12 | 652 | 106 | 0 | 3.72 | 54% | 54/47/5 | 52/49/5 |
| v13 | 593 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** SELL HIGH calls are too optimistic: 12 of 20 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'q_template_open' fired 82 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 22 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 20 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 68 | 40 | 12 | 7 | 4 | 2 / 2 |
| dan_x | 30 | 26 | 19 | 22 | 14 | 6 | 5 / 1 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #249 (Below 150) over 6 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #193 (Below 150) over 8 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #204 (Below 150) over 8 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #262 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #32 (Top 50) over 7 games, since it was written. Same as the no-AI guess.
