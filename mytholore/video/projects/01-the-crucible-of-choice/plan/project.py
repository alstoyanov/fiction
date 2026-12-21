"""project.json for a Crucible of Choice song: python project.py 1"""
import json, pathlib, sys
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).parent))
src = open(pathlib.Path(__file__).parent / "gen.py", encoding="utf-8").read().split("if __name__")[0]; G = {"__file__": str(pathlib.Path(__file__).parent / "gen.py")}; exec(src, G)
A, shots, ROOT = G["A"], G["shots"], G["ROOT"]
n = int(sys.argv[1]); a = A[n]; P = ROOT / a["slug"]; T = json.load(open(P / "timing.json", encoding="utf-8"))
keys = [k for k, *_ in a["imgs"]]; side = {k: s for k, _, s in a["imgs"]}

# 1. Which lines share a card: rhyming pairs in verses, pairs in the chorus when the same voice sings both, the same words twice once
groups, i = [], 0
while i < len(T):
    c = T[i]; txt = lambda c: " ".join(p["text"] for p in c["parts"]); voice = lambda c: c["parts"][0]["voice"]
    g = [c]
    while i + len(g) < len(T) and txt(T[i + len(g)]) == txt(c) and T[i + len(g)]["section"] == c["section"]: g.append(T[i + len(g)])
    if len(g) == 1 and i + 1 < len(T):
        d = T[i + 1]; sec = c["section"].split()[0]
        if sec in ("verse", "pre-chorus") and d["section"] == c["section"] and (i - next(j for j in range(i, -1, -1) if j == 0 or T[j - 1]["section"] != c["section"])) % 2 == 0: g.append(d)
        elif sec in ("chorus", "hook") and d["section"] == c["section"] and voice(d) == voice(c) and len(txt(c)) + len(txt(d)) <= 80 and d["start"] - c["end"] < 1 \
                and not (i + 2 < len(T) and txt(T[i + 2]) == txt(d)): g.append(d)
    groups.append(g); i += len(g)
starts = [g[0]["start"] for g in groups]

# 2. Pictures: each change moved to where a card starts, so a line never sits on a picture it wasn't placed for
LOOK = {"clock": ("push", {"dust": .35, "fog": .3}), "cage": ("pull+up", {"dust": .5, "embers": .25, "fog": .3}), "room": ("push+left", {"dust": .5}),
        "plans": ("push", {"dust": .4, "flicker": .5}), "mason": ("left", {"dust": .6}), "prints": ("push", {"dust": .4, "embers": .2}),
        "inside": ("push", {"dust": .4, "embers": .35}), "key": ("push+right", {"dust": .5, "embers": .2}), "ajar": ("pull", {"dust": .3, "embers": .45, "fog": .3}),
        "museum": ("push", {"dust": .5, "fog": .3}), "window": ("left", {"dust": .6}), "stairs": ("up", {"dust": .5}),
        "hammer": ("push", {"embers": .5, "dust": .4, "flicker": .4}), "break": ("push", {"dust": .9, "embers": .6}), "mirror": ("right", {"dust": .5}),
        "open": ("pull", {"dust": .3, "fog": .4, "embers": .3})}
AGAIN = {"push": "pull", "pull": "push", "left": "right", "right": "left", "up": "down", "push+left": "pull+right", "push+right": "pull+left", "pull+up": "push+down"}
CUT = [("shade", 1.6), ("depth", 2.0), ("gate", 1.0), ("sketch", 1.2), ("rack", 1.0), ("zoom", .8), ("lightning", .6), ("rack", .8), ("burn", 1.0), ("shroud", 1.4),
       ("shade", .8), ("rack", .8), ("zoom", .8), ("depth", 1.0), ("lightning", .6), ("rack", .8), ("burn", 1.0), ("snuff", 1.6), ("crack", 1.2), ("sketch", 1.2),
       ("crack", 1.0), ("shaft", 1.0), ("lightning", .6), ("zoom", .8), ("burn", 1.0), ("shroud", 1.4), ("depth", 2.0)]
