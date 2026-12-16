"""Turns one still image into a moving shot: a camera move with real depth, plus weather. build.py calls it.
Try one image:  python scripts/animate.py <image> <out.mp4> <seconds> '{"move": "push", "fx": {"fog": 0.6, "ash": 0.5}}'

move   push, pull, left, right, up, down, orbit, or two together: "push+left"       amount  1 is normal, 2 is twice as far
depth  how much more near things move than far things: 1 is normal, 0.2 nearly flat. Lower it when thin, tall things bend
roll   degrees the camera turns over the shot, such as 2 or -3
fx     fog, ash, embers, rain, snow, dust, wisps (glowing blue motes), crows, flicker (fire and candle light), aura (pale glowing things
       pulse), lightning, beams (light falling in through bright windows), gleam (a glint wanders over gold), leaves, smoke (rises behind
       the skyline from the points in smoke_from), coals (dark rubble still glows inside the areas in coals_in),
       glitter (snow and ice sparkle): each 0 to 1
smoke_from  [[x, y, size], ...]: where smoke rises, as fractions of the picture; size 1 is normal
coals_in    areas that still glow, written like cloth
beams_to  where the beams point, [x, y] as fractions: normally the middle, below the picture
expose how bright the picture is: 1 is as it was made, .7 darker, so pale lyrics show on snow or fog
sky    how fast the clouds drift: 1 is calm, 3 is stormy, negative goes left
water  areas that move like water: [[x0, y0, x1, y1], ...] as fractions of the picture
crop   use only part of the picture, [left, top, right, bottom] as fractions: a second, closer shot from the same image
cloth  areas that ripple like fabric: [[x0, y0, x1, y1], ...] as fractions of the picture"""
import hashlib, json, math, pathlib, subprocess, sys
import cv2, numpy as np

CACHE = pathlib.Path(__file__).resolve().parents[1] / "depth"
MOVES = {  # pan x, pan y, zoom, over the whole shot, as fractions of the frame
    "push": (0, 0, .10), "pull": (0, 0, -.10), "left": (-.035, 0, .03), "right": (.035, 0, .03),
    "up": (0, -.035, .03), "down": (0, .035, .03), "orbit": (.045, 0, 0)}

def depth_of(path):
    """0 = far, 1 = near. Estimated once for each picture by a small free model, on this computer."""
    CACHE.mkdir(exist_ok=True); f = CACHE / (hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()[:16] + ".png")
    if not f.exists():
        from PIL import Image
        from transformers import pipeline
        d = np.asarray(pipeline("depth-estimation", "depth-anything/Depth-Anything-V2-Small-hf")(Image.open(path).convert("RGB"))["predicted_depth"].squeeze().float().numpy())
        lo, hi = np.percentile(d, [1, 99]); cv2.imwrite(str(f), (np.clip((d - lo) / (hi - lo), 0, 1) * 65535).astype(np.uint16))
    return cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535

def cloud(size, seed, octaves=5):
    """Soft noise that tiles, so it can scroll for ever."""
    rng, out = np.random.default_rng(seed), np.zeros((size, size), np.float32)
    for o in range(octaves):
        n = 4 * 2 ** o; g = np.pad(rng.random((n, n), np.float32), 2, mode="wrap"); k = size // n
        out += cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[2 * k:2 * k + size, 2 * k:2 * k + size] / 2 ** o
    return (out - out.min()) / (out.max() - out.min())

class Weather:
    """Everything that floats in front of the camera. Same seed, same motion, so re-renders match."""
    def __init__(self, fx, W, H, seed):
        self.fx, self.W, self.H, self.rng = fx, W, H, np.random.default_rng(seed); r = self.rng
        self.sets = {}
        for k, most in {"ash": 260, "embers": 170, "rain": 900, "snow": 420, "dust": 150, "wisps": 70, "leaves": 26}.items():
            n = int(most * fx.get(k, 0)); self.sets[k] = dict(x=r.random(n), y=r.random(n), z=r.random(n) ** 2, a=r.random(n) * 6.28, b=r.random(n))
        n = int(round(14 * fx.get("crows", 0))); self.crows = dict(x=r.random(n), y=.08 + .26 * r.random(n), z=.35 + .65 * r.random(n), a=r.random(n) * 6.28, d=np.where(r.random(n) < .75, 1, -1))

    def draw(self, t):
        """Returns light to add and a shadow mask, both at full size."""
        W, H = self.W, self.H; add = np.zeros((H, W, 3), np.float32); dark = np.zeros((H, W), np.float32); s = W / 1920
        for k, p in self.sets.items():
            if not len(p["x"]): continue
            x, y, z, a = p["x"], p["y"], p["z"], p["a"]; near = .35 + z
            if k == "rain":   x, y = x + .05 * t * near, y + 1.5 * t * near
            elif k == "snow": x, y = x + .015 * t * near + .012 * np.sin(t * .8 + a), y + .07 * t * near
            elif k == "ash":  x, y = x + .022 * t * near + .010 * np.sin(t * .7 + a), y + .030 * t * near + .006 * np.sin(t * 1.1 + a * 2)
            elif k == "dust": x, y = x + .006 * t * near + .010 * np.sin(t * .4 + a), y - .004 * t + .008 * np.cos(t * .3 + a)
            elif k == "wisps": x, y = x + .008 * t * near + .020 * np.sin(t * .5 + a), y - .016 * t * near + .010 * np.sin(t * .8 + a * 3)
            elif k == "leaves": x, y = x + .075 * t * near + .02 * np.sin(t * .9 + a), y + .035 * t * near + .022 * np.sin(t * 1.7 + a * 2)
            else:             x, y = x + .030 * t * near + .012 * np.sin(t * 1.6 + a), y - .085 * t * near
            x, y = (x % 1.1 - .05) * W, (y % 1.1 - .05) * H
            layer = np.zeros((H, W, 3), np.float32); blur = np.zeros((H, W, 3), np.float32)
            for i in range(len(x)):
                if k == "leaves":                           # curled brown shapes that tumble
                    R = (9 + 22 * z[i]) * s; sp = t * (1.2 + p["b"][i]) + a[i]; ca, sa = math.cos(sp), math.sin(sp); fl = .25 + .75 * abs(math.sin(sp * 1.7 + a[i]))
                    pts = np.array([[-1, 0], [-.45, -.42], [.3, -.36], [1, .05], [.35, .40], [-.4, .34]]) * [R, R * fl] @ np.array([[ca, sa], [-sa, ca]]) + [x[i], y[i]]
                    cv2.fillPoly(dark, [(pts * 16).astype(np.int32)], .85, cv2.LINE_AA, 4); cv2.fillPoly(layer, [(pts * 16).astype(np.int32)], tuple(v * (.5 + .7 * fl) * (.5 + .5 * p["b"][i]) for v in (.15, .27, .42)), cv2.LINE_AA, 4); continue
                c = {"rain": (.20, .19, .17), "snow": (.75, .74, .72), "ash": (.42, .43, .45), "dust": (.22, .27, .32)}.get(k)
                if k == "wisps": f = .5 + .5 * math.sin(t * 1.3 + a[i] * 3); c = (1.0 * f, .74 * f, .42 * f)
                if k == "embers": f = .55 + .45 * math.sin(t * 7 + a[i] * 5); c = (.10 * f, .42 * f, 1.0 * f)
                big = z[i] > .72; dst = blur if big and k != "rain" else layer; pt = (int(x[i] * 16), int(y[i] * 16))
                if k == "rain":
                    L = (26 + 60 * z[i]) * s; q = .35 + .65 * z[i]
                    cv2.line(dst, pt, (int((x[i] - .06 * L) * 16), int((y[i] - L) * 16)), tuple(v * q for v in c), 1, cv2.LINE_AA, 4)
                else:
                    R = (1.0 + (5.5 if big else 2.2) * z[i]) * s * (.8 if k == "embers" else 1); v = .45 if big else .5 + .5 * p["b"][i]
                    stretch = (max(R, .6), max(R * (.45 + .4 * abs(math.sin(t * 1.5 + a[i]))), .5)) if k == "ash" else (max(R, .6),) * 2
                    cv2.ellipse(dst, pt, (int(stretch[0] * 16), int(stretch[1] * 16)), math.degrees(a[i] + t), 0, 360, tuple(u * v for u in c), -1, cv2.LINE_AA, 4)
            add += layer
            if blur.any(): add += cv2.GaussianBlur(blur, (0, 0), 3.2 * s)
            if k == "wisps": add += 2.2 * cv2.GaussianBlur(layer + blur, (0, 0), 9 * s)
            if k == "embers": add += 1.6 * cv2.GaussianBlur(layer, (0, 0), 7 * s)
        c = self.crows
        for i in range(len(c["x"])):
            z = c["z"][i]; x = ((c["x"][i] + c["d"][i] * .022 * t * z) % 1.2 - .1) * W; y = (c["y"][i] + .012 * math.sin(t * .6 + c["a"][i])) * H
            R = 17 * z * s; glide = .5 + .5 * math.sin(t * .5 + c["a"][i]); w = (.25 + .65 * glide) * math.sin(t * 9 * (1.3 - .5 * z) + c["a"][i]) - .15
            pts = lambda d: np.array([[x, y], [x + d * R * .55, y - R * w * .75], [x + d * R * 1.15, y - R * w * .35], [x + d * R * .5, y - R * w * .35 + R * .16]])
            for d in (-1, 1): cv2.fillPoly(dark, [(pts(d) * 16).astype(np.int32)], .55 + .4 * z, cv2.LINE_AA, 4)
            cv2.ellipse(dark, (int(x * 16), int(y * 16)), (int(R * .36 * 16), int(R * .12 * 16)), 0, 0, 360, .55 + .4 * z, -1, cv2.LINE_AA, 4)
        return add, dark

def animate(image, out, frames, fps, W, H, shot, seed=1):
    img = cv2.imdecode(np.fromfile(str(image), np.uint8), cv2.IMREAD_COLOR); h, w = img.shape[:2]
    d = cv2.resize(depth_of(image), (w, h)); x0, y0, x1, y1 = shot.get("crop", (0, 0, 1, 1))
    part = slice(int(y0 * h), int(y1 * h)), slice(int(x0 * w), int(x1 * w)); img, d = img[part], d[part]; h, w = img.shape[:2]
    if w / h > W / H: c = int(h * W / H); x = (w - c) // 2; crop = (slice(None), slice(x, x + c))
    else:             c = int(w * H / W); y = (h - c) // 2; crop = (slice(y, y + c), slice(None))
    img, d = img[crop], d[crop]
    SW = int(W * 1.35); SH = int(H * 1.35); src = cv2.resize(img, (SW, SH), interpolation=cv2.INTER_AREA if w > SW else cv2.INTER_LANCZOS4).astype(np.float32) / 255 * shot.get("expose", 1)
    gw, gh = W // 2, H // 2                                # the motion is worked out at half size, then scaled up
    d = cv2.resize(d, (gw, gh), interpolation=cv2.INTER_AREA)
    d = cv2.GaussianBlur(cv2.dilate(d, np.ones((7, 7))), (0, 0), 4 * W / 1920 + 1)     # edges of near things carry a little background with them
    mid = float(np.median(d)); k = shot.get("amount", 1); px, py, zoom = (k * sum(m) for m in zip(*(MOVES[m] for m in shot.get("move", "push").split("+"))))
    orbit = "orbit" in shot.get("move", ""); roll = math.radians(shot.get("roll", 0))
    X, Y = np.meshgrid((np.arange(gw, dtype=np.float32) + .5) / gw * 2 - 1, (np.arange(gh, dtype=np.float32) + .5) / gh * 2 - 1)
    look = lambda a, x, y: cv2.remap(a, (x + 1) * gw / 2 - .5, (y + 1) * gh / 2 - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    margin = 1 / ((1 - 1.55 * max(abs(px), abs(py)) - .006) * (1 - 1.03 * abs(zoom))) * (1 + 1.8 * abs(math.sin(roll / 2)))     # zoomed in just enough that no edge ever shows
    fx = shot.get("fx", {}); air = Weather(fx, W, H, seed); fog = fx.get("fog", 0); n1, n2 = cloud(512, seed), cloud(512, seed + 7)
    tint = np.array(shot["fog_color"][::-1], np.float32) if "fog_color" in shot else np.clip(cv2.resize(src, (1, 1), interpolation=cv2.INTER_AREA)[0, 0] * 1.3 + .16, 0, .62)
    warm = None
    if fx.get("flicker"):
        g = cv2.resize(src, (gw, gh)); warm = np.clip((g[..., 2] - g[..., 0]) * 2.2, 0, 1) * np.clip(g.max(2) * 1.6 - .35, 0, 1)
        warm = cv2.GaussianBlur(warm, (0, 0), 5) + .6 * cv2.GaussianBlur(warm, (0, 0), 40)
    near = cv2.GaussianBlur(d, (0, 0), 2); beams = gold = None; small = cv2.resize(src, (gw, gh), interpolation=cv2.INTER_AREA)
    if fx.get("beams"):                                     # windows smeared away from the light, towards one point
        bx, by = shot.get("beams_to", (.5, 1.5)); bx, by = bx * 2 - 1, by * 2 - 1; lit = np.clip((cv2.GaussianBlur(small.mean(2), (0, 0), 2) - .42) * 3, 0, 1); beams = np.zeros((gh, gw), np.float32)
        for q in np.linspace(0, 1, 60).tolist(): beams += cv2.remap(lit, ((bx + (X - bx) * (1 + .9 * q)) + 1) * gw / 2 - .5, ((by + (Y - by) * (1 + .9 * q)) + 1) * gh / 2 - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * (1 - q) ** .7
        beams = cv2.GaussianBlur(beams / 60, (0, 0), 3 * W / 1920 + 1); beams = np.clip(beams / max(np.percentile(beams, 99.5), .02), 0, 1) * (1 - .6 * lit); spoke = np.arctan2(X - bx, by - Y) * 5
    if fx.get("gleam"): gold = cv2.GaussianBlur(np.clip((small[..., 2] - small[..., 0] - .10) * 5, 0, 1) * np.clip(small[..., 2] * 2.2 - .35, 0, 1), (0, 0), 1.2)
    cloth = np.zeros((gh, gw), np.float32)
    for x0, y0, x1, y1 in shot.get("cloth", []): cloth[int(y0 * gh):int(y1 * gh), int(x0 * gw):int(x1 * gw)] = 1
    if cloth.any(): cloth = cv2.GaussianBlur(cloth, (0, 0), gw * .018)
    far = (d < .12).astype(np.float32); g = cv2.GaussianBlur(cv2.resize(src, (gw, gh), interpolation=cv2.INTER_AREA).mean(2), (0, 0), 1.2 * W / 1920 + .3)
    edge = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) > .055 * 1920 / W / 1.4        # clouds are soft; castles, hills and branches have sharp edges
    _, lab = cv2.connectedComponents((cv2.dilate(edge.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0).astype(np.uint8), connectivity=4); top = np.unique(lab[:max(gh // 40, 2)])      # the sky: everything joined to the top edge
    open_sky = np.isin(lab, top[top > 0]).astype(np.uint8); open_sky = cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(open_sky, gw // 120 | 1), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.2 * W / 1920 + .4)
    far *= np.cumsum(edge | (far == 0), 0) < 2; far = cv2.erode(far, np.ones((max(gh // 22, 3), max(gw // 26, 3)))); far[int(gh * .62):] = 0
    clouds = cv2.GaussianBlur(far, (0, 0), gw * .010) * np.clip((.62 - np.arange(gh) / gh) / .25, 0, 1).astype(np.float32)[:, None] * shot.get("sky", 0)
    water = np.zeros((gh, gw), np.float32)
    for x0, y0, x1, y1 in shot.get("water", []): water[int(y0 * gh):int(y1 * gh), int(x0 * gw):int(x1 * gw)] = np.linspace(.25, 1, int(y1 * gh) - int(y0 * gh))[:, None]
    if water.any(): water = cv2.GaussianBlur(water, (0, 0), gw * .008)
    aura = None
    if fx.get("aura"):
        g = cv2.resize(src, (gw, gh)); aura = np.clip((g[..., 0] - g[..., 2] + .02) * 5, 0, 1) * np.clip(g.mean(2) * 2.4 - .75, 0, 1) * (cv2.GaussianBlur(d, (0, 0), 6) > .12)
        aura = cv2.GaussianBlur(aura, (0, 0), 4) * .6 + cv2.GaussianBlur(aura, (0, 0), 45) * 1.1
    coals = None
    if fx.get("coals"):                                     # glowing cracks in the dark parts of the rubble, each with its own slow pulse
        area = np.zeros((gh, gw), np.float32)
        for x0, y0, x1, y1 in shot.get("coals_in", [[0, .7, 1, 1]]): area[int(y0 * gh):int(y1 * gh), int(x0 * gw):int(x1 * gw)] = 1
        fine = cv2.resize(cloud(512, seed + 11)[:288], (gw, gh), interpolation=cv2.INTER_CUBIC); vein = cv2.resize(np.random.default_rng(seed + 12).random((gh // 3 + 1, gw // 3 + 1), np.float32), (gw, gh), interpolation=cv2.INTER_CUBIC)
        tone = small.mean(2); busy = cv2.GaussianBlur(np.abs(tone - cv2.GaussianBlur(tone, (0, 0), 2.5)), (0, 0), 5)          # rubble has detail; dark doorways don't
        coals = cv2.GaussianBlur(area, (0, 0), gw * .02) * np.clip((fine - .60) * 6, 0, 1) * np.clip((vein - .62) * 4, 0, 1) * np.clip((.22 - tone) * 9, 0, 1) * np.clip((busy - .018) * 60, 0, 1)
        coals = cv2.GaussianBlur(coals, (0, 0), .7) * 1.2 + .5 * cv2.GaussianBlur(coals, (0, 0), 5 * W / 1920 + 1) + .5 * cv2.GaussianBlur(coals, (0, 0), 22 * W / 1920 + 1)
    ice = None
    if fx.get("glitter"):
        r = np.random.default_rng(seed + 21); tone = small.mean(2) / max(shot.get("expose", 1), .1); ice = (r.random((gh, gw)) > .9965) * np.clip((tone - .28) * 5, 0, 1) * np.clip(1 - (small.max(2) - small.min(2)) * 5, 0, 1) * np.clip((np.arange(gh) / gh - .36) * 8, 0, 1)[:, None]
        ice = ice.astype(np.float32); turn = r.random((gh, gw), np.float32) * 6.28
    bolts = np.random.default_rng(seed + 3).uniform(.12, .92, 2) * frames / fps if fx.get("lightning") else []
    rng = np.random.default_rng(seed); grain = [rng.normal(0, .009, (H, W, 1)).astype(np.float32) for _ in range(6)]
    tmp = pathlib.Path(str(out) + ".part.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    d = mid + (d - mid) * shot.get("depth", 1)
    for f in range(frames):
        t = f / fps; s = f / max(frames - 1, 1) - .5        # s runs from -0.5 to 0.5 at a steady speed
        sx, sy = .0016 * math.sin(t * .9), .0016 * math.sin(t * .7 + 1)      # a hand-held breath
        ang = roll * s; XR = X * math.cos(ang) - Y * math.sin(ang) * H / W; YR = X * math.sin(ang) * W / H + Y * math.cos(ang)
        u, v = XR / margin, YR / margin; e = d
        for _ in range(4):                                  # which point of the picture ends up at this pixel?
            rel = e - mid; z = 1 + zoom * s * (.55 + 1.5 * e)
            m = 2 * s * (rel * 1.5 if orbit else .45 + 1.1 * e)
            u, v = XR / margin / z + px * m + sx * (1 + rel), YR / margin / z + py * m + sy * (1 + rel); e = look(d, u, v)
        if cloth.any():
            c = look(cloth, u, v); ph = u * 16 - t * 3.1 + 2.2 * v
            u = u + c * .0035 * np.sin(ph + 1.3); v = v + c * .0075 * (np.sin(ph) + .5 * np.sin(ph * 1.9 - t))
        if water.any():
            c = look(water, u, v); ph = v * 95 / (.35 + c)
            u = u + c * .0030 * np.sin(ph - t * 2.1 + 1.5 * np.sin(u * 7 + t * .6)); v = v + c * .0042 * np.sin(ph * .7 - t * 1.6 + 2 * np.sin(u * 4 - t * .4))
        grab = lambda u: cv2.remap(src, cv2.resize((u + 1) * SW / 2 - .5, (W, H), interpolation=cv2.INTER_LINEAR), my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        my = cv2.resize((v + 1) * SH / 2 - .5, (W, H), interpolation=cv2.INTER_LINEAR)
        if shot.get("sky"):                                 # clouds: two copies drift and take turns, so it never ends or smears
            c = look(clouds, u, v); a1, a2 = (t / 9) % 1, (t / 9 + .5) % 1; w1 = 1 - abs(2 * a1 - 1)
            im = grab(u - c * .075 * (a1 - .5)) * w1 + grab(u - c * .075 * (a2 - .5)) * (1 - w1)
        else: im = grab(u)
        if aura is not None: im = im + cv2.resize(look(aura, u, v), (W, H))[..., None] * np.array([.34, .25, .14], np.float32) * fx["aura"] * (.45 + .55 * math.sin(t * 1.5))
        if warm is not None:
            fl = .55 * math.sin(t * 7.3) * math.sin(t * 2.9 + 1) + .45 * math.sin(t * 12.1 + 2) * math.sin(t * 4.7)
            im *= 1 + cv2.resize(look(warm, u, v), (W, H))[..., None] * fx["flicker"] * .42 * fl
        if gold is not None:                                # a narrow light passes over the gold every few seconds
            c = look(gold, u, v); band = np.exp(-(((X + .25 * Y) * .5 + .5 - ((t / 6.5 + .15) % 1.5 - .25)) / .075) ** 2); im = im * (1 + cv2.resize(c * (band * 1.5 + .12 * math.sin(t * 2.1)), (W, H))[..., None] * fx["gleam"])
        if beams is not None:
            c = look(beams, u, v) * np.clip(1.5 - 2 * look(near, u, v), 0, 1); sh = .62 + .38 * cv2.remap(n1, ((spoke + t * .035) * 160) % 512, np.full_like(Y, (t * 5) % 512), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) + .22 * np.clip(cv2.remap(n2, ((X * .8 + t * .02) * 256) % 512, ((Y * .8 - t * .012) * 256) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * 2 - 1, -1, 1)
            im = im + cv2.resize(c * sh, (W, H))[..., None] * np.array([.44, .42, .37], np.float32) * fx["beams"] * (1 - .5 * im)
        if ice is not None:
            g = ice * np.clip(np.sin(t * 1.9 + turn), 0, 1) ** 5; g = cv2.GaussianBlur(g, (0, 0), .7) * 2.6 + cv2.GaussianBlur(g, (0, 0), 3 * W / 1920 + .6) * 5; im = im + cv2.resize(look(g, u, v), (W, H))[..., None] * np.array([1.0, .95, .86], np.float32) * fx["glitter"]
        if coals is not None:
            c = look(coals, u, v); c = c * (.62 + .38 * np.sin(t * 1.25 + 14 * look(fine, u, v))); im = im + cv2.resize(c, (W, H))[..., None] * np.array([.05, .27, 1.0], np.float32) * fx["coals"]
        if fx.get("smoke"):
            U, V = (u + 1) / 2, (v + 1) / 2; thick = np.zeros((gh, gw), np.float32)
            for i, (px0, py0, big) in enumerate(shot.get("smoke_from", [[.5, .5, 1]])):
                up = np.clip(py0 - V, 0, 1); mid_ = px0 + .22 * up ** 1.35 + .016 * np.sin(up * 15 - t * .8 + i * 2) * np.minimum(up * 7, 1); wide = big * (.010 + .16 * up)
                n = .6 * cv2.remap(n1, ((U - mid_) * 420 / big + 90 * i) % 512, ((V * 300 / big) + t * 17) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) + .4 * cv2.remap(n2, ((U - mid_) * 1100 / big + 50 * i) % 512, ((V * 800 / big) + t * 38) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
                thick = np.maximum(thick, np.exp(-((U - mid_) / wide) ** 2) * np.clip(n * 1.9 - .30, 0, 1) * np.clip(up / .03, 0, 1) * np.exp(-up * 2.6))
            a = cv2.resize(np.clip(thick * look(open_sky, u, v) * fx["smoke"], 0, .85), (W, H))[..., None]; im = im * (1 - a) + (tint * .34 + .015) * a
        if fog:
            P = lambda n, sc, vx, vy: cv2.remap(n, ((X * 1.78 * sc + vx * t) * 256) % 512, ((Y * sc * 1.9 + vy * t) * 256) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            far = np.clip(1.15 - e, .15, 1); low = .35 + .65 * np.clip((Y + .7) / 1.4, 0, 1)
            a = np.clip(P(n1, .45, .045, .006) * 1.5 - .45, 0, 1) * far + .7 * np.clip(P(n2, .28, .085, -.004) * 1.6 - .6, 0, 1) * low
            a = cv2.resize(np.clip(a * low * fog * .75, 0, .7), (W, H))[..., None]; im = im * (1 - a) + tint * a
        for b in bolts:                                     # two flashes, like real lightning
            q = t - b; flash = (math.exp(-q * 9) + .8 * math.exp(-(q - .22) * 7) * (q > .22)) * (q > 0); im = im * (1 + .75 * flash * fx["lightning"]) + np.array([.085, .07, .055], np.float32) * flash * fx["lightning"]
        add, dark = air.draw(t)
        if dark.any(): im *= 1 - cv2.GaussianBlur(dark, (0, 0), .8)[..., None]
        im = im + add * (1 - .5 * im) + grain[f % 6]
        ff.stdin.write((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit("ffmpeg failed while writing " + str(out))
    tmp.replace(out)

if __name__ == "__main__":
    animate(sys.argv[1], sys.argv[2], round(float(sys.argv[3]) * 24), 24, 1920, 1080, json.loads(sys.argv[4])); print(sys.argv[2])
