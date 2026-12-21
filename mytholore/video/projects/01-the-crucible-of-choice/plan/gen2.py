import json,sys,glob,numpy as np,librosa,torch
S=sys.argv[1]; torch.set_num_threads(4)
from speechbrain.inference.speaker import EncoderClassifier; from speechbrain.utils.fetching import LocalStrategy
from sklearn.linear_model import LogisticRegression
enc=EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb",savedir=S+"/ecapa",local_strategy=LocalStrategy.COPY)
def emb(X):
    E=[]
    for i in range(0,len(X),64): e=enc.encode_batch(torch.tensor(np.stack(X[i:i+64]))).squeeze(1).detach().numpy(); E.append(e/np.linalg.norm(e,axis=1,keepdims=True))
    return np.concatenate(E) if E else np.zeros((0,192))
D=np.load(S+"/duo2/D.npy",allow_pickle=True)[0]; rng=np.random.default_rng(0); X=[];Y=[];G=[]
for n,g in D.items():
    for w in "mf":
        v=g[w]; v=[v[i] for i in rng.permutation(len(v))[:60]]
        if v: X.append(emb(v)); Y+= [w=="f"]*len(v); G+=[n]*len(v)
X=np.concatenate(X);Y=np.array(Y);G=np.array(G)
acc=[(LogisticRegression(C=3,max_iter=2000,class_weight="balanced").fit(X[G!=n],Y[G!=n]).score(X[G==n],Y[G==n])) for n in D if (G==n).any()]; print("left-out accuracy",np.round(acc,2),flush=True)
clf=LogisticRegression(C=3,max_iter=2000,class_weight="balanced").fit(X,Y)
for n in range(1,11):
    P=glob.glob(f"projects/01-the-crucible-of-choice/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); M=json.load(open(f"{S}/cr/m_{n:02d}.json")); y,_=librosa.load(P+"/vocals.wav",sr=16000,mono=True); r={}; hi=[]
    for c,k in zip(T,M):
        x=[y[int(t*16000):int(t*16000)+16000] for t in np.arange(k["s"],max(min(k["e"],k["s"]+5)-1,k["s"]+.01),.5)]; x=[q for q in x if len(q)==16000 and np.sqrt((q**2).mean())>.008]
        if not x: continue
        p=clf.predict_proba(emb(x))[:,1]; r.setdefault(c["section"],[]).extend(p); 
        if p.mean()>.5: hi.append((c["id"],round(float(p.mean()),2)))
    print(n,{k:round(float(np.mean(v)),2) for k,v in r.items()},"\n    female-like lines:",hi,flush=True)
