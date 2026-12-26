import json,sys
S=sys.argv[1]
for n in map(int,sys.argv[2:]):
    T=json.load(open(f"{S}/ca/t_{n:02d}.json",encoding="utf-8")); M=json.load(open(f"{S}/ca/m_{n:02d}.json")); print("\n##",n); pe=0
    for c,k in zip(T,M):
        w=c["w"]; a,b=w[0][1],w[-1][2]; p=sum(x[3] for x in w)/len(w); f=[]
        hs,he=k["h"]
        if k["q"]>=.8 and he-hs<9:
            if abs(hs-a)>.5: f.append(f"start {a} heard {hs}")
            if abs(he-b)>.8: f.append(f"end {b} heard {he}")
        if abs(a-c["start"])>.6: f.append(f"start {a} first {c['start']}")
        g=max([y[1]-x[1] for x,y in zip(w,w[1:])] or [0])
        if g>1.8: f.append(f"gap {g:.1f}")
        if b-w[-1][1]>2: f.append(f"last {b-w[-1][1]:.1f}")
        if p<.45: f.append(f"p {p:.2f}")
        if a<pe-.05: f.append("overlap")
        if len(w)!=len(c["sung"].split()): f.append("WORDCOUNT")
        pe=b
        if f: print(f"{c['id']:3} {a:7.2f}-{b:7.2f} {c['sung'][:50]:50} | {'; '.join(f)}")
