import json,collections,subprocess,sys,statistics as st,random
sys.path.insert(0,'lib'); from weeks import calendar
C=calendar(); box=[json.loads(l) for l in open('data/nba/2026-27/box.jsonl')]
def at(path,when):
    h=subprocess.check_output(['git','log','-1','--format=%h',f'--before={when}','--',path]).decode().strip()
    return json.loads(subprocess.check_output(['git','show',f'{h}:{path}'])) if h else None
rows=[]
for w in (5,6,7,8,9):
    H=json.load(open(f'data/nba/2026-27/proj_hist/W{w}.json')); P=H['players']; made=H.get('made')
    inj=at('data/nba/2026-27/raw/espn_injuries.json',made) or []
    I={i['name']:i for i in inj if isinstance(i,dict)}
    a,b=[d.isoformat() for d in C.week_range(w)]
    played=collections.Counter(); dnp=collections.Counter(); teamg=collections.Counter()
    for r in box:
        if a<=r['date']<=b:
            if r.get('played',True) and (r.get('min') or 0)>0: played[r['name']]+=1
            else: dnp[r['name']]+=1
    for n,x in P.items():
        if not isinstance(x,dict) or not x.get('g_sched') or x.get('min',0)<20: continue
        i=I.get(n,{}); s=i.get('status') or 'sağlam'
        rows.append(dict(w=w,n=n,g=x['g'],gs=x['g_sched'],act=played[n],st=s,short=(i.get('short') or '')[:80],min=x['min']))
print('oyuncu-hafta (20+ dk):',len(rows))
tot=sum((r['g']-r['act'])**2 for r in rows)
for s in ('sağlam','Day-To-Day','Out'):
    g=[r for r in rows if r['st']==s]
    if not g: continue
    se=sum((r['g']-r['act'])**2 for r in g)
    print(f"{s:11}: {len(g):4} · beklenen {sum(r['g'] for r in g):6.0f} oynanan {sum(r['act'] for r in g):5} (oran {sum(r['g'] for r in g)/max(1,sum(r['act'] for r in g)):.3f}) · ort. hata {st.mean(abs(r['g']-r['act']) for r in g):.2f} · kare hata payı %{100*se/tot:.0f}")
# healthy: miss distribution
h=[r for r in rows if r['st']=='sağlam']
miss=[r for r in h if r['gs']-r['act']>=1]
print('sağlam olup en az 1 maç kaçıran: %',round(100*len(miss)/len(h)),'· 2+ kaçıran %',round(100*sum(1 for r in h if r['gs']-r['act']>=2)/len(h)))
print('sağlam beklenen p ort', round(sum(r['g'] for r in h)/sum(r['gs'] for r in h),3),'gerçek oynama oranı',round(sum(r['act'] for r in h)/sum(r['gs'] for r in h),3))
# calibration by predicted rate bins (all)
for lo,hi in ((0,.2),(.2,.5),(.5,.8),(.8,.9),(.9,.95),(.95,1.01)):
    g=[r for r in rows if lo<=r['g']/r['gs']<hi]
    if g: print(f"  tahmin oranı {lo:.2f}-{hi:.2f}: {len(g):4} · dedik {sum(r['g'] for r in g)/sum(r['gs'] for r in g):.3f} oynadı {sum(r['act'] for r in g)/sum(r['gs'] for r in g):.3f}")
# Out / DTD details: biggest misses
for s in ('Out','Day-To-Day'):
    g=sorted([r for r in rows if r['st']==s],key=lambda r:-abs(r['g']-r['act']))[:8]
    print(s,'en büyük ıskalar:'); [print(f"   W{r['w']} {r['n'][:20]:20} dedik {r['g']:.1f}/{r['gs']} oynadı {r['act']} | {r['short']}") for r in g]
json.dump(rows,open('/home/claude/work/gp_rows.json','w'))
