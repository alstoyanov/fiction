"""lyrics.json + audio -> timing.json.   python scripts/align.py <project folder> [model]"""
import json, pathlib, sys
import stable_whisper

proj = pathlib.Path(sys.argv[1]); model = sys.argv[2] if len(sys.argv) > 2 else "medium.en"
out = proj / "timing.json"
if out.exists(): sys.exit(f"{out} exists (it may hold your corrections). Delete it to align again.")
cards = json.loads((proj / "lyrics.json").read_text(encoding="utf-8"))
audio = proj / "vocals.wav"                         # a vocals-only stem is far easier to align
if not audio.exists(): audio = proj / "song.wav"
res = stable_whisper.load_model(model, device="cpu").align(
    str(audio), "\n".join(c["sung"] for c in cards), language="en", original_split=True)
if len(res.segments) != len(cards): sys.exit(f"{len(res.segments)} segments for {len(cards)} lines")
for c, s in zip(cards, res.segments):
    p = sum(w.probability for w in s.words) / len(s.words)
    c.update(start=round(s.start, 2), end=round(s.end, 2), p=round(p, 2))
    flag = "  <-- CHECK" if p < .5 or s.end - s.start < .4 else ""
    print(f"#{c['id']:<3} {s.start:7.2f} {s.end:7.2f}  p={p:.2f}  {c['sung']}{flag}")
out.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
