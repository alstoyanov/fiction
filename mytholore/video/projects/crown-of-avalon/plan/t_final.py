# t_NN + overrides + voice activity -> timing.json with word starts
import json,sys,glob,re,copy
S=sys.argv[1]; sys.path.insert(0,S+"/ca"); from vad import act
def even(a,b,n): return [round(a+(b-a)*i/n,2) for i in range(n)]
# (song,id): (word starts or None, end)
OV={}
EXTRA={}
CHECK={}
for n in map(int,sys.argv[2:]):
    P=glob.glob(f"projects/crown-of-avalon/{n:02d}-*")[0]; T=json.load(open(f"{S}/ca/t_{n:02d}.json",encoding="utf-8")); M={k["id"]:k for k in json.load(open(f"{S}/ca/m_{n:02d}.json"))}; H=json.load(open(f"{S}/ca/h_{n:02d}.json",encoding="utf-8"))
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
