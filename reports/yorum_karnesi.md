# Claude görüş karnesi: 2026-11-23

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 195 | 45 | 3.05 | 33% | 79/78/38 | 47/134/14 |
| v8 | 288 | 257 | 66 | 3.38 | 43% | 76/142/39 | 47/195/15 |
| v9 | 389 | 364 | 77 | 3.34 | 41% | 82/228/52 | 36/296/28 |
| v10 | 664 | 577 | 44 | 3.43 | 40% | 126/378/67 | 88/415/68 |
| v11 | 632 | 537 | 8 | 4.25 | 70% | 188/331/17 | 175/355/6 |
| v12 | 652 | 439 | 6 | 4.06 | 62% | 193/220/26 | 173/246/20 |
| v13 | 874 | 103 | 0 | 4.09 | 64% | 35/61/7 | 34/64/5 |

## Öneriler (otomatik)

- **high** Radar calls are too optimistic: 9 of 13 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **high** On Radar, the luck-adjusted rank alone beat our tier 7 times vs 0. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Rental calls are too optimistic: 15 of 27 measured played below the tier. → Lower the default tier for Rental by one unless the take names the reason.
- **high** SELL HIGH calls are too optimistic: 26 of 45 measured played below the tier. → Lower the default tier for SELL HIGH by one unless the take names the reason.
- **mid** Lint 'q_rotation_link' fired 40 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'num_not_in_data' fired 24 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'no_return_date' fired 19 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 124 | 70 | 43 | 9 | 6 | 2 | 1 / 1 |
| dan_x | 30 | 26 | 20 | 16 | 11 | 3 | 3 / 0 |

## En uzak 5 çağrı

- Peyton Watson (v7, Lock · Top 150): Called Top 150. Played like #209 (Below 150) over 7 games, since it was written. Same as the no-AI guess.
- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #134 (Top 150) over 10 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #207 (Below 150) over 10 games, since it was written. Closer than the no-AI guess (Top 125).
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #23 (Top 25) over 9 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #42 (Top 50) over 9 games, since it was written. Same as the no-AI guess.
