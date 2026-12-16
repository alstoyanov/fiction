import json,sys,pathlib,wave
sys.dont_write_bytecode=True; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from album_b import A,SPIRIT,BARD,GUIN,PERC,BANNER,CROWN,HILL,CASTLE,STONES,VALLEY,THRONE,FORT
ROOT=pathlib.Path("D:/Git/fiction/mytholore/video/projects/ashes-of-albion")
SPACE={"C":"Large calm dark empty area across the upper centre of the frame.","R":"Large calm dark empty area across the centre and right of the frame.","L":"Large calm dark empty area across the centre and left of the frame."}
STYLE="Photorealistic cinematic film still, medieval Celtic Britain, realistic weathered materials, clear foreground, middle ground and far background, deep shadows, low exposure, subtle film grain, wide 16:9 composition. No text, no lettering, no blood, no birds in the air, no falling rain or snow, no sparks, no floating particles."
def num(n,k): return f"{[s[0] for s in A[n]['shots']].index(k)+1:02d}"
# the picture that fixes how each recurring thing looks. (words to find, name, song, shot)
REFS=[("spirit of the land","the spirit",1,"pre"),("Guinevere","Guinevere",4,"chB"),("Percival","Percival",5,"v3a"),("old wandering bard","the bard",6,"v2a"),("crimson war banner","the dragon banner",1,"chA"),
("five tall points","the crown",2,"title"),("dragon-headed","the throne",2,"v1b"),("tall leaning boulder","the valley",1,"intro"),("lone hill","Camelot's hill",3,"intro"),("seven ancient standing","the standing stones",1,"title"),("round oak table","the round table",2,"v1a"),("black fortress of","the black fortress",7,"title"),("pointed black visor","Mordred's visor",1,"v2a")]
def refs(n,k,scene):
    own,att=[],[]
    for w,name,rn,rk in REFS:
        if name=="Camelot's hill" and (n==1 or "tall leaning boulder" in scene): rn,rk,name=1,"intro","the valley and castle"
        if w.lower() in scene.lower() and (name,rn,num(rn,rk)) not in att and not (name=="the valley and castle" and any(a[0]=="the valley" for a in own+att)): (own if (rn,rk)==(n,k) else att).append((name,rn,num(rn,rk)))
    if (n,k)==(3,"intro"): att.insert(0,("the valley and castle",1,num(1,"intro")))
    if n>1 or k!="title":
        if "standing stones" in scene and not any("stones" in a[0] for a in own+att): att.append(("the standing stones",1,num(1,"title")))
    return own,att
def dur(p): w=wave.open(str(p)); return w.getnframes()/w.getframerate()
def slots(n,T,D):
    """Which lines belong to which picture, and when each shot starts."""
    runs=[]
    for c in T:
        if not runs or runs[-1][0]!=c["section"]: runs.append((c["section"],[]))
        runs[-1][1].append(c)
    keys=[k for k,*_ in A[n]["shots"]]; out=[]; seen={}
    for sec,L in runs:
        seen[sec]=seen.get(sec,0)+1
        def half(a,b):
            words=[c["sung"] for c in L]; cut=len(L)//2 if sec!="chorus" or n>1 else next(i for i,w in enumerate(words) if w.startswith("No victory"))
            if sec=="final chorus" and n==1: cut=next(i for i,w in enumerate(words) if w.startswith("No victory"))
            return [(a,L[:cut]),(b,L[cut:])]
        if sec=="intro": out.append(("intro",L))
        elif sec.startswith("verse"):
            v=sec[-1]
            for k,g in half(f"v{v}a",f"v{v}b"):
                if k+"2" in keys: m=len(g)//2; out+=[(k,g[:m]),(k+"2",g[m:])]
                else: out.append((k,g))
        elif sec=="pre-chorus": out.append(("pre",L))
        elif sec=="chorus": out+=half("chA","chB")
        elif sec=="final chorus": out+=half("fcA","fcB")
        else: out.append((sec,L))
    return out
def shots(n):
    P=ROOT/A[n]["slug"]; T=json.load(open(P/"timing.json",encoding="utf-8")); D=dur(P/"song.wav"); sl=slots(n,T,D); R=[]
    for i,(k,g) in enumerate(sl):
        st=0 if i==0 else max(g[0]["start"]-.8,(sl[i-1][1][-1]["start"]+g[0]["start"])/2); R.append([k,st,g])
    keys=[k for k,*_ in A[n]["shots"]]
    if R[0][0]=="intro":                            # sung intro: title in the gap after it
        last=R[0][2][-1]["start"]+3.5; v1=R[1][1]
        R.insert(1,["title",last if v1-last>=6 else last-.5 if v1-last>3 else max(v1-4.5,R[0][2][-1]["start"]+1.5),[]])
    else:                                           # instrumental opening: shared by the intro and title pictures
        v1=R[0][2][0]["start"]-1; R[0][1]=v1; R[:0]=[["intro",0,[]],["title",v1/2,[]]]
    gaps=[]
    for i in range(len(R)-1):                       # long instrumental breaks get their own picture
        g,h=R[i][2],R[i+1][2]
        if g and h and "brk" in keys:
            e=min(g[-1]["end"],g[-1]["start"]+6)+.5
            if h[0]["start"]-e>=8: gaps.append((i,e,h[0]["start"]-1))
    for j,(i,e,v) in reversed(list(enumerate(gaps))):
        R[i+1][1]=v; R.insert(i+1,["brk2" if "brk2" in keys and j==len(gaps)-1 else "brk",e,[]])
    out=[]; used={}
    for i,(k,st,g) in enumerate(R):
        en=R[i+1][1] if i+1<len(R) else D; m=1 if en-st<=20 else 2 if en-st<=40 else 3
        two=k+"2" in keys and k[0]!="v" and k!="brk"   # a second picture for this part
        if two and m==1 and en-st>=16: m=2
        cuts=[st]
        for j in range(1,m):                        # too long: cut again at the line start nearest the ideal point
            t=st+(en-st)*j/m; left=(en-st)-20*(m-j)
            near=[x for x in (c["start"]-.4 for c in g) if abs(x-t)<6 and x>cuts[-1]+4 and x-cuts[-1]<=20 and x-st>=left]; cuts.append(min(near,key=lambda x:abs(x-t)) if near else t)
        cuts.append(en)
        for q,(a,b) in enumerate(zip(cuts,cuts[1:])):
            kk=k+"2" if two and q%2 else k; used[kk]=used.get(kk,0)+1; out.append((kk,used[kk],a,b,[c for c in g if a-.5<=c["start"]<b-.5]))
    return out,D
if __name__=="__main__":
    for n in map(int,sys.argv[1:]):
        S,D=shots(n); print(n,A[n]["slug"],round(D),"shots",len(S),"longest",round(max(b-a for _,_,a,b,_ in S),1),"shortest",round(min(b-a for _,_,a,b,_ in S),1)); print("  "," ".join(f"{k}{'*'*(u-1)}:{b-a:.0f}" for k,u,a,b,_ in S))
