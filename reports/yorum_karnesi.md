# Claude görüş karnesi: 2026-11-18

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 191 | 0 | 2.99 | 27% | 77/77/37 | 45/131/15 |
| v8 | 288 | 251 | 0 | 3.35 | 40% | 74/139/38 | 45/190/16 |
| v9 | 389 | 356 | 0 | 3.36 | 41% | 81/223/50 | 37/289/26 |
| v10 | 664 | 558 | 0 | 3.38 | 42% | 123/368/61 | 89/398/65 |
| v11 | 632 | 475 | 2 | 4.26 | 72% | 183/283/9 | 169/303/3 |
| v12 | 652 | 75 | 0 | 4.08 | 65% | 40/32/3 | 39/34/2 |
| v13 | 478 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **mid** Radar calls are too cautious: 7 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** SELL HIGH calls are too optimistic: 9 of 17 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'q_template_open' fired 82 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'no_return_date' fired 30 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 17 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 67 | 42 | 16 | 10 | 6 | 3 / 3 |
| dan_x | 30 | 26 | 20 | 23 | 14 | 6 | 5 / 1 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #247 (Below 150) over 6 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #189 (Below 150) over 8 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #202 (Below 150) over 8 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #261 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #32 (Top 50) over 7 games, since it was written. Same as the no-AI guess.
