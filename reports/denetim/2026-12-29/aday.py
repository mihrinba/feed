import json,sys,random,collections
R,SP=sys.argv[1],sys.argv[2]; sys.path[:0]=[R+'/lib']
import tiers
tk=[json.loads(l) for m in (11,12) for l in open(f'{SP}/tk{m}.jsonl') if l.strip()]
ev=[json.loads(l) for m in (11,12) for l in open(f'{SP}/ev{m}.jsonl') if l.strip()]
last={}
for e in ev:
    if e['call'] not in last or e['evaluated_at']>=last[e['call']]['evaluated_at']: last[e['call']]=e
calls={}
for t in tk:
    v=t.get('view') or {}
    if not v.get('at'): continue
    calls.setdefault(f"{t['player']}|{v['at']}",(t['player'],v))
random.seed(11)
for key in ('ros_range','now_range'):
  for band in (["Top 20","Top 35"],["Top 35","Top 60"],["Top 60","Top 100"]):
    rows=[];fin=[]
    for cid,(p,v) in calls.items():
        if (v.get('rv') or 0)!=13 or v.get(key)!=band: continue
        e=last.get(cid)
        if not e or e.get('status') not in ('final','provisional') or e.get('rank') is None: continue
        lo=tiers.bounds(band[0],13)[0]; hi=tiers.bounds(band[1],13)[1]
        r=e['rank']; s=1 if r>hi else -1 if r<lo else 0
        rows.append((p,s)); 
        if e['status']=='final': fin.append((p,s))
    if not rows: continue
    def bt(rs):
        byp=collections.defaultdict(list)
        for p,s in rs: byp[p].append(s)
        ps=list(byp); B=[]
        for _ in range(2000):
            x=[s for q in random.choices(ps,k=len(ps)) for s in byp[q]]; B.append(sum(x)/len(x))
        B.sort(); return f"{sum(s for _,s in rs)/len(rs):+.2f} ({B[50]:+.2f} … {B[1949]:+.2f}; n={len(rs)}, oyuncu={len(ps)})"
    c=collections.Counter(s for _,s in rows)
    print(key,band,'içeride',c[0],'altında',c[1],'üstünde',c[-1],'net',bt(rows),'| kesin',bt(fin) if fin else '-')
