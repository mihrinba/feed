# Claude görüş karnesi: 2026-12-04

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 192 | 174 | 3.27 | 34% | 69/83/40 | 29/130/33 |
| v8 | 288 | 254 | 224 | 3.61 | 46% | 64/147/43 | 26/192/36 |
| v9 | 389 | 363 | 321 | 3.61 | 48% | 75/233/52 | 35/278/45 |
| v10 | 664 | 584 | 509 | 3.72 | 49% | 128/375/74 | 79/411/87 |
| v11 | 633 | 551 | 423 | 4.27 | 70% | 169/352/25 | 117/399/30 |
| v12 | 652 | 543 | 223 | 4.33 | 70% | 193/320/26 | 171/346/22 |
| v13 | 1419 | 807 | 38 | 4.32 | 73% | 243/526/30 | 200/578/21 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 75 times vs 72. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 101 times vs 80. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 8 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'k555_schedule' fired 156 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_internal' fired 147 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 107 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 165 | 107 | 92 | 62 | 27 | 12 / 15 |
| dan_x | 30 | 26 | 20 | 4 | 3 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #126 (Top 150) over 15 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #207 (Below 150) over 15 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #216 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 14 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #90 (Top 100) over 14 games, since it was written. Same as the no-AI guess.
