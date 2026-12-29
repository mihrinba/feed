"""Eşleşme tahmini ne kadar doğru, z toplamı ne kadar iyi gösterge (Serhat 29 Ara 04:22). Hafta başı projeksiyonunun (proj_hist + kilitli kadrolar)
beklenen kategori skoru ve projeksiyon z farkı ↔ gerçek eşleşme skoru; favori kazanma oranı, söylenen kazanma olasılığının kalibrasyonu.
  python3 tools/mu_tahmin_eval.py"""
import sys,json,math,statistics as st,io,contextlib
sys.path.insert(0,'tools'); sys.path.insert(0,'collectors'); sys.path.insert(0,'lib')
import proj_eval as PE
sys.path.insert(0,'tools'); import z_vs_skor as ZS
CN=['pts','reb','ast','stl','blk','tpm','tov','fgm','fga','ftm','fta']
rows=[]
for n in (5,6,7,8,9):
    with contextlib.redirect_stdout(io.StringIO()): r=PE.evaluate(n)
    W=list(PE.WINS)
    snap=json.load(open(f'data/nba/2026-27/proj_hist/W{n}.json')); P=snap['players']
    wf=json.load(open(f'data/league/2026-27/sources/manual/weeks/W{n}.json'))
    lu={t:[s['player'] for s in sl if s.get('starter')] for t,sl in wf['lineups'].items()}
    T={}
    for t,L in lu.items():
        s={k:0.0 for k in CN}
        for p in L:
            x=P.get(p)
            if x:
                for k in CN: s[k]+=x['tot'].get(k,0)
        s['fg']=s['fgm']/max(s['fga'],1); s['ft']=s['ftm']/max(s['fta'],1); T[t]=s
    z=ZS.zs(T); zt={t:sum(v.values()) for t,v in z.items()}
    act=wf['teams']; za=ZS.zs(act); zat={t:sum(v.values()) for t,v in za.items()}
    det=r['matchups']['detail']
    sch=json.load(open('data/league/2026-27/schedule.json'))['weeks'][str(n)]['matchups']
    for i,(a,b) in enumerate(sch):
        w,l=ZS.score(act[a],act[b])
        wp,y,e,rr=W[i] if i<len(W) else (None,None,None,None)
        d_=next(x for x in det if x['a']==a and x['b']==b); w,l=d_['real']
        rows.append(dict(n=n,a=a,b=b,exp=e,wp=wp,real=w,realb=l,zp=zt[a]-zt[b],za=zat[a]-zat[b]))
def corr(x,y):
    mx,my=st.mean(x),st.mean(y);sx=math.sqrt(sum((v-mx)**2 for v in x));sy=math.sqrt(sum((v-my)**2 for v in y));return sum((a-mx)*(b-my) for a,b in zip(x,y))/(sx*sy)
R=[r for r in rows if r['exp'] is not None]
print('eşleşme',len(R))
# exp is expected cats for a? check by comparing with real
diff=[r['real']-r['realb'] for r in R]
expd=[2*r['exp']-9 for r in R]
print('beklenen skor farkı ↔ gerçek skor farkı korelasyon',round(corr(expd,diff),2))
print('beklenen kategori hata (ort mutlak)',round(st.mean(abs(r['exp']-r['real']) for r in R),2))
print('sadece ortalama (4.5) tahmin hatası',round(st.mean(abs(4.5-r['real']) for r in R),2))
dec=[r for r in R if r['real']!=r['realb']]
print('favori kazandı (beklenen>4.5):',sum((r['exp']>4.5)==(r['real']>r['realb']) for r in dec),'/',len(dec))
print('proj z farkı ↔ gerçek skor farkı',round(corr([r['zp'] for r in R],diff),2),'· z favorisi kazandı',sum((r['zp']>0)==(r['real']>r['realb']) for r in dec),'/',len(dec))
print('proj z farkı ↔ beklenen skor farkı',round(corr([r['zp'] for r in R],expd),2))
print('gerçek z farkı ↔ gerçek skor',round(corr([r['za'] for r in R],diff),2))
# calibration by expected bucket
for lo,hi in ((4.5,5.25),(5.25,6),(6,9.1)):
    g=[r for r in R if lo<=max(r['exp'],9-r['exp'])<hi]
    if g:
        fav=[ (r['real'] if r['exp']>=4.5 else r['realb']) for r in g]
        won=sum(1 for r in g if (r['exp']>=4.5 and r['real']>r['realb']) or (r['exp']<4.5 and r['realb']>r['real']))
        print(f"  favori beklenen {lo}-{hi}: {len(g)} eşleşme · ort. beklenen {st.mean(max(r['exp'],9-r['exp']) for r in g):.2f} · ort. gerçek {st.mean(fav):.2f} · favori kazandı {won}/{len(g)} · söylenen kazanma ort %{100*st.mean(max(r['wp'],1-r['wp']) for r in g):.0f}")
# per-week
for n in (5,6,7,8,9):
    g=[r for r in R if r['n']==n]; print(f"  W{n}: beklenen↔gerçek kor {corr([2*r['exp']-9 for r in g],[r['real']-r['realb'] for r in g]):+.2f} · hata {st.mean(abs(r['exp']-r['real']) for r in g):.2f}")
