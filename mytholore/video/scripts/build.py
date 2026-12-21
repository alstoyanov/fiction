"""timing.json + project.json -> the finished video.
python scripts/build.py <project folder>                      full video
python scripts/build.py <project folder> --preview 60 80      seconds 60-80 at half size"""
import argparse, concurrent.futures, hashlib, itertools, json, os, pathlib, shutil, subprocess
import cv2, numpy as np
from PIL import Image

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
FPS, LEAD, TAIL, FADE, XFADE = 24, .15, .6, 4, 1.5    # LEAD: text appears this early. TAIL: and stays this long after.
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--preview", nargs=2, type=float)
args = ap.parse_args()
VIDEO = pathlib.Path(__file__).resolve().parents[1]; proj = pathlib.Path(args.project).resolve()
W, H = (960, 540) if args.preview else (1920, 1080)
conf = json.loads((proj / "project.json").read_text(encoding="utf-8")); style = conf["style"]
style["font"] = str(VIDEO / "fonts" / style["font"])
cards = json.loads((proj / "timing.json").read_text(encoding="utf-8"))
song = proj / "song.wav"; (proj / "out").mkdir(exist_ok=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(song)]))
total = round(dur * FPS)
bgs = conf["backgrounds"]

# 1. Captions for YouTube
def ts(t): ms = round(t * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
(proj / "out/captions.srt").write_text("\n".join(
    f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{' '.join(p['text'] for p in c['parts']).replace(chr(10), ' ')}\n" for i, c in enumerate(cards, 1)), encoding="utf-8")

# 2. Cards: when each one is on screen, and how it moves
by_id = {c["id"]: c for c in cards}                   # "groups": lines shown together as one card, such as the two lines of a fast rap couplet
for g in conf.get("groups", []):
    cs = [by_id[i] for i in g]; parts, words = [], []
    for c in cs:
        if parts and [p["text"] for p in c["parts"]] == [p["text"] for p in cs[cs.index(c) - 1]["parts"]]: continue     # the same words again: show them once
        parts += c["parts"]; words += c.get("words") or []
    first = {**cs[0], "parts": parts, "end": cs[-1]["end"], "words": words}
    for c in cs: cards.remove(c)
    cards.append(first)
if conf.get("title"): cards.append({"section": "title", "parts": [{"voice": "both", "text": conf["title"]["text"]}], **conf["title"]})
cards.sort(key=lambda c: c["start"])
WEAK = set("a an the and but or of in on at to for from with my your his her i i'm it's that who".split())     # bad words to end a row on
ROW = conf.get("row", 36)                              # longest line that stays on one row
def wrap(parts):                                      # balanced rows, breaking at punctuation when it can
    out = []
    for p in parts:
        if "\n" in p["text"]: out += [{"voice": p["voice"], "text": l.strip()} for l in p["text"].split("\n")]; continue     # broken by hand
        words = p["text"].rstrip(",;").split(); n = len(p["text"]); rows = min(1 if n <= ROW else 2 if n <= max(76, 2 * ROW) else -(-n // max(36, ROW)), len(words)); best = None
        for cuts in itertools.combinations(range(1, len(words)), rows - 1):
            edges = [0, *cuts, len(words)]; lines = [" ".join(words[a:b]) for a, b in zip(edges, edges[1:])]
            cost = max(map(len, lines)) - sum(8 for l in lines[:-1] if l[-1] in ",.;:?!") + sum(8 for l in lines[:-1] if l.split()[-1].lower() in WEAK)
            if best is None or cost < best[0]: best = (cost, lines)
        out += [{"voice": p["voice"], "text": l} for l in best[1]]
    return out
COMES = {"breath": (1.15, .56), "veil": (.85, .42), "forge": (.4, .2), "meet": (.35, .2), "frost": (1.2, .42), "gather": (1.2, .35)}   # seconds until a letter can be read, and how far the letters of the last word are spread out
def in_time(fx, last, leaves, out_s):                 # a short line comes in faster, so that its last word can be read before the first one goes
    if fx["in"] not in COMES: return fx
    k = fx.get("speed", 1); arrive, spread = COMES[fx["in"]]; need = (arrive * .75 + spread * .9) / max(leaves + out_s * .2 - .15 - last, .01)
    return {**fx, "speed": round(min(max(need, k), 3), 2)} if need > k else fx
READ = conf.get("read", 1.0)                          # seconds the finished line stands still before it leaves
def lands(fx): a, b = COMES.get(fx["in"], (.2, .2)); k = fx.get("speed", 1); return a * .75 / k + b * .9 / max(k, 1)   # from the start of the last word until it can be read
def together(at, leaves, fx):                         # words sung too close to the end come a little early, as one phrase, instead of flashing up and going
    if fx["in"] in COMES and at[-1] + lands(fx) + READ > leaves: fx = {**fx, "speed": max(fx.get("speed", 1), 1.7)}
    by = max(leaves - READ - lands(fx), at[0] + .05); late = [i for i, x in enumerate(at) if x > by]; step = .06
    for j, i in enumerate(late): at = at[:i] + [min(at[i], max(by - step * (len(late) - 1 - j), (at[i - 1] + step) if i else at[0]))] + at[i + 1:]
    if fx["in"] in COMES and leaves - at[-1] - lands(fx) < .8: fx = {**fx, "speed": max(fx["speed"], 2.6)}      # a very short line: be quick about it
    return at, fx
fx_for = conf.get("effects", {})                      # how lines come and go: by singer, "singer/section", or line number (the last one wins)
def effect(c):
    v = "title" if c["section"] == "title" else c["parts"][0]["voice"]; e = {}
    for k in (v, f"{v}/{c['section'].split()[0]}", f"{v}/{c['section']}", str(c.get("id"))): e |= fx_for.get(k, {})
    return e if e.get("in") else None
for i, c in enumerate(cards):                         # two or three words with the next line right behind them: start a little early, if it's quiet before them
    n = len(c.get("words") or []); room = c["start"] - (cards[i - 1]["end"] if i else 0) - .8; until = (cards[i + 1]["start"] if i + 1 < len(cards) else dur) - c["start"]
    if 0 < n < 4 and effect(c) and until < 1.9 and room > 0: d = min(room, 1.9 - until, .4); cards[i] = {**c, "start": c["start"] - d, "words": [x - d for x in c["words"]]}
jobs, place = [], []
for i, c in enumerate(cards):
    nxt = cards[i + 1]["start"] if i + 1 < len(cards) else dur
    f0 = max(round((c["start"] - LEAD) * FPS), 0)
    f1 = min(round((c["end"] + c.get("hold", TAIL)) * FPS), round((nxt - LEAD) * FPS), total)
    fx = effect(c)
    if fx:                                            # letters come and go one by one: leave time for it, but clear the screen before the next line
        gap = nxt - c["end"]; out_s = min(fx.get("out_s", 1.0), max(gap + .30, .45)); out_s = min(out_s, max(nxt - .12 - (c.get("words") or [0])[-1] - .55, .35)) if c.get("words") else out_s; rest = max(.35, min((c.get("words") or [0])[-1] + lands(fx) + READ - c["end"], 1.5)); f1 = min(round((min(c["end"] + c.get("hold", rest), nxt - .12 - out_s) + out_s) * FPS), round((nxt - .06) * FPS), total)
        f1 = max(f1, min(round((c["end"] + .1) * FPS), round((nxt - .04) * FPS)))
    if f1 - f0 < 2: print(f"skipped (no time on screen): {c['parts']}"); continue
    if args.preview and not (f1 / FPS > args.preview[0] and f0 / FPS < args.preview[1]): continue
    big = c["section"] in ("title", "chorus", "final chorus", "hook", "refrain")
    b = [b for b in bgs if b["start"] <= max(c["start"], bgs[0]["start"])][-1]
    card = {"parts": wrap(c["parts"]), "frames": f1 - f0, "motion": "slam" if big else "rise", "scale": 1.25 if big else 1,
            "background": str(proj / b["file"]), "area": {"x": .5, "y": .5, "width": .86, **b.get("text", {})}}
    own = style.get("singers", {}).get(c["parts"][0]["voice"]) if len({p["voice"] for p in c["parts"]}) == 1 and c["section"] != "title" else None
    fade = [FADE, FADE]
    if own:                                           # this singer has a look of their own
        look = {**style, **own}; look.pop("singers"); look["font"] = str(VIDEO / "fonts" / pathlib.Path(look["font"]).name)
        dx, dy = own.get("shift", [0, 0]); card["area"]["x"] += dx; card["area"]["y"] += dy; fade = own.get("fade", fade)
        card |= {"look": look, "motion": own.get("motion", card["motion"]), "scale": own.get("scale", card["scale"])}
    if fx:
        n = len(" ".join(p["text"] for p in c["parts"]).split()); at = [c["start"]] * n if fx.get("whole") else c.get("words") or [c["start"] + (c["end"] - c["start"]) * .8 * k / n for k in range(n)]
        at, fx = together(list(at), f1 / FPS - out_s, fx); fx = in_time(fx, at[-1], f1 / FPS - out_s, out_s)
        card |= {"letters": {**fx, "out_s": round(out_s, 3)}, "words": [round(max(x - f0 / FPS - .06, 0), 3) for x in at]}
        if "scale" in fx: card["scale"] = fx["scale"]
    key = hashlib.sha1(json.dumps([card, style, FPS, W]).encode()).hexdigest()[:16]
    card["out"] = (proj / "cache" / key).as_posix(); jobs.append(card); place.append((f0, f1 - f0, card["out"], fade, card))

# 3. Blender renders whatever isn't in the cache yet
def blender(k):                                       # several at once: each takes every third card
    part = jobs[k::WORKERS]
    if not part: return
    job = proj / f"job{k}.json"; job.write_text(json.dumps({"fps": FPS, "size": [W, H], "style": style, "cards": part}), encoding="utf-8")
    run = subprocess.Popen([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(VIDEO / "scripts/render_text.py"), "--", str(job)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace"); tail = []
    for line in run.stdout:
        tail = (tail + [line])[-15:]
        if line.startswith("RENDERED"): print(line.strip(), flush=True)
    if run.wait(): raise SystemExit("".join(tail))
    job.unlink()
WORKERS = 3
with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool: list(pool.map(blender, range(WORKERS)))

# 4. One PNG per video frame: hard links to the cache where nothing changes, so they take little extra space
tl = proj / "timeline"; shutil.rmtree(tl, ignore_errors=True); tl.mkdir()
blank = proj / "cache" / f"blank{W}.png"; blank.parent.mkdir(exist_ok=True); Image.new("RGBA", (W, H)).save(blank)
used = set(); import text_fx
def finish(job):                                      # sparks, ash and mist, kept in memory only for the frames that have them
    i, (f0, n, out, _, card) = job; return [(f0 + k, x if isinstance(x, pathlib.Path) else cv2.imencode(".png", (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])[1]) for k, x in text_fx.process(card, FPS, W, H, i + 1)]
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    for frames in pool.map(finish, [(i, p) for i, p in enumerate(place) if "letters" in p[4]]):
        for f, x in frames:
            if f >= total: continue
            dst = tl / f"{f:05d}.png"
            if f in used:                             # the last of one line is still in the air when the next begins
                top = text_fx.read(x) if isinstance(x, pathlib.Path) else cv2.imdecode(x, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
                im = text_fx.over(text_fx.read(dst), top); dst.unlink(); text_fx.write(dst, im)
            elif isinstance(x, pathlib.Path): os.link(x, dst)
            else: dst.write_bytes(x.tobytes())
            used.add(f)
for f0, n, out, (fin, fout), card in place:
    if "letters" in card: continue
    for k in range(n):
        src, dst = f"{out}/{k:04d}.png", tl / f"{f0 + k:05d}.png"
        alpha = min((k + 1) / fin, (n - k) / fout, 1); used.add(f0 + k)
        if alpha < 1:
            im = Image.open(src); im.putalpha(im.getchannel("A").point(lambda v: round(v * alpha))); im.save(dst, compress_level=1)
        else: os.link(src, dst)
for f in set(range(total)) - used: shutil.copy(blank, tl / f"{f:05d}.png")     # copies: Windows allows 1023 links per file

# 5. Backgrounds move and crossfade; shadow + glow + text go on top; audio underneath
t0, t1 = args.preview or (0, dur)                     # a preview only builds the shots it shows
shots = []
for i, b in enumerate(bgs):
    start = b["start"] if i else 0; end = bgs[i + 1]["start"] + bgs[i + 1].get("fade", XFADE) if i + 1 < len(bgs) else dur + .5
    if end > t0 and start < t1: shots.append((i, b, start, round((end - start) * FPS)))
def clip(shot):                                       # shots with a "move" or "fx" go through animate.py, once
    i, b, start, n = shot
    if not ("move" in b or "fx" in b): return None
    import animate
    spec = {k: b[k] for k in ("move", "amount", "depth", "roll", "fx", "sky", "water", "crop", "cloth", "fog_color", "beams_to", "smoke_from", "coals_in", "expose") if k in b}; img = proj / b["file"]
    out = proj / "cache" / f"shot_{hashlib.sha1(json.dumps([spec, n, FPS, W, i]).encode() + img.read_bytes()).hexdigest()[:16]}.mp4"
    if not out.exists(): part = out.with_suffix(".part.mp4"); animate.animate(img, part, n, FPS, W, H, spec, seed=i + 1); os.replace(part, out); print(f"animated shot {i + 1} ({b['file']})", flush=True)
    return out
if any("move" in b or "fx" in b for _, b, *_ in shots):
    import animate
    for _, b, *_ in shots: animate.depth_of(proj / b["file"])
with concurrent.futures.ThreadPoolExecutor(3) as pool: clips = list(pool.map(clip, shots))
inputs, chains, last = [], [], ""
def blend(j):                                         # the few frames where two shots meet, made in Python
    import transitions, animate
    (i, b, start, _), (ia, ba, sa, _) = shots[j], shots[j - 1]; name = b["transition"]; n = round(b.get("fade", XFADE) * FPS)
    out = proj / "cache" / f"cut_{hashlib.sha1(json.dumps([name, n, W, clips[j - 1].name, clips[j].name, round((start - sa) * FPS)]).encode() + pathlib.Path(transitions.__file__).read_bytes()).hexdigest()[:16]}.mp4"
    if out.exists(): return out
    def frames(clip, skip):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{skip / FPS:.4f}", "-i", str(clip), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); return x if len(x) == n else np.concatenate([x, np.repeat(x[-1:], n - len(x), 0)])
    A, B = frames(clips[j - 1], round((start - sa) * FPS)), frames(clips[j], 0); d = [cv2.resize(animate.depth_of(proj / s["file"]), (W, H)) for s in (ba, b)]
    tmp = out.with_suffix(".part.mp4"); ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for k in range(n):
        im = transitions.ALL[name](A[k].astype(np.float32) / 255, B[k].astype(np.float32) / 255, (k + .5) / n, k / FPS, dA=d[0], dB=d[1], seed=i + 1)
        ff.stdin.write((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit("ffmpeg failed while writing " + str(out))
    tmp.replace(out); return out
cuts = {}
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    cuts = dict(zip(js := [j for j in range(1, len(shots)) if shots[j][1].get("transition") and clips[j] and clips[j - 1]], pool.map(blend, js)))
if cuts and len(cuts) == len(shots) - 1:              # every change is a made one: simply play shot, change, shot, change
    parts, N = [], lambda j: round(shots[j][1].get("fade", XFADE) * FPS)
    for j, (i, b, start, n) in enumerate(shots):
        if j: parts.append((cuts[j], 0, N(j)))
        a = N(j) if j else 0; z = round((shots[j + 1][2] - start) * FPS) if j + 1 < len(shots) else n
        parts.append((clips[j], a, z))
    off = round((t0 - shots[0][2]) * FPS); last = "b0"
    for q, (f, a, z) in enumerate(parts): inputs += ["-i", str(f)]; chains.append(f"[{q}:v]trim=start_frame={a}:end_frame={z},setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS},setsar=1,format=yuv420p[p{q}]")
    chains.append("".join(f"[p{q}]" for q in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0,trim=start_frame={off},setpts=PTS-STARTPTS[b0]"); count = len(parts)
else: count = len(shots)
for j, ((i, b, start, n), c) in enumerate(zip(shots, clips) if count == len(shots) else []):
    inputs += ["-i", str(c or proj / b["file"])]
    z = f"1+0.08*on/{n}" if i % 2 == 0 else f"1.08-0.08*on/{n}"
    look = "" if c else (f"scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos,crop=3840:2160,"
                         f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},")
    chains.append(f"[{j}:v]{look}trim=start_frame={round(max(t0 - start, 0) * FPS)},setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS},setsar=1,format=yuv420p[b{j}]")
    if j: chains.append(f"[{last}][b{j}]xfade=transition=fade:duration={b.get('fade', XFADE)}:offset={max(start - t0, 0)}[x{j}]")
    last = f"x{j}" if j else "b0"
k = W / 1920; t = count
ends = (",fade=t=in:d=1" if t0 == 0 else "") + (f",fade=t=out:st={dur - t0 - 2}:d=2" if t1 >= dur else "")
chains += [f"[{last}]eq=brightness={conf.get('darken', -.06)}:gamma={conf.get('gamma', 1)},vignette={conf.get('vignette', 'PI/5')}[bg]",
           f"[{t}:v]format=rgba,split=3[t][s][g]",
           f"[s]colorchannelmixer=rr=0:gg=0:bb=0:aa={style.get('shadow', .85)},gblur=sigma={14 * k}[shadow]",
           f"[g]gblur=sigma={22 * k},colorchannelmixer=aa={style['glow']}[glow]",
           f"[bg][shadow]overlay[o1];[o1][glow]overlay[o2];[o2][t]overlay{ends},format=yuv420p[v]"]
final = proj / "out" / ("preview.mp4" if args.preview else f"{proj.name}.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-framerate", str(FPS), "-start_number", str(round(t0 * FPS)), "-i", str(tl / "%05d.png"),
                "-ss", str(t0), "-i", str(song), "-filter_complex", ";".join(chains), "-map", "[v]", "-map", f"{t + 1}:a", "-t", str(t1 - t0),
                "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(final)], check=True)
print(final)
