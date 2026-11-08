# Claude görüş karnesi: 2026-11-07

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v7 | 213 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v8 | 288 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v9 | 389 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v10 | 664 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v11 | 317 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **info** No call has 4+ games in its window yet; accuracy numbers start about a week after a take. → Nothing to do; ratings and lint still guide the rules meanwhile.
- **mid** Lint 'num_not_in_data' fired 46 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'no_return_date' fired 19 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'ruled_out' fired 16 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
