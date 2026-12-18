"""What the 3D letters leave in the air: sparks when a word lands, ash or mist when a line goes. build.py calls it.

in   forge, strike (sparks)   meet (warm and cold sparks)   breath, veil (drifting motes)   gather (ash blows in and settles into the letters)
     frost (the letters freeze into shape)
out  ash (crumbles in the wind), burn (burns away from below, and the ash falls), snow (falls apart into snowflakes),
     leaves (blows away as autumn leaves), wash (the rain washes the paint down), rust (rusts through and falls in flakes), slash (a blade cuts through the line and the halves slide off), embers (glows and rises as sparks from a campfire), echo (repeats fainter and further away), worn (worn off like an old inscription), seeds (drifts off like dandelion seeds), topple (dust), mist (dissolves upwards), ripple (like water), sink (dust), split (dust)"""
import json, math, pathlib
import cv2, numpy as np

def noise(h, w, seed, cell=90):
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for o in range(4):
        n = max(int(cell / 2 ** o), 3); out += cv2.resize(rng.random((h // n + 3, w // n + 3), np.float32), (w, h), interpolation=cv2.INTER_CUBIC) / 2 ** o
    return (out - out.min()) / (out.max() - out.min())

def read(path): return cv2.imread(str(path), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255       # BGRA
smooth = lambda a: (lambda x: x * x * (3 - 2 * x))(np.clip(a, 0, 1))

class Dots:
    """Small glowing or ashen particles, drawn as colour plus opacity."""
    def __init__(self): self.p = []
    def add(self, **k): self.p.append(k)
    def draw(self, t, H, W):
        s = W / 1920; sharp = np.zeros((H, W, 4), np.float32); soft = np.zeros((H, W, 4), np.float32); any_ = False
        for p in self.p:
            a = t - p["t"]
            if a < 0 or a > p["life"]: continue
            any_ = True; q = a / p["life"]; drag = (1 - math.exp(-p["drag"] * a)) / p["drag"]
            x = p["x"] + (p["vx"] * drag + p["wx"] * a + p["w"] * math.sin(a * p["f"] + p["ph"])) * s
            y = p["y"] + (p["vy"] * drag + p["g"] * a * a / 2 + p["w"] * .6 * math.cos(a * p["f"] * .8 + p["ph"])) * s
            if "ox" in p: e = (1 - q) ** 1.7; x = p["x"] + (p["ox"] * e + p["w"] * e * math.sin(a * p["f"] + p["ph"])) * s; y = p["y"] + (p["oy"] * e + p["w"] * e * math.cos(a * p["f"] + p["ph"])) * s     # on its way to a letter
            v = p["v"] * min(a / .06, 1) * (1 - q) ** p.get("fade", 1); dst = soft if p.get("soft") else sharp; R = max(p["r"] * s * (1 - .4 * q), .5); col = p["c"]
            if p.get("cool"): col = tuple(c * (1 - q) + k * q for c, k in zip(col, (.10, .11, .13)))
            if not (-20 < x < W + 20 and -20 < y < H + 20): continue
            if p.get("streak"):
                vx, vy = p["vx"] * math.exp(-p["drag"] * a), p["vy"] * math.exp(-p["drag"] * a) + p["g"] * a
                cv2.line(dst, (int(x * 16), int(y * 16)), (int((x - vx * .022 * s) * 16), int((y - vy * .022 * s) * 16)), (*col, v), max(round(R), 1), cv2.LINE_AA, 4)
            else: cv2.ellipse(dst, (int(x * 16), int(y * 16)), (int(R * 16), int(max(R * p.get("flat", 1), .5) * 16)), math.degrees(p["ph"] + a * 2), 0, 360, (*col, v), -1, cv2.LINE_AA, 4)
        if not any_: return None
        soft = cv2.GaussianBlur(soft, (0, 0), 3 * s); return over(soft, sharp)

def over(a, b):
    """b on top of a; straight alpha"""
    A, B = a[..., 3:], b[..., 3:]; o = B + A * (1 - B); return np.dstack([(b[..., :3] * B + a[..., :3] * A * (1 - B)) / np.maximum(o, 1e-4), o])

def process(card, fps, W, H, seed):
    """Yields (frame offset, image or path) for the line itself and for what is still in the air after it."""
    src = pathlib.Path(card["out"]); n = card["frames"]; L = card["letters"]; boxes = json.loads((src / "words.json").read_text()); rng = np.random.default_rng(seed); s = W / 1920
    total = n / fps; o0 = total - L["out_s"]; dots = Dots(); warm, cold = [(.10, .42, 1.0), (.18, .60, 1.0), (.06, .28, .95)], [(1.0, .86, .66), (1.0, .78, .50), (1.0, .95, .86)]
    for x0, y0, x1, y1, t in boxes:
        wide = (x1 - x0) / s
        if L["in"] in ("strike", "forge", "meet"):
            hit = L["in"] != "forge"; hue = warm + cold if L["in"] == "meet" else warm
            for _ in range(int((10 + wide / 9) * (1 if hit else .55))):
                a = rng.uniform(-math.pi, 0); v = rng.uniform(120, 620 if hit else 260)
                dots.add(t=t + (.1 if hit else rng.uniform(.0, .5)), life=rng.uniform(.3, 1.0), x=rng.uniform(x0, x1), y=y1 - rng.uniform(0, .25) * (y1 - y0), vx=math.cos(a) * v, vy=math.sin(a) * v, drag=2.6, g=520 if hit else 60, wx=25,
                         w=4, f=5, ph=rng.uniform(0, 6), r=rng.uniform(.8, 2.0), v=rng.uniform(.6, 1), c=hue[rng.integers(len(hue))], streak=hit)
        elif L["in"] in ("breath", "veil"):
            for _ in range(int(5 + wide / 26)):
                dots.add(t=t + rng.uniform(-.1, .9), life=rng.uniform(1.0, 2.4), x=rng.uniform(x0, x1), y=rng.uniform(y0, y1 + 20 * s), vx=0, vy=rng.uniform(-40, -8), drag=.5, g=0, wx=rng.uniform(-6, 14), w=rng.uniform(4, 16), f=rng.uniform(.8, 2), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.2), v=rng.uniform(.3, .85), c=cold[rng.integers(3)], soft=rng.random() < .5)
    X0, Y0, X1, Y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    last = read(src / f"{max(round(o0 * fps) - 1, 0):04d}.png"); ys, xs = np.nonzero(last[::3, ::3, 3] > .5); ys, xs = ys * 3, xs * 3
    N = noise(H, W, seed, 70); gx = np.clip((np.arange(W, dtype=np.float32) - X0) / max(X1 - X0, 1), 0, 1)[None]
    come = None
    if L["in"] in ("gather", "frost"):                                     # when each point of each letter is there
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); best = np.full((H, W), 1e9, np.float32); come = np.zeros((H, W), np.float32); cool = L["in"] == "frost"; slow = (.6 if cool else .42) / L.get("speed", 1); pale = cool or card["parts"][0]["voice"] == "female"
        for x0, y0, x1, y1, t in boxes:
            far = np.maximum(np.maximum(x0 - xx, xx - x1), 0) + 2 * np.maximum(np.maximum(y0 - yy, yy - y1), 0); near = far < best; best[near] = far[near]; come[near] = (t - .06 + slow * (.55 * np.clip((xx - x0) / max(x1 - x0, 1), 0, 1) + (.25 * noise(H, W, seed + 4, 46) + .55 * np.abs(noise(H, W, seed + 6, 22) * 2 - 1) if cool else .45 * noise(H, W, seed + 4, 46) + .35 * noise(H, W, seed + 6, 9))))[near]
        settled = float(max(b[4] for b in boxes)) + slow * 1.3 + .15
        for i in rng.integers(0, len(xs), min(260, len(xs))) if len(xs) and cool else []:       # ice glints where it freezes
            x, y = float(xs[i]), float(ys[i]); dots.add(t=float(come[ys[i], xs[i]]) + rng.uniform(0, .5), life=rng.uniform(.25, .9), x=x, y=y, vx=0, vy=0, drag=1, g=0, wx=0, w=0, f=1, ph=rng.uniform(0, 6), r=rng.uniform(1, 2.6), v=rng.uniform(.6, 1), c=cold[2], soft=rng.random() < .3)
        for i in rng.integers(0, len(xs), min(1500, len(xs))) if len(xs) and not cool else []:
            x, y = float(xs[i]), float(ys[i]); at = float(come[ys[i], xs[i]]) + .03; life = rng.uniform(.45, 1.2); hot = rng.random() < .25; g = rng.uniform(.55, .9) if rng.random() < .55 else rng.uniform(.06, .22)
            dots.add(t=at - life, life=life, x=x, y=y, vx=0, vy=0, wx=0, g=0, drag=1, ox=-rng.uniform(60, 420), oy=-rng.uniform(-60, 260), w=rng.uniform(10, 46), f=rng.uniform(2, 6), ph=rng.uniform(0, 6), r=rng.uniform(1.4, 4.8), flat=rng.uniform(.35, .9), v=rng.uniform(.6, 1), fade=.15,
                     c=(cold if pale else warm)[rng.integers(3)] if hot else (g * 1.12, g * 1.04, g * .94) if pale else (g * .94, g * .97, g), soft=rng.random() < .15)
    if L["out"] == "burn":                                                 # every row from its own foot up, so the words sung last aren't the first to go
        rows = []
        for a, b in sorted((b[1], b[3]) for b in boxes):
            if rows and a < (rows[-1][0] + rows[-1][1]) / 2: rows[-1][1] = max(rows[-1][1], b)
            else: rows.append([a, b])
        yy = np.arange(H, dtype=np.float32); gy = np.zeros(H, np.float32); best = np.full(H, 1e9, np.float32)
        for a, b in rows: off = np.abs(yy - (a + b) / 2); m = off < best; best[m] = off[m]; gy[m] = np.clip((b - yy[m]) / max(b - a, 1), 0, 1)
        gy = gy[:, None]; when = (.62 * gy + .26 * N + .12 * noise(H, W, seed + 6, 9)) * .82       # from the bottom up
    if L["out"] == "snow": when = (.25 * gx + .40 * N + .35 * noise(H, W, seed + 6, 9)) * .82
    if L["out"] in ("wash", "rust", "slash", "embers", "echo", "worn", "seeds"):                                    # in reading order: the word sung last is the last to go
        tops = []
        for a, b in sorted((b[1], b[3]) for b in boxes):
            if tops and a < sum(tops[-1]) / 2: tops[-1] = (tops[-1][0], max(tops[-1][1], b))
            else: tops.append((a, b))
        line = np.abs(np.arange(H)[:, None] - np.array([[(a + b) / 2 for a, b in tops]])).argmin(1) / max(len(tops) - 1, 1); read_at = (.42 * line[:, None] + (.58 if len(tops) > 1 else 1) * gx).astype(np.float32)
    if L["out"] == "slash":                                                # one stroke through every row, from its first word to its last
        cuts = [((a + b) / 2, (b - a) * .30 * (-1 if i % 2 else 1), .22 * i / max(len(tops) - 1, 1)) for i, (a, b) in enumerate(tops)]; STROKE = .34
        for yc, rise, start in cuts:
            for _ in range(130):
                f = rng.random(); x = X0 + f * (X1 - X0); y = yc + rise * (.5 - f) * 2; a = rng.uniform(-2.4, .5); v0 = rng.uniform(80, 620); dots.add(t=o0 + (start + STROKE * f) * L["out_s"] + rng.uniform(0, .03), life=rng.uniform(.15, .6), x=x, y=y, vx=math.cos(a) * v0 + 160, vy=math.sin(a) * v0, drag=2.2, g=520, wx=0, w=0, f=1, ph=0, r=rng.uniform(.8, 2.6), v=rng.uniform(.7, 1), c=warm[rng.integers(3)], cool=True, soft=rng.random() < .1)
    if L["out"] == "wash":
        c = np.random.default_rng(seed + 9); col = [cv2.resize(c.random((1, n), np.float32), (W, 1), interpolation=cv2.INTER_CUBIC)[0] for n in (14, 80, 320)]; col = .4 * col[0] + .35 * col[1] + .25 * col[2]; col = np.clip((col - col.min()) / (col.max() - col.min()), 0, 1)[None]
        when = (.72 * read_at + .28 * col) * .62; heads = sorted({round(b[1]) for b in boxes}); rowtop = np.zeros(H, np.float32); rowend = np.zeros(H, np.float32); rows = []
        for a, b in sorted((b[1], b[3]) for b in boxes):
            if rows and a < (rows[-1][0] + rows[-1][1]) / 2: rows[-1] = [min(rows[-1][0], a), max(rows[-1][1], b)]
            else: rows.append([a, b])
    if L["out"] == "rust": when = (.60 * read_at + .22 * N + .18 * noise(H, W, seed + 6, 14)) * .82; spot = noise(H, W, seed + 8, 34)
    if L["out"] in ("embers", "seeds"): when = (.52 * read_at + .30 * N + .18 * noise(H, W, seed + 6, 9)) * .82
    if L["out"] == "worn": when = (.46 * read_at + .26 * N + .28 * noise(H, W, seed + 6, 12)) * .72
    if L["out"] in ("ash", "leaves"): when = (.5 * gx + .5 * N) * .82                  # the wind takes it from left to right
    elif L["out"] == "mist": when = (.35 * (1 - gx) + .65 * N) * .6
    if len(xs) and L["out"] in ("ash", "burn", "snow", "leaves", "wash", "rust", "topple", "sink", "split", "mist", "embers", "worn", "seeds"):
        many = {"embers": 1100, "worn": 200, "seeds": 420, "wash": 420, "rust": 620, "ash": 900, "burn": 800, "snow": 900, "leaves": 300, "topple": 260, "sink": 320, "split": 300, "mist": 240}[L["out"]]; pick = rng.integers(0, len(xs), int(min(many, len(xs)) * min(1, .35 + wide_of(X0, X1, s))))
        for i in pick:
            x, y = float(xs[i]), float(ys[i])
            if L["out"] == "ash":
                hot = rng.random() < .22
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(.6, 1.7), x=x, y=y, vx=rng.uniform(0, 60), vy=rng.uniform(-50, 20), drag=1.5, g=rng.uniform(-30, 45), wx=rng.uniform(60, 230), w=rng.uniform(3, 14), f=rng.uniform(2, 5), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.4) * (.7 if hot else 1), flat=rng.uniform(.3, .9), v=rng.uniform(.5, .95), c=warm[rng.integers(3)] if hot else tuple(rng.uniform(.25, .5) * np.array([.92, .97, 1.05])), cool=hot, soft=rng.random() < .12)
            elif L["out"] == "embers":
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .10), life=rng.uniform(.7, 2.3), x=x, y=y, vx=rng.uniform(-30, 30), vy=rng.uniform(-90, -10), drag=1.0, g=rng.uniform(-150, -20), wx=rng.uniform(-12, 34), w=rng.uniform(4, 22), f=rng.uniform(1.5, 4.5), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.2), v=rng.uniform(.6, 1), c=warm[rng.integers(3)], soft=rng.random() < .16)
            elif L["out"] == "seeds":
                g = rng.uniform(.7, 1); big = rng.random() < .55; k = dict(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .10), life=rng.uniform(1.2, 2.8), x=x, y=y, vx=rng.uniform(0, 50), vy=rng.uniform(-50, 0), drag=1.0, g=rng.uniform(-34, 14), wx=rng.uniform(40, 190), w=rng.uniform(8, 26), f=rng.uniform(.8, 2.4), ph=rng.uniform(0, 6))
                if big: dots.add(**k, r=rng.uniform(3.5, 7.5), v=.42, c=(g, g, g * .96), soft=True)
                dots.add(**k, r=rng.uniform(1.0, 2.2), v=.9, c=(g, g, g * .97))
            elif L["out"] == "worn":
                g = rng.uniform(.45, .85); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .10), life=rng.uniform(.7, 1.7), x=x, y=y, vx=rng.uniform(-8, 8), vy=rng.uniform(0, 14), drag=.6, g=rng.uniform(16, 60), wx=rng.uniform(-4, 8), w=rng.uniform(2, 6), f=rng.uniform(1, 2.5), ph=rng.uniform(0, 6),
                         r=rng.uniform(.8, 2.0), v=rng.uniform(.3, .7), c=(g, g * .99, g * .97), soft=rng.random() < .35)
            elif L["out"] == "snow":
                g = rng.uniform(.6, 1); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(1.0, 2.6), x=x, y=y, vx=rng.uniform(-20, 30), vy=rng.uniform(-30, 20), drag=1.0, g=rng.uniform(8, 46), wx=rng.uniform(4, 46), w=rng.uniform(6, 20), f=rng.uniform(1, 2.6), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.6), v=rng.uniform(.55, 1), c=(g, g * .96, g * .90), soft=rng.random() < .25)
            elif L["out"] == "leaves":
                k = rng.uniform(.5, 1.15); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(.9, 2.2), x=x, y=y, vx=rng.uniform(0, 80), vy=rng.uniform(-70, 10), drag=1.2, g=rng.uniform(-20, 50), wx=rng.uniform(110, 330), w=rng.uniform(8, 26), f=rng.uniform(1.5, 4), ph=rng.uniform(0, 6),
                         r=rng.uniform(3, 9.5), flat=rng.uniform(.25, .6), v=rng.uniform(.75, 1), fade=.5, c=tuple(k * v for v in [(.05, .24, .56), (.06, .34, .66), (.05, .14, .44), (.08, .22, .36)][rng.integers(4)]), soft=rng.random() < .08)
            elif L["out"] == "wash":
                g = rng.uniform(.5, .95); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(.0, .45), life=rng.uniform(.5, 1.2), x=x, y=y + rng.uniform(0, 40) * s, vx=0, vy=rng.uniform(20, 120), drag=.4, g=rng.uniform(260, 620), wx=0, w=0, f=1, ph=0,
                         r=rng.uniform(.9, 2.4), v=rng.uniform(.3, .8), c=(g, g * .95, g * .88), streak=True, soft=rng.random() < .15)
            elif L["out"] == "rust":
                g = rng.uniform(.5, 1.1); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .1), life=rng.uniform(.6, 1.5), x=x, y=y, vx=rng.uniform(-40, 40), vy=rng.uniform(-40, 30), drag=.7, g=rng.uniform(240, 620), wx=rng.uniform(-8, 14), w=rng.uniform(1, 7), f=rng.uniform(2, 6), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.2, 5.2), flat=rng.uniform(.3, .8), v=rng.uniform(.7, 1), fade=.5, c=tuple(g * v for v in [(.06, .17, .42), (.05, .13, .30), (.08, .24, .56), (.10, .11, .13)][rng.integers(4)]), soft=rng.random() < .06)
            elif L["out"] == "burn":
                hot = rng.random() < .30; up = hot and rng.random() < .6
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(.7, 1.9), x=x, y=y, vx=rng.uniform(-30, 30), vy=rng.uniform(-70, -20) if up else rng.uniform(-10, 30), drag=1.2, g=-20 if up else rng.uniform(40, 130), wx=rng.uniform(-10, 34), w=rng.uniform(4, 16), f=rng.uniform(1.5, 4), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.4) * (.7 if hot else 1), flat=rng.uniform(.3, .9), v=rng.uniform(.5, .95), c=warm[rng.integers(3)] if hot else tuple(rng.uniform(.25, .55) * np.array([.95, .98, 1.0])), cool=hot, soft=rng.random() < .12)
            elif L["out"] == "mist":
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"], life=rng.uniform(.9, 2.2), x=x, y=y, vx=rng.uniform(-10, 10), vy=rng.uniform(-60, -15), drag=.6, g=-8, wx=rng.uniform(-8, 20), w=rng.uniform(5, 18), f=rng.uniform(.8, 2.2), ph=rng.uniform(0, 6),
                         r=rng.uniform(.9, 2.8), v=rng.uniform(.25, .8), c=cold[rng.integers(3)], soft=rng.random() < .5)
            else:
                dots.add(t=o0 + L["out_s"] * rng.uniform(.35, .85), life=rng.uniform(.5, 1.3), x=x, y=Y1 - rng.uniform(-4, 16) * s, vx=rng.uniform(-120, 160), vy=rng.uniform(-110, -10), drag=2.4, g=rng.uniform(10, 70), wx=35, w=5, f=2, ph=rng.uniform(0, 6),
                         r=rng.uniform(1, 3.6), flat=.7, v=rng.uniform(.3, .7), c=tuple(rng.uniform(.2, .42) * np.array([.85, .95, 1.05])), soft=rng.random() < .35)
    end = max([total] + [p["t"] + p["life"] for p in dots.p]); jj, ii = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    for f in range(math.ceil(end * fps)):
        t = f / fps; p = (t - o0) / L["out_s"]; d = dots.draw(t, H, W)
        if f < n:
            path = src / f"{f:04d}.png"
            if d is None and (come is None or t > settled) and (p <= 0 or L["out"] in ("topple", "sink", "split", "none")): yield f, path; continue
            im = read(path)
            if come is not None and t <= settled:
                k = t - come; edge = np.exp(-np.abs(k - .02) / .05) * (im[..., 3] > .05); im[..., :3] += (np.array([.95, .66, .38], np.float32) if pale else np.array([.06, .32, .95], np.float32)) * edge[..., None] * .7; im[..., 3] *= np.clip(k / .05 + .5, 0, 1)
            if p > 0 and L["out"] in ("ash", "burn", "snow", "leaves", "embers", "seeds"):
                k = when - p * .9; edge = np.clip(1 - np.abs(k - .02) / .05, 0, 1) * (im[..., 3] > .05); im[..., :3] = im[..., :3] * (1 - edge[..., None] * .85) + np.array({"snow": [1.0, .95, .88], "seeds": [.96, 1.0, 1.0], "leaves": [.05, .24, .50]}.get(L["out"], [.08, .38, 1.0]), np.float32) * edge[..., None] * .85
                im[..., 3] *= np.clip(k / .035 + .5, 0, 1)
            elif p > 0 and L["out"] == "worn":                              # first the colour, then the letters themselves
                k = when - p * .94 + .10; old = np.clip((p * 2.2 - read_at * .9) / .5, 0, 1); lum = (im[..., :3].mean(2) * .62 + .16)[..., None]; im[..., :3] += (lum * np.array([.98, 1.0, 1.0], np.float32) - im[..., :3]) * (old * .85)[..., None]; im[..., 3] *= smooth(k / .16 + .35)
            elif p > 0 and L["out"] == "echo":                              # the same line again and again, each time further away
                P = pre(im); cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; out = P * (1 - smooth((p - .34 * read_at) / .42))[..., None]
                for j in (1, 2, 3):
                    q = float(np.clip((p - .13 * (j - 1)) / (1 - .13 * (j - 1)), 0, 1)); a = min(q * 5, 1) * (1 - q) ** 1.3 * .62 ** j
                    if a > .004: z = 1 - (.06 + .05 * j) * q; M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z) - (16 + 26 * j) * s * q]]); g = cv2.GaussianBlur(cv2.warpAffine(P, M, (W, H)), (0, 0), .4 + (1.2 + 1.6 * j) * q * s * 2) * a; out = out + g * (1 - out[..., 3:])
                im = unpre(out)
            elif p > 0 and L["out"] == "wash":                              # every row runs down from its own head
                out = np.zeros_like(im); P = pre(im)
                for m, (a, b) in enumerate(rows):
                    late = (.72 * (.42 * m / max(len(rows) - 1, 1) + (.58 if len(rows) > 1 else 1) * gx) + .28 * col) * .62; q = np.clip((p * 1.05 - late) / .43, 0, 1).astype(np.float32); sway = 5 * s * q * np.sin(ii / (21 * s) + t * 3)
                    part = np.zeros_like(P); u, v = max(int(a - 14 * s), 0), min(int(b + 14 * s), H); part[u:v] = P[u:v]; k = 1 + q * (1.1 + 1.5 * col)
                    gone = cv2.remap(part, jj + sway, (a - 14 * s + (ii - a + 14 * s - q * q * 60 * s) / k).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * (1 - smooth((q - .25) / .75))[..., None]; out = gone + out * (1 - gone[..., 3:])
                im = unpre(out)
            elif p > 0 and L["out"] == "slash":
                P = pre(im); out = np.zeros_like(P); light = np.zeros((H, W), np.float32)
                for (yc, rise, start), (a, b) in zip(cuts, tops):
                    u, v = max(int(a - 16 * s), 0), min(int(b + 16 * s), H); row = np.zeros_like(P); row[u:v] = P[u:v]; head = (p - start) / STROKE; q = np.clip((p - start - STROKE * gx) / max(1 - start - STROKE, .1), 0, 1); e = q * q * (2.2 - 1.2 * q); line = lambda x: yc + rise * (.5 - (x - X0) / max(X1 - X0, 1)) * 2
                    for way in (-1, 1):                                    # the upper half slides back, the lower half falls
                        mx, my = jj - way * e * (46 if way < 0 else 30) * s, ii - (e * (-16 if way < 0 else 92)) * s - way * np.minimum(q * 30, 1) * 1.5 * s; half = cv2.remap(row, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); keep = np.clip((my - line(mx)) * way / 1.2 + .5, 0, 1); keep = np.where(q > 0, keep, .5 * (1 + way * np.sign(my - line(mx) + 1e-3)))
                        out = np.maximum(out, half * (keep * (1 - smooth((q - .30) / .70)))[..., None]); rim = np.exp(-np.abs(my - line(mx)) / (2.6 * s)) * half[..., 3] * np.exp(-q * 5) * (q > 0); light = np.maximum(light, rim * .8)
                    if 0 < head < 1.5:                                     # the blade itself: a thin flash with a long tail
                        hx = X0 - 60 * s + min(head, 1.12) * (X1 - X0 + 120 * s); tail = np.clip(1 - (hx - jj) / (.42 * (X1 - X0)), 0, 1) ** 1.6 * (jj <= hx); thin = np.abs(ii - line(jj)); glow = (np.exp(-thin / (2.2 * s)) + .38 * np.exp(-thin / (9 * s))) * tail * float(np.clip((1.5 - head) / .45, 0, 1)); light = np.maximum(light, glow)
                im = out; add = light[..., None] * np.array([.86, .95, 1.0], np.float32); im = np.dstack([np.minimum(im[..., :3] + add, 1.0), np.maximum(im[..., 3], np.clip(light, 0, 1))]); im = unpre(im)
            elif p > 0 and L["out"] == "rust":
                k = when - p * .9; grown = np.clip((p * 2.6 + .25 - when * 1.1 - spot * .9) / .30, 0, 1) * (im[..., 3] > .02); lum = im[..., :3].mean(2); rough = .55 + .9 * noise(H, W, seed + 11, 8)
                im[..., :3] = im[..., :3] * (1 - grown[..., None] * .92) + ((.10 + .62 * lum) * rough * grown)[..., None] * np.array([.14, .40, .95], np.float32); im[..., :3] *= (1 - .7 * np.clip(1 - np.abs(k - .02) / .05, 0, 1))[..., None]; im[..., 3] *= np.clip(k / .02 + .5, 0, 1)
            elif p > 0 and L["out"] == "mist":
                q = smooth((p - when) / .4).astype(np.float32); up = q * 46 * s; sw = (N - .5) * 90 * s * q
                im = cv2.remap(im, jj + sw + 6 * s * q * np.sin(ii / (17 * s) + t * 5), ii + up, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); im[..., 3] *= 1 - q
                b = cv2.GaussianBlur(pre(im), (0, 0), .5 + 11 * s * min(p, 1)); m = np.clip(p * 1.6, 0, 1); im = unpre(pre(im) * (1 - m) + b * m)
            elif p > 0 and L["out"] == "ripple":
                a = float(smooth(p)) * 26 * s; im = cv2.remap(im, jj + a * np.sin(ii / (11 * s) - t * 9), ii + a * .35 * np.sin(jj / (60 * s) + t * 6), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); im[..., 3] *= 1 - smooth((p - .25) / .75)
            yield f, im if d is None else over(im, d)
        elif d is not None: yield f, d

def wide_of(x0, x1, s): return min((x1 - x0) / s / 1300, .65)
def pre(a): return np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
def unpre(a): return np.dstack([a[..., :3] / np.maximum(a[..., 3:], 1e-4), a[..., 3]])
def write(path, im): cv2.imwrite(str(path), (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
