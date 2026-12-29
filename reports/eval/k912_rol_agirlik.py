import json,collections,sys,statistics as st,random
sys.path.insert(0,'lib'); from weeks import calendar
C=calendar(); box=[json.loads(l) for l in open('data/nba/2026-27/box.jsonl')]
byp=collections.defaultdict(list)
for r in box:
    if r.get('played',True) and (r.get('min') or 0)>0: byp[r['name']].append(r)
for v in byp.values(): v.sort(key=lambda r:r['date'])
K={'reb':400,'blk':700,'ast':400,'stl':700}
def cases(weeks):
    out=[]
    for w in weeks:
        H=json.load(open(f'data/nba/2026-27/proj_hist/W{w}.json'))['players']; a,b=[d.isoformat() for d in C.week_range(w)]
        for n,x in H.items():
            if not isinstance(x,dict) or not x.get('g') or not x.get('min'): continue
            pre=[r for r in byp[n] if r['date']<a]
            if len(pre)<8: continue
            last=pre[-3:]; early=pre[:-3]
            m_l=sum(r['min'] for r in last)/3; m_e=sum(r['min'] for r in early)/len(early)
            if m_l-m_e<5: continue                      # role change: last 3 games +5 min
            # extend post-change window backwards while minutes stay high
            post=list(last)
            for r in reversed(early):
                if r['min']>=m_e+5: post.insert(0,r)
                else: break
            act=[r for r in byp[n] if a<=r['date']<=b]
            if not act: continue
            M=sum(r['min'] for r in pre); Mp=sum(r['min'] for r in post)
            out.append(dict(w=w,n=n,x=x,M=M,Mp=Mp,Cp={k:sum(r[k] for r in post) for k in K},act=act))
    return out
def err(cs,a,k):
    e=[]
    for c in cs:
        x=c['x']; pm=x['min']; r0=x['tot'][k]/x['g']/pm
        rn=(r0*(c['M']+K[k])+(a-1)*c['Cp'][k])/(c['M']+K[k]+(a-1)*c['Mp'])
        for r in c['act']:
            e.append(abs(rn*r['min']-r[k]))     # per played game, scaled to his actual minutes (isolates the rate)
    return st.mean(e),len(e)
tr=cases((5,6,7,8)); te=cases((9,))
print('rol değişikliği vakası: ayar',len(tr),'test',len(te))
for k in ('reb','blk','ast','stl'):
    row=[]
    for a in (1,1.5,2,3):
        row.append((a,round(err(tr,a,k)[0],3),round(err(te,a,k)[0],3)))
    print(k,row)
