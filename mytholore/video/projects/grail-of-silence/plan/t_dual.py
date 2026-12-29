# Only two singers on this album: every "both" (dual vocals, choir) line goes to the voice that sounds strongest in it.
# A classifier per song learns him and her from the lines the lyrics give to one of them, then judges the dual lines. Unsure lines get "check": "who?".
import json,sys,glob,numpy as np,librosa,torch
S=sys.argv[1]; torch.set_num_threads(6)
from speechbrain.inference.speaker import EncoderClassifier; from speechbrain.utils.fetching import LocalStrategy
from sklearn.linear_model import LogisticRegression
enc=EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb",savedir=S+"/ecapa",local_strategy=LocalStrategy.COPY)
def emb(X):
    E=[]
    for i in range(0,len(X),64): e=enc.encode_batch(torch.tensor(np.stack(X[i:i+64]))).squeeze(1).detach().numpy(); E.append(e/np.linalg.norm(e,axis=1,keepdims=True))
    return np.concatenate(E)
def clips(y,c):
    x=[y[int(t*16000):int(t*16000)+16000] for t in np.arange(c["start"],max(min(c["end"],c["start"]+6)-1,c["start"]+.01),.5)]
    return [q for q in x if len(q)==16000 and np.sqrt((q**2).mean())>.008]
for n in map(int,sys.argv[2:]):
    P=glob.glob(f"projects/grail-of-silence/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); y,_=librosa.load(P+"/vocals.wav",sr=16000,mono=True)
    X,Y=[],[]
    for c in T:
        v={p["voice"] for p in c["parts"]}
        if v=={"male"} or v=={"female"}:
            e=clips(y,c)
            if e: E=emb(e); X.append(E); Y+= [v=={"female"}]*len(E)
    clf=LogisticRegression(C=2,max_iter=3000,class_weight="balanced").fit(np.concatenate(X),Y); out=[]
    for c in T:
        v={p["voice"] for p in c["parts"]}
        if v<= {"male","female"}: continue
        e=clips(y,c); p=float(clf.predict_proba(emb(e))[:,1].mean()) if e else .5
        w="female" if p>.5 else "male"
        for q in c["parts"]: q["voice"]=w
        if .3<p<.7: c["check"]="who?"
        out.append(f"{c['id']}{w[0]}{'?' if .3<p<.7 else ''}")
    json.dump(T,open(P+"/timing.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    L=json.load(open(P+"/lyrics.json",encoding="utf-8")); by={c["id"]:c for c in T}
    for c in L:
        if c["id"] in by:
            for q,r in zip(c["parts"],by[c["id"]]["parts"]): q["voice"]=r["voice"]
        else:
            for q in c["parts"]:
                if q["voice"] not in ("male","female"): q["voice"]="male"
    json.dump(L,open(P+"/lyrics.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print(n," ".join(out),flush=True)
