import json,sys,pathlib,wave,re
sys.dont_write_bytecode=True; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from data import *
import planfix
ROOT=pathlib.Path(__file__).parent.parent
SPACE={"C":"Large calm dark empty area across the upper centre of the frame.","R":"Large calm dark empty area across the centre and right of the frame.","L":"Large calm dark empty area across the centre and left of the frame."}
STYLE=("Dark epic history painting style, photorealistic cinematic film still, smoke and firelight chiaroscuro, charcoal black and ash grey palette with ember red accents, "
 "monumental, highly detailed, realistic materials, clear foreground, middle ground and far background, deep shadows, low exposure, high contrast, heavy film grain, wide 16:9 composition. "
 "No text, no lettering, no numbers, no logos, no flags of real countries, no coats of arms, no crowns, no religious symbols, no blood, no sparks, no falling ash or snow, nothing flying in the air.")
def load(n):
    P=ROOT/A[n]["slug"]; T=json.load(open(P/"timing.json",encoding="utf-8")); w=wave.open(str(P/"song.wav")); return T,w.getnframes()/w.getframerate()
def shots(n):
    T,D=load(n); out=[]; by={c["id"]:i for i,c in enumerate(T)}
    for a,k in A[n]["plan"]:
        if a=="0": t=0
        else:
            q,_,x=a.lstrip(">=").partition("+"); i=by[int(q)]; c=T[i]; p=T[i-1]["end"] if i else 0
            t=c["end"]+.4 if a[0]==">" else c["start"]+float(x) if x else max(c["start"]-.8,(p+c["start"])/2 if p<c["start"] else c["start"]-.1)
        out.append([k,t])
    for i in range(1,len(out)):
        if out[i][1]<=out[i-1][1]: print("!! order",n,out[i-1],out[i])
    return [(k,a,(out[i+1][1] if i+1<len(out) else D),[c for c in T if a-.3<=c["start"]<(out[i+1][1] if i+1<len(out) else 1e9)-.3]) for i,(k,a) in enumerate(out)],D
if __name__=="__main__":
    for n in map(int,sys.argv[1:] or A):
        S,D=shots(n); print(n,round(D),len(S),"long",[(k,round(a),round(b-a,1)) for k,a,b,_ in S if b-a>20],"short",[(k,round(a),round(b-a,1)) for k,a,b,_ in S if b-a<4])
