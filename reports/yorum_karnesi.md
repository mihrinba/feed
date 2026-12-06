# Claude görüş karnesi: 2026-12-05

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 192 | 174 | 3.27 | 32% | 68/84/40 | 29/130/33 |
| v8 | 288 | 254 | 224 | 3.61 | 45% | 63/148/43 | 26/192/36 |
| v9 | 389 | 363 | 321 | 3.6 | 48% | 75/233/52 | 35/278/45 |
| v10 | 664 | 584 | 512 | 3.73 | 50% | 128/375/74 | 79/411/87 |
| v11 | 633 | 551 | 424 | 4.27 | 70% | 167/354/25 | 119/397/30 |
| v12 | 652 | 545 | 228 | 4.32 | 70% | 196/319/26 | 173/346/22 |
| v13 | 1421 | 814 | 46 | 4.31 | 73% | 241/532/33 | 200/585/21 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 75 times vs 72. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 101 times vs 80. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 8 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Lint 'k555_schedule' fired 106 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_internal' fired 92 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 79 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 166 | 107 | 93 | 63 | 28 | 12 / 16 |
| dan_x | 30 | 26 | 20 | 4 | 3 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #207 (Below 150) over 15 games, since it was written. Closer than the no-AI guess (Top 125).
- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #216 (Below 150) over 13 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #18 (Top 25) over 15 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #70 (Top 75) over 15 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #154 (Below 150) over 8 games, since it was written. Same as the no-AI guess.
