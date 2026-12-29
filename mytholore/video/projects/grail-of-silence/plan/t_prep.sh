cd D:/Git/fiction/mytholore/video; export PYTHONIOENCODING=utf-8; S="$1"; R=projects/grail-of-silence
for P in $R/[01]*; do [ -f $P/vocals.wav ] || { echo "sep $P $(date +%T)"; "$S/demucs-venv/Scripts/python" "$S/sep.py" $P/song.wav $P/vocals.wav 2>/dev/null | tail -1; }; done
for P in $R/[01]*; do [ -f $P/timing.json ] || { echo "align $P $(date +%T)"; .venv/Scripts/python scripts/align.py $P 2>/dev/null | grep -c CHECK; }; done
.venv/Scripts/python - "$S" <<'PY'
import json,glob,sys,stable_whisper
m=stable_whisper.load_model("medium.en",device="cpu")
for P in sorted(glob.glob("projects/grail-of-silence/[01]*")):
    n=P.replace("\\","/").split("/")[-1][:2]
    r=m.transcribe(P+"/vocals.wav",language="en",condition_on_previous_text=False,verbose=None,fp16=False)
    json.dump([[w.word.strip(),round(float(w.start),2),round(float(w.end),2),round(float(w.probability),2)] for s in r.segments for w in s.words],open(f"{sys.argv[1]}/gs/h_{n}.json","w",encoding="utf-8")); print("heard",n,flush=True)
PY
echo ALLDONE $(date +%T)
