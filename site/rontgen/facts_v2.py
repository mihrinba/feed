"""Röntgen v2 için ham malzeme (9 Kas 2026): güç sıralaması, takım dosyaları, waiver, yedek kulübesi, revir, tek hafta rekorları.

    python3 site/rontgen/facts_v2.py --week N > factsv2_N.json

Sadece hesap yapar; metni (manşet, ödül cümleleri, güç sıralaması satırları) Claude yazar → render_v2.py content.json.
Kurallar (Serhat 9 Kas):
- Güç sırası = sezon "herkesle" (all-play) oranı (haram.season power_rank); yanında lig (puan tablosu) sırası. Ok (▲▼) yalnız önceki hafta
  güç sıralaması YAYINLANDIYSA (published_power argümanı) — yayınlanmamış sıralamaya göre ok koyma.
- Waiver adayı: draft'ta alınmamış, transactions.json'da "add" kaydı olan, fantezi takımının kilitli ilk-10'unda EN AZ BİR HAFTA oynamış
  (bu hafta alınıp henüz oynamamış olan aday değil), en az 5 NBA maçı. Fiyat = FAAB (draft fiyatıyla karıştırma: ayrı bütçe).
- Revir takım bazında (oyuncu listesi tek başına bir şey anlatmıyor): sezonda kaçan maç / plan, en çok kaçıran 2 oyuncu.
- Rekorlar: tek haftada en iyi değer (toplam değil), 8 kategori (TO hariç: kısa haftada "az TO" anlamsız), bu hafta kırıldıysa new=1.
  Hafta başına maç sayısı değişir (mac_basina_ort): rekorların çoğu uzun haftadan geliyorsa notta söyle.
- Uzun sakatlık: ESPN dönüş tarihi bugünden 14+ gün sonra olanlar (tarih tahmindir, "~" ile yaz); bırakılan sakat oyuncular
  (transactions drop + ESPN Out) "dropped_injured" — yalnız önemliyse: draft'ta $5+ verilmiş ya da waiver'dan alınıp ilk-10'da en az
  bir hafta oynamış ve maç başı ilk 150'de (Serhat 9 Kas: FA'dan alınıp hiç oynamamış Ben Simmons haber değil).
"""
import contextlib, io, json, os, sys, collections, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ('lib', 'site', 'site/rontgen'):
    sys.path.insert(0, os.path.join(ROOT, p))
os.chdir(ROOT)
import argparse  # noqa: E402
ap = argparse.ArgumentParser(); ap.add_argument('--week', type=int, required=True); A = ap.parse_args()
_argv = sys.argv; sys.argv = [sys.argv[0]]
with contextlib.redirect_stdout(io.StringIO()):
    import draft_value as dv  # noqa: E402  (maç başı z-değeri, sıra, draft)
sys.argv = _argv
from core import norm  # noqa: E402
import haram, league_source, box_weeks  # noqa: E402
from seasons import LEAGUE  # noqa: E402

W, _ = league_source.weeks(); W = [w for w in W if w.get('final') and w['week'] <= A.week]
wk = W[-1]; assert wk['week'] == A.week, f"hafta {A.week} final değil"
SH = {'Game Time Decision': 'GTD', 'Game Time': 'GTD', 'TheHouseNegroCollective': 'THNC', 'Young Bloods': 'Y. Bloods', 'WonderKid': 'Wonderkid'}
sh = lambda t: SH.get(t, t)
ros = json.load(open(os.path.join(LEAGUE, 'rosters.json')))
moves = json.load(open(os.path.join(LEAGUE, 'transactions.json')))['moves']
inj = {norm(x['name']): x for x in json.load(open(os.path.join(ROOT, 'data/nba/2026-27/raw/espn_injuries.json')))}
rank = {n: i + 1 for i, n in enumerate(sorted(dv.val, key=lambda n: -dv.val[n]))}
dprice = {norm(p['name']): p['price'] for p in dv.draft}
adds = {(m['team'], norm(m['player'])): m for m in moves if m['type'] == 'add'}
today = datetime.date.fromisoformat(wk['end']) + datetime.timedelta(days=1)

# güç + lig sırası
S = haram.season(W)['rows']; Sprev = {r['team']: r for r in haram.season(W[:-1])['rows']} if len(W) > 1 else {}
table = sorted(S, key=lambda r: (-r['pts'], -r['pexp']))
lig = {r['team']: i + 1 for i, r in enumerate(table)}
CATS = ['fg', 'ft', 'tpm', 'pts', 'reb', 'ast', 'stl', 'blk', 'tov']
power = []
for r in sorted(S, key=lambda r: r['power_rank']):
    t = r['team']
    power.append({'rank': r['power_rank'], 'team': sh(t), 'rec': f"{r['rw']}–{r['rl']}" + (f"–{r['rt']}" if r['rt'] else ''),
                  'ap': f"%{round(r['pct'] * 100)}", 'aps': f"{r['w']}–{r['l']}" + (f"–{r['t']}" if r['t'] else ''),
                  'lig': lig[t], 'pts': r['pts'], 'haram_sezon': r['pdiff'], 'prev_power_rank': Sprev.get(t, {}).get('power_rank'),
                  'cat_best': [c for c in CATS if r['ranks'][c] <= 2], 'cat_worst': [c for c in CATS if r['ranks'][c] >= 13]})

# takım dosyaları: kadro, kaynak (draft $ / FAAB), maç başı sıra, uzun sakatlık
def src(t, p):
    if norm(p) in dprice: return {'kind': 'draft', 'price': dprice[norm(p)]}
    a = adds.get((t, norm(p)))
    return {'kind': 'faab', 'price': a['faab'], 'date': a['date']} if a else {'kind': '?'}
