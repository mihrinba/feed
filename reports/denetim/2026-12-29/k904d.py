import sys,collections,statistics,random,json,datetime as dt
exec(open('audit.py').read().split('out = []')[0])
st={8:f"{SP}/ps_c3ffb571.json",9:f"{SP}/ps_3e7f9d0b.json"}
G=collections.defaultdict(lambda: collections.defaultdict(list))
for n in (8,9):
    w,h,act=week(n); made=dt.datetime.fromisoformat(h["made"].replace("Z","+00:00")); ps=json.load(open(st[n]))["players"]
    for p,s in ps.items():
        pj=s.get("proj") or {}
        if not pj.get("min") or not str(pj.get("at","")).startswith("20") or p not in h["players"] or p not in act: continue
        age=(made-dt.datetime.fromisoformat(pj["at"].replace("Z","+00:00"))).total_seconds()/86400
        x=h["players"][p]; a=act[p]; e=abs(a[1]/a[0]-x["min"])
        mb="<18" if x["min"]<18 else "18-24" if x["min"]<24 else "24+"
        G[mb]["old" if age>=14 else "new"].append((p,e)); G["hepsi"]["old" if age>=14 else "new"].append((p,e))
random.seed(1)
def grp(rs):
    b=collections.defaultdict(list)
    for p,v in rs: b[p].append(v)
    return b
for mb,d in G.items():
    o,nw=grp(d["old"]),grp(d["new"]); B=[]
    for _ in range(2000):
        so=[v for q in random.choices(list(o),k=len(o)) for v in o[q]]; sn=[v for q in random.choices(list(nw),k=len(nw)) for v in nw[q]]
        B.append(statistics.mean(so)-statistics.mean(sn))
    B.sort(); est=statistics.mean(v for _,v in d["old"])-statistics.mean(v for _,v in d["new"])
    print(mb,f"14+ − <14 mutlak hata farkı {est:+.2f} ({B[50]:+.2f} … {B[1949]:+.2f}); n {len(d['old'])}/{len(d['new'])}")
