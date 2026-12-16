"""From one shot to the next. build.py calls it; each takes the two pictures (0-1, BGR), progress p (0-1) and the time t.

fade, mist (fog rolls through), burn (an ember edge eats the picture), depth (the new place arrives from far to near), banner (torn cloth sweeps
past the lens), crows (a flock hides the cut), lightning, ripple (like water), rack (out of focus and back), zoom (a rush forward), crack (the picture breaks
in two and falls apart), shaft (a beam of light sweeps across), shroud (a dark cloth is drawn over), ashes (the picture turns to ash and the wind takes it),
sketch (the new place is drawn in chalk on black, then fills in), frost (ice grows over the lens and melts), whiteout (a gust of snow),
leaves (a gust of autumn leaves)"""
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

ALL = {f.__name__: f for f in (fade, mist, burn, depth, banner, crows, lightning, ripple, rack, zoom, crack, shaft, shroud, ashes, sketch, frost, whiteout, leaves)}
