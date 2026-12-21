"""project.json for a Burn the Palace song: python project.py 1 (needs timing.json and the images in bg/)"""
import json, pathlib, sys, re
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gen import A, shots, ROOT
n = int(sys.argv[1]); a = A[n]; P = ROOT / a["slug"]; T = json.load(open(P / "timing.json", encoding="utf-8"))
keys = [k for k, *_ in a["imgs"]]; side = {k: s for k, _, s in a["imgs"]}; desc = {k: d for k, d, _ in a["imgs"]}
ext = {k: next((f.suffix for f in (P / "bg").glob(f"{i + 1:02d}.*")), ".jpeg") for i, k in enumerate(keys)}

# 1. Which lines share a card: two lines in a row by the same singer in the same section, if they fit in two rows; the same words twice once
txt = lambda c: " ".join(p["text"] for p in c["parts"]); who = lambda c: tuple(sorted({p["voice"] for p in c["parts"]}))
groups, i = [], 0
while i < len(T):
    c = T[i]; g = [c]
    while i + len(g) < len(T) and txt(T[i + len(g)]) == txt(c) and T[i + len(g)]["section"] == c["section"]: g.append(T[i + len(g)])
    if len(g) == 1 and i + 1 < len(T):
        d = T[i + 1]; sec = c["section"].split()[0]
        if sec not in ("intro", "outro", "bridge") and d["section"] == c["section"] and who(c) == who(d) and len(c["parts"]) == len(d["parts"]) == 1 \
                and len(txt(c)) + len(txt(d)) <= 108 and d["start"] - c["end"] < 1.2 and not (i + 2 < len(T) and txt(T[i + 2]) == txt(d)): g.append(d)
    groups.append(g); i += len(g)
starts = [g[0]["start"] for g in groups]

# 2. Pictures: how each one moves, and what moves in it, from what is in it
def look(k, j):
    d = desc[k].lower(); fx = {"dust": .35}
    if re.search(r"fire|flame|burning|torch|forge|hearth", d): fx |= {"embers": .45, "flicker": .45}
    if re.search(r"smoke|burned|ruin", d): fx |= {"smoke": .3}
    if re.search(r"lamp|candle|lamplight", d): fx |= {"flicker": .4}
    if re.search(r"rain", d): fx = {"rain": .6, "fog": .25}
    if re.search(r"mist|fog|dawn|morning", d): fx |= {"fog": .3}
    if "lightning" in d or "storm" in d: fx |= {"lightning": 1}
    if re.search(r"crowd|square|thousands|rows", d) and "rain" not in fx: fx |= {"fog": fx.get("fog", .2)}
    mv = "push" if d.startswith("close view") else ["push", "pull+up", "push+left", "left", "push+right", "pull", "right", "up"][j % 8]
    return mv, fx
AGAIN = {"push": "pull", "pull": "push", "left": "right", "right": "left", "up": "down", "push+left": "pull+right", "push+right": "pull+left", "pull+up": "push+down"}
CUTS = {"default": [("shade", 1.4), ("depth", 1.8), ("rack", .9), ("burn", 1.0), ("zoom", .8), ("crack", 1.1), ("shaft", 1.0), ("ashes", 1.2)],
        5: [("flames", 1.2), ("burn", 1.0), ("zoom", .8), ("ashes", 1.2), ("depth", 1.6), ("crack", 1.0), ("rack", .8)],
        9: [("lightning", .6), ("shade", 1.4), ("rack", .9), ("depth", 1.8), ("crack", 1.1), ("zoom", .8)],
        12: [("wash", 1.6), ("mist", 1.8), ("depth", 1.8), ("shade", 1.4), ("rack", .9), ("shaft", 1.2)]}
CUT = CUTS.get(n, CUTS["default"])
AREA = {"R": {"x": .64, "y": .42, "width": .6}, "L": {"x": .36, "y": .42, "width": .6}, "C": {"x": .5, "y": .38, "width": .72}}
S, D = shots(n); bgs, seen = [], {}
for j, (k, t, _, _) in enumerate(S):
    fade = CUT[(j - 1) % len(CUT)][1] if j else 0; quick = j and S[j][2] - S[j][1] < 3.2      # a fast montage shot: a quick cut, not a long blend
    if quick: fade = .4
    if j:
        later = [s for s in starts if s >= t - .3]; inside = [s for s in starts if s < t - .3]; near = [s for s in starts if t - .5 <= s <= t + 1.6]
        s0 = near[0] if near else later[0] if inside and later and later[0] - t < 4 else None
        t = round(s0 - .85 * fade, 2) if s0 is not None else round(t, 2)
    mv, fx = look(k, keys.index(k)); mv = AGAIN.get(mv, mv) if seen.get(k, 0) % 2 else mv; seen[k] = seen.get(k, 0) + 1
    b = {"file": f"bg/{keys.index(k) + 1:02d}{ext[k]}", "start": t, "move": mv, "amount": 1, "fx": fx, "depth": .5, "text": dict(AREA[side[k]])}
    if j: b |= {"transition": "rack" if quick else CUT[(j - 1) % len(CUT)][0], "fade": fade}
    bgs.append(b)

