import sys, os, random, statistics
R=sys.argv[1]; sys.path[:0]=[R+'/tools',R+'/lib',R+'/collectors']
import proj_eval as PE
random.seed(3); allp=[]
for n in range(5,10):
    res=PE.evaluate(n); P=list(PE.PROBS); allp+= [(n,q,y) for q,y in P]
    br=statistics.mean((q-y)**2 for q,y in P)
    print(f"W{n} Brier {br:.4f} n={len(P)}")
def band(xs,lo,hi):
    return [(max(q,1-q), y if q>=.5 else 1-y) for _,q,y in xs if lo<=max(q,1-q)<hi]
for lab,xs in (("W9",[x for x in allp if x[0]==9]),("W5-9",allp),("W5-8",[x for x in allp if x[0]<9])):
    for lo,hi in ((.5,.62),(.62,.85),(.85,1.01)):
        b=band(xs,lo,hi)
        if not b: continue
        hits=[y for _,y in b]; bs=sorted(statistics.mean(random.choices(hits,k=len(hits))) for _ in range(2000))
        print(lab,f"{lo}-{hi}: dedik %{100*statistics.mean(q for q,_ in b):.1f} tuttu {sum(hits)}/{len(b)} %{100*statistics.mean(hits):.1f} boot %{100*bs[50]:.0f}–{100*bs[1949]:.0f}")
# hafta kesiti: W5-9 %85+ haftalara göre
for n in range(5,10):
    b=band([x for x in allp if x[0]==n],.85,1.01); print(' W',n,'85+',sum(y for _,y in b),'/',len(b))
