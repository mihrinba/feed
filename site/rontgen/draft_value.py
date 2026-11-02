"""Draft karnesi için hesap: oyuncu başına maç başı değer, o değerin draft fiyat eğrisindeki karşılığı ve kâr.

    python3 site/rontgen/draft_value.py > draftval.json

Değer = maç başı 9 kategori z-skoru toplamı (havuz: maç başı 12+ dk). n'inci sıradaki sağlam oyuncunun "değeri" =
draft'ta ödenen n'inci en yüksek fiyat. Kâr = değer − ödenen. Sakat sayılan (IL'de, hiç oynamamış, takımının 2+ maçını
koç kararı dışında kaçırmış) oyuncular hariç ("out" listesinde nedeniyle).
"""
import json, math, os, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'lib'))
from core import norm  # noqa: E402
from seasons import LEAGUE, BOX  # noqa: E402
box=[json.loads(l) for l in open(BOX)]
draft=json.load(open(os.path.join(LEAGUE,'draft.json')))['players']
ros=json.load(open(os.path.join(LEAGUE,'rosters.json')))
league={t.lower():t for t in ros['teams']}
il={norm(n) for v in (ros.get('il') or {}).values() for n in v}
S=["min","pts","reb","ast","stl","blk","tpm","fgm","fga","ftm","fta","tov"]
tg=collections.defaultdict(set); tot={}; coach=collections.Counter(); inj=collections.defaultdict(list); team={}
for r in box:
    tg[r['team']].add(r['gid']); team[r['name']]=r['team']
    if r.get('played'):
        o=tot.setdefault(r['name'],{'gp':0,**{c:0 for c in S}}); o['gp']+=1
        for c in S: o[c]+=r[c] or 0
    elif 'COACH' in (r.get('dnp') or ''): coach[r['name']]+=1
    else: inj[r['name']].append(r.get('dnp'))
def missed(n):
    gp=tot.get(n,{}).get('gp',0); return len(tg[team[n]])-gp-coach[n] if n in team else 99
pool=[(n,t) for n,t in tot.items() if t['min']/t['gp']>=12]
lg={'fg':sum(t['fgm'] for _,t in pool)/sum(t['fga'] for _,t in pool),'ft':sum(t['ftm'] for _,t in pool)/sum(t['fta'] for _,t in pool)}
def raw(t):
    g=t['gp']; return {'fg':(t['fgm']-lg['fg']*t['fga'])/g,'ft':(t['ftm']-lg['ft']*t['fta'])/g,'tov':-t['tov']/g,**{c:t[c]/g for c in ('tpm','pts','reb','ast','stl','blk')}}
R={n:raw(t) for n,t in pool}; val={n:0 for n in R}; zc={n:{} for n in R}
for c in ('fg','ft','tpm','pts','reb','ast','stl','blk','tov'):
    v=[r[c] for r in R.values()]; m=sum(v)/len(v); sd=math.sqrt(sum((x-m)**2 for x in v)/len(v)) or 1
    for n,r in R.items(): z=(r[c]-m)/sd; val[n]+=z; zc[n][c]=round(z,2)
bynorm={norm(n):n for n in set(team)|set(tot)}
rows=[];out=[]
for p in draft:
    n=bynorm.get(norm(p['name'])); tm=league.get(p['team'].lower(),p['team'])
    why=None
    if not n or n not in tot: why='hiç oynamadı'
    elif norm(n) in il: why='IL'
    elif missed(n)>=2: why=f"{missed(n)} maç kaçırdı"
    elif n not in val: why='<12 dk'
    if why: out.append((p['name'],tm,p['price'],why)); continue
    t=tot[n]; g=t['gp']; rows.append({'dname':p['name'],'name':n,'team':tm,'price':p['price'],'val':val[n],'gp':g,'pg':{c:round(t[c]/g,1) for c in ('pts','reb','ast','stl','blk','tpm','tov','min')},'fg':round(t['fgm']/max(1,t['fga']),3),'ft':round(t['ftm']/max(1,t['fta']),3),'z':zc[n]})
# healthy pool ranking -> price curve from all draft prices
healthy=sorted([n for n in val if missed(n)<2 and norm(n) not in il],key=lambda n:-val[n])
prices=sorted([p['price'] for p in draft],reverse=True)
rank={n:i for i,n in enumerate(healthy)}
for r in rows:
    i=rank[r['name']]; r['worth']=prices[i] if i<len(prices) else 0; r['surplus']=r['worth']-r['price']; r['rank']=i+1
json.dump({'rows':rows,'out':out,'total':len(draft),'through':max(r['date'] for r in box)},sys.stdout,ensure_ascii=False)
