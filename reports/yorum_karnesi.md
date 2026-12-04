# Claude görüş karnesi: 2026-12-02

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 194 | 174 | 3.22 | 32% | 69/86/39 | 29/132/33 |
| v8 | 288 | 257 | 224 | 3.59 | 46% | 65/151/41 | 27/195/35 |
| v9 | 389 | 366 | 318 | 3.57 | 47% | 73/235/55 | 33/281/47 |
| v10 | 664 | 584 | 501 | 3.72 | 50% | 131/375/71 | 79/411/87 |
| v11 | 633 | 550 | 411 | 4.31 | 71% | 173/351/22 | 128/394/24 |
| v12 | 652 | 539 | 181 | 4.31 | 68% | 196/313/27 | 171/341/24 |
| v13 | 1342 | 772 | 22 | 4.3 | 72% | 235/504/28 | 196/550/21 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 76 times vs 71. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 104 times vs 77. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 8 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **mid** Lint 'q_internal' fired 181 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'k555_schedule' fired 163 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 110 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 156 | 99 | 88 | 60 | 27 | 11 / 16 |
| dan_x | 30 | 26 | 20 | 8 | 6 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #164 (Below 150) over 14 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #211 (Below 150) over 14 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #220 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #20 (Top 25) over 14 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #89 (Top 100) over 14 games, since it was written. Same as the no-AI guess.
