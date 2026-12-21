# compare the alignment with what whisper hears on its own; merged line times -> m_NN.json
import json,sys,glob,re,difflib,numpy as np
S=sys.argv[1]; nz=lambda w:re.sub(r"[^a-z0-9]","",w.lower().replace("’","'"))
def sim(a,b): return 1 if a==b else (difflib.SequenceMatcher(None,a,b).ratio() if a and b else 0)
for n in map(int,sys.argv[2:]):
    P=glob.glob(f"projects/01-the-crucible-of-choice/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); H=[h for h in json.load(open(f"{S}/cr/h_{n:02d}.json",encoding="utf-8")) if nz(h[0])]
    L=[(i,nz(w)) for i,c in enumerate(T) for w in c["sung"].split() if nz(w)]; a=len(L); b=len(H)
    sc=np.zeros((a+1,b+1)); bt=np.zeros((a+1,b+1),int)
    for i in range(1,a+1):
        for j in range(1,b+1):
            s=sim(L[i-1][1],nz(H[j-1][0])); o=(sc[i-1,j-1]+(2*s-.9 if s>.6 else -.6), sc[i-1,j]-.15, sc[i,j-1]-.1); k=int(np.argmax(o)); sc[i,j]=o[k]; bt[i,j]=k
    i,j=a,b; M={}; used=set()
    while i and j:
        k=bt[i,j]
        if k==0:
            if sim(L[i-1][1],nz(H[j-1][0]))>.6: M.setdefault(L[i-1][0],[]).append(j-1); used.add(j-1)
            i-=1;j-=1
        elif k==1:i-=1
        else:j-=1
    out=[]; print(f"\n=== {n} {P[-24:]}  lyrics {a} heard {b}")
    for i,c in enumerate(T):
        m=sorted(M.get(i,[])); tot=len([w for w in c["sung"].split() if nz(w)]); q=len(m)/max(tot,1); hs,he=(H[m[0]][1],H[m[-1]][2]) if m else (None,None)
        ok=q>=.6 and (he-hs)<14; s,e=(hs,he) if ok else (c["start"],c["end"]); d=abs(hs-c["start"])>.6 or abs(he-c["end"])>.8 if m else True
        if q<.6 or d: print(f"{c['id']:3} {c['start']:7.2f}-{c['end']:7.2f} p{c['p']:.2f}  heard {q:.0%} {hs}-{he}  {c['sung'][:66]}   <{' '.join(H[x][0] for x in range(m[0],m[-1]+1))[:60] if m else ''}>")
        out.append(dict(id=c["id"],q=round(q,2),a=[c["start"],c["end"]],h=[hs,he],s=s,e=e))
    # heard but not in the lyrics
    run=[]
    for j in range(b+1):
        if j<b and j not in used and H[j][3]>.3: run.append(j)
        else:
            if len(run)>=3: print("   EXTRA",H[run[0]][1],H[run[-1]][2]," ".join(H[x][0] for x in run)[:150])
            if j>=b or j in used: run=[]
    json.dump(out,open(f"{S}/cr/m_{n:02d}.json","w"))
