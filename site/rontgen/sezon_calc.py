"""Sezon ara raporu hesapları (Serhat 30 Kas): takas değerleri, menajer karnesi bileşenleri, playoff simülasyonu.

    python3 site/rontgen/sezon_calc.py <klasör>   # klasörde draftval.json ve factsv2_6.json'un bir üst klasörü beklenir; trades.json, card.json, playoff.json yazar
"""
import json,math,collections,random,sys,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; SC=sys.argv[1].rstrip('/')+'/' if len(sys.argv)>1 else './'
sys.path.insert(0,R+'lib')
box=[json.loads(l) for l in open(R+'data/nba/2026-27/box.jsonl')]
S=["min","pts","reb","ast","stl","blk","tpm","fgm","fga","ftm","fta","tov"]
tot={}
for r in box:
    if r.get('played'):
        o=tot.setdefault(r['name'],{'gp':0,**{c:0 for c in S}}); o['gp']+=1
        for c in S: o[c]+=r[c] or 0
pool=[t for t in tot.values() if t['min']/t['gp']>=12]
lfg=sum(t['fgm'] for t in pool)/sum(t['fga'] for t in pool); lft=sum(t['ftm'] for t in pool)/sum(t['fta'] for t in pool)
def raw1(t,g):
    return {'fg':(t['fgm']-lfg*t['fga'])/g,'ft':(t['ftm']-lft*t['fta'])/g,'tov':-t['tov']/g,**{c:t[c]/g for c in ('tpm','pts','reb','ast','stl','blk')}}
RW=[raw1(t,t['gp']) for t in pool]
C=('fg','ft','tpm','pts','reb','ast','stl','blk','tov')
mu={c:sum(r[c] for r in RW)/len(RW) for c in C}; sd={c:math.sqrt(sum((r[c]-mu[c])**2 for r in RW)/len(RW)) for c in C}
def zgame(r):  # one game's z sum relative to per-game mean
    t={c:r.get(c) or 0 for c in S}; x=raw1(t,1); return sum((x[c]-mu[c])/sd[c] for c in C)
def pgz(n):
    t=tot.get(n); 
    if not t: return None
    x=raw1(t,t['gp']); return sum((x[c]-mu[c])/sd[c] for c in C)
def since(n,d):
    g=[r for r in box if r['name']==n and r.get('played') and r['date']>d]
    return len(g), sum(zgame(r) for r in g)
P=json.load(open(R+'data/nba/2026-27/proj_week.json'))['players']
def ros(n):
    r=(P.get(n) or {}).get('ros') or {}; return r.get('rank'), r.get('v')
trades=[("10 Kas","2026-11-10","The Monk",["Myles Turner","Peyton Watson"],"UC",["Julian Champagnie","Franz Wagner"]),
("17 Kas","2026-11-17","Underwood",["Zach LaVine"],"SRTKLR",["Lauri Markkanen"]),
("21 Kas","2026-11-21","Underwood",["Matisse Thybulle","Neemias Queta","Davion Mitchell"],"Wonderkid",["Jordan Goodwin","Robert Williams III","Chet Holmgren"]),
("24 Kas","2026-11-24","SRTKLR",["De'Anthony Melton","Darius Garland","Ajay Mitchell"],"TheHouseNegroCollective",["Darryn Peterson","Aday Mara","Kyshawn George"]),
("27 Kas","2026-11-27","Underwood",["Moussa Diabate"],"Emekli",["Davion Mitchell"]),
("28 Kas","2026-11-28","UC",["RJ Barrett"],"Nevermind",["Nic Claxton"])]
out=[]
for lab,d,a,ga,b,gb in trades:
    def side(L):
        return [{"n":n,"pgz":round(pgz(n) or 0,2),"since":since(n,d),"ros":ros(n)} for n in L]
    A,B=side(ga),side(gb)
    out.append({"date":lab,"a":a,"a_got":A,"b":b,"b_got":B,
      "a_since":round(sum(x['since'][1] for x in A),1),"b_since":round(sum(x['since'][1] for x in B),1),
      "a_ros":round(sum((x['ros'][1] or 0) for x in A),2),"b_ros":round(sum((x['ros'][1] or 0) for x in B),2)})
json.dump(out,open(SC+'trades.json','w'),ensure_ascii=False,indent=1)
for t in out:
    print(t['date'],t['a'],[(x['n'],x['pgz'],x['since'],x['ros']) for x in t['a_got']],t['a_since'],t['a_ros'])
    print('   ',t['b'],[(x['n'],x['pgz'],x['since'],x['ros']) for x in t['b_got']],t['b_since'],t['b_ros'])

# ---- manager card
D=json.load(open(SC+'../draftval.json'))
dr=json.load(open(R+'data/league/2026-27/draft.json'))['players']
ROS=json.load(open(R+'data/league/2026-27/rosters.json'))
teams=list(ROS['teams'])
lk={t.lower():t for t in teams}; lk.update({'thnc':'TheHouseNegroCollective','game time':'Game Time Decision','gtd':'Game Time Decision','the house negro collective':'TheHouseNegroCollective'})
from core import norm
byn={norm(n):n for n in tot}
draft_tot=collections.defaultdict(float); draft_best={}; draft_bust={}
for p in dr:
    t=lk.get(p['team'].lower(),p['team']); n=byn.get(norm(p['name']))
    v=(pgz(n) or 0)*tot[n]['gp'] if n else 0
    draft_tot[t]+=v
    if v>draft_best.get(t,(None,-1e9))[1]: draft_best[t]=(p['name'],v,p['price'])
    if p['price']>=25 and (draft_bust.get(t) is None or v<draft_bust[t][1]): draft_bust[t]=(p['name'],v,p['price'])
