import json,collections,subprocess,sys,statistics as st,datetime as dt
sys.path.insert(0,'lib'); sys.path.insert(0,'collectors')
import avail as AV
from weeks import calendar
C=calendar(); box=[json.loads(l) for l in open('data/nba/2026-27/box.jsonl')]
S=json.load(open('data/nba/2026-27/raw/espn_schedule_cache.json'))
def team_games(team,a,b):
    out=[]
    for d,G in S.items():
        ds=f"{d[:4]}-{d[4:6]}-{d[6:]}"
        if a<=ds<=b:
            for g in G:
                if team in (g['home'],g['away']): out.append(ds)
    return sorted(out)
def at(path,when):
    h=subprocess.check_output(['git','log','-1','--format=%h',f'--before={when}','--',path]).decode().strip()
    return json.loads(subprocess.check_output(['git','show',f'{h}:{path}'])) if h else None
byp=collections.defaultdict(list)
for r in box: byp[r['name']].append(r)
res=[]
for w in (5,6,7,8,9):
    H=json.load(open(f'data/nba/2026-27/proj_hist/W{w}.json')); P=H['players']; made=H['made']
    inj={i['name']:i for i in (at('data/nba/2026-27/raw/espn_injuries.json',made) or []) if isinstance(i,dict)}
    pst=(at('data/nba/2026-27/player_state.json',made) or {}).get('players',{})
    a,b=[d.isoformat() for d in C.week_range(w)]; today=dt.date.fromisoformat(a)
    for n,x in P.items():
        if not isinstance(x,dict) or x.get('min',0)<20 or not x.get('g_sched') or n not in inj: continue
        e=inj[n]; L=sorted(byp[n],key=lambda r:r['date'])
        team=(L[-1].get('team') if L else None)
        prior=[r for r in L if r['date']<a]; pl=[r for r in prior if r.get('played',True) and (r.get('min') or 0)>0]
        mpg=sum(r['min'] for r in pl)/len(pl) if pl else 0
        # missed before window: team games since last played
        last=pl[-1]['date'] if pl else None
        missed=len([d for d in team_games(team,last or '2026-10-01',(today-dt.timedelta(days=1)).isoformat()) if d>(last or '')]) if team else 0
        ks,kd,f=AV.factors(e,None,today,missed,mpg)
        tg=team_games(team,a,b) if team else []
        offd={str(d) for d in (AV.out_days(e,[dt.date.fromisoformat(d) for d in tg],today) or [])}
        bk=(pst.get(n) or {}).get('return') or (e.get('return') if e.get('status')=='Out' else None)
        ie=str(e.get('return') or '')[:10]
        if e.get('status')=='Out' and bk and ie and ie>str(bk)[:10]: bk=ie
        bk=str(bk)[:10] if bk else None
        if ks=='out_far': f=[1,1,1]
        aj=0; exp=0
        for d in tg:
            if (bk and d<bk) or d in offd: continue
            exp+= f[aj] if aj<len(f) else 0.93; aj+=1
        res.append(dict(w=w,n=n,st=e.get('status'),ks=ks,kd=kd,old=x['g'],new=exp,gs=len(tg),act=sum(1 for r in L if a<=r['date']<=b and r.get('played',True) and (r.get('min') or 0)>0),short=e.get('short','')[:70],bk=bk))
        continue
        if not f: continue
        exp=sum(0 if d in offd else f[min(i,len(f)-1)] for i,d in enumerate(tg))
        act=sum(1 for r in L if a<=r['date']<=b and r.get('played',True) and (r.get('min') or 0)>0)
        res.append(dict(w=w,n=n,st=e.get('status'),ks=ks,kd=kd,old=x['g'],new=exp,gs=len(tg),act=act,short=e.get('short','')[:70]))
print('sakatlık raporundaki 20+ dk oyuncu-hafta:',len(res))
for lab,g in (('hepsi',res),('Out',[r for r in res if r['st']=='Out']),('Day-To-Day',[r for r in res if r['st']!='Out'])):
    print(f"{lab}: n {len(g)} · eski tahmin {sum(r['old'] for r in g):.0f} · bugünkü tablo {sum(r['new'] for r in g):.0f} · oynanan {sum(r['act'] for r in g)} · kare hata eski {st.mean((r['old']-r['act'])**2 for r in g):.2f} yeni {st.mean((r['new']-r['act'])**2 for r in g):.2f}")
by=collections.defaultdict(list)
for r in res: by[r['ks']].append(r)
for k,g in sorted(by.items(),key=lambda kv:-len(kv[1])):
    print(f"  {str(k):12} n {len(g):3} · tablo beklenen {sum(r['new'] for r in g)/max(1,sum(r['gs'] for r in g)):.2f}/maç · gerçek {sum(r['act'] for r in g)/max(1,sum(r['gs'] for r in g)):.2f}/maç")
for r in sorted(res,key=lambda r:-abs(r['new']-r['act']))[:10]:
    print(f"   W{r['w']} {r['n'][:18]:18} {r['ks']:11} eski {r['old']:.1f} yeni {r['new']:.1f} /{r['gs']} oynadı {r['act']} | {r['short']}")
