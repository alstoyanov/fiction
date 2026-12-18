"""From one shot to the next. build.py calls it; each takes the two pictures (0-1, BGR), progress p (0-1) and the time t.

fade, mist (fog rolls through), burn (an ember edge eats the picture), depth (the new place arrives from far to near), banner (torn cloth sweeps
past the lens), crows (a flock hides the cut), lightning, ripple (like water), rack (out of focus and back), zoom (a rush forward), crack (the picture breaks
in two and falls apart), shaft (a beam of light sweeps across), shroud (a dark cloth is drawn over), ashes (the picture turns to ash and the wind takes it),
sketch (the new place is drawn in chalk on black, then fills in), frost (ice grows over the lens and melts), whiteout (a gust of snow),
leaves (a gust of autumn leaves), wash (rain runs down the lens and washes the picture away),
gate (an iron portcullis slams down, and lifts on the next place), charge (a wall of dust and flung earth rolls past),
wheel (the picture breaks into rings that turn against each other and lock into the next one), snuff (the light goes out like a candle, and a new one is lit),
flames (fire climbs up past the lens), strings (the picture trembles like the strings of a harp), shade (the shadow of a cloud passes)"""
import math
import cv2, numpy as np
from animate import cloud

smooth = lambda a: (lambda x: x * x * (3 - 2 * x))(np.clip(a, 0, 1))
_c = {}
def _n(W, H, seed, k=1.0):
    if (W, H, seed, k) not in _c:
        c = cloud(512, seed); h = max(int(512 * H / W / k), 8); w = max(int(512 / k), 8); _c[W, H, seed, k] = cv2.resize(c[:h, :w], (W, H), interpolation=cv2.INTER_CUBIC)
    return _c[W, H, seed, k]
def _grid(W, H):
    if ("g", W, H) not in _c: _c["g", W, H] = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    return _c["g", W, H]
def _mix(A, B, m): m = m[..., None] if np.ndim(m) == 2 else m; return A * (1 - m) + B * m

def fade(A, B, p, t, **k): return _mix(A, B, float(smooth(p)))

