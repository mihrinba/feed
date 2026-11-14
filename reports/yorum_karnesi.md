# Claude görüş karnesi: 2026-11-12

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 160 | 0 | 2.95 | 24% | 59/68/33 | 35/111/14 |
| v8 | 288 | 205 | 0 | 3.26 | 35% | 56/113/36 | 34/154/17 |
| v9 | 389 | 247 | 0 | 3.28 | 39% | 60/153/32 | 27/206/12 |
| v10 | 664 | 216 | 0 | 3.21 | 41% | 44/144/26 | 33/163/18 |
| v11 | 626 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v12 | 195 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** Radar calls are too optimistic: 7 of 13 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **high** On Radar, the luck-adjusted rank alone beat our tier 7 times vs 0. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Rental calls are too optimistic: 10 of 20 measured played below the tier. → Lower the default tier for Rental by one unless the take names the reason.
- **mid** Lint 'q_template_open' fired 959 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_opener' fired 91 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_compare' fired 54 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 18 | 6 | 1 | 1 | 0 | 0 / 0 |
| dan_x | 30 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #163 (Below 150) over 5 games, since it was written. Same as the no-AI guess.
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #239 (Below 150) over 4 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #16 (Top 25) over 4 games, since it was written. Same as the no-AI guess.
- John Collins (v7, Lock · Top 150): Called Top 150. Played like #56 (Top 75) over 4 games, since it was written. Same as the no-AI guess.
- Paul Reed (v7, Rental · Top 75): Called Top 75. Played like #243 (Below 150) over 4 games, while the window lasts. Closer than the no-AI guess (Top 50).
