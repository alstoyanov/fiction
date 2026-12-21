# is it one singer? voice prints per section against the song's own verses, and against Albion's man and woman
import json,sys,glob,numpy as np,librosa,torch
S=sys.argv[1]; torch.set_num_threads(4)
from speechbrain.inference.speaker import EncoderClassifier; from speechbrain.utils.fetching import LocalStrategy
enc=EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb",savedir=S+"/ecapa",local_strategy=LocalStrategy.COPY)
def emb(y,a,b):
    X=[y[int(t*16000):int(t*16000)+24000] for t in np.arange(a,max(b-1.5,a+.01),1.0)]; X=[x for x in X if len(x)==24000 and np.sqrt((x**2).mean())>.008]
    if not X: return np.zeros((0,192))
    e=enc.encode_batch(torch.tensor(np.stack(X))).squeeze(1).detach().numpy(); return e/np.linalg.norm(e,axis=1,keepdims=True)
mean=lambda E:(lambda m:m/np.linalg.norm(m))(E.mean(0)); allv=[]
for n in range(1,11):
    P=glob.glob(f"projects/01-the-crucible-of-choice/{n:02d}-*")[0]; T=json.load(open(P+"/timing.json",encoding="utf-8")); M=json.load(open(f"{S}/cr/m_{n:02d}.json")); y,_=librosa.load(P+"/vocals.wav",sr=16000,mono=True); G={}
    for c,k in zip(T,M): G.setdefault(c["section"],[]).append(emb(y,k["s"],min(k["e"],k["s"]+5)))
    G={k:np.concatenate(v) for k,v in G.items()}; V=mean(G.get("verse 1",next(iter(G.values())))); allv.append(V)
    print(n,"like verse 1:",{k:round(float((e@V).mean()),2) for k,e in G.items() if len(e)},flush=True)
A=np.stack(allv); print("verses between songs"); print(np.round(A@A.T,2))
