# fixes heard by ear, after final.py: (song, id): (start, end) â€” word times are stretched to fit; EXTRA: the same words sung again
import json,sys,glob,copy
FIX={1:{49:(312.5,322.0)},6:{59:(347.3,361.4)}}
EXTRA={}
def fit(c,a,b):
    w=c["words"]; s,e=w[0],max(c["end"],w[-1]+.01); c["words"]=[round(a+(x-s)*(b-a)/(e-s),2) if e>s else a for x in w]; c["start"],c["end"]=a,b
for n in map(int,sys.argv[1:]):
    P=glob.glob(f"projects/crown-of-avalon/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); by={c["id"]:c for c in T}; top=max(by)
    for i,(a,b) in FIX.get(n,{}).items(): fit(by[i],a,b)
    for i,a,b in EXTRA.get(n,[]): top+=1; d=copy.deepcopy(by[i]); d["id"]=top; fit(d,a,b); T.append(d)
    T.sort(key=lambda c:c["start"])
    for x,y in zip(T,T[1:]):
        if x["end"]>y["start"]: x["end"]=round(max(y["start"],x["words"][-1]+.1),2)
    json.dump(T,open(P+"/timing.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print(n,len(T))
