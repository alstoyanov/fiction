"""Join finished songs into one album video.
python scripts/album.py album <out.mp4>                        the whole album, with the joins in PLANS (one per pair of songs)
set ALBUM=crown-of-avalon to work on another album than Ashes of Albion
python scripts/album.py sample <out.mp4> A:B:kind:T1:T2 ...    a short clip around each join, for listening (T2: "-" for one transition)
kind: hard (a short pause after the last hit), mid (the next song starts as the last one fades), soft (they overlap)"""
import json, os, pathlib, subprocess, sys, wave
import cv2, numpy as np
VIDEO = pathlib.Path("D:/Git/fiction/mytholore/video"); sys.path.insert(0, str(VIDEO / "scripts"))
import transitions
ALBUM = VIDEO / "projects" / os.environ.get("ALBUM", "ashes-of-albion"); WORK = pathlib.Path(__file__).parent; PY = VIDEO / ".venv/Scripts/python.exe"
FPS, W, H, D, B0, L_PREF, SR, TARGET = 24, 1920, 1080, 24, 12, 120, 48000, -14.0     # D: transition frames, B0: frames of the next song's fade-in skipped, L_PREF: card frames
GAP = {"hard": 1.2, "mid": -.8, "soft": -2.5}      # seconds between the last sound of one song and the first of the next (minus: overlap)
ROMAN = "I II III IV V VI VII VIII IX X XI XII".split()
songs = {p.name[:2]: p for p in sorted(ALBUM.glob("[01][0-9]-*"))}
def run(*a): subprocess.run([str(x) for x in a], check=True)
def out(*a): return subprocess.check_output([str(x) for x in a], text=True)

