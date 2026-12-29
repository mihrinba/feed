"""Projeksiyonun geriye dönük ölçümü (Serhat 29 Ara 00:35): proj_hist/W*.json (hafta başı donmuş) ↔ box.jsonl. Maç sayısı, toplamlar, kategori kategori;
basit taban (sezon ortalaması × programdaki maç) ile karşılaştırma.  python3 tools/proj_backtest.py"""
import json,collections,sys,math
sys.path.insert(0,'lib')
from weeks import calendar
C=calendar(); rng=C.week_range
box=[json.loads(l) for l in open('data/nba/2026-27/box.jsonl')]
CN=['pts','reb','ast','stl','blk','tpm','tov','fgm','fga','ftm','fta']
def agg(rows):
    s=collections.Counter()
    for r in rows:
        for k in CN: s[k]+=r.get(k,0) or 0
    return s
out={}
for w in (5,6,7,8,9):
    H=json.load(open(f'data/nba/2026-27/proj_hist/W{w}.json')); PL=H['players']
    a,b=rng(w); a=a.isoformat() if hasattr(a,'isoformat') else a; b=b.isoformat() if hasattr(b,'isoformat') else b
    played=collections.defaultdict(list); before=collections.defaultdict(list)
    for r in box:
        if not (r.get('played',True) and (r.get('min') or 0)>0): continue
        if a<=r['date']<=b: played[r['name']].append(r)
        elif r['date']<a: before[r['name']].append(r)
    rows=[]
    for n,x in PL.items():
        if not isinstance(x,dict) or 'g' not in x: continue
        act=agg(played[n]); g=len(played[n])
        bp=before[n]; base=None
        if len(bp)>=5:
            s=agg(bp); base={k:s[k]/len(bp)*x.get('g_sched',0) for k in CN}; base['g']=x.get('g_sched',0)
        rows.append((n,x,act,g,base))
    out[w]=rows
def stat(w,rows,k):
    P=[];A=[];B=[]
    for n,x,act,g,base in rows:
        p=x['g'] if k=='g' else x['tot'].get(k,0); av=g if k=='g' else act[k]
        P.append(p);A.append(av);B.append(base[k] if base else None)
    sp,sa=sum(P),sum(A)
    mae=sum(abs(p-a) for p,a in zip(P,A))/len(P)
    mb=[(b,a) for b,a in zip(B,A) if b is not None]; mp=[(p,a) for p,a,b in zip(P,A,B) if b is not None]
    maeb=sum(abs(b-a) for b,a in mb)/len(mb); maep=sum(abs(p-a) for p,a in mp)/len(mp)
    n=len(P); mp_=sp/n; ma_=sa/n
    cov=sum((p-mp_)*(a-ma_) for p,a in zip(P,A)); vp=sum((p-mp_)**2 for p in P); va=sum((a-ma_)**2 for a in A)
    r=cov/math.sqrt(vp*va) if vp and va else 0
    return sp/sa if sa else 0, r, maep, maeb, len(mp)
print("hafta | kat | toplam biz/gerçek | korelasyon | ort. mutlak hata biz | basit (sezon ort × program) | n")
for w,rows in out.items():
    for k in ['g','pts','reb','ast','stl','blk','tpm','tov']:
        ra,r,mp,mb,n=stat(w,rows,k)
        print(f"W{w} | {k:3} | {ra:.3f} | {r:.2f} | {mp:.2f} | {mb:.2f} | {n}")
# pooled per category & pct
print('--- havuz W8-W9 (v14) ve tüm')
for ws in ((8,9),(5,6,7,8,9)):
    for k in ['g','pts','reb','ast','stl','blk','tpm','tov']:
        P=A=0; E=Eb=0; N=0
        for w in ws:
            for n,x,act,g,base in out[w]:
                if not base: continue
                p=x['g'] if k=='g' else x['tot'].get(k,0); av=g if k=='g' else act[k]; b=base[k]
                P+=p;A+=av;E+=abs(p-av);Eb+=abs(b-av);N+=1
        print(ws,k,f"oran {P/A:.3f} hata biz {E/N:.2f} basit {Eb/N:.2f} iyileşme %{100*(1-E/Eb):.0f}")
