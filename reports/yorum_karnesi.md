# Claude görüş karnesi: 2026-11-09

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 41 | 0 | 2.73 | 24% | 15/15/11 | 7/29/5 |
| v8 | 288 | 53 | 0 | 3.09 | 36% | 14/28/11 | 7/41/5 |
| v9 | 389 | 57 | 0 | 3.19 | 33% | 13/34/10 | 4/48/5 |
| v10 | 664 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v11 | 621 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v12 | 107 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** Lock calls are too optimistic: 29 of 53 measured played below the tier. → Lower the default tier for Lock by one unless the take names the reason.
- **mid** Fade calls are too cautious: 4 of 8 played above the tier. → Check whether Fade tiers lean on old seasons too much.
- **mid** Lint 'q_opener' fired 91 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'dash' fired 56 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_compare' fired 54 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |
| dan_x | 30 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #137 (Top 150) over 4 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #271 (Below 150) over 4 games, since it was written. Closer than the no-AI guess (Top 125).
- Collin Gillespie (v7, Lock · Top 125): Called Top 125. Played like #202 (Below 150) over 4 games, since it was written. Same as the no-AI guess.
- Khaman Maluach (v7, None · Below 150): Called Below 150. Played like #94 (Top 100) over 4 games, since it was written. Same as the no-AI guess.
- Dylan Harper (v7, Lock · Top 50): Called Top 50. Played like #114 (Top 125) over 4 games, since it was written. Same as the no-AI guess.
