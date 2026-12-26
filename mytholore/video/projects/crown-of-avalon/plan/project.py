"""project.json for a Crown of Avalon song: python project.py 1 (needs timing.json and the images in bg/)"""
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
        if sec not in ("intro", "outro") and d["section"] == c["section"] and who(c) == who(d) and len(c["parts"]) == len(d["parts"]) == 1 \
                and len(txt(c)) + len(txt(d)) <= 34 and d["start"] - c["end"] < 1.0: g.append(d)          # two very short lines in a row: one card
    groups.append(g); i += len(g)
starts = [g[0]["start"] for g in groups]

# 2. Pictures: how each one moves, and what moves in it, from what is in it
def look(k, j):
    d = desc[k].lower(); fx = {"dust": .3}
    if re.search(r"fire|flame|torch|forge|hearth|brazier|blazing", d): fx |= {"embers": .35, "flicker": .45}
    if re.search(r"candle|lantern|lamp", d): fx |= {"flicker": .4}
    if re.search(r"window|beam|shaft|ray", d): fx |= {"beams": .5}
    if re.search(r"gold|crown|sword|sapphire", d): fx |= {"gleam": .5}
    if re.search(r"mist|lake|fog|dawn", d): fx |= {"fog": .5, "wisps": .3}
    if re.search(r"frost", d): fx |= {"glitter": .5}
    if re.search(r"smoke|battle", d): fx |= {"smoke": .3}
    if re.search(r"blossom|orchard|rose garden|petals", d): fx |= {"leaves": .25}
    if re.search(r"glow|vision|magic|moon", d): fx |= {"aura": .4}
    mv = "push" if d.startswith("close view") else ["push", "pull+up", "push+left", "left", "push+right", "pull", "right", "up"][j % 8]
    return mv, fx
AGAIN = {"push": "pull", "pull": "push", "left": "right", "right": "left", "up": "down", "push+left": "pull+right", "push+right": "pull+left", "pull+up": "push+down"}
ACT = {1: [("mist", 2.0), ("depth", 1.8), ("shaft", 1.4), ("rack", 1.0), ("shroud", 1.6)], 2: [("depth", 1.8), ("mist", 2.0), ("rack", 1.0), ("zoom", 1.0), ("shaft", 1.4)],
       3: [("shade", 1.6), ("snuff", 1.6), ("rack", 1.0), ("burn", 1.2), ("depth", 1.8)], 4: [("ashes", 1.4), ("depth", 1.8), ("mist", 2.0), ("crack", 1.2), ("rack", 1.0)]}
