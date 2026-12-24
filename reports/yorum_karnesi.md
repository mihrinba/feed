# Claude görüş karnesi: 2026-12-23

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 195 | 3.22 | 37% | 77/85/35 | 31/134/32 |
| v8 | 288 | 258 | 257 | 3.59 | 49% | 75/147/36 | 32/194/32 |
| v9 | 389 | 364 | 364 | 3.55 | 47% | 76/233/52 | 32/280/47 |
| v10 | 664 | 592 | 590 | 3.73 | 50% | 136/378/69 | 77/417/89 |
| v11 | 633 | 578 | 557 | 4.24 | 69% | 157/371/36 | 112/414/38 |
| v12 | 652 | 566 | 520 | 4.43 | 76% | 214/323/20 | 187/349/21 |
| v13 | 2171 | 1549 | 891 | 4.37 | 74% | 560/923/51 | 491/1019/24 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 77 times vs 68. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 102 times vs 78. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 6 of 9 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 103 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 81 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 37 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 46 | 37 | 10 | 4 / 6 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #19 (Top 25) over 23 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #62 (Top 75) over 23 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #151 (Below 150) over 16 games, since it was written. Same as the no-AI guess.
- Robert Williams III (v7, Lock · Top 125): Called Top 125. Played like #177 (Below 150) over 19 games, since it was written. The no-AI guess (Top 150) was closer.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #109 (Top 125) over 21 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