AREA = {"R": {"x": .64, "y": .42, "width": .6}, "L": {"x": .36, "y": .42, "width": .6}, "C": {"x": .5, "y": .38, "width": .72}}
EARLY = {1: ("mirror",)}
S, D = shots(n); bgs, seen = [], {}
for j, (k, t, _, _) in enumerate(S):
    fade = CUT[j - 1][1] if j else 0
    if j:
        later = [s for s in starts if s >= t - .3]; inside = [s for s in starts if s < t - .3]
        near = [s for s in starts if t - .5 <= s <= t + 1.6]
        if near: s0 = near[0]
        elif k in EARLY.get(n, ()) and inside: s0 = inside[-1]          # the picture belongs to a line in the middle of a card: start it with that card
        elif inside and later and later[0] - t < 4: s0 = later[0]     # the next card, unless that is a long way off
        else: s0 = None
        t = round(s0 - .85 * fade, 2) if s0 is not None else round(t, 2)
    mv, fx = LOOK[k]; mv = AGAIN.get(mv, mv) if seen.get(k, 0) % 2 else mv; seen[k] = seen.get(k, 0) + 1
    area = dict(AREA[side[k]]); area |= {"x": .3, "width": .5} if k == "window" else {}
    b = {"file": f"bg/{keys.index(k) + 1:02d}.jpeg", "start": t, "move": mv, "amount": 1.2 if k in ("museum", "open") else 1, "fx": fx, "depth": .5, "text": area}
    if j: b |= {"transition": CUT[j - 1][0], "fade": fade}
    bgs.append(b)

conf = {"row": 52, "read": 1.2, "darken": 0, "vignette": "PI/6",
        "title": {"text": "THE ARCHITECT'S\nCAGE", "start": 28.0, "end": 36.5, "words": [28.0, 28.9, 30.0]},
        "groups": [[c["id"] for c in g] for g in groups if len(g) > 1],
        "backgrounds": bgs,
        "style": {"font": "Anton-Regular.ttf", "max_size": .6, "extrude": .12, "bevel": .018, "weight": .004, "metallic": .75, "roughness": .38, "bump": .2,
                  "emission": .03, "glow": .25, "light": .6, "env_strength": 1.0, "key": [1, .93, .86], "rim": [1, .42, .08], "samples": 16, "side": [.03, .03, .03],
                  "voices": {"lead": [.62, .62, .64], "male": [.62, .62, .64], "both": [.62, .62, .64], "crowd": [1, .45, .1]},
                  "singers": {"male": {"motion": "rise", "scale": 1.0, "fade": [4, 6]},
                              "crowd": {"color": [1, .45, .1], "emission": .35, "metallic": .3, "roughness": .4, "scale": .95, "fade": [3, 5]}},
                  "shadow": .95, "heat": .9, "hot": [1, .35, .05], "lean": -6, "turn": 10, "glint": .4},
        "effects": {"title": {"in": "forge", "speed": .7, "out": "burn", "out_s": 1.5, "scale": 1.3},
                    "male/intro": {"in": "forge", "speed": .8, "out": "ash", "out_s": 1.2}, "male/bridge": {"in": "forge", "out": "burn", "out_s": .8, "scale": 1.2},
                    "male/outro": {"in": "forge", "speed": .7, "out": "ash", "out_s": 1.6},
                    "male/chorus": {"in": "strike", "whole": True, "speed": 1.8, "out": "burn", "out_s": .4, "scale": 1.1},
                    "crowd": {"in": "strike", "whole": True, "speed": 2.2, "out": "split", "out_s": .3}}}
(P / "project.json").write_text(json.dumps(conf, indent=1, ensure_ascii=False), encoding="utf-8")
for g in groups: print(f'{g[0]["start"]:7.2f} {g[-1]["section"][:8]:8} {[c["id"] for c in g]} {" / ".join(" ".join(p["text"] for p in c["parts"]) for c in g)[:90]}')
for b in bgs: print(b["start"], b["file"], b.get("transition"), b.get("fade"), b["move"])
lens = [(bgs[j + 1]["start"] if j + 1 < len(bgs) else D) - b["start"] for j, b in enumerate(bgs)]; print("shot lengths", [round(x, 1) for x in lens])
