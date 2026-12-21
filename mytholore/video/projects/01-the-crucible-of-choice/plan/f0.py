import json,sys,glob,numpy as np,librosa
S=sys.argv[1]
for n in range(1,11):
    P=glob.glob(f"projects/01-the-crucible-of-choice/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); M=json.load(open(f"{S}/cr/m_{n:02d}.json")); y,_=librosa.load(P+"/vocals.wav",sr=16000,mono=True); o=[]; by={}
    for c,k in zip(T,M):
        a=k["s"]; b=min(k["e"],a+2.5)
        if b-a<.3: continue
        f,v,_=librosa.pyin(y[int(a*16000):int(b*16000)],fmin=60,fmax=800,sr=16000,frame_length=1024,hop_length=256); f=f[~np.isnan(f)]
        if len(f)<6: continue
        m=float(np.median(f)); by.setdefault(c["section"],[]).append(m); o.append((m,c["id"],c["sung"][:36]))
    print(n,{k:round(float(np.median(v))) for k,v in by.items()}); print("   top",[(round(a),i,s) for a,i,s in sorted(o)[-5:]],flush=True)
