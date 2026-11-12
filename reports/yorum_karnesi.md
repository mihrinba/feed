# Claude görüş karnesi: 2026-11-11

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 139 | 0 | 2.98 | 26% | 53/56/30 | 29/97/13 |
| v8 | 288 | 176 | 0 | 3.3 | 38% | 49/94/33 | 27/133/16 |
| v9 | 389 | 214 | 0 | 3.33 | 40% | 52/132/30 | 21/180/13 |
| v10 | 664 | 150 | 0 | 3.33 | 43% | 30/102/18 | 27/107/16 |
| v11 | 621 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v12 | 107 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 0. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'q_opener' fired 91 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_compare' fired 54 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'dash' fired 42 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 13 | 3 | 0 | 0 | 0 | 0 / 0 |
| dan_x | 30 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #144 (Top 150) over 4 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #308 (Below 150) over 4 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #237 (Below 150) over 4 games, since it was written. Same as the no-AI guess.
- Brandin Podziemski (v7, Lock · Top 100): Called Top 100. Played like #16 (Top 25) over 4 games, since it was written. Same as the no-AI guess.
- Kevin Durant (v7, Lock · Top 25): Called Top 25. Played like #76 (Top 100) over 4 games, since it was written. Same as the no-AI guess.
