# Claude görüş karnesi: 2026-12-03

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 194 | 174 | 3.26 | 34% | 70/85/39 | 29/132/33 |
| v8 | 288 | 258 | 224 | 3.61 | 47% | 65/151/42 | 26/196/36 |
| v9 | 389 | 367 | 320 | 3.58 | 47% | 75/236/53 | 34/282/46 |
| v10 | 664 | 584 | 503 | 3.73 | 50% | 129/375/73 | 80/411/86 |
| v11 | 633 | 551 | 418 | 4.32 | 72% | 175/350/21 | 127/395/24 |
| v12 | 652 | 543 | 207 | 4.32 | 70% | 197/316/26 | 173/344/22 |
| v13 | 1342 | 792 | 27 | 4.32 | 72% | 246/510/28 | 205/558/21 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 75 times vs 72. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 101 times vs 80. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 8 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'q_internal' fired 181 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'k555_schedule' fired 160 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 110 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 161 | 102 | 93 | 62 | 28 | 12 / 16 |
| dan_x | 30 | 26 | 20 | 8 | 6 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #164 (Below 150) over 14 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #208 (Below 150) over 14 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #217 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #18 (Top 25) over 14 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #91 (Top 100) over 14 games, since it was written. Same as the no-AI guess.
