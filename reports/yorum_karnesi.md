# Claude görüş karnesi: 2026-11-02

Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.

| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |
|---|---|---|---|---|---|---|---|
| v1 | 178 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v2 | 23 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v3 | 50 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v4 | 29 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v5 | 23 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v6 | 23 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |
| v7 | 23 | 0 | 0 | – | – | 0/0/0 | 0/0/0 |

## Öneriler (otomatik)

- **info** No call has 4+ games in its window yet; accuracy numbers start about a week after a take. → Nothing to do; ratings and lint still guide the rules meanwhile.
- **mid** Lint 'no_return_date' fired 72 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'vague' fired 56 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
- **mid** Lint 'long' fired 29 times in the last 7 days. → Add a worked example of the right sentence to the rules, or make the check an error.
