import json,collections,sys,statistics as st,random
sys.path.insert(0,'lib'); from weeks import calendar
C=calendar(); box=[json.loads(l) for l in open('data/nba/2026-27/box.jsonl')]
byp=collections.defaultdict(list)
for r in box:
    if r.get('played',True) and (r.get('min') or 0)>0: byp[r['name']].append(r)
res=collections.defaultdict(list)
for w in (5,6,7,8):
    H=json.load(open(f'data/nba/2026-27/proj_hist/W{w}.json'))['players']; a,_=[d.isoformat() for d in C.week_range(w)]
    b=[d.isoformat() for d in C.week_range(min(w+2,10))][1]     # the next ~3 weeks
    for n,x in H.items():
        if not isinstance(x,dict) or not x.get('g') or x.get('min',0)<20: continue
        pre=[r for r in byp[n] if r['date']<a]; post=[r for r in byp[n] if a<=r['date']<=b]
        if len(pre)<8 or len(post)<5: continue
        t=x['tot']; S=lambda L,k:sum(r[k] for r in L)
        for cat,(m,d) in {'fg':('fgm','fga'),'ft':('ftm','fta')}.items():
            if S(pre,d)<20 or S(post,d)<15 or not t.get(d): continue
            pj=t[m]/t[d]; se=S(pre,m)/S(pre,d); ac=S(post,m)/S(post,d)
            res[cat].append((pj,se,ac,S(post,d),n,w))
        for cat in ('reb','ast','stl','blk','tpm','pts'):
            pj=t[cat]/x['g']/x['min']; se=S(pre,cat)/S(pre,'min'); ac=S(post,cat)/S(post,'min')
            res[cat].append((pj,se,ac,S(post,'min'),n,w))
for cat,L in res.items():
    wsum=sum(z[3] for z in L)
    ep=sum(abs(z[0]-z[2])*z[3] for z in L)/wsum; es=sum(abs(z[1]-z[2])*z[3] for z in L)/wsum
    up=[z for z in L if z[0]>z[1]*1.03]   # projection notably above season
    if up:
        hit=sum(1 for z in up if abs(z[0]-z[2])<abs(z[1]-z[2]))
    print(f"{cat}: n {len(L)} · ağırlıklı hata projeksiyon {ep:.4f} / sezon {es:.4f} ({'proj iyi' if ep<es else 'sezon iyi'}) · proj sezonun %3+ üstünde: {len(up)} vaka, gelecek proj'e daha yakın {hit}/{len(up)}" + (f" · bu vakalarda gelecek ortalaması / proj {st.mean(z[2] for z in up)/st.mean(z[0] for z in up):.3f}, sezon/proj {st.mean(z[1] for z in up)/st.mean(z[0] for z in up):.3f}" if up else ''))
print('--- yukarı çekmeyi α ile kısma: proj\' = sezon + α (proj − sezon), yalnız proj > sezon; ayar W5–W6, test W7–W8')
def err(L,a,up_only=True):
    wsum=sum(z[3] for z in L); e=0
    for pj,se,ac,wt,n,w in L:
        p=se+a*(pj-se) if (pj>se or not up_only) else pj
        e+=abs(p-ac)*wt
    return e/wsum
for cat,L in res.items():
    tr=[z for z in L if z[5]<=6]; te=[z for z in L if z[5]>=7]
    best=min((err(tr,a),a) for a in [x/10 for x in range(0,13)])[1]
    print(f"  {cat}: ayarda en iyi α {best} · test hata α=1 {err(te,1):.4f} → α={best} {err(te,best):.4f} ({100*(1-err(te,best)/err(te,1)):+.1f}%)")
