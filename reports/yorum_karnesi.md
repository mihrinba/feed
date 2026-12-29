# Claude görüş karnesi: 2026-12-28

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 196 | 3.21 | 35% | 75/85/37 | 31/133/33 |
| v8 | 288 | 259 | 258 | 3.57 | 47% | 73/148/38 | 32/194/33 |
| v9 | 389 | 367 | 367 | 3.58 | 49% | 77/235/52 | 34/283/45 |
| v10 | 664 | 597 | 597 | 3.77 | 53% | 146/381/61 | 80/422/86 |
| v11 | 633 | 577 | 572 | 4.27 | 71% | 160/370/33 | 111/415/37 |
| v12 | 652 | 565 | 539 | 4.48 | 77% | 213/321/22 | 176/359/21 |
| v13 | 2386 | 1698 | 1077 | 4.38 | 73% | 612/1016/55 | 528/1131/24 |

## Öneriler (otomatik)

- **high** On -, the luck-adjusted rank alone beat our tier 102 times vs 78. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 9 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 5 of 8 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 90 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 75 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 29 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 34 | 29 | 6 | 2 / 4 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #202 (Below 150) over 21 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #21 (Top 25) over 25 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #68 (Top 75) over 25 games, since it was written. Same as the no-AI guess.
- Anthony Black (v7, Fade · Top 150): Called Top 150. Played like #67 (Top 75) over 23 games, since it was written. The no-AI guess (Top 125) was closer.
- Keegan Murray (v7, Stash · Top 100): Called Top 100. Played like #164 (Below 150) over 15 games, since his return. The no-AI guess (Below 150) was closer.
