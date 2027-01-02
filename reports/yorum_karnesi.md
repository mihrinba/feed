# Claude görüş karnesi: 2027-01-01

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 197 | 196 | 3.23 | 37% | 79/84/34 | 31/133/33 |
| v8 | 288 | 257 | 256 | 3.57 | 49% | 78/145/34 | 32/192/33 |
| v9 | 389 | 365 | 365 | 3.62 | 49% | 81/233/48 | 34/281/45 |
| v10 | 664 | 589 | 589 | 3.8 | 52% | 144/373/63 | 77/414/89 |
| v11 | 633 | 576 | 574 | 4.28 | 70% | 161/368/33 | 114/415/33 |
| v12 | 652 | 562 | 554 | 4.5 | 78% | 209/321/23 | 176/356/21 |
| v13 | 2525 | 1821 | 1291 | 4.42 | 74% | 656/1076/74 | 586/1195/25 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 75 times vs 72. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 102 times vs 78. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 16 times vs 6. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 9 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** Stash calls are too optimistic: 5 of 8 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 78 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 48 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 17 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 182 | 125 | 26 | 23 | 4 | 2 / 2 |
| dan_x | 30 | 26 | 20 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #21 (Top 25) over 27 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #66 (Top 75) over 27 games, since it was written. Same as the no-AI guess.
- Duncan Robinson (v7, Fade · Top 100): Called Top 100. Played like #155 (Below 150) over 20 games, since it was written. Same as the no-AI guess.
- Jared McCain (v7, None · Below 150): Called Below 150. Played like #99 (Top 100) over 27 games, since it was written. Same as the no-AI guess.
- Domantas Sabonis (v7, Lock · Top 50): Called Top 50. Played like #104 (Top 125) over 24 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
