import sys,glob,json,subprocess,numpy as np,stable_whisper
m=stable_whisper.load_model("medium.en",device="cpu")
for q in sys.argv[1:]:
    n,a,b=q.split(":"); a=float(a); P=glob.glob(f"projects/01-the-crucible-of-choice/{int(n):02d}-*")[0]
    for src in ("vocals.wav","song.wav"):
        x=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-ss",str(a),"-to",b,"-i",P+"/"+src,"-ac","1","-ar","16000","-f","f32le","-"]),np.float32).copy()
        r=m.transcribe(x,language="en",condition_on_previous_text=False,verbose=None,fp16=False); print(q,src[:4]," ".join(f"{w.word.strip()}[{w.start+a:.2f},{w.probability:.2f}]" for s in r.segments for w in s.words),flush=True)
