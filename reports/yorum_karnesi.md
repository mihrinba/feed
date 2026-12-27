# Claude görüş karnesi: 2026-12-26

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 196 | 3.21 | 34% | 77/84/36 | 31/133/33 |
| v8 | 288 | 260 | 259 | 3.58 | 47% | 75/148/37 | 32/195/33 |
| v9 | 389 | 368 | 368 | 3.58 | 48% | 76/236/53 | 34/284/45 |
| v10 | 664 | 593 | 593 | 3.73 | 51% | 140/379/65 | 81/418/85 |
| v11 | 633 | 572 | 560 | 4.25 | 69% | 159/366/33 | 112/410/36 |
| v12 | 652 | 568 | 527 | 4.45 | 77% | 214/325/20 | 184/354/21 |
| v13 | 2231 | 1625 | 961 | 4.34 | 72% | 589/964/57 | 514/1072/24 |

## Öneriler (otomatik)

- **high** On -, the luck-adjusted rank alone beat our tier 102 times vs 78. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 9 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 5 of 8 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 74 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 61 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 28 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 40 | 33 | 8 | 3 / 5 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #20 (Top 25) over 24 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #63 (Top 75) over 24 games, since it was written. Same as the no-AI guess.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #110 (Top 125) over 21 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #164 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
- De'Aaron Fox (v7, Lock · Top 75): Called Top 75. Played like #161 (Below 150) over 15 games, since it was written. Same as the no-AI guess.
