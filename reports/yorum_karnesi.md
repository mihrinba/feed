# Claude görüş karnesi: 2026-11-08

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v8 | 288 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v9 | 389 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v10 | 664 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v11 | 584 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v12 | 20 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **info** No call has 4+ games in its window yet; accuracy numbers start about a week after a take. → Nothing to do; ratings and lint still guide the rules meanwhile.
- **mid** Lint 'q_opener' fired 91 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'dash' fired 56 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'q_compare' fired 55 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.

## Dış kaynak eylemleri (OD20; sonraki 21 gün)

droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.
Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.

| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |
|---|---|---|---|---|---|---|---|
| bbm_box | 73 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |
| dan_x | 30 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |
