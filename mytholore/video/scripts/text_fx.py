"""What the 3D letters leave in the air: sparks when a word lands, ash or mist when a line goes. build.py calls it.

in   forge, strike (sparks)   meet (warm and cold sparks)   breath, veil (drifting motes)   gather (ash blows in and settles into the letters)
     frost (the letters freeze into shape)
out  ash (crumbles in the wind), burn (burns away from below, and the ash falls), snow (falls apart into snowflakes),
     leaves (blows away as autumn leaves), topple (dust), mist (dissolves upwards), ripple (like water), sink (dust), split (dust)"""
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
    if L["out"] in ("ash", "leaves"): when = (.5 * gx + .5 * N) * .82                  # the wind takes it from left to right
    elif L["out"] == "mist": when = (.35 * (1 - gx) + .65 * N) * .6
    if len(xs) and L["out"] in ("ash", "burn", "snow", "leaves", "topple", "sink", "split", "mist"):
        many = {"ash": 900, "burn": 800, "snow": 900, "leaves": 300, "topple": 260, "sink": 320, "split": 300, "mist": 240}[L["out"]]; pick = rng.integers(0, len(xs), int(min(many, len(xs)) * min(1, .35 + wide_of(X0, X1, s))))
        for i in pick:
            x, y = float(xs[i]), float(ys[i])
            if L["out"] == "ash":
                hot = rng.random() < .22
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(.6, 1.7), x=x, y=y, vx=rng.uniform(0, 60), vy=rng.uniform(-50, 20), drag=1.5, g=rng.uniform(-30, 45), wx=rng.uniform(60, 230), w=rng.uniform(3, 14), f=rng.uniform(2, 5), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.4) * (.7 if hot else 1), flat=rng.uniform(.3, .9), v=rng.uniform(.5, .95), c=warm[rng.integers(3)] if hot else tuple(rng.uniform(.25, .5) * np.array([.92, .97, 1.05])), cool=hot, soft=rng.random() < .12)
            elif L["out"] == "snow":
                g = rng.uniform(.6, 1); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(1.0, 2.6), x=x, y=y, vx=rng.uniform(-20, 30), vy=rng.uniform(-30, 20), drag=1.0, g=rng.uniform(8, 46), wx=rng.uniform(4, 46), w=rng.uniform(6, 20), f=rng.uniform(1, 2.6), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.6), v=rng.uniform(.55, 1), c=(g, g * .96, g * .90), soft=rng.random() < .25)
            elif L["out"] == "leaves":
                k = rng.uniform(.5, 1.15); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(.9, 2.2), x=x, y=y, vx=rng.uniform(0, 80), vy=rng.uniform(-70, 10), drag=1.2, g=rng.uniform(-20, 50), wx=rng.uniform(110, 330), w=rng.uniform(8, 26), f=rng.uniform(1.5, 4), ph=rng.uniform(0, 6),
                         r=rng.uniform(3, 9.5), flat=rng.uniform(.25, .6), v=rng.uniform(.75, 1), fade=.5, c=tuple(k * v for v in [(.05, .24, .56), (.06, .34, .66), (.05, .14, .44), (.08, .22, .36)][rng.integers(4)]), soft=rng.random() < .08)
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
            if p > 0 and L["out"] in ("ash", "burn", "snow", "leaves"):
                k = when - p * .9; edge = np.clip(1 - np.abs(k - .02) / .05, 0, 1) * (im[..., 3] > .05); im[..., :3] = im[..., :3] * (1 - edge[..., None] * .85) + np.array({"snow": [1.0, .95, .88], "leaves": [.05, .24, .50]}.get(L["out"], [.08, .38, 1.0]), np.float32) * edge[..., None] * .85
                im[..., 3] *= np.clip(k / .035 + .5, 0, 1)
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
