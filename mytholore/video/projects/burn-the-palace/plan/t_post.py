# fixes heard by ear, after final.py: (song, id): (start, end) — word times are stretched to fit; EXTRA: the same words sung again
import json,sys,glob,copy
FIX={5:{1:(8.8,15.2),46:(196.2,198.2),70:(284.3,288.0),71:(306.5,307.4),72:(307.5,308.3),73:(308.4,311.0)},8:{62:(238.6,240.3),63:(244.0,245.2),64:(249.3,250.6)},10:{65:(229.2,239.5),66:(241.6,241.95),67:(242.0,243.0)},11:{39:(167.8,172.5),63:(283.8,287.0)},3:{69:(220.6,221.8),70:(222.8,223.9)},2:{46:(167.5,168.6),47:(177.1,178.0),48:(179.0,179.6)},4:{4:(43.7,49.0)},6:{23:(107.8,108.4),41:(163.5,167.4),42:(177.0,178.1),43:(178.4,180.3)},
     7:{70:(216.7,218.0)},12:{1:(8.3,13.0),2:(16.1,17.8),3:(19.0,19.8),77:(261.0,263.4),78:(265.1,266.4)}}
EXTRA={5:[(1,17.6,20.6),(70,290.8,292.6),(70,293.9,297.0),(70,299.7,301.6),(73,314.6,318.0)],7:[(70,222.8,225.4),(70,226.5,230.2),(70,231.5,232.8),(70,236.7,237.6),(70,238.8,240.2)],12:[(77,282.2,285.6),(78,289.3,290.6)]}
def fit(c,a,b):
    w=c["words"]; s,e=w[0],max(c["end"],w[-1]+.01); c["words"]=[round(a+(x-s)*(b-a)/(e-s),2) if e>s else a for x in w]; c["start"],c["end"]=a,b
for n in map(int,sys.argv[1:]):
    P=glob.glob(f"projects/burn-the-palace/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); by={c["id"]:c for c in T}; top=max(by)
    for i,(a,b) in FIX.get(n,{}).items(): fit(by[i],a,b)
    for i,a,b in EXTRA.get(n,[]): top+=1; d=copy.deepcopy(by[i]); d["id"]=top; fit(d,a,b); T.append(d)
    T.sort(key=lambda c:c["start"])
    for x,y in zip(T,T[1:]):
        if x["end"]>y["start"]: x["end"]=round(max(y["start"],x["words"][-1]+.1),2)
    json.dump(T,open(P+"/timing.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print(n,len(T))
