# fixes heard by ear, after final.py: (song, id): (start, end) â€” word times are stretched to fit; EXTRA: the same words sung again
import json,sys,glob,copy
FIX={7:{47:(275.6,278.4),48:(279.2,281.9),49:(283.0,285.5),50:(287.0,292.2)},11:{11:(65.6,67.1),12:(67.18,69.9),47:(261.68,264.0),48:(264.2,266.9),49:(267.12,269.0),50:(269.2,271.6),58:(309.9,316.2),59:(319.6,325.8),60:(327.7,338.3)},12:{60:(252.88,256.6)},10:{61:(266.38,270.6)}}
EXTRA={12:[(60,242.2,245.5),(60,245.64,249.2),(60,249.4,252.7)]}
def fit(c,a,b):
    w=c["words"]; s,e=w[0],max(c["end"],w[-1]+.01); c["words"]=[round(a+(x-s)*(b-a)/(e-s),2) if e>s else a for x in w]; c["start"],c["end"]=a,b
for n in map(int,sys.argv[1:]):
    P=glob.glob(f"projects/grail-of-silence/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); by={c["id"]:c for c in T}; top=max(by)
    for i,(a,b) in FIX.get(n,{}).items(): fit(by[i],a,b)
    for i,a,b in EXTRA.get(n,[]): top+=1; d=copy.deepcopy(by[i]); d["id"]=top; fit(d,a,b); T.append(d)
    T.sort(key=lambda c:c["start"])
    for x,y in zip(T,T[1:]):
        if x["end"]>y["start"]: x["end"]=round(max(y["start"],x["words"][-1]+.1),2)
    json.dump(T,open(P+"/timing.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print(n,len(T))