M=json.load(open(R+'data/league/2026-27/transactions.json'))['moves']
adds=collections.defaultdict(list)
for m in M:
    if m['type']=='add': adds[m['team']].append(m)
drops=collections.Counter(m['team'] for m in M if m['type']=='drop')
waiver_val=collections.defaultdict(float); waiver_best={}
for t,L in adds.items():
    for m in L:
        n=byn.get(norm(m['player']))
        if not n: continue
        # production while on this team: games after add until a later drop by same team
        dd=[x['date'] for x in M if x['team']==t and x['type']=='drop' and x['player']==m['player'] and x['date']>=m['date']]
        end=min(dd) if dd else '9999'
        g=[r for r in box if r['name']==n and r.get('played') and m['date']<r['date']<=end]
        v=sum(zgame(r) for r in g); waiver_val[t]+=v
        if v>waiver_best.get(t,(None,-1e9))[1]: waiver_best[t]=(m['player'],v,m.get('faab'))
spent=collections.Counter(); 
for t,L in adds.items(): spent[t]=sum(m.get('faab') or 0 for m in L)
tr=collections.defaultdict(float)
for x in out:
    d_since=x['a_since']-x['b_since']; d_ros=x['a_ros']-x['b_ros']
    tr[x['a']]+=d_since+20*d_ros; tr[x['b']]-=d_since+20*d_ros
F=json.load(open(SC+'../factsv2_6.json'))
ap={ {'GTD':'Game Time Decision','Y. Bloods':'Young Bloods','THNC':'TheHouseNegroCollective'}.get(p['team'],p['team']) :p for p in F['power']}
rev={ {'GTD':'Game Time Decision','Y. Bloods':'Young Bloods','THNC':'TheHouseNegroCollective'}.get(r['team'],r['team']):r for r in F['revir']}
card={}
for t in teams:
    card[t]={'draft':round(draft_tot[t],1),'draft_best':draft_best.get(t),'draft_bust':draft_bust.get(t),'waiver':round(waiver_val[t],1),'waiver_best':waiver_best.get(t),
             'adds':len(adds[t]),'faab':spent[t],'trade':round(tr.get(t,0),1),'ntr':sum(1 for x in out if t in (x['a'],x['b'])),
             'ap':ap.get(t,{}).get('ap'),'aps':ap.get(t,{}).get('aps'),'haram':ap.get(t,{}).get('haram_sezon'),'rec':ap.get(t,{}).get('rec'),
             'cat_best':ap.get(t,{}).get('cat_best'),'cat_worst':ap.get(t,{}).get('cat_worst'),'missed_pct':(rev.get(t) or {}).get('pct')}
json.dump(card,open(SC+'card.json','w'),ensure_ascii=False,indent=1)
for t,c in sorted(card.items(),key=lambda kv:-kv[1]['draft']): print(t[:12].ljust(12), c['draft'], c['draft_best'] and (c['draft_best'][0],round(c['draft_best'][1]),c['draft_best'][2]), c['draft_bust'] and (c['draft_bust'][0],round(c['draft_bust'][1]),c['draft_bust'][2]),'| W',c['waiver'],c['waiver_best'] and (c['waiver_best'][0],round(c['waiver_best'][1]),c['waiver_best'][2]),'adds',c['adds'],'$',c['faab'],'| T',c['trade'],c['ntr'],'| ap',c['ap'],'haram',c['haram'],'miss%',c['missed_pct'])

# ---- playoff simulation
SCH=json.load(open(R+'data/league/2026-27/schedule.json'))['weeks']
cur={}
for w in range(1,7):
    for m in json.load(open(R+f'data/league/2026-27/sources/yahoo_results/W{w}.json'))['matchups']:
        for x,y,xw,yw in ((m['a'],m['b'],m['aw'],m['bw']),(m['b'],m['a'],m['bw'],m['aw'])):
            c=cur.setdefault(x,[0,0,0]); c[0]+=xw; c[1]+=yw; c[2]+=m['t']
def s_of(t):
    a=card[t]['aps']; w,l=[int(v) for v in a.split('–')[:2]]; s=w/(w+l); return 0.7*s+0.15
st={t:s_of(t) for t in teams}
rem=[SCH[str(w)]['matchups'] for w in range(7,19)]
N=20000; po=collections.Counter(); top3=collections.Counter(); seed=collections.defaultdict(list); rng=random.Random(7)
for _ in range(N):
    rec={t:list(cur[t]) for t in teams}
    ss={t:min(.9,max(.1,rng.gauss(st[t],.09))) for t in teams}       # what we don't know about a team's true level (6 weeks, trades, injuries)
    for ms in rem:
        for a,b in ms:
            sa,sb=[min(.95,max(.05,rng.gauss(ss[x],.10))) for x in (a,b)]   # week-to-week swing (games played, injuries)
            q=sa*(1-sb)/(sa*(1-sb)+sb*(1-sa)); wa=sum(rng.random()<q for _ in range(9))
            rec[a][0]+=wa; rec[a][1]+=9-wa; rec[b][0]+=9-wa; rec[b][1]+=wa
    order=sorted(teams,key=lambda t:(-(rec[t][0]+rec[t][2]/2),rng.random()))
    for i,t in enumerate(order):
        if i<8: po[t]+=1
        if i<3: top3[t]+=1
        seed[t].append(i+1)
pl={t:{'po':round(100*po[t]/N),'top3':round(100*top3[t]/N),'med':sorted(seed[t])[N//2],'cur':cur[t],'s':round(st[t],3)} for t in teams}
# what record Underwood needs: avg category wins/week in sims where Underwood made it
json.dump(pl,open(SC+'playoff.json','w'),ensure_ascii=False,indent=1)
for t,v in sorted(pl.items(),key=lambda kv:-kv[1]['po']): print(t[:14].ljust(14),v)
