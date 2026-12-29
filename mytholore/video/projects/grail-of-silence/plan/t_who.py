# who sings each line: voice prints, a classifier per song trained on the lyric labels of the other lines -> lines that sound like the other singer
import json,sys,glob,numpy as np,librosa,torch
S=sys.argv[1]; torch.set_num_threads(6)
from speechbrain.inference.speaker import EncoderClassifier; from speechbrain.utils.fetching import LocalStrategy
from sklearn.linear_model import LogisticRegression
enc=EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb",savedir=S+"/ecapa",local_strategy=LocalStrategy.COPY)
def emb(X):
    E=[]
    for i in range(0,len(X),64): e=enc.encode_batch(torch.tensor(np.stack(X[i:i+64]))).squeeze(1).detach().numpy(); E.append(e/np.linalg.norm(e,axis=1,keepdims=True))
    return np.concatenate(E)
out={}
for n in map(int,sys.argv[2:]):
    P=glob.glob(f"projects/grail-of-silence/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); y,_=librosa.load(P+"/vocals.wav",sr=16000,mono=True)
    L=[]
    for c in T:
        v={p["voice"] for p in c["parts"]}
        if len(v)!=1 or list(v)[0] not in ("male","female"): continue
        x=[y[int(t*16000):int(t*16000)+16000] for t in np.arange(c["start"],max(min(c["end"],c["start"]+6)-1,c["start"]+.01),.5)]; x=[q for q in x if len(q)==16000 and np.sqrt((q**2).mean())>.008]
        if x: L.append((c,list(v)[0]=="female",emb(x)))
    k=np.arange(len(L))%5; res=[]
    for f in range(5):
        X=np.concatenate([e for (c,w,e),kk in zip(L,k) if kk!=f]); Y=np.concatenate([[w]*len(e) for (c,w,e),kk in zip(L,k) if kk!=f])
        clf=LogisticRegression(C=2,max_iter=3000,class_weight="balanced").fit(X,Y)
        for (c,w,e),kk in zip(L,k):
            if kk==f: res.append((c,w,float(clf.predict_proba(e)[:,1].mean())))
    res.sort(key=lambda r:r[0]["start"]); acc=np.mean([(p>.5)==w for c,w,p in res]); out[n]=[(c["id"],w,round(p,2)) for c,w,p in res]
    print(f"\n## {n} agrees with the lyrics on {acc:.0%} of {len(res)} lines",flush=True)
    for c,w,p in res:
        if (w and p<.35) or (not w and p>.65): print(f"  {c['id']:3} {c['start']:7.2f} lyrics {'HER' if w else 'HIM'} sounds {'HER' if p>.5 else 'HIM'} ({p:.2f})  {c['sung'][:62]}",flush=True)
json.dump(out,open(f"{S}/gs/who_{'_'.join(sys.argv[2:])}.json","w"))
