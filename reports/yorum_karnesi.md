# Claude görüş karnesi: 2026-12-07

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 193 | 179 | 3.31 | 34% | 71/83/39 | 28/130/35 |
| v8 | 288 | 257 | 230 | 3.67 | 47% | 69/148/40 | 28/193/36 |
| v9 | 389 | 364 | 329 | 3.63 | 49% | 80/234/47 | 35/279/45 |
| v10 | 664 | 590 | 524 | 3.73 | 50% | 133/379/69 | 78/415/88 |
| v11 | 633 | 562 | 457 | 4.29 | 69% | 171/358/26 | 116/407/32 |
| v12 | 652 | 534 | 314 | 4.4 | 74% | 203/307/20 | 167/341/22 |
| v13 | 1512 | 904 | 104 | 4.3 | 72% | 279/585/32 | 218/651/27 |

## Öneriler (otomatik)

- **high** On Lock, the luck-adjusted rank alone beat our tier 77 times vs 70. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On -, the luck-adjusted rank alone beat our tier 102 times vs 79. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** On Fade, the luck-adjusted rank alone beat our tier 14 times vs 8. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **mid** Radar calls are too cautious: 10 of 13 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 2. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Stash calls are too optimistic: 3 of 6 measured played below the tier. → Lower the default tier for Stash by one unless the take names the reason.
- **mid** Lint 'k555_schedule' fired 89 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_rotation_link' fired 76 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_min_range' fired 26 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 192 | 180 | 115 | 100 | 70 | 26 | 9 / 17 |
| dan_x | 30 | 26 | 20 | 2 | 2 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #128 (Top 150) over 15 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #206 (Below 150) over 15 games, since it was written. Closer than the no-AI guess (Top 125).
- Ausar Thompson (v7, Lock · Top 100): Called Top 100. Played like #18 (Top 25) over 15 games, since it was written. Same as the no-AI guess.
- Daniss Jenkins (v7, None · Below 150): Called Below 150. Played like #68 (Top 75) over 15 games, since it was written. Same as the no-AI guess.
- Jalen Suggs (v7, Stash · Top 75): Called Top 75. Played like #153 (Below 150) over 10 games, since his return. Closer than the no-AI guess (Top 50). Upside Top 50 not reached.