CUT = ACT[(n - 1) // 3 + 1] if n not in (6, 11) else [("ripple", 1.6), ("mist", 2.2), ("depth", 1.8), ("shroud", 1.6)]
AREA = {"R": {"x": .635, "y": .3, "width": .6}, "L": {"x": .365, "y": .3, "width": .6}, "C": {"x": .5, "y": .28, "width": .7}}
OVR = {(1, "child"): {"x": .32, "width": .48}, (4, "forge"): {"x": .71, "width": .5}, (5, "dressing"): {"x": .3, "width": .45},
       (6, "face"): {"x": .68, "width": .5}, (6, "loom"): {"x": .7, "width": .5}, (7, "garden"): {"x": .68, "width": .5},
       (8, "mirror"): {"x": .3, "width": .45}, (8, "hallway"): {"x": .29, "width": .44}, (8, "trust"): {"x": .7, "width": .48}, (8, "tear"): {"x": .68, "width": .5},
       (9, "whisper"): {"x": .32, "width": .48}, (9, "accuse"): {"x": .3, "width": .45}, (9, "rescue"): {"x": .7, "width": .48},
       (10, "dawn"): {"x": .58, "width": .55}, (10, "field"): {"x": .58, "width": .55}, (10, "alone"): {"x": .7, "width": .48},
       (10, "face"): {"y": .24}, (10, "spear"): {"x": .7, "width": .48},
       (11, "shore"): {"x": .3, "width": .45}, (11, "queens"): {"x": .7, "width": .48}, (11, "morgan"): {"x": .7, "width": .48},
       (12, "song"): {"x": .72, "width": .46}, (12, "kind"): {"x": .7, "width": .48}, (12, "banner"): {"x": .3, "width": .45},
       (12, "eyes"): {"x": .7, "width": .48}, (12, "dawn"): {"x": .58, "width": .55}, (12, "hilltop"): {"x": .62, "width": .5}}   # a head near the usual text area
S, D = shots(n); bgs, seen = [], {}
for j, (k, t, _, _) in enumerate(S):
    fade = CUT[(j - 1) % len(CUT)][1] if j else 0; quick = j and S[j][2] - S[j][1] < 3.2      # a fast montage shot: a quick cut, not a long blend
    if quick: fade = .6
    if j:
        later = [s for s in starts if s >= t - .3]; inside = [s for s in starts if s < t - .3]; near = [s for s in starts if t - .5 <= s <= t + 1.6]
        s0 = near[0] if near else later[0] if inside and later and later[0] - t < 4 else None
        t = round(s0 - .85 * fade, 2) if s0 is not None else round(t, 2)
    mv, fx = look(k, keys.index(k)); mv = AGAIN.get(mv, mv) if seen.get(k, 0) % 2 else mv; seen[k] = seen.get(k, 0) + 1
    b = {"file": f"bg/{keys.index(k) + 1:02d}{ext[k]}", "start": t, "move": mv, "amount": 1.4, "fx": fx, "depth": .6, "text": dict(AREA[side[k]]) | OVR.get((n, k), {})}
    if j: b |= {"transition": "rack" if quick else CUT[(j - 1) % len(CUT)][0], "fade": fade}
    bgs.append(b)

while True:                                                      # moving a change to a card start can leave a sliver of a shot: drop it
    lens = [(bgs[j + 1]["start"] if j + 1 < len(bgs) else D) - b["start"] for j, b in enumerate(bgs)]; k = next((j for j in range(1, len(bgs)) if lens[j] < 1.6), None)
    if k is None: break
    bgs.pop(k)

# 3. The title: in the first quiet stretch of the intro
gaps = [(0, T[0]["start"])] + [(T[i]["end"], T[i + 1]["start"]) for i in range(len(T) - 1) if T[i]["end"] < 80]
gap = next((g for g in gaps if g[1] - g[0] >= 8), max(gaps, key=lambda g: g[1] - g[0]))
title = a["title"].upper(); w = title.split(); t0 = round(gap[0] + .6, 2)
title = " ".join(w[:(len(w) + 1) // 2]) + "\n" + " ".join(w[(len(w) + 1) // 2:]) if len(title) > 14 else title

BRONZE = [.6, .36, .17]; BLUE = [.5, .72, 1]; SILVER = [.7, .77, .9]
conf = {"row": 22, "darken": .015, "gamma": 1.15, "vignette": "PI/7",
        "title": {"text": title, "start": t0, "end": round(min(gap[1] - .4, t0 + 9), 2), "words": [round(t0 + .9 * i, 2) for i in range(len(w))]},
        "groups": [[c["id"] for c in g] for g in groups if len(g) > 1],
        "backgrounds": bgs,
        "style": {"font": "Metamorphous-Regular.ttf", "max_size": 1.0, "extrude": .18, "bevel": .028, "weight": .006, "metallic": .85, "roughness": .32, "bump": .25, "emission": .05,
                  "glow": .3, "light": .62, "env_strength": 1.0, "key": [1, .9, .75], "rim": [1, .5, .2], "samples": 16, "side": [.05, .025, .012],
                  "voices": {"lead": BRONZE, "male": BRONZE, "female": BLUE, "both": SILVER, "choir": SILVER},
                  "singers": {"male": {"motion": "rise", "scale": 1.0, "fade": [5, 10]},
                              "female": {"font": "CormorantGaramond-BoldItalic.ttf", "color": BLUE, "motion": "drift", "scale": 1.05, "fade": [12, 20], "extrude": .1, "bevel": .012,
                                         "weight": 0, "leading": .85, "metallic": .15, "roughness": .45, "bump": 0, "emission": .12, "light": .3, "glint": 1.0, "key": [.75, .88, 1],
                                         "rim": [.4, .6, 1], "side": [.05, .09, .18], "hot": [.55, .8, 1], "heat": .7, "lean": -8, "turn": 14},
                              "both": {"font": "Cinzel-ExtraBold.ttf", "color": SILVER, "scale": 1.0, "extrude": .18, "bevel": .022, "weight": 0, "leading": 1.0, "metallic": .85,
                                       "roughness": .28, "bump": .1, "emission": .07, "light": .62, "glint": .7, "env_strength": 1.0, "key": [.86, .93, 1], "rim": [1, .52, .16],
                                       "side": [.42, .22, .06], "hot": [.35, .62, 1], "heat": .8, "lean": -10, "turn": 14}},
                  "shadow": .95, "heat": .9, "hot": [1, .2, .02], "lean": -10, "turn": 16, "glint": .45},
        "effects": {"title": {"in": "forge", "speed": .6, "out": "mist", "out_s": 1.9, "scale": 1.3},
                    "male": {"in": "forge", "out": "ash" if n in (9, 10) else "mist", "out_s": 1.1}, "male/chorus": {"in": "strike", "scale": 1.12}, "male/final": {"in": "strike", "scale": 1.12},
                    "male/bridge": {"speed": 1.5, "out_s": .6}, "male/outro": {"speed": .6, "out_s": 2.2},
                    "female": {"in": "breath", "out": "mist", "out_s": 1.2, "sway": .012}, "female/bridge": {"speed": 1.4, "out_s": .8}, "female/pre-chorus": {"speed": 1.5, "out_s": .9},
                    "female/outro": {"speed": .7, "out_s": 2.2},
                    "both": {"in": "meet", "out": "embers" if n in (7, 9, 10) else "mist", "out_s": 1.1, "scale": 1.15}}}
(P / "project.json").write_text(json.dumps(conf, indent=1, ensure_ascii=False), encoding="utf-8")
for g in groups: print(f'{g[0]["start"]:7.2f} {g[-1]["section"][:8]:8} {[c["id"] for c in g]} {" / ".join(txt(c) for c in g)[:90]}')
print("title", conf["title"])
lens = [(bgs[j + 1]["start"] if j + 1 < len(bgs) else D) - b["start"] for j, b in enumerate(bgs)]; print("shot lengths", [round(x, 1) for x in lens])
