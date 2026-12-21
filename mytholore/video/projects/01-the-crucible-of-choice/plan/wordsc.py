# second pass: align each section inside its own window, with word times and voices -> t_NN.json
import json,sys,glob,re,numpy as np,stable_whisper,subprocess
S=sys.argv[1]; sys.path.insert(0,S+"/cr"); from voices import voice
m=stable_whisper.load_model("medium.en",device="cpu")
def aud(P,a,b): return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-ss",str(max(a,0)),"-to",str(b),"-i",P+"/vocals.wav","-ac","1","-ar","16000","-f","f32le","-"]),np.float32).copy()
for n in map(int,sys.argv[2:]):
    P=glob.glob(f"projects/01-the-crucible-of-choice/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); M=json.load(open(f"{S}/cr/m_{n:02d}.json"))
    runs=[]
    for c,k in zip(T,M):
        c["s"],c["e"]=k["s"],k["e"]
        if not runs or runs[-1][0]["section"]!=c["section"] or len(runs[-1])>=10 and c["s"]-runs[-1][-1]["e"]>.5: runs.append([])
        runs[-1].append(c)
    for i,g in enumerate(runs):
        a=max(0,g[0]["s"]-1.0,(runs[i-1][-1]["e"]-.2) if i else 0); a=min(a,g[0]["s"]-.15); b=min(g[-1]["e"]+1.6,(runs[i+1][0]["s"]+.15) if i+1<len(runs) else 1e9); b=max(b,g[-1]["e"]+.2)
        r=m.align(aud(P,a,b),"\n".join(c["sung"] for c in g),language="en",original_split=True); assert len(r.segments)==len(g)
        for c,s in zip(g,r.segments): c["w"]=[[w.word.strip(),round(float(w.start)+a,2),round(float(w.end)+a,2),round(float(w.probability),2)] for w in s.words]
    for c in T:
        for p in c["parts"]: p["voice"]=voice(n,c)
    json.dump(T,open(f"{S}/cr/t_{n:02d}.json","w",encoding="utf-8"),ensure_ascii=False); print("words",n,flush=True)
print("WDONE")
