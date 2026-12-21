# t_NN + overrides + voice activity -> timing.json with word starts
import json,sys,glob,re,copy
S=sys.argv[1]; sys.path.insert(0,S+"/cr"); from vad import act
def even(a,b,n): return [round(a+(b-a)*i/n,2) for i in range(n)]
# (song,id): (word starts or None, end)
OV={(1,1):([8.56],8.9),(1,2):([8.95],9.18),(1,3):([9.2,9.74],10.3),(1,36):([112.82,113.2,113.36,113.7,114.0],114.6),(1,82):([254.3],255.2),(1,83):([255.5],256.5),
 (2,1):([3.94,4.1,4.28,4.42,7.14,7.5,7.86,8.22,8.4,8.6,8.98],9.5),(7,52):([164.68,164.84,165.1],166.2),(8,75):([215.7,215.86],217.0),(8,76):([217.5,219.0],221.5),(8,77):([224.6,226.56,226.8],227.9),(9,1):([7.92,8.15],8.9),(9,64):([228.14],228.6),(10,1):([6.9],7.7),(10,3):([16.0],16.8),(2,43):([183.92,184.1,184.6,184.8],186.0),(2,58):([248.56,248.72,248.86],249.9),(2,59):([250.98,251.12,251.24],252.2),
 (3,26):([94.98,95.24,95.72],96.6),(3,49):([172.44,172.66,173.2],174.1),
 (4,1):([1.4],2.2),(4,2):([3.98],4.8),(4,50):([164.75],166.0),
 (5,2):([19.8],20.8),(5,7):([45.42,45.6,45.72,45.84,46.06,46.3],46.8),(5,9):([50.94,51.12,51.32,53.4,54.2],55.0),
 (6,8):([29.88],30.8),(6,82):([238.5,238.75],239.3)}
EXTRA={7:[(76,52,[168.46,170.16,170.5],171.3)],1:[(86,36,[118.3,118.55,118.75,119.0,119.35],119.8)]}
CHECK={(7,76):"sung a second time",(9,64):"timing",(8,77):"where the first word starts",(1,1):"timing of the ticks",(1,82):"timing of the ticks",(1,83):"timing of the ticks",(1,86):"sung a second time",(6,8):"does he say Nah here?"}
for n in map(int,sys.argv[2:]):
    P=glob.glob(f"projects/01-the-crucible-of-choice/{n:02d}-*")[0]; T=json.load(open(f"{S}/cr/t_{n:02d}.json",encoding="utf-8")); M={k["id"]:k for k in json.load(open(f"{S}/cr/m_{n:02d}.json"))}; H=json.load(open(f"{S}/cr/h_{n:02d}.json",encoding="utf-8"))
    out=[]; log=[]
    for c in T:
        k=M[c["id"]]; w=c["w"]; st=[x[1] for x in w]; en=w[-1][2]; p=sum(x[3] for x in w)/len(w); hs,he=k["h"]; o=OV.get((n,c["id"])); N=len(c["sung"].split())
        for j in (0,):
            if N>1 and len(st)>1 and st[1]-st[0]>1.2 and w[0][3]<.6: st[0]=round(st[1]-.3,2); log.append(f"{c['id']} first word")
        if len(st)!=N: st=even(st[0],en,N); log.append(f"{c['id']} count")
        if not o and k["q"]>=.99 and he-hs<9 and (p<.35 or abs(st[0]-hs)>1.2 and abs(c["start"]-hs)<abs(c["start"]-st[0])):
            hw=[x for x in H if hs-.01<=x[1]<=he+.01 and re.sub(r"\W","",x[0])]
            if len(hw)==N: st=[x[1] for x in hw]; en=he; log.append(f"{c['id']} heard")
        if o: st,en=(o[0] or st),o[1]
        out.append(dict(id=c["id"],section=c["section"],parts=c["parts"],sung=c["sung"],start=st[0],end=en,words=st,p=round(p,2)))
    for i,src,st,en in EXTRA.get(n,[]):
        c=next(x for x in out if x["id"]==src); d=copy.deepcopy(c); d.update(id=i,start=st[0],end=en,words=st); out.insert(out.index(c)+1,d)
    for i,c in enumerate(out):
        nx=out[i+1]["start"] if i+1<len(out) else c["end"]+3
        seg=[tuple(map(float,s.split("(")[0].split("-"))) for s in act(n,max(c["start"]-.3,0),max(c["end"],c["start"]+.5)+.6,-38)]
        if seg and (n,c["id"]) not in OV and (n,c["id"]) not in ((1,86),(7,76)):
            inside=[s for s in seg if s[1]>c["start"]-.05]
            if inside and c["start"]<inside[0][0]-.15 and inside[0][0]<c["end"]: c["start"]=round(inside[0][0]-.03,2)
            e=[s for s in seg if s[0]<c["end"]]
            if e: c["end"]=round(min(max(e[-1][1],c["words"][-1]+.25),c["end"]+.4),2)
        c["end"]=round(min(c["end"],nx),2); c["end"]=max(c["end"],round(c["start"]+.2,2))
        c["words"]=[round(max(c["start"],x),2) for x in c["words"]]
        for j in range(1,len(c["words"])): c["words"][j]=max(c["words"][j],c["words"][j-1])
        ck=CHECK.get((n,c["id"])); 
        if ck: c["check"]=ck
        if c["start"]<(out[i-1]["end"]-.06 if i else 0): log.append(f"{c['id']} overlap {out[i-1]['end']}>{c['start']}")
        if c["words"][-1]>c["end"]: log.append(f"{c['id']} lastword")
        r=len(c["sung"])/max(c["end"]-c["start"],.1)
        if r>32: log.append(f"{c['id']} fast {r:.0f}/s")
        if c["end"]-c["start"]>7.5: log.append(f"{c['id']} long {c['end']-c['start']:.1f}")
    json.dump(out,open(P+"/timing.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print(n,len(out),log)
