"""Hafta hafta, kilitli ilk-10 üzerinden ESPN box score hesapları (kaçan maçlar + kategori tablosu için).

week_stats(w)  → takım → toplamlar (pts, reb, …, fgm, fga, ftm, fta, tov, gp). Hafta 1'de Yahoo ile birebir tuttu.
week_missed(w) → takım → {plan, played, missed, players: [{player, nba, plan, played, missed, coach}]}
  plan = starter'ın NBA takımının o haftaki maç sayısı; kaçan = plan − oynanan (sakatlık, dinlenme, koç kararı).
"""
import collections, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'lib'))
from seasons import BOX  # noqa: E402

K = ["pts", "reb", "ast", "stl", "blk", "tpm", "fgm", "fga", "ftm", "fta", "tov"]
_BOX = None


def box():
    global _BOX
    if _BOX is None:
        _BOX = [json.loads(l) for l in open(BOX)] if os.path.exists(BOX) else []
    return _BOX


def weeks(upto):
    import league_source
    w, _ = league_source.weeks()
    return [x for x in w if x['week'] <= upto and x.get('final') and x.get('lineups')]


def _starters(w):
    return {t: [p for p in l if p['starter']] for t, l in w['lineups'].items()}


def week_stats(w):
    B = [r for r in box() if w['start'] <= r['date'] <= w['end'] and r.get('played')]
    out = {}
    for t, l in _starters(w).items():
        S = {p['player'] for p in l}
        o = {k: 0 for k in K}; o['gp'] = 0
        for r in B:
            if r['name'] in S:
                o['gp'] += 1
                for k in K:
                    o[k] += r[k] or 0
        out[t] = o
    return out


def week_missed(w):
    B = [r for r in box() if w['start'] <= r['date'] <= w['end']]
    games = collections.defaultdict(set); byp = collections.defaultdict(list)
    for r in B:
        games[r['team']].add(r['gid']); byp[r['name']].append(r)
    out = {}
    for t, l in _starters(w).items():
        plan = played = 0; pl = []
        for p in l:
            g = len(games[p['nba']]); rs = byp.get(p['player'], [])
            pd = sum(1 for r in rs if r.get('played'))
            coach = sum(1 for r in rs if not r.get('played') and 'COACH' in (r.get('dnp') or ''))
            plan += g; played += pd
            if g > pd:
                pl.append({'player': p['player'], 'nba': p['nba'], 'plan': g, 'played': pd, 'missed': g - pd, 'coach': coach})
        out[t] = {'plan': plan, 'played': played, 'missed': plan - played, 'players': pl}
    return out
