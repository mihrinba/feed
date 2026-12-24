# Claude görüş karnesi: 2026-12-23

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 195 | 3.24 | 37% | 77/86/34 | 31/134/32 |
| v8 | 288 | 258 | 257 | 3.61 | 49% | 75/148/35 | 32/194/32 |
| v9 | 389 | 364 | 364 | 3.55 | 47% | 76/234/51 | 32/280/47 |
| v10 | 664 | 590 | 588 | 3.71 | 49% | 137/376/68 | 75/415/91 |
| v11 | 633 | 577 | 557 | 4.23 | 68% | 161/368/34 | 114/413/36 |
| v12 | 652 | 566 | 518 | 4.43 | 76% | 211/326/20 | 186/350/21 |
| v13 | 2113 | 1530 | 880 | 4.38 | 74% | 556/909/50 | 491/1002/22 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 77 times vs 68. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 104 times vs 76. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 9 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 84 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 63 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 34 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 48 | 37 | 10 | 4 / 6 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Aaron Gordon (v7, Lock · Top 150): Called Top 150. Played like #201 (Below 150) over 18 games, since it was written. Same as the no-AI guess.
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #20 (Top 25) over 23 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #61 (Top 75) over 23 games, since it was written. Same as the no-AI guess.
- Robert Williams III (v7, Lock · Top 125): Called Top 125. Played like #178 (Below 150) over 19 games, since it was written. The no-AI guess (Top 150) was closer.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #108 (Top 125) over 20 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