def mist(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920
    n = cv2.remap(_n(W, H, seed, .8), (x + (p * 900 - 450) * s), y - 60 * s * p, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); n2 = cv2.remap(_n(W, H, seed + 5, 1.6), x - 500 * s * p, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    im = _mix(A, B, smooth((p - .5 + (n - .5) * .25) / .26 + .5)); tone = np.clip((A.mean((0, 1)) * (1 - p) + B.mean((0, 1)) * p) * 1.35 + .10, 0, .55)
    c = float(smooth(min(p, 1 - p) * 2.3)); a = np.clip((n * .6 + n2 * .6) * 1.5 - .95 + 1.15 * c, 0, 1) * c; return _mix(im, np.broadcast_to(tone, A.shape).astype(np.float32), a * .97)

def burn(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); n = _n(W, H, seed, .9) * .55 + _n(W, H, seed + 3, 3.2) * .16 + .34 * np.hypot((x / W - .5) * 1.5, y / H - .62); n = (n - n.min()) / (n.max() - n.min())
    e = n - (p * 1.25 - .12); im = _mix(B, A, np.clip(e / .012 + .5, 0, 1)); char = np.clip(1 - e / .13, 0, 1) * (e > 0); im = im * (1 - .88 * char[..., None])
    glow = np.exp(-np.abs(e) / .011) + .40 * np.exp(-np.abs(e) / .045) * (.7 + .3 * np.sin(t * 13 + n * 60)); return im + glow[..., None] * np.array([.05, .30, .95], np.float32) * float(np.clip(min(p, 1 - p) * 9, 0, 1))

def depth(A, B, p, t, dA=None, dB=None, seed=1, **k):
    H, W = A.shape[:2]; d = .5 * dA + .5 * dB if dA is not None else np.linspace(0, 1, H, dtype=np.float32)[:, None].repeat(W, 1)
    w = np.clip(d * .8 + .2 * _n(W, H, seed, 1.5), 0, 1); m = smooth((p * 1.5 - w) / .5); haze = (m * (1 - m) * 4)[..., None] * .30
    im = _mix(A, B, m); return im * (1 - haze) + haze * np.clip(im.mean((0, 1)) * 1.4 + .06, 0, .5)

def banner(A, B, p, t, seed=1, color=(.075, .060, .44), trim=(.12, .42, .62), **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); u, v = x / W, y / H; X0 = 1.75 - p * 3.35                       # right to left, wider than the picture
    wave = .05 * np.sin(v * 5 + t * 5) + .028 * np.sin(v * 13 - t * 7) + .045 * (_n(W, H, seed, .5) - .5)
    q = (u - X0 + wave + .22 * (v - .5)) / 1.22                                                              # 0 to 1 across the cloth
    ragged = .035 * (_n(W, H, seed + 2, 4) - .5) * 2 + .02 * np.sin(v * 41 + 3 * np.sin(v * 17)); a = np.clip((q - ragged * .6) / .012, 0, 1) * np.clip((1 - q - ragged) / .010, 0, 1)
    fold = .5 + .30 * np.sin(q * 15 + 1.8 * np.sin(v * 2.6 + t * 2) + t * 3) + .20 * np.sin(q * 33 - v * 4 + t * 4); weave = .93 + .07 * _n(W, H, seed + 4, 6); sh = (.13 + .62 * np.clip(fold, 0, 1) ** 1.4) * weave
    cloth = sh[..., None] * np.array(color, np.float32); gold = (np.abs((v - .5) * 2) > .83) & (np.abs((v - .5) * 2) < .865); cloth = np.where(gold[..., None], sh[..., None] * np.array(trim, np.float32), cloth)
    under = _mix(A, B, (np.clip((u - (X0 + .61)) / .05 + .5, 0, 1)).astype(np.float32)); shade = cv2.GaussianBlur(a, (0, 0), W * .02)[..., None]
    b = cv2.GaussianBlur(np.dstack([cloth * a[..., None], a]).astype(np.float32), (0, 0), W / 1920 * 3.2); return under * (1 - .45 * shade) * (1 - b[..., 3:]) + b[..., :3]

def crows(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; r = np.random.default_rng(seed); s = W / 1920; dark = np.zeros((H, W), np.float32); near = np.zeros((H, W), np.float32)
    for i in range(150):
        z = .5 + r.random() ** 2 * 5.5; y0, lag, ph, dy, spd = r.random() * 1.1 - .05, r.random(), r.random() * 6.28, r.uniform(-.22, .12), r.uniform(.9, 1.25)
        q = (p * 1.65 - lag * .65) * spd
        if not 0 < q < 1.05: continue
        x = (-.2 + 1.4 * q) * W; y = (y0 + dy * q + .02 * math.sin(q * 9 + ph)) * H; R = 26 * z * s; w = .85 * math.sin(t * (19 - 2 * z) + ph); dst = near if z > 3.4 else dark
        for d in (-1, 1): cv2.fillPoly(dst, [(np.array([[x + R * .25, y], [x + d * R * .45 - R * .1, y - R * w * .8], [x + d * R * 1.2 - R * .35, y - R * w * .45], [x + d * R * .55 - R * .35, y - R * w * .3 + R * .14], [x - R * .3, y + R * .08]]) * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
        cv2.ellipse(dst, (int(x * 16), int(y * 16)), (int(R * .48 * 16), int(R * .14 * 16)), -6, 0, 360, 1.0, -1, cv2.LINE_AA, 4)
    m = np.maximum(cv2.GaussianBlur(dark, (0, 0), 1.2 * s), cv2.GaussianBlur(near, (0, 0), 7 * s)); x, _ = _grid(W, H)
    return _mix(A, B, smooth((p * 1.5 - .25 - x / W * .6) / .3)) * (1 - .96 * m[..., None]) + .012 * m[..., None]

def lightning(A, B, p, t, **k):
    q = p - .30; f = math.exp(-abs(p - .12) * 26) * .7 + (math.exp(-q * 5.5) if q > 0 else 0) + (.8 * math.exp(-(p - .47) * 9) if p > .47 else 0)
    im = A if q < 0 else B; return im * (1 + .8 * f) + np.array([.30, .26, .22], np.float32) * f * .55

def ripple(A, B, p, t, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); dx, dy = x - W * .5, (y - H * .6) * 1.9; r = np.hypot(dx, dy) / W; front = p * 1.15; env = np.exp(-((r - front) / .13) ** 2) * math.sin(math.pi * min(max(p, 0), 1)) ** .5
    k_ = env * np.sin((r - front) * 95) * 16 * W / 1920; ux, uy = dx / (r * W + 1), dy / (r * W + 1); g = lambda I: cv2.remap(I.astype(np.float32), x + ux * k_, y + uy * k_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return _mix(g(A), g(B), smooth((front - r) / .22)) * (1 + .10 * env[..., None] * np.sin((r - front) * 95)[..., None])

def rack(A, B, p, t, **k):
    b = 1 - abs(2 * p - 1); s = A.shape[1] / 1920 * 26 * float(smooth(b)); g = lambda I: cv2.resize(cv2.GaussianBlur(cv2.resize(I, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), (0, 0), max(s / 2, .3)), (I.shape[1], I.shape[0])) if s > 1.2 else I
    return _mix(g(A), g(B), float(smooth((p - .3) / .4)))

def zoom(A, B, p, t, **k):
    H, W = A.shape[:2]
    def rush(I, z, n=9): return sum(cv2.warpAffine(I, np.float32([[zz, 0, W / 2 * (1 - zz)], [0, zz, H * .48 * (1 - zz)]]), (W, H), borderMode=cv2.BORDER_REFLECT) for zz in np.linspace(z, z + (.16 * math.sin(math.pi * p)), n)) / n
    e = p * p * (3 - 2 * p); return _mix(rush(A, 1 + .55 * e * e), rush(B, 1 + .0 + .22 * (1 - e) ** 2), float(smooth((p - .32) / .36)))

def shroud(A, B, p, t, seed=1, **k): return banner(A, B, p, t, seed, (.32, .33, .35), (.32, .33, .35))

def crack(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; r = np.random.default_rng(seed); yy = np.linspace(-.3, 1.3, 23); zig = np.cumsum(r.uniform(-1, 1, 23)); zig = (zig - np.linspace(zig[0], zig[-1], 23)) * .016 + r.uniform(-.012, .012, 23) + .5 + r.choice((-1, 1)) * .07 * (yy - .5)
    line = lambda v: np.interp(v / H, yy, zig).astype(np.float32) * W; n = _n(W, H, seed, 3); o = float(np.clip((p - .26) / .74, 0, 1)) ** 2.1; open_ = (3.5 * float(smooth(p / .26)) * s + o * W * .74); ang = math.radians(9 * o); drop = H * .10 * o
    q = float(np.clip(p / .22, 0, 1)); jolt = math.exp(-p * 16) * math.sin(p * 130) * 7 * s
    def half(sign):                                       # -1: left piece, 1: right piece
        cx, cy = W / 2 + sign * W * .25, H * 1.1; dx, dy = x - sign * open_ - cx, y - drop - cy; c, si = math.cos(sign * ang), math.sin(sign * ang); u, v = cx + dx * c + dy * si, cy - dx * si + dy * c
        u = u.astype(np.float32); v = (v + jolt).astype(np.float32); e = sign * (u - line(v)) + (n - .5) * 5 * s; m = np.clip(e / (1.4 * s) + .5, 0, 1); I = cv2.remap(A.astype(np.float32), u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        rim = np.exp(-np.clip(e, 0, None) / (5 * s)); return I * (1 - .55 * np.exp(-np.clip(e, 0, None) / (26 * s)))[..., None] + rim[..., None] * np.array([.10, .22, .34], np.float32) * (.35 + .65 * n[..., None]), m, v
    L, mL, v = half(-1); R, mR, _ = half(1); shown = np.clip((q * 1.15 * H - y) / (30 * s), 0, 1) if q < 1 else 1.0; m = np.maximum(mL, mR); under = B * (.35 + .65 * float(smooth(p * 1.15))); sh = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 34 * s); under = under * (1 - .7 * sh)[..., None]
    im = _mix(_mix(under, L, mL), R, mR); im = _mix(cv2.remap(A.astype(np.float32), x, y + jolt, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), im, np.broadcast_to(np.float32(shown), (H, W)))
    if p < .4: near = np.abs(x - line(y)); im = im + (np.exp(-near / (3 * s)) * .8 + np.exp(-near / (30 * s)) * .22)[..., None] * np.array([.35, .68, 1.0], np.float32) * np.broadcast_to(np.float32(shown), (H, W))[..., None] * float(np.clip(1 - p / .4, 0, 1)) * min(q * 3, 1)
    return im

def shaft(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); q = x / W + .42 * (y / H - .5); X0 = -.45 + 1.9 * (.35 * p + .65 * float(smooth(p))); d = q - X0; n = cv2.remap(_n(W, H, seed, 1.4), x, (y + 260 * p) % H, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    streak = .75 + .25 * np.sin(q * 70 + 6 * np.sin(q * 11) + t * .8); beam = np.exp(-(d / .085) ** 2) * streak + .45 * np.exp(-(d / .24) ** 2); im = _mix(B, A, smooth(d / .12 + .5))
    return im * (1 + .7 * beam[..., None]) + (beam * (.16 + .24 * n))[..., None] * np.array([.82, .95, 1.0], np.float32) * float(np.clip(min(p, 1 - p) * 8, 0, 1))

def ashes(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; when = (.50 * x / W + .16 * (1 - y / H) + .26 * _n(W, H, seed, .8) + .20 * _n(W, H, seed + 3, 3.5)); lo, hi = float(when.min()), float(when.max()); when = (when - lo) / (hi - lo) * .74
    e = when - p; grey = A.mean(2, keepdims=True); dead = np.clip(1 - e / .26, 0, 1) * (e > -.05); left = _mix(A, grey * np.array([.80, .84, .88], np.float32), dead * .9) * (1 - .45 * np.clip(1 - e / .05, 0, 1))[..., None]
    im = _mix(B, left, np.clip(e / .010 + .5, 0, 1)); im = im + (np.exp(-np.abs(e) / .006) * (.35 + .65 * _n(W, H, seed + 5, 5)))[..., None] * np.array([.05, .26, .85], np.float32) * .8 * float(np.clip(min(p, 1 - p) * 9, 0, 1))
    r = np.random.default_rng(seed); N = 2600; px, py, sz, ph, sp, li = r.random(N), r.random(N), r.random(N) ** 2.2, r.random(N) * 6.28, r.uniform(.6, 1.5, N), r.uniform(.16, .5, N); far, near = np.zeros((H, W, 4), np.float32), np.zeros((H, W, 4), np.float32)
    for i in range(N):
        a = p - when[min(int(py[i] * H), H - 1), min(int(px[i] * W), W - 1)]; q = a / li[i]
        if not 0 < q < 1: continue
        c = float(A[min(int(py[i] * H), H - 1), min(int(px[i] * W), W - 1)].mean()) * .9 + .05 + .10 * (i % 3); hot = i % 9 == 0
        X, Y = px[i] * W + (a * sp[i] * 1.15 + .02 * math.sin(a * 22 + ph[i])) * W, py[i] * H + (-.34 * a * sp[i] + .05 * math.sin(a * 15 + ph[i] * 2)) * H; R = (2.2 + 15 * sz[i]) * s * (1 - .5 * q); col = (.06, .30 * (1 - q) + .05, 1.0 * (1 - q) + .05) if hot else (c * 1.04, c, c * .95)
        cv2.ellipse(near if sz[i] > .55 else far, (int(X * 16), int(Y * 16)), (int(R * 16), int(R * (.25 + .5 * abs(math.sin(a * 25 + ph[i]))) * 16)), math.degrees(ph[i] + a * 12), 0, 360, tuple(map(float, (*col, 1 - q ** 2))), -1, cv2.LINE_AA, 4)
    for L, b in ((far, .6), (near, 3.5)): L = cv2.GaussianBlur(np.dstack([L[..., :3] * L[..., 3:], L[..., 3]]), (0, 0), max(b * s, .4)); im = im * (1 - L[..., 3:]) + L[..., :3]
    return im

def sketch(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; g = np.clip(cv2.cvtColor(np.clip(B, 0, 1).astype(np.float32), cv2.COLOR_BGR2GRAY) ** .6, 0, 1); soft = cv2.GaussianBlur(g, (0, 0), 1.3 * s); lines = np.clip(soft - cv2.GaussianBlur(g, (0, 0), 5 * s), 0, 1) * 7 + np.clip(cv2.GaussianBlur(g, (0, 0), 5 * s) - cv2.GaussianBlur(g, (0, 0), 16 * s), 0, 1) * 2.2
    chalk = np.clip(lines * 1.5 - .20, 0, 1) * (.35 + .65 * np.clip(_n(W, H, seed + 9, .5) * .4 + np.random.default_rng(seed).random((H, W), np.float32) * .9, 0, 1)); hatch = np.clip(np.sin((x + y * .8) * .55 / s + 5 * _n(W, H, seed, 2)) - .45, 0, 1) * np.clip(g - .42, 0, 1) * .55
    drawn = smooth((p * 2.5 - (.62 * x / W + .38 * _n(W, H, seed, .9)) - .12) / .12); filled = smooth((p * 2.6 - 1.35 - .55 * _n(W, H, seed + 2, 1.2) - .5 * np.abs(y / H - .55)) / .4)
    board = np.array([.045, .040, .038], np.float32) + ((chalk + hatch) * drawn)[..., None] * np.array([.80, .84, .86], np.float32)
    return _mix(_mix(A, board, float(smooth(p / .26))), B + (chalk * (1 - filled) * .5)[..., None], filled)

def _ice(W, H, seed):
    """Feathers of ice, drawn once: bright where a crystal is."""
    if ("ice", W, H, seed) not in _c:
        r = np.random.default_rng(seed); im = np.zeros((540, 960), np.float32)
        def grow(x, y, a, n, w):
            if n < 5: return
            x1, y1 = x + math.cos(a) * n, y + math.sin(a) * n; cv2.line(im, (int(x * 16), int(y * 16)), (int(x1 * 16), int(y1 * 16)), w, 1, cv2.LINE_AA, 4); k = int(n / 7)
            for i in range(1, k + 1):
                q = i / (k + .5)
                for s in (-1, 1): grow(x + (x1 - x) * q, y + (y1 - y) * q, a + s * 1.02 + r.normal(0, .05), n * .40 * (1.1 - q) * r.uniform(.7, 1.2), w * .8)
        for _ in range(210): grow(r.uniform(-20, 980), r.uniform(-20, 560), r.uniform(0, 6.28), r.uniform(26, 105), r.uniform(.35, .9))
        _c["ice", W, H, seed] = cv2.resize(im + .6 * cv2.GaussianBlur(im, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_CUBIC)
    return _c["ice", W, H, seed]

def frost(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; ice = _ice(W, H, seed); n = _n(W, H, seed, 1.1); edge = 1 - np.minimum(np.minimum(x, W - x) / W * 2, np.minimum(y, H - y) / H * 1.6 + .1)     # 1 at the edges, 0 in the middle
    come = np.clip(.62 * (1 - edge) + .38 * n - .22 * np.clip(ice, 0, 1), 0, 1); on = smooth((p * 2.35 - come) / .16); off = smooth((p * 2.5 - 1.30 - (.60 * edge + .50 * n)) / .18); m = on * (1 - off)
    im = _mix(A, B, float(smooth((p - .40) / .2))); small = cv2.resize(im.astype(np.float32), (W // 8, H // 8), interpolation=cv2.INTER_AREA); soft = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.6), (W, H), interpolation=cv2.INTER_CUBIC)
    tone = float(np.clip(im.mean() * 1.1 + .10, .12, .42)); glass = soft * .55 + np.array([1.12, 1.0, .86], np.float32) * tone * (.34 + .30 * n + .62 * np.clip(ice, 0, 1.3))[..., None]
    rim = np.clip(on * (1 - on) * 4, 0, 1) * (1 - off) + np.clip(off * (1 - off) * 4, 0, 1) * on; return _mix(im, glass, m) + (rim * np.clip(ice, 0, 1) * .5)[..., None] * np.array([1, .92, .8], np.float32)

def whiteout(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; c = float(smooth(min(p, 1 - p) * 2.6)); wind = lambda q, sx, sy, v: cv2.remap(_n(W, H, q, 1.0), np.abs((x * sx + y * .30 - v * t * W) % (2 * W) - W).astype(np.float32), (y * sy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    g = wind(seed, .45, 1.3, .50) * .6 + wind(seed + 4, .8, 2.2, .85) * .4; a = np.clip((g - .5) * 2.2 - .35 + 1.5 * c, 0, 1) * c; im = _mix(A, B, float(smooth((p - .36) / .28))); tone = float(np.clip(im.mean() * 1.3 + .10, .14, .42))
    im = _mix(im, np.array([1.08, 1.0, .92], np.float32) * tone * (.55 + .95 * g[..., None]), a * .96); r = np.random.default_rng(seed); near, far = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    for i in range(900):
        z = .25 + r.random() ** 3 * 2.4; X = ((r.random() + t * (.45 + .45 * z)) % 1.2 - .1) * W; Y = ((r.random() + t * .16 * z + .03 * math.sin(t * 5 + i)) % 1.1 - .05) * H; v = r.uniform(.25, .8); cv2.ellipse(near if z > 1 else far, (int(X * 16), int(Y * 16)), (int((5 + 7 * z) * z * s * 16) + 8, int(1.9 * z * s * 16) + 6), 14, 0, 360, v, -1, cv2.LINE_AA, 4)
    return im + ((cv2.GaussianBlur(far, (0, 0), .9 * s + .2) + .55 * cv2.GaussianBlur(near, (0, 0), 4 * s)) * c * .6)[..., None] * np.array([1, .96, .9], np.float32)

def leaves(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; r = np.random.default_rng(seed); s = W / 1920; far, near = np.zeros((H, W, 4), np.float32), np.zeros((H, W, 4), np.float32); shape = np.array([[-1, 0], [-.6, -.34], [-.1, -.46], [.45, -.30], [1, .02], [.45, .32], [-.1, .44], [-.6, .30]]); x, y = _grid(W, H)
    for i in range(330):
        z = .5 + r.random() ** 2 * 4.6; y0, lag, ph, spd, dy, g, h = r.random() * 1.2 - .1, r.random(), r.random() * 6.28, r.uniform(.85, 1.3), r.uniform(-.2, .16), r.uniform(.35, 1), r.random(); q = (p * 1.7 - lag * .7) * spd
        if not 0 < q < 1.05: continue
        X = (-.25 + 1.5 * q) * W; Y = (y0 + dy * q + .05 * math.sin(q * 8 + ph)) * H; R = 15 * z * s; a = t * (2 + 3 * h) + ph; f = .2 + .8 * abs(math.sin(a * 1.4)); ca, sa = math.cos(a), math.sin(a)
        pts = shape * [R, R * f] @ np.array([[ca, sa], [-sa, ca]]) + [X, Y]; col = np.array([(.04, .14, .36), (.05, .24, .52), (.04, .09, .30), (.06, .17, .28)][i % 4]) * g * (.6 + .6 * f); cv2.fillPoly(near if z > 3 else far, [(pts * 16).astype(np.int32)], (*map(float, col), 1.0), cv2.LINE_AA, 4)
    im = _mix(A, B, smooth((p * 1.55 - .28 - x / W * .6 - .12 * _n(W, H, seed, 1.5)) / .22))
    for L, b in ((far, .8), (near, 5)): L = cv2.GaussianBlur(np.dstack([L[..., :3] * L[..., 3:], L[..., 3]]), (0, 0), max(b * s, .4)); im = im * (1 - L[..., 3:]) + L[..., :3]
    return im

def wash(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; r = np.random.default_rng(seed); line = lambda n, sd: cv2.resize(np.random.default_rng(sd).random((1, n), np.float32), (W, 1), interpolation=cv2.INTER_CUBIC)[0]
    lag = .62 * line(6, seed) + .38 * line(19, seed + 1); lag = (lag - lag.min()) / (lag.max() - lag.min()); sheet = lambda q, sx, sy, v: cv2.remap(_n(W, H, q, 1.0), (np.abs((x * sx) % (2 * W) - W)).astype(np.float32), np.abs((y * sy - v * t * H) % (2 * H) - H).astype(np.float32), cv2.INTER_LINEAR)
    run = sheet(seed + 4, 2.1, .16, .30) * .6 + sheet(seed + 5, 4.3, .30, .55) * .4; run = cv2.GaussianBlur(run, (0, 0), 3 * s + .3); gx = cv2.Sobel(run, cv2.CV_32F, 1, 0, ksize=5) * (W / 960); gy = cv2.Sobel(run, cv2.CV_32F, 0, 1, ksize=5) * (W / 960); n = max(float(np.abs(gx).std()) * 2.5, 1e-4); gx, gy = np.clip(gx / n, -1.5, 1.5), np.clip(gy / n, -1.5, 1.5)
    d = (p * 1.9 - .28 - .42 * lag)[None] - y / H * .92 + .16 * (run - .5); c = float(np.clip(min(p, 1 - p) * 7, 0, 1)); film = np.exp(-np.abs(np.where(d > 0, d / .42, d / .20))) * c         # the sheet of water: thin ahead of the front, long behind it
    def through(I, pull): return cv2.remap(I.astype(np.float32), (x + gx * film * 34 * s).astype(np.float32), (y + gy * film * 22 * s - pull).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    sag = np.clip((d + .34) / .34, 0, 1.4) ** 2 * H * .085 * (.5 + run); a, b = through(A, sag), through(B, film * 26 * s); m = smooth(d / .20 + .5); im = _mix(a, b, m); soft = cv2.GaussianBlur(cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3 * s + .5)
    im = _mix(im, cv2.resize(soft, (W, H), interpolation=cv2.INTER_LINEAR), np.clip(film * .75, 0, .75).astype(np.float32)); tone = float(np.clip(im.mean() * 1.1 + .08, .10, .42)); im = im * (1 + .16 * film * np.clip(-gx, -1, 1))[..., None] + (film * np.clip(gx - .35, 0, 1) ** 1.5 * tone * .62)[..., None] * np.array([1.06, 1, .95], np.float32); drops = np.zeros((H, W), np.float32)
    for i in range(170):
        X0, v, q = r.random() * W, r.uniform(1.6, 3.0), r.random(); Y0 = ((q + t * v) % 1.25 - .1) * H; L = r.uniform(30, 110) * s; cv2.line(drops, (int(X0 * 16), int(Y0 * 16)), (int((X0 - .06 * L) * 16), int((Y0 - L) * 16)), r.uniform(.15, .5), max(int(r.uniform(1, 2.6) * s + .5), 1), cv2.LINE_AA, 4)
    return im + (cv2.GaussianBlur(drops, (0, 0), .9 * s + .2) * tone * .8 * c)[..., None]

def _iron(W, H, seed):
    if ("iron", W, H, seed) in _c: return _c["iron", W, H, seed]
    S = W / 1920; h = int(H * 1.16); col = np.zeros((h, W, 3), np.float32); al = np.zeros((h, W), np.float32); yy, xx = np.mgrid[0:h, 0:W].astype(np.float32); rust = cv2.resize(_n(W, H, seed, .8), (W, h)); grain = cv2.resize(_n(W, H, seed + 1, 7), (W, h)); foot = h - 96 * S
    def bar(c, w, m, along):                                # a round iron bar: lit from the upper left
        u = c / w; a = np.clip((w - np.abs(c)) / (1.2 * S), 0, 1) * m; lum = .045 + .20 * np.clip(1 - ((u + .38) / .62) ** 2, 0, 1) ** 1.6 + .05 * np.clip((u - .7) / .3, 0, 1); lum = lum * (.55 + .75 * grain); R = np.clip(rust * 2.4 - 1.25, 0, 1) * .5
        k = (lum[..., None] * ((1 - R)[..., None] * np.array([1.12, 1.02, .95], np.float32) + R[..., None] * np.array([.35, .72, 1.55], np.float32))).astype(np.float32); col[:] = col * (1 - a[..., None]) + k * a[..., None]; al[:] = np.maximum(al, a)
    for i in range(7): cy = (i + .35) * 190 * S; bar(yy - cy, 19 * S, (yy < foot).astype(np.float32), xx)
    for i in range(10):
        cx = (i + .5) * W / 10; tip = np.clip((h - yy) / (96 * S), 0, 1); w = np.where(yy < foot, 27 * S, 27 * S * tip * (1 + .5 * np.sin(np.clip(tip, 0, 1) * math.pi)) + .01); bar(xx - cx, w, 1.0, yy)
        for j in range(7):
            cy = (j + .35) * 190 * S; R = np.hypot(xx - cx, yy - cy); a = np.clip((15 * S - R) / (1.2 * S), 0, 1); l = np.clip(.10 + .24 * np.clip(1 - np.hypot(xx - cx + 5 * S, yy - cy + 6 * S) / (13 * S), 0, 1), 0, 1); col[:] = col * (1 - a[..., None]) + (l * a)[..., None] * np.array([1.1, 1, .92], np.float32)
    _c["iron", W, H, seed] = np.dstack([col, al]); return _c["iron", W, H, seed]

def gate(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; s = W / 1920; g = _iron(W, H, 1); h = g.shape[0]; hit, up = .30, .56; after = p - hit
    low = (min(p / hit, 1) ** 2.3) if p < up else 1 - float(smooth((p - up) / (1 - up))) ** 1.15; bounce = .022 * abs(math.sin(after * 34)) * math.exp(-after * 22) if 0 < after < up - hit else 0
    top = int(round((low - bounce) * h * 1.02 - h * 1.02 + (H - h) * 0)); jolt = math.exp(-after * 15) * math.sin(after * 120) * 11 * s if after > 0 else 0
    im = _mix(A, B, float(smooth((p - hit - .03) / .22))); dim = 1 - .55 * float(smooth(1 - abs(p - .44) / .22)); im = im * dim; iron = np.zeros((H, W, 4), np.float32); y0, y1 = max(top, 0), min(top + h, H)
    if y1 > y0: iron[y0:y1] = g[y0 - top:y1 - top]
    v = abs(low - (min(max(p - .02, 0) / hit, 1) ** 2.3)) * h if p < hit else 0
    if v > 2: iron = cv2.blur(iron, (1, max(int(v * .5), 1)))
    sh = cv2.GaussianBlur(np.roll(iron[..., 3], (int(16 * s), int(22 * s)), (0, 1)), (0, 0), 16 * s); im = im * (1 - .6 * sh)[..., None]; im = im * (1 - iron[..., 3:]) + iron[..., :3] * (.75 + .6 * float(np.clip(im.mean() * 2, 0, 1)))
    if jolt: im = cv2.warpAffine(im.astype(np.float32), np.float32([[1, 0, jolt * .4], [0, 1, jolt]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    if 0 < after < .3:
        r = np.random.default_rng(seed); L = np.zeros((H, W, 3), np.float32); a = after * 3.2; X, Y = _grid(W, H)
        for i in range(260):
            cx = (int(r.random() * 10) + .5) * W / 10; an = r.uniform(-math.pi, 0); sp = r.uniform(200, 1500) * s; life = r.uniform(.12, .7); q = a / life
            if q > 1: continue
            x0 = cx + math.cos(an) * sp * a; yy = H * .99 + math.sin(an) * sp * a + 900 * s * a * a; dx, dy = math.cos(an) * sp * .018, (math.sin(an) * sp + 1800 * s * a) * .018; cv2.line(L, (int(x0 * 16), int(yy * 16)), (int((x0 - dx) * 16), int((yy - dy) * 16)), tuple(float(c) * (1 - q) for c in (.25, .62, 1.0)), max(int(2.2 * s + .5), 1), cv2.LINE_AA, 4)
        dust = np.clip(1 - (H - Y) / (H * (.10 + .45 * a)), 0, 1) ** 1.4 * _n(W, H, seed + 7, 1.2) * math.exp(-after * 9) * .42; im = im * (1 - dust[..., None]) + dust[..., None] * np.array([.34, .37, .40], np.float32) + L + cv2.GaussianBlur(L, (0, 0), 7 * s) * .8
    return im

def charge(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; w, h = W // 2, H // 2; s = W / 1920; x, y = _grid(w, h); u, v = x / w, y / h; way = 1 if seed % 2 else -1; run = p * 1.1
    def n(i, k, sx, sy):                              # noise that repeats without a seam, so it can stream past
        c = _c.setdefault(("t", seed + i), cloud(512, seed + i)); z = 512 / w * k; return cv2.remap(c, (((x - way * run * sx * w) * z) % 512).astype(np.float32), (((y + run * sy * h) * z) % 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    big = n(1, .5, 1.5, .10); warp = (n(2, .5, 1.8, .2) - .5) * w * .09; puff = cv2.remap(.58 * n(3, .55, 1.9, .22) + .26 * n(4, .95, 2.3, .34) + .16 * n(5, .25, 2.8, .5), (x + warp).astype(np.float32), (y + warp * .7).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    puff = (puff - puff.mean()) / (puff.std() + 1e-4); big = (big - big.mean()) / (big.std() + 1e-4); q = u if way > 0 else 1 - u; mid = -.95 + p * 2.9                        # the wall of dust: higher at the ground, ragged in front, thin behind
    side = q - mid; wall = np.minimum((.62 - side) / .30, (.80 + side) / .40) + .16 * puff + .20 * big + .35 * (v - .55); a = smooth(wall); a = a * float(np.clip(min(p, 1 - p) * 10, 0, 1))
    z = cv2.GaussianBlur((puff * .6 + big * .5).astype(np.float32), (0, 0), 1.6 * s + .3); light = np.clip(.78 - cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=5) * -.030 * (w / 960) + .10 * puff - .42 * (v - .4), .22, 1.35)
    tone = np.clip((A.mean((0, 1)) + B.mean((0, 1))) * .5, .12, .34); earth = (tone * .45 + np.array([.15, .205, .26], np.float32) * .62)[None, None] * light[..., None]
    im = _mix(A, B, cv2.resize(smooth((-side + .04 * puff + .02) / .16 + .5).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)); im = _mix(im, cv2.resize(earth.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .985)
    r = np.random.default_rng(seed); near, sharp = np.zeros((h, w), np.float32), np.zeros((H, W), np.float32)
    for i in range(420):                              # clods and stones thrown up by the feet
        at, life, z0 = r.uniform(-.05, .80), r.uniform(.16, .42), r.random(); e = (p - at) / life; x0 = -.95 + at * 2.9 + r.uniform(.1, .75); y0, vx, vy, size = r.uniform(.80, 1.15), r.uniform(.3, 1.5), r.uniform(-2.6, -.7), 1.2 + r.pareto(1.9) * 2.2
        if not 0 < e < 1: continue
        X, Y = x0 + vx * life * e, y0 + vy * life * e * 1.6 + 2.6 * (life * e * 1.6) ** 2; dx, dy = vx * .016, (vy + 5.2 * life * e * 1.6) * .026; X, dx = (X, dx) if way > 0 else (1 - X, -dx)
        if z0 < .10: cv2.circle(near, (int(X * w * 16), int(Y * h * 16)), int(min(size * 3.4, 26) * s * 8), 1, -1, cv2.LINE_AA, 4)
        else:
            R = min(size, 12) * s; ang = r.uniform(0, 6.3) + e * r.uniform(-9, 9); c = np.linspace(0, 2 * math.pi, 7, endpoint=False); rough = r.uniform(.6, 1.15, 7); pts = np.stack([np.cos(c) * R * rough, np.sin(c) * R * rough * .75], 1); pts = pts @ np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]]); far = r.uniform(.6, 1)
            at0 = np.array([X * W, Y * H]); hull = np.concatenate([pts + at0, pts * .55 + at0 - [dx * W * .5, dy * H * .5]]).astype(np.float32); cv2.fillConvexPoly(sharp, np.int32(cv2.convexHull(hull) * 16), far, cv2.LINE_AA, 4)
    bits = np.maximum(cv2.GaussianBlur(sharp, (0, 0), 1.1 * s + .2), cv2.resize(cv2.GaussianBlur(near, (0, 0), 5 * s + .3), (W, H), interpolation=cv2.INTER_LINEAR) * .8); im = _mix(im, np.broadcast_to(np.array([.045, .062, .085], np.float32), A.shape), bits)
    j = math.sin(math.pi * p) ** 2 * 7 * s; return cv2.warpAffine(im.astype(np.float32), np.float32([[1, 0, j * math.sin(t * 47)], [0, 1, j * math.sin(t * 61 + 1)]]), (W, H), borderMode=cv2.BORDER_REFLECT)

def wheel(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; cx, cy = W * .5, H * .56; dx, dy = x - cx, y - cy; far = np.hypot(dx, dy); edges = [0, 190, 370, 560, 770, 1000, 1500]; out = np.zeros_like(A, np.float32)
    for i in range(6):
        lag = .16 * i / 5; q = float(np.clip((p - lag) / (1 - .16), 0, 1)); e = lambda q: q * q * q * (q * (6 * q - 15) + 10); way = (1 if i % 2 else -1) * (150 - 11 * i); a0 = e(q) * way; speed = (e(min(q + .012, 1)) - e(max(q - .012, 0))) * way; n = int(np.clip(abs(speed) * 1.3, 1, 9)); b = float(smooth((q - .40) / .20)); R0, R1 = edges[i] * s, edges[i + 1] * s
        ring = np.clip((far - R0) / 1.5 + .5, 0, 1) * np.clip((R1 - far) / 1.5 + .5, 0, 1) if i else np.clip((R1 - far) / 1.5 + .5, 0, 1); im = np.zeros_like(A, np.float32)
        for j in range(n):
            a = a0 + speed * ((j + .5) / n - .5)
            for pic, weight, turn in ((A, 1 - b, a), (B, b, a - way)):
                if weight > 0:
                    M = cv2.getRotationMatrix2D((cx, cy), turn, 1 + .10 * math.sin(math.pi * q)); im += cv2.warpAffine(pic.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * (weight / n)
        c = float(smooth(min(q, 1 - q) * 6)); lip = np.exp(-np.abs(far - R1 + 9 * s) / (9 * s)) * .75 + np.exp(-np.abs(far - R0 - 3 * s) / (3 * s)) * (i > 0) * .5; shine = np.exp(-np.abs(far - R0 - 6 * s) / (2.2 * s)) * (i > 0) * np.clip(-dy / np.maximum(far, 1) * .8 + dx / np.maximum(far, 1) * .3, 0, 1)
        out += (im * (1 - c * np.clip(lip, 0, .9))[..., None] + (shine * c * .30)[..., None] * np.array([.75, .85, .95], np.float32)) * ring[..., None]
    return out

def snuff(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; s = W / 1920; x, y = _grid(W, H); cx, cy = W * .5, H * .62; far = np.hypot(x - cx, (y - cy) * 1.25) / W; shake = 1 + .05 * math.sin(t * 23) + .04 * math.sin(t * 37 + 1)
    def lit(pic, R, warm):                            # only what the candle still reaches
        m = np.clip(1 - far / max(R * shake, 1e-3), 0, 1) ** 1.3 if R < 3 else np.ones((H, W), np.float32); m = m * min(R * 6, 1); tint = np.array([.62, .88, 1.10], np.float32) * warm + (1 - warm); return pic * m[..., None] * tint
    def reach(q): return float(.07 + 2.4 * q ** 1.7 + (3 if q > .985 else 0))
    if p < .48: q = 1 - p / .48; im = _mix(lit(A, reach(q), 1 - q), A, float(smooth((q - .72) / .28))) * min(q * 5, 1)
    else: q = (p - .52) / .48; im = np.zeros_like(A) if q <= 0 else _mix(lit(B, reach(q), (1 - q) * .55), B, float(smooth((q - .60) / .40))) * min(q * 5, 1)
    a = math.sin(math.pi * float(np.clip((p - .22) / .60, 0, 1))) ** 1.3                                                       # the thread of smoke it leaves
    if a > .01:
        L = np.zeros((H, W), np.float32); n = 90; up = np.linspace(0, 1, n) * min((p - .22) * 2.6, 1); sway = (np.sin(up * 9 - t * 3.2 + seed) * 26 + np.sin(up * 21 - t * 5.1) * 11) * up * s; pts = np.stack([cx + sway, cy - up * H * .66], 1)
        for i in range(n - 1): cv2.line(L, tuple(int(v * 16) for v in pts[i]), tuple(int(v * 16) for v in pts[i + 1]), float((1 - up[i]) ** .8), max(int((2 + 16 * up[i]) * s), 1), cv2.LINE_AA, 4)
        L = cv2.GaussianBlur(L, (0, 0), 3.5 * s + .3) * .55 + cv2.GaussianBlur(L, (0, 0), 14 * s) * .6; im = im + (np.minimum(L, 1) * a * .42)[..., None] * np.array([.95, .88, .84], np.float32)
    glow = math.exp(-((p - .47) / .10) ** 2); im = im + (np.exp(-np.hypot(x - cx, y - cy) / (5 * s)) * glow * .9 + np.exp(-np.hypot(x - cx, y - cy) / (40 * s)) * glow * .18)[..., None] * np.array([.10, .42, 1.0], np.float32)
    return im

def flames(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; w, h = W // 2, H // 2; x, y = _grid(w, h); u, v = x / w, 1 - y / h; c = _c.setdefault(("f", seed), [cloud(512, seed * 7 + i) for i in range(4)])
    def n(i, fx, fy, up, side=0): return cv2.remap(c[i], ((u * fx + side) * 512 % 512).astype(np.float32), (((-v * fy) + t * up) * 512 % 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    warp = (n(0, .9, .45, .75) - .5) * .22; u = u + warp * np.clip(v + .3, 0, 1); z = .52 * n(1, 1.6, .42, 1.15) + .30 * n(2, 3.4, .95, 1.75, .3) + .18 * n(3, 6.5, 2.0, 2.4, .6); z = np.clip((z - z.mean()) / (z.std() + 1e-4), -2.4, 2.4)
    top, foot = -.30 + 2.25 * p, -1.20 + 2.80 * p; f = np.minimum((top - v) / .50, (v - foot) / .42) + .21 * z; heat = np.clip(f, 0, 1.25); a = smooth(heat / .34); mid = (top + foot) / 2 + .12 * z
    im = _mix(A, B, cv2.resize(smooth((mid - v) / .22 + .5).astype(np.float32), (W, H))); body = np.clip(heat / 1.25, 0, 1) * np.clip(.80 + .20 * z, .3, 1.2)
    fire = np.dstack([.02 + .30 * body ** 3.2, .06 + .68 * body ** 1.5, .30 + .78 * body ** .62]); g = cv2.GaussianBlur((a * body).astype(np.float32), (0, 0), w * .03)
    up = lambda q: cv2.resize(q.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); im = _mix(im, up(fire), up(a) * .93); im = im + up(g)[..., None] * np.array([.02, .13, .34], np.float32) * (1 - up(a)[..., None] * .7)
    r = np.random.default_rng(seed); L = np.zeros((H, W, 3), np.float32); s = W / 1920                                         # sparks ahead of the fire
    for i in range(170):
        at, life = r.uniform(0, .75), r.uniform(.18, .4); e = (p - at) / life; x0, y0 = r.random(), -.42 + 2.35 * at - .35; sw, ph, rise = r.uniform(.005, .03), r.uniform(0, 6), r.uniform(.7, 1.5)
        if 0 < e < 1: X, Y = x0 + sw * math.sin(e * 7 + ph), 1 - (y0 + rise * e); q = (1 - e) * min(e * 8, 1); cv2.line(L, (int(X * W * 16), int(Y * H * 16)), (int((X - sw * .1) * W * 16), int((Y + .012 * rise) * H * 16)), (.14 * q, .52 * q, 1.0 * q), max(int(r.uniform(1.2, 3.6) * s + .5), 1), cv2.LINE_AA, 4)
    return im + L + cv2.GaussianBlur(L, (0, 0), 6 * s) * .8

def strings(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; s = W / 1920; x, y = _grid(W, H); N = 46; gap = W / N; way = 1 if seed % 2 else -1; bow = np.sin(math.pi * np.clip(y / H, 0, 1)).astype(np.float32); i = np.clip(np.floor(x / gap), 0, N - 1)
    late = (i / (N - 1) if way > 0 else 1 - i / (N - 1)) * .46; q = np.clip((p - late) / .54, 0, 1); env = np.exp(-q * 4.2) * np.clip(q * 14, 0, 1) * np.clip((1 - p) * 6, 0, 1)
    dx = (env * 15 * s * bow * np.sin(q * 40 + i * 1.9)).astype(np.float32); off = x - dx - i * gap - gap / 2; b = smooth((q * .78 - np.abs(off) / gap) / .10 + .5 * 0)                   # the new place opens along every string
    P = cv2.remap(A.astype(np.float32), x - dx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); Q = cv2.remap(B.astype(np.float32), x - dx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); im = _mix(P, Q, b.astype(np.float32))
    blur = 1 + env * 5; line = np.exp(-(off / (1.5 * s * blur)) ** 2) / blur ** .5; seen = np.clip(q * 12, 0, 1) * np.clip((1 - q) * 1.6, 0, 1); shine = .30 + .70 * np.exp(-((y / H - .5 - .35 * np.sin(i * 2.3)) / .22) ** 2)
    return im * (1 - .45 * seen * np.exp(-((off - 3 * s) / (3 * s)) ** 2))[..., None] + (line * seen * shine * .85)[..., None] * np.array([.86, .93, 1.0], np.float32)

def shade(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); way = 1 if seed % 2 else -1; u = x / W if way > 0 else 1 - x / W; n = _n(W, H, seed + 2, .7); side = u + .30 * (y / H - .5) + .42 * (n - .5); mid = -.75 + 2.5 * p
    dark = smooth((.62 - np.abs(side - mid)) / .50).astype(np.float32) * .80; sun = np.exp(-((side - mid + .86) / .20) ** 2) * .16 * math.sin(math.pi * p); im = _mix(A, B, smooth((mid - side) / .42 + .5).astype(np.float32))
    return im * (1 - dark[..., None] * np.array([.94, .98, 1.0], np.float32)) * (1 + sun[..., None])

ALL = {f.__name__: f for f in (fade, mist, burn, depth, banner, crows, lightning, ripple, rack, zoom, crack, shaft, shroud, ashes, sketch, frost, whiteout, leaves, wash, gate, charge, wheel, snuff, flames, strings, shade)}