# per-game ratio among players who played (as before) per category
print('--- maç başı (oynayanlar, 2+ maç)')
for k in ['pts','reb','ast','stl','blk','tpm','tov']:
    for w,rows in out.items():
        po=pa=0;e=0;m=0
        for n,x,act,g,base in rows:
            if g<2 or not x['g']: continue
            pg=x['tot'][k]/x['g']; po+=pg*g; pa+=act[k]; e+=abs(pg-act[k]/g); m+=1
        print(f"  {k} W{w}: oran {po/pa:.3f} · oyuncu başı ort. mutlak hata {e/m:.2f}/maç ({m})")
# pct: team-level? FG FT ratio pooled
for w,rows in out.items():
    fo=fa=po=pa=0; f2=f3=0
    for n,x,act,g,base in rows:
        if g<2 or not x['g']: continue
        t=x['tot']; s=g/x['g']
        fo+=t['fgm']*s; fa+=t['fga']*s; po+=act['fgm']; pa+=act['fga']; f2+=t['ftm']*s; f3+=t['fta']*s
    print(f"  FG% W{w}: biz {fo/fa:.3f} gerçek {po/pa:.3f}")
print('--- maç sayısı, oyuncu grubuna göre (W8-W9)')
for lo,hi,lab in ((28,99,'28+ dk'),(20,28,'20-28 dk'),(0,20,'<20 dk')):
    P=A=E=N=0; inj=0
    for w in (8,9):
        a,b=rng(w); a=a.isoformat(); 
        for n,x,act,g,base in out[w]:
            bp=[r for r in box if r['name']==n and r['date']<a and r.get('played',True) and (r.get('min') or 0)>0] if False else None
            m=x.get('min',0)
            if not (lo<=m<hi): continue
            P+=x['g'];A+=g;E+=abs(x['g']-g);N+=1
    print(f"  {lab}: {N} · beklenen {P:.0f} maç, oynanan {A} · oran {P/A:.3f} · oyuncu başı hata {E/N:.2f}")

# --- Dakika (Serhat 29 Ara 03:19): maç başı planlanan dakika ↔ oynanan dakika (oynanan maçlar); taban: sezon ortalaması ve son 14 gün
print('--- dakika (oynanan maçlar, maç başı)')
for w in (5,6,7,8,9):
    H=json.load(open(f'data/nba/2026-27/proj_hist/W{w}.json'))['players']
    a,b=[d.isoformat() for d in rng(w)]
    from datetime import date, timedelta
    a14=(date.fromisoformat(a)-timedelta(days=14)).isoformat()
    G=collections.defaultdict(list); S=collections.defaultdict(list); R=collections.defaultdict(list)
    for r in box:
        if not (r.get('played',True) and (r.get('min') or 0)>0): continue
        if a<=r['date']<=b: G[r['name']].append(r)
        elif r['date']<a:
            S[r['name']].append(r['min'])
            if r['date']>=a14: R[r['name']].append(r['min'])
    for lo,hi,lab in ((28,99,'28+'),(20,28,'20-28'),(0,20,'<20')):
        e=es=er=bias=n=0; big=0
        for nm,x in H.items():
            if not isinstance(x,dict) or nm not in G or len(S[nm])<5 or not (lo<=x.get('min',0)<hi): continue
            day={d[0]:d[2] for d in x.get('days',[]) if len(d)>2}
            sa=sum(S[nm])/len(S[nm]); ra=sum(R[nm])/len(R[nm]) if R[nm] else sa
            for r in G[nm]:
                pm=day.get(r['date'],x['min']); m=r['min']
                e+=abs(pm-m); es+=abs(sa-m); er+=abs(ra-m); bias+=pm-m; n+=1; big+=abs(pm-m)>=8
        if n: print(f"  W{w} {lab:>5} dk: {n} maç · hata biz {e/n:.1f} · sezon ort {es/n:.1f} · son 14 gün {er/n:.1f} · sapma {bias/n:+.1f} · 8+ dk ıskalanan %{100*big/n:.0f}")
