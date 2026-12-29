import sys,collections,statistics,random
sys.argv=[sys.argv[0],sys.argv[1]]
exec(open('audit.py').read().split('out = []')[0])
rows=collections.defaultdict(list)
for n in range(5,10):
    w,h,act=week(n)
    lu={s["player"] for sl in w["lineups"].values() for s in sl if s.get("starter")}
    for p in lu:
        x=h["players"].get(p)
        if not x or not x.get("g_sched"): continue
        r=x["g"]/x["g_sched"]; pl=act.get(p,[0])[0]
        if x.get("dtd"): rows["dtd"].append((p,x["g"]-pl))
        elif .5<=r<.75: rows["s50-75"].append((p,100*(pl/x["g_sched"]-r)))
for k,v in rows.items(): print(k,fmt(boot(v)))
