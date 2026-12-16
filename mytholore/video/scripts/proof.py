"""timing.json -> proof.mp4, a plain numbered video for checking timing and singers.   python scripts/proof.py <project folder>
Optional per line in timing.json: "check": "who" shows a red note, for lines you aren't sure about."""
import json, pathlib, subprocess, sys

proj = pathlib.Path(sys.argv[1])
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BorderStyle, Outline, Alignment, MarginL, MarginR
Style: D,Arial,44,&H00FFFFFF,&H00000000,1,2,5,40,40
[Events]
Format: Layer, Start, End, Style, Text
"""
#          label  colour (BGR)  row
LOOK = {"male": ("HIM", "50B4FF", 270), "female": ("HER", "FFC890", 400), "both": ("BOTH", "90FF90", 335), "choir": ("CHOIR", "60E0FF", 335),
        "lead": ("HIM", "50B4FF", 270), "crowd": ("CROWD", "FFC890", 400), "judge": ("JUDGE", "90FF90", 400), "robot": ("MACHINE VOICE", "FF90D0", 400)}
cards = json.loads((proj / "timing.json").read_text(encoding="utf-8")); ev = []
def put(a, b, x, y, size, color, text): ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},D,{{\\pos({x},{y})\\fs{size}\\c&H{color}&}}{text}")
for i, c in enumerate(cards):
    a, b = c["start"], c["end"]; label, color, y = LOOK.get(c["parts"][0]["voice"], ("", "FFFFFF", 335))
    text = " ".join(f"{{\\c&H{LOOK.get(p['voice'], ('', 'FFFFFF'))[1]}&}}{p['text']}" for p in c["parts"]).replace("\n", " ")
    put(a, b, 640, y, 44 if len(c["sung"]) < 46 else 36, color, text)
    put(a, b, 640, y - 48, 24, color, f"#{c['id']}  {label}  ({c['section']})")
    if c.get("check"): put(a, b, 640, 490, 28, "5050FF", f"?  not sure: {c['check']}")
    if i + 1 < len(cards):
        n = cards[i + 1]; l, k, _ = LOOK.get(n["parts"][0]["voice"], ("", "FFFFFF", 0)); put(a, n["start"], 640, 610, 26, k, f"{{\\alpha&H70&}}next:  #{n['id']}  {l}  {n['sung']}")
if cards: n = cards[0]; l, k, _ = LOOK.get(n["parts"][0]["voice"], ("", "FFFFFF", 0)); put(0, n["start"], 640, 610, 26, k, f"{{\\alpha&H70&}}next:  #{n['id']}  {l}  {n['sung']}")
(proj / "proof.ass").write_text(head + "\n".join(ev), encoding="utf-8")
clock = r"drawtext=fontfile='C\:/Windows/Fonts/consola.ttf':text='%{pts\:hms}':x=20:y=20:fontsize=28:fontcolor=yellow"
name = r"drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='" + proj.resolve().name.replace("'", "") + r"':x=w-tw-20:y=22:fontsize=22:fontcolor=gray"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=0x202020:s=1280x720:r=24", "-i", "song.wav",
                "-vf", f"ass=proof.ass,{clock},{name}", "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "proof.mp4"], cwd=proj, check=True)
print(proj / "proof.mp4")
