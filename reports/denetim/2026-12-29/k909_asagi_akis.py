import sys,json,copy,collections,io,contextlib,os,statistics as st,random
sys.path.insert(0,'tools'); sys.path.insert(0,'collectors'); sys.path.insert(0,'lib')
import proj_eval as PE
from weeks import calendar
C=calendar(); box=[json.loads(l) for l in open('data/nba/2026-27/box.jsonl')]
CN=['pts','reb','ast','stl','blk','tpm','tov','fgm','fga','ftm','fta']
def season_avg(a):
    S=collections.defaultdict(list)
    for r in box:
        if r['date']<a and r.get('played',True) and (r.get('min') or 0)>0: S[r['name']].append(r['min'])
    return {n:sum(v)/len(v) for n,v in S.items() if len(v)>=5}
def blended(snap,k,sa):
    s=copy.deepcopy(snap)
    for n,x in s['players'].items():
        if not isinstance(x,dict) or n not in sa or not x.get('min'): continue
        nm=(1-k)*x['min']+k*sa[n]; f=nm/x['min']
        x['tot']={c:v*f for c,v in x['tot'].items()}; x['min']=nm
        x['days']=[[d[0],d[1],(1-k)*d[2]+k*sa[n]]+list(d[3:]) if len(d)>2 else d for d in x.get('days',[])]
    return s
orig=PE.PJ.load
res={}
for k in (0.0,0.4):
    tot=[];bri=[];exp=[];teamerr=collections.defaultdict(list)
    for w in (5,6,7,8,9):
        a,b=[d.isoformat() for d in C.week_range(w)]
        snap=json.load(open(f'data/nba/2026-27/proj_hist/W{w}.json')); sa=season_avg(a); sb=blended(snap,k,sa)
        # 1) total minutes per player-week incl DNP
        act=collections.Counter()
        for r in box:
            if a<=r['date']<=b: act[r['name']]+=(r.get('min') or 0) if r.get('played',True) else 0
        for n,x in sb['players'].items():
            if not isinstance(x,dict) or n not in sa or not x.get('g_sched'): continue
            pm=x['g']*x['min']
            tot.append((pm-act[n], n, w))
        # 2) downstream via proj_eval with blended snapshot
        PE.PJ.load=lambda p,d=None,_sb=sb,_w=w: _sb if p.endswith(f'proj_hist/W{_w}.json') or p.endswith(f'W{_w}.json') and 'proj_hist' in p else orig(p,d)
        with contextlib.redirect_stdout(io.StringIO()): r=PE.evaluate(w)
        PE.PJ.load=orig
        bri+= [(q-y)**2 for q,y in PE.PROBS]; exp+=[abs(e-rr) for _,_,e,rr in PE.WINS]
    res[k]=dict(tot=tot,bri=bri,exp=exp)
    E=[t[0] for t in tot]
    print(f"k={k}: oyuncu-hafta toplam dakika (DNP dahil) ort. mutlak hata {st.mean(abs(e) for e in E):.2f} · sapma {st.mean(E):+.2f} · n {len(E)} | kategori Brier {st.mean(bri):.4f} (n {len(bri)}) | beklenen skor hatası {st.mean(exp):.3f}")
# paired bootstrap by player for total-minutes MAE diff
A={(n,w):abs(e) for e,n,w in res[0.0]['tot']}; B={(n,w):abs(e) for e,n,w in res[0.4]['tot']}
keys=[k for k in A if k in B]; byp=collections.defaultdict(list)
for kk in keys: byp[kk[0]].append(A[kk]-B[kk])
P=list(byp); rnd=random.Random(1); bs=[]
for _ in range(2000):
    s=[x for p in (rnd.choice(P) for _ in P) for x in byp[p]]; bs.append(st.mean(s))
bs.sort(); print('toplam dakika hatası iyileşme (0 − 0,4):',round(st.mean(x for p in P for x in byp[p]),3),'GA',round(bs[50],3),round(bs[1949],3))
# by week brier diff
for lab,lo,hi in (('<18',0,18),('18-28',18,28),('28+',28,99)):
    for k in (0.0,0.4):
        pass
snapm={}
for w in (5,6,7,8,9):
    for n,x in json.load(open(f'data/nba/2026-27/proj_hist/W{w}.json'))['players'].items():
        if isinstance(x,dict): snapm[(n,w)]=x.get('min',0)
for lab,lo,hi in (('<18',0,18),('18-28',18,28),('28+',28,99)):
    for k in (0.0,0.4):
        E=[e for e,n,w in res[k]['tot'] if lo<=snapm.get((n,w),0)<hi]
        print(f"  {lab} k={k}: toplam dk hata {st.mean(abs(e) for e in E):.2f} sapma {st.mean(E):+.2f} n {len(E)}")
