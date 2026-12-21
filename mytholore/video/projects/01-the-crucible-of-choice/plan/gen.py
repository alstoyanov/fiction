import json,sys,pathlib,wave,re
sys.dont_write_bytecode=True; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from data_b import *
import planfix
ROOT=pathlib.Path("D:/Git/fiction/mytholore/video/projects/01-the-crucible-of-choice")
SPACE={"C":"Large calm dark empty area across the upper centre of the frame.","R":"Large calm dark empty area across the centre and right of the frame.","L":"Large calm dark empty area across the centre and left of the frame."}
STYLE="Photorealistic cinematic film still, dark and dramatic, realistic materials, clear foreground, middle ground and far background, deep shadows, low exposure, high contrast, subtle film grain, wide 16:9 composition. No text, no lettering, no numbers, no logos, no blood, no sparks, no falling snow or ash, nothing flying in the air."
# words to find, name, song, picture that fixes how it looks
REFS=[("a lean man of about thirty","the man",1,"room"),("charcoal hooded coat","the man",1,"room"),("the same man in a charcoal coat","the man",1,"room"),("pointed gothic dome","the cage",1,"cage"),("iron clock with plain marks","the clock",1,"clock"),("gold nib","the pen",1,"plans"),("iron key with a round bow","the key",1,"key"),("handprints of other people","the clay man",2,"figure"),
("boy of about six","the boy",2,"kitchen"),("black leather notebook","the notebook",2,"night"),("deep hollow of a body","the armchair",3,"chair"),("plain straight iron sword blade","the blade",7,"forge"),("old judge of about sixty","the judge",8,"judge")]
def num(n,k): return [i[0] for i in A[n]["imgs"]].index(k)+1
norm=lambda s:re.sub(r"[^a-z0-9(>' ]","",s.lower().replace("’","'"))
def load(n):
    P=ROOT/A[n]["slug"]; T=json.load(open(P/"timing.json",encoding="utf-8")); w=wave.open(str(P/"song.wav")); return T,w.getnframes()/w.getframerate()
def shots(n):
    T,D=load(n); out=[]
    for a,k in A[n]["plan"]:
        if a=="0": t=0
        elif a=="END": t=T[-1]["end"]+.8
        elif a.lstrip(">").startswith("="):
            q,_,x=a.lstrip(">=").partition("+"); i=next(j for j,c in enumerate(T) if c["id"]==int(q)); c=T[i]; p=T[i-1]["end"] if i else 0
            t=c["end"]+.4 if a[0]==">" else c["start"]+float(x) if x else max(c["start"]-.8,(p+c["start"])/2 if p<c["start"] else c["start"]-.1)
        else:
            q,_,o=a.partition("#"); after=q.startswith(">"); q=norm(q.lstrip(">")); m=[i for i,c in enumerate(T) if norm(c["sung"]).startswith(q)]
            if len(m)<int(o or 1): print("!! not found",n,a); continue
            i=m[int(o or 1)-1]; c=T[i]
            if after: t=c["end"]+.4
            else: p=T[i-1]["end"] if i else 0; t=max(c["start"]-.8,(p+c["start"])/2 if p<c["start"] else c["start"]-.1)
        out.append([k,t])
    for i in range(1,len(out)):
        if out[i][1]<=out[i-1][1]: print("!! order",n,out[i-1],out[i])
    return [(k,a,(out[i+1][1] if i+1<len(out) else D),[c for c in T if a-.3<=c["start"]<(out[i+1][1] if i+1<len(out) else 1e9)-.3]) for i,(k,a) in enumerate(out)],D
if __name__=="__main__":
    for n in map(int,sys.argv[1:] or A):
        S,D=shots(n); d=[b-a for _,a,b,_ in S]; print(n,round(D),len(S),"long",[(k,round(a),round(b-a,1)) for k,a,b,_ in S if b-a>19],"short",[(k,round(a),round(b-a,1)) for k,a,b,_ in S if b-a<4])
