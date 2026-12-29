# does the pitch of each line match who the lyrics say sings it? -> lines that sound like the other singer
import json,sys,glob,numpy as np,librosa
for n in map(int,sys.argv[1:]):
    P=glob.glob(f"projects/grail-of-silence/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); y,_=librosa.load(P+"/vocals.wav",sr=16000,mono=True); r=[]
    for c in T:
        v={p["voice"] for p in c["parts"]}
        if len(v)!=1 or list(v)[0] not in ("male","female"): continue
        a,b=c["start"],min(c["end"],c["start"]+3)
        if b-a<.3: continue
        f,_,_=librosa.pyin(y[int(a*16000):int(b*16000)],fmin=65,fmax=700,sr=16000,frame_length=1024,hop_length=320); f=f[~np.isnan(f)]
        if len(f)<5: continue
        r.append((c["id"],list(v)[0],float(np.median(np.log2(f))),c["start"],c["sung"][:60]))
    M=np.median([x[2] for x in r if x[1]=="male"]); F=np.median([x[2] for x in r if x[1]=="female"]); mid=(M+F)/2
    print(f"\n## {n} him {2**M:.0f} Hz, her {2**F:.0f} Hz",flush=True)
    for i,v,p,s,t in r:
        if (v=="male" and p>mid+.1) or (v=="female" and p<mid-.1): print(f"  {i:3} {s:7.2f} says {v:6} sounds {'female' if p>mid else 'male'} ({2**p:.0f} Hz)  {t}",flush=True)