def audio(n):                                       # float32 stereo at 48 kHz
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(songs[n] / "song.wav"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2)
def loud(n):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(songs[n] / "song.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([l for l in s.splitlines() if l.strip().startswith("I:")][-1].split()[1])
def sound(x):                                       # first and last moment with sound in it (45 dB below the loudest)
    m = x.mean(1); w = SR // 20; k = len(m) // w; db = 20 * np.log10(np.sqrt((m[:k * w].reshape(k, w) ** 2).mean(1)) + 1e-9); on = np.where(db > db.max() - 45)[0]
    return on[0] * w / SR, (on[-1] + 1) * w / SR
def mp4(n): return songs[n] / "out" / f"{songs[n].name}.mp4"
def keys(path): return [round(float(l.split(",")[0]) * FPS) for l in out("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", path).split() if "K" in l]
def frames(path, f0, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{f0 / FPS:.5f}", "-i", str(path), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); assert len(x) == n, (path, f0, n, len(x)); return x

def plan(a, b, kind):
    xa, xb = audio(a), audio(b); sa, ea = sound(xa); sb, eb = sound(xb); dur_a = len(xa) / SR
    ob = round((ea + GAP[kind] - sb) * FPS)         # frame of song A where song B starts
    cut = min(round(ea * FPS), round((dur_a - 1.2) * FPS))     # A's picture is gone by here (its own fade-out has begun)
    if ob + B0 >= cut: return {"a": a, "b": b, "kind": kind, "ob": ob, "cut": cut, "two": True, "ea": ea, "sb": sb}   # dark in between
    cut = max(min(ob + B0 + D, round((dur_a - .8) * FPS)), ob + D); return {"a": a, "b": b, "kind": kind, "ob": ob, "cut": cut, "two": False, "ea": ea, "sb": sb}

def segment(j, path, T1, T2):                       # from a keyframe of A to a keyframe of B: the only part encoded again
    ob, cut = j["ob"], j["cut"]; ka = max(k for k in keys(mp4(j["a"])) if k <= cut - D - FPS)
    first = ob + B0 if j["two"] else cut - D        # album frame (A's time) where B's picture is first used
    kb = min(k for k in keys(mp4(j["b"])) if k >= first - ob + D + FPS)
    A = frames(mp4(j["a"]), ka, cut - ka); Bf = frames(mp4(j["b"]), first - ob, kb - (first - ob))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    f = lambda x: x.astype(np.float32) / 255; put = lambda im: ff.stdin.write((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    black = np.zeros((H, W, 3), np.float32); seed = int(j["b"])
    for x in A[:-D]: ff.stdin.write(x.tobytes())
    if j["two"]:
        for k in range(D): put(transitions.ALL[T1](f(A[-D + k]), black, (k + .5) / D, k / FPS, seed=seed))
        for k in range(first - cut): ff.stdin.write(bytes(H * W * 3))
        for k in range(D): put(transitions.ALL[T2](black, f(Bf[k]), (k + .5) / D, k / FPS, seed=seed + 20))
    else:
        for k in range(D): put(transitions.ALL[T1](f(A[-D + k]), f(Bf[k]), (k + .5) / D, k / FPS, seed=seed))
    for x in Bf[D:]: ff.stdin.write(x.tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    return ka, kb                                   # album frames: the segment covers A[ka:] .. B[:kb]

def ts(src, dst, f0=None, f1=None):                 # a piece of a finished video, copied without encoding again
    seek = [] if f0 is None else ["-ss", f"{f0 / FPS:.5f}"]; n = [] if f1 is None else ["-frames:v", f1 - f0]     # f0 is a keyframe
    run("ffmpeg", "-v", "error", "-y", *seek, "-i", src, *n, "-map", "0:v", "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", dst)

def sample(dst, joins, pad=12):
    pieces, sounds = [], []
    for i, (a, b, kind, T1, T2) in enumerate(joins):
        j = plan(a, b, kind); print(j, flush=True); seg = WORK / f"seg_{a}{b}.mp4"; ka, kb = segment(j, seg, T1, T2)
        ka0 = max(k for k in keys(mp4(a)) if k <= ka - pad * FPS); kb1 = min(k for k in keys(mp4(b)) if k >= kb + pad * FPS)
        for name, args in ((f"p{i}a", (mp4(a), ka0, ka)), (f"p{i}s", (seg,)), (f"p{i}b", (mp4(b), kb, kb1))):
            ts(*args[:1], WORK / f"{name}.ts", *args[1:]); pieces.append(WORK / f"{name}.ts")
        xa, xb = audio(a) * 10 ** ((TARGET - loud(a)) / 20), audio(b) * 10 ** ((TARGET - loud(b)) / 20)
        t0, t1 = ka0 / FPS, (j["ob"] + kb1) / FPS; mix = np.zeros((round((t1 - t0) * SR), 2), np.float32)
        pa = xa[round(t0 * SR):]; mix[:len(pa)] += pa[:len(mix)]
        if kind != "hard":                          # the end of A fades away under the start of B
            s = round((j["ob"] / FPS + j["sb"] - t0) * SR); e = round((j["ea"] + .3 - t0) * SR); r = np.ones(len(mix), np.float32)
            r[s:e] = np.cos(np.linspace(0, np.pi / 2, e - s)) ** 2; r[e:] = 0; mix[:, 0] *= r; mix[:, 1] *= r
        o = round((j["ob"] / FPS - t0) * SR); mix[o:] += xb[:len(mix) - o]
        if i: mix[:SR // 2] *= np.linspace(0, 1, SR // 2)[:, None]
        mix[-SR // 2:] *= np.linspace(1, 0, SR // 2)[:, None]; sounds.append(mix)
    (WORK / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in pieces))
    wav = WORK / "sample.f32"; np.concatenate(sounds).astype(np.float32).tofile(wav)
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", WORK / "list.txt", "-f", "f32le", "-ar", SR, "-ac", 2, "-i", wav,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest", dst)
    print(dst)

PLANS = {"ashes-of-albion": [("mid", "crack", "-"), ("hard", "ashes", "flames"), ("hard", "snuff", "frost"), ("soft", "mist", "-"), ("mid", "shaft", "-"), ("mid", "gate", "-"),
        ("hard", "shroud", "charge"), ("hard", "ashes", "rack"), ("hard", "shroud", "banner"), ("hard", "snuff", "mist"), ("soft", "ashes", "-")],
         "crown-of-avalon": [("hard", "shade", "frost"), ("mid", "shaft", "-"), ("hard", "shade", "flames"), ("hard", "snuff", "shaft"), ("soft", "mist", "-"),
        ("hard", "ripple", "flames"), ("hard", "snuff", "shade"), ("mid", "crack", "mist"), ("hard", "ashes", "charge"), ("mid", "mist", "-"), ("soft", "shaft", "-")]}
PLAN = PLANS[ALBUM.name]
def album(dst):
    dst = pathlib.Path(dst).resolve(); parts = dst.parent / "parts"; parts.mkdir(parents=True, exist_ok=True); ns = sorted(songs)
    js = [plan(a, b, k) | {"T": (t1, t2)} for (a, b), (k, t1, t2) in zip(zip(ns, ns[1:]), PLAN)]
    start, segs = [0], []                           # album frame where each song's own frame 0 sits
    for j in js: start.append(start[-1] + j["ob"])
    pieces, prev = [], 0                            # prev: first frame of the current song still to copy
    for i, j in enumerate(js):
        seg = parts / f"seg_{j['a']}{j['b']}.mp4"; ka, kb = segment(j, seg, *j["T"]); print(j["a"], "->", j["b"], j["kind"], j["T"], flush=True)
        ts(mp4(j["a"]), parts / f"{j['a']}.ts", prev, ka); ts(seg, parts / f"seg_{j['a']}.ts"); pieces += [parts / f"{j['a']}.ts", parts / f"seg_{j['a']}.ts"]; prev = kb
    last = ns[-1]; nlast = int(out("ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", mp4(last)).split()[0])
    ts(mp4(last), parts / f"{last}.ts", prev, nlast); pieces.append(parts / f"{last}.ts")
    total = start[-1] + nlast; n = round(total / FPS * SR); mix = np.lib.format.open_memmap(parts / "mix.npy", "w+", np.float32, (n, 2))
    for i, a in enumerate(ns):                      # each song at the same loudness, where it starts in the album
        x = audio(a) * np.float32(10 ** ((TARGET - loud(a)) / 20)); o = round(start[i] / FPS * SR)
        if i < len(js) and js[i]["kind"] != "hard":  # its end fades away under the start of the next song
            j = js[i]; s0 = round((j["ob"] / FPS + j["sb"]) * SR); e0 = min(round((j["ea"] + .3) * SR), len(x)); x = x.copy()
            x[s0:e0] *= (np.cos(np.linspace(0, np.pi / 2, e0 - s0)) ** 2)[:, None]; x[e0:] = 0
        m = min(len(x), n - o); mix[o:o + m] += x[:m]; print("sound", a, round(loud(a), 1), flush=True)
    mix[-SR:] *= np.linspace(1, 0, SR, dtype=np.float32)[:, None]; mix.flush(); mix[:].tofile(parts / "mix.f32"); del mix
    count = lambda p: int(out("ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p).split()[0])
    sizes = [count(p) for p in pieces]; assert sum(sizes) == total, (sizes, total)
    # each piece's exact length: without it the pieces drift (lengths read from the files come out a little short), and
    # joining the raw stream instead loses the display times, so players show the frames out of order
    (parts / "list.txt").write_text("".join(f"file '{p.as_posix()}'\nduration {n / FPS:.6f}\n" for p, n in zip(pieces, sizes)))
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", parts / "list.txt", "-f", "f32le", "-ar", SR, "-ac", 2, "-i", parts / "mix.f32",
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", dst)
    marks = [0.0] + [(start[i + 1] / FPS + j["sb"]) for i, j in enumerate(js)]
    (dst.parent / "chapters.json").write_text(json.dumps([{"song": songs[a].name, "start": round(t, 2)} for a, t in zip(ns, marks)], indent=1))
    def srt(t): ms = round(t * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    cards = [(start[i] / FPS + c["start"], start[i] / FPS + c["end"], " ".join(q["text"] for q in c["parts"]).replace("\n", " "))
             for i, a in enumerate(ns) for c in json.loads((songs[a] / "timing.json").read_text(encoding="utf-8"))]
    (dst.parent / "captions.srt").write_text("\n".join(f"{k}\n{srt(t0)} --> {srt(t1)}\n{x}\n" for k, (t0, t1, x) in enumerate(cards, 1)), encoding="utf-8")
    print(dst, total, "frames", flush=True)

if __name__ == "__main__" and sys.argv[1] == "sample":
    sample(sys.argv[2], [tuple(x.split(":")) for x in sys.argv[3:]])
if __name__ == "__main__" and sys.argv[1] == "album":
    album(sys.argv[2])
