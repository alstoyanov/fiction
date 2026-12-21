import sys,glob,wave,numpy as np
def act(n,a,b,th=-42):
    P=glob.glob(f"projects/01-the-crucible-of-choice/{n:02d}-*")[0]; w=wave.open(P+"/vocals.wav"); sr=w.getframerate(); w.setpos(int(a*sr)); x=np.frombuffer(w.readframes(int((b-a)*sr)),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768
    h=int(.02*sr); r=20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))+1e-6); on=r>th; s=[];i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j:j+8].any(): j+=1
            if j-i>3: s.append(f"{a+i*.02:.2f}-{a+j*.02:.2f}({r[i:j].max():.0f})")
            i=j
        else: i+=1
    return s
if __name__=="__main__":
    for q in sys.argv[1:]: n,a,b=q.split(":")[:3]; print(q,*act(int(n),float(a),float(b)))