teams = {}
for t, pl in ros['teams'].items():
    rows = []
    for p in pl + (ros.get('il') or {}).get(t, []):
        n = dv.bynorm.get(norm(p), p); i = inj.get(norm(p)); tt = dv.tot.get(n, {})
        long = None
        if i and i.get('status') == 'Out' and i.get('return') and datetime.date.fromisoformat(i['return']) >= today + datetime.timedelta(days=14):
            long = {'return': i['return'], 'why': i['short'][:160]}
        rows.append({'player': n, **src(t, p), 'rank': rank.get(n), 'gp': tt.get('gp', 0), 'long_injury': long})
    teams[sh(t)] = sorted(rows, key=lambda x: x['rank'] or 999)
dropped_injured = []   # Serhat 9 Kas: sadece önemli olan sakat bırakılanlar — draft'ta $5+ verilmiş ya da waiver'dan alınıp ilk-10'da oynamış ve iyi (ilk 150)
def started(t, pn): return sum(1 for w in W for x in w.get('lineups', {}).get(t, []) if norm(x['player']) == pn and x['starter'])
for m in moves:
    pn = norm(m['player']); i = inj.get(pn)
    if m['type'] != 'drop' or not i or i.get('status') != 'Out': continue
    dp = dprice.get(pn); n = dv.bynorm.get(pn, m['player'])
    if not ((dp or 0) >= 5 or (pn not in dprice and started(m['team'], pn) >= 1 and (rank.get(n) or 999) <= 150)): continue
    dropped_injured.append({'team': sh(m['team']), 'player': m['player'], 'date': m['date'], 'return': i.get('return'),
                            'draft_price': dp, 'rank': rank.get(n), 'why': i['short'][:160]})

# waiver adayları
waiver = []
for (t, pn), a in adds.items():
    if pn in dprice or t not in ros['teams'] or pn not in {norm(x) for x in ros['teams'][t]}: continue
    n = dv.bynorm.get(pn, a['player']); starts = 0; first = None
    for w in W:
        for x in w.get('lineups', {}).get(t, []):
            if norm(x['player']) == pn and x['starter']: starts += 1; first = first or w['week']
    tt = dv.tot.get(n, {}); g = tt.get('gp', 0)
    if starts < 1 or g < 5 or n not in rank: continue
    waiver.append({'player': n, 'team': sh(t), 'faab': a['faab'], 'date': a['date'], 'rank': rank[n], 'weeks_in_top10': starts, 'gp': g,
                   'pg': {c: round(tt[c] / g, 1) for c in ('pts', 'reb', 'ast', 'stl', 'blk', 'tpm', 'min')}})
waiver.sort(key=lambda x: x['rank'])
faab_top = sorted([{'player': dv.bynorm.get(norm(m['player']), m['player']), 'team': sh(m['team']), 'faab': m['faab'],
                    'rank': rank.get(dv.bynorm.get(norm(m['player']), m['player']))} for m in moves if m['type'] == 'add'],
                  key=lambda x: -x['faab'])[:5]

# yedek kulübesi (bu hafta BN oyuncularının sayısı)
B = [x for x in box_weeks.box() if wk['start'] <= x['date'] <= wk['end'] and x.get('played')]
bench = []
for t, l in wk['lineups'].items():
    bn = {p['player'] for p in l if p['pos'] == 'BN'}
    rows = [x for x in B if x['name'] in bn]
    bench.append({'team': sh(t), 'pts': sum(x['pts'] for x in rows), 'games': len(rows), 'players': sorted(bn)})
bench.sort(key=lambda x: -x['pts'])

# revir (takım bazında)
M = {w['week']: box_weeks.week_missed(w) for w in box_weeks.weeks(A.week)}
rv = collections.defaultdict(lambda: {'missed': 0, 'plan': 0, 'pl': collections.Counter()})
for w in M.values():
    for t, v in w.items():
        rv[t]['missed'] += v['missed']; rv[t]['plan'] += v['plan']
        for p in v['players']:
            if p['missed']: rv[t]['pl'][p['player']] += p['missed']
revir = sorted([{'team': sh(t), 'missed': o['missed'], 'plan': o['plan'], 'pct': round(100 * o['missed'] / max(1, o['plan'])),
                 'top': o['pl'].most_common(2), 'week_missed': M[A.week][t]['missed'], 'week_plan': M[A.week][t]['plan'],
                 'week_top': [(p['player'], p['missed']) for p in sorted(M[A.week][t]['players'], key=lambda p: -p['missed']) if p['missed']][:2]}
                for t, o in rv.items()], key=lambda x: -x['missed'])

# tek hafta rekorları
records = []
for c in ['pts', 'reb', 'ast', 'tpm', 'blk', 'stl', 'fg', 'ft']:
    best = max(((w['week'], t, v[c]) for w in W for t, v in w['teams'].items()), key=lambda x: x[2])
    records.append({'cat': c, 'team': sh(best[1]), 'value': best[2], 'week': best[0], 'new': int(best[0] == A.week)})
gp_avg = {w['week']: round(sum(t['gp'] for t in w['teams'].values()) / len(w['teams']), 1) for w in W}

json.dump({'week': A.week, 'range': f"{wk['start']}..{wk['end']}", 'power': power, 'teams': teams, 'dropped_injured': dropped_injured,
           'waiver': waiver[:8], 'faab_top': faab_top, 'bench': bench, 'revir': revir, 'records': records, 'mac_basina_ort': gp_avg},
          sys.stdout, ensure_ascii=False, indent=1)
