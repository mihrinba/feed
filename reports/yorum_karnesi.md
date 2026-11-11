# Claude görüş karnesi: 2026-11-10

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 84 | 0 | 2.81 | 24% | 32/32/20 | 21/55/8 |
| v8 | 288 | 108 | 0 | 3.15 | 34% | 30/57/21 | 20/79/9 |
| v9 | 389 | 116 | 0 | 3.21 | 35% | 27/71/18 | 11/98/7 |
| v10 | 664 | 9 | 0 | 4.11 | 78% | 2/7/0 | 1/8/0 |
| v11 | 621 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v12 | 107 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **high** Lock calls are too optimistic: 50 of 99 measured played below the tier. → Lower the default tier for Lock by one unless the take names the reason.
- **high** Radar calls are too optimistic: 5 of 10 measured played below the tier. → Lower the default tier for Radar by one unless the take names the reason.
- **mid** Radar calls are too cautious: 5 of 10 played above the tier. → Check whether Radar tiers lean on old seasons too much.
- **high** On Radar, the luck-adjusted rank alone beat our tier 5 times vs 0. → Stay on the adjusted rank's tier unless there is a named role change; say it in the take.
- **high** Rental calls are too optimistic: 6 of 6 measured played below the tier. → Lower the default tier for Rental by one unless the take names the reason.
- **mid** Lint 'q_opener' fired 91 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'dash' fired 56 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_compare' fired 54 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 1 | 0 | 0 | 0 | 0 | 0 / 0 |
| dan_x | 30 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |

## En uzak 5 çağrı

- Daniel Gafford (v7, Lock · Top 75): Called Top 75. Played like #134 (Top 150) over 4 games, since it was written. Same as the no-AI guess.
- Zaccharie Risacher (v7, Fade · Top 150): Called Top 150. Played like #283 (Below 150) over 4 games, since it was written. Closer than the no-AI guess (Top 125).
- Jared McCain (v7, None · Below 150): Called Below 150. Played like #45 (Top 50) over 4 games, since it was written. Same as the no-AI guess.
- Joel Embiid (v7, Lock · Top 50): Called Top 50. Played like #118 (Top 125) over 4 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
- LeBron James (v7, Lock · Top 50): Called Top 50. Played like #106 (Top 125) over 4 games, since it was written. Closer than the no-AI guess (Top 25). Upside Top 25 not reached.
