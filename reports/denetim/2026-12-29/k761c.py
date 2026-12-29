import sys, random, statistics
R=sys.argv[1]; sys.path[:0]=[R+'/tools',R+'/lib',R+'/collectors']
import proj_eval as PE
orig=PE.matchups; clusters=[]
def wrap(lu_pred,pred,lu_act,act,pairs):
    H=N=0; D=[]
    for pr in pairs:
        k=len(PE.PROBS); h,n,d=orig(lu_pred,pred,lu_act,act,[pr]); H+=h;N+=n;D+=d
        cl=[(max(q,1-q), y if q>=.5 else 1-y) for q,y in PE.PROBS[k:]]
        cl=[x for x in cl if x[0]>=.85]
        if cl: clusters.append(cl)
    return H,N,D
PE.matchups=wrap
for n in range(5,10): PE.evaluate(n)
random.seed(5); bs=[]
for _ in range(4000):
    s=[x for c in random.choices(clusters,k=len(clusters)) for x in c]
    bs.append(statistics.mean(y for _,y in s)-statistics.mean(q for q,_ in s))
bs.sort(); allx=[x for c in clusters for x in c]
print(len(clusters),'eşleşme',len(allx),'kategori', 'tuttu−dedik',round(statistics.mean(y for _,y in allx)-statistics.mean(q for q,_ in allx),3),'küme boot',round(bs[100],3),round(bs[3899],3))
