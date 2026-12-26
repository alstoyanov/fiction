# lines in the lyrics that the song doesn't sing (the intro is hummed instead): out of timing.json and m_NN.json
import json,sys,glob
S=sys.argv[1]; DROP={3:[1,2,3],4:[1,2,3],5:[1,2,3,4],6:[1,2],7:[1,2]}
for n,ids in DROP.items():
    P=glob.glob(f"projects/crown-of-avalon/{n:02d}-*")[0]+"/timing.json"; T=json.load(open(P,encoding="utf-8"))
    json.dump([c for c in T if c["id"] not in ids],open(P,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    p=f"{S}/ca/m_{n:02d}.json"; M=json.load(open(p)); json.dump([k for k in M if k["id"] not in ids],open(p,"w")); print(n,len(T)-len(ids))
