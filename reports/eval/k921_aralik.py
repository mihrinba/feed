"""K921: maç başı projeksiyon [sezon, son 14 gün] aralığının dışına taşarsa taşan kısmın k'sı kalır. proj_hist W5–W10, eğitim W5–W7, test W8–W10.
Varyant a: aralık = sezon, son 14 gün (sakatlık / kısıtla kısa kalan maçlar hariç: dakika < sezon medyanının %60'ı)
Varyant b: a + son 5 maç (yeni rol)"""
import json, glob, datetime as dt, statistics as st
box = [json.loads(l) for l in open('data/nba/2026-27/box.jsonl')]
by = {}
for r in box:
    if r['played'] and r['min'] > 0: by.setdefault(r['name'], []).append(r)
rows = []
for f in sorted(glob.glob('data/nba/2026-27/proj_hist/W*.json')):
    H = json.load(open(f)); w = H['week']
    if w >= 11: continue
    d0 = (dt.date.fromisoformat(H['today']) + dt.timedelta(1)).isoformat(); d1 = (dt.date.fromisoformat(d0) + dt.timedelta(7)).isoformat()
    a14 = (dt.date.fromisoformat(d0) - dt.timedelta(14)).isoformat()
    for n, x in H['players'].items():
        if not x.get('g') or x['g'] < 1: continue
        R = by.get(n, []); S = [r for r in R if r['date'] < d0]; A = [r for r in R if d0 <= r['date'] < d1]
        if len(S) < 8 or len(A) < 2: continue
        med = st.median(r['min'] for r in S); SF = [r for r in S if r['min'] >= .6 * med]
        L = [r for r in SF if r['date'] >= a14]; L5 = SF[-5:]
        if len(L) < 3: continue
        for c in ('pts', 'reb', 'ast'):
            m = lambda X: st.mean(r[c] for r in X)
            rows.append((w, c, x['tot'][c] / x['g'], [m(SF), m(L)], [m(SF), m(L), m(L5)], m(A), len(A)))
def adj(pj, rg, k):
    hi, lo = max(rg), min(rg)
    return hi + k * (pj - hi) if pj > hi else lo + k * (pj - lo) if pj < lo else pj
for v, ix in (('a', 3), ('b', 4)):
    for c in ('pts', 'reb', 'ast'):
        tr = [r for r in rows if r[1] == c and r[0] <= 7]; te = [r for r in rows if r[1] == c and r[0] >= 8]
        err = lambda D, k: sum(r[6] * abs(adj(r[2], r[ix], k) - r[5]) for r in D) / sum(r[6] for r in D)
        best = min([i / 10 for i in range(11)], key=lambda k: err(tr, k))
        print(f"{v} {c}: eğitim k={best} · test şimdiki {err(te, 1):.3f} → k=0,5 {err(te, .5):.3f} ({(1 - err(te, .5) / err(te, 1)) * 100:.1f}%) · k={best} {err(te, best):.3f} · n={len(te)}")