while True:                                                      # moving a change to a card start can leave a sliver of a shot: drop it
    lens = [(bgs[j + 1]["start"] if j + 1 < len(bgs) else D) - b["start"] for j, b in enumerate(bgs)]; k = next((j for j in range(1, len(bgs)) if lens[j] < 1.6), None)
    if k is None: break
    bgs.pop(k)

# 3. The title: in the first quiet stretch of the intro
gaps = [(0, T[0]["start"])] + [(T[i]["end"], T[i + 1]["start"]) for i in range(len(T) - 1) if T[i]["end"] < 80]
gap = next((g for g in gaps if g[1] - g[0] >= 6), max(gaps, key=lambda g: g[1] - g[0]))
title = a["title"].upper(); w = title.split(); t0 = round(gap[0] + .6, 2)
title = " ".join(w[:(len(w) + 1) // 2]) + "\n" + " ".join(w[(len(w) + 1) // 2:]) if len(title) > 14 else title

IRON = [.62, .62, .64]; PAPER = [.86, .80, .70]; EMBER = [1, .42, .12]; RED = [.95, .2, .06]
conf = {"row": 52, "read": 1.2, "darken": 0, "vignette": "PI/6",
        "title": {"text": title, "start": t0, "end": round(min(gap[1] - .4, t0 + 9), 2), "words": [round(t0 + .8 * i, 2) for i in range(len(w))]},
        "groups": [[c["id"] for c in g] for g in groups if len(g) > 1],
        "backgrounds": bgs,
        "style": {"font": "Anton-Regular.ttf", "max_size": .6, "extrude": .12, "bevel": .018, "weight": .004, "metallic": .75, "roughness": .38, "bump": .2,
                  "emission": .03, "glow": .25, "light": .6, "env_strength": 1.0, "key": [1, .93, .86], "rim": [1, .42, .08], "samples": 16, "side": [.03, .03, .03],
                  "voices": {"lead": IRON, "male": IRON, "female": PAPER, "both": EMBER, "choir": RED},
                  "singers": {"male": {"motion": "rise", "scale": 1.0, "fade": [4, 6]},
                              "female": {"font": "PlayfairDisplay-Black.ttf", "color": PAPER, "motion": "drift", "scale": 1.0, "fade": [4, 6], "metallic": .2, "roughness": .5,
                                         "bump": .05, "emission": .06, "extrude": .1, "bevel": .012, "rim": [1, .5, .2]},
                              "both": {"color": EMBER, "emission": .25, "metallic": .4, "scale": 1.05, "fade": [3, 5]},
                              "choir": {"font": "Cinzel-ExtraBold.ttf", "color": RED, "emission": .35, "metallic": .3, "roughness": .4, "scale": .95, "fade": [3, 5]}},
                  "shadow": .95, "heat": .9, "hot": [1, .35, .05], "lean": -6, "turn": 10, "glint": .4},
        "effects": {"title": {"in": "forge", "speed": .7, "out": "burn", "out_s": 1.5, "scale": 1.3},
                    "male": {"in": "strike", "speed": 1.6, "out": "split", "out_s": .35},
                    "male/chorus": {"in": "strike", "whole": True, "speed": 1.8, "out": "burn", "out_s": .4, "scale": 1.1},
                    "female": {"in": "veil", "speed": 1.4, "out": "wash", "out_s": .45},
                    "female/chorus": {"in": "strike", "whole": True, "speed": 1.8, "out": "wash", "out_s": .45, "scale": 1.05},
                    "both": {"in": "meet", "whole": True, "speed": 1.6, "out": "embers", "out_s": .5, "scale": 1.1},
                    "choir": {"in": "strike", "whole": True, "speed": 2.2, "out": "split", "out_s": .3},
                    "male/bridge": {"in": "forge", "out": "burn", "out_s": .8}, "female/bridge": {"in": "veil", "out": "wash", "out_s": .8},
                    "male/intro": {"in": "forge", "speed": .8, "out": "ash", "out_s": 1.0}, "female/intro": {"in": "veil", "speed": .8, "out": "wash", "out_s": 1.0},
                    "male/outro": {"in": "forge", "speed": .7, "out": "ash", "out_s": 1.4}, "female/outro": {"in": "veil", "speed": .7, "out": "wash", "out_s": 1.4}}}
(P / "project.json").write_text(json.dumps(conf, indent=1, ensure_ascii=False), encoding="utf-8")
for g in groups: print(f'{g[0]["start"]:7.2f} {g[-1]["section"][:8]:8} {[c["id"] for c in g]} {" / ".join(txt(c) for c in g)[:90]}')
print("title", conf["title"])
lens = [(bgs[j + 1]["start"] if j + 1 < len(bgs) else D) - b["start"] for j, b in enumerate(bgs)]; print("shot lengths", [round(x, 1) for x in lens])
