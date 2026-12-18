"""Runs inside Blender (build.py calls it). Renders each card to transparent PNG frames.
Cards with "letters" move letter by letter, each word arriving when it is sung; the others move as one block."""
import bmesh, bpy, json, math, os, random, sys, time
import numpy as np

job = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
st, fps, (W, H) = job["style"], job["fps"], job["size"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = st["samples"]
sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = W, H, fps
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"

# The world is the song's own background image, so the letters reflect the picture they sit on.
world = sc.world = bpy.data.worlds.new("world"); world.use_nodes = True
nodes = world.node_tree.nodes; env = nodes.new("ShaderNodeTexEnvironment")
bg = next(n for n in nodes if n.type == "BACKGROUND"); bg.inputs[1].default_value = st["env_strength"]
world.node_tree.links.new(env.outputs[0], bg.inputs[0])

def material(st, name, color, rough, bump=0, emission=0, letters=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs
    b["Base Color"].default_value = b["Emission Color"].default_value = (*color, 1)
    b["Metallic"].default_value, b["Roughness"].default_value = st["metallic"], rough
    b["Emission Strength"].default_value = emission
    if bump:
        noise, bn = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeBump")
        noise.inputs["Scale"].default_value = 9; bn.inputs["Strength"].default_value = bump
        t.links.new(noise.outputs[0], bn.inputs["Height"]); t.links.new(bn.outputs[0], b["Normal"])
    if letters:                                        # every letter carries its own heat (glow) and fade (opacity)
        heat, fade, mix, mul = (t.nodes.new(x) for x in ("ShaderNodeAttribute", "ShaderNodeAttribute", "ShaderNodeMix", "ShaderNodeMath"))
        heat.attribute_name, fade.attribute_name = "heat", "fade"; mix.data_type = "RGBA"
        rgba = [s for s in mix.inputs if s.type == "RGBA"]; rgba[0].default_value = (*color, 1); rgba[1].default_value = (*st.get("hot", [1, .32, .06]), 1)
        mul.operation = "MULTIPLY_ADD"; mul.inputs[1].default_value = st.get("heat", 2.5); mul.inputs[2].default_value = emission
        t.links.new(heat.outputs["Fac"], mul.inputs[0]); t.links.new(mul.outputs[0], b["Emission Strength"])
        t.links.new(heat.outputs["Fac"], mix.inputs[0]); t.links.new(next(s for s in mix.outputs if s.type == "RGBA"), b["Emission Color"])
        t.links.new(fade.outputs["Fac"], b["Alpha"])
    return m
VOICES = list(st["voices"])
def materials(st, letters=False):
    return [material(st, v, st.get("color") or st["voices"][v], st["roughness"], st["bump"], st["emission"], letters) for v in VOICES] + \
           [material(st, v + "_side", st["side"], min(st["roughness"] + .15, 1), letters=letters) for v in VOICES]

cam = sc.camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.location.z = 12; cam.data.lens = 50
view_w = 12 * 36 / 50; view_h = view_w * H / W       # what the camera sees at the text's depth

def area(loc, power, color, size):
    d = bpy.data.lights.new("light", "AREA"); d.energy, d.color, d.size = power, color, size
    o = bpy.data.objects.new("light", d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler(); return o
key = area((-4, 5, 7), 500, st["key"], 3); rim = area((5, -3, 5), 250, st["rim"], 4)
sweep = area((0, 1, 4), 250, (1, 1, 1), .6)           # travels left to right: the glint
looks = {}
def use_look(st, letters=False):                      # each singer can have their own font, metal and light
    k = json.dumps(st, sort_keys=True) + str(bool(letters))
    if k not in looks: looks[k] = bpy.data.fonts.load(st["font"], check_existing=True), materials(st, letters)
    key.data.energy, rim.data.energy, sweep.data.energy = 500 * st["light"], 250 * st["light"], 250 * st["light"] * st.get("glint", 1)
    key.data.color, rim.data.color = st["key"], st["rim"]; bg.inputs[1].default_value = st["env_strength"]
    return looks[k]

def text_object(parts, st, letters=False):
    font, mats = use_look(st, letters)
    cu = bpy.data.curves.new("text", "FONT"); cu.font = font; cu.align_x = cu.align_y = "CENTER"
    cu.space_line, cu.offset = st.get("leading", 1), st.get("weight", 0)     # weight makes thin fonts heavier
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = st["extrude"], st["bevel"], 2
    cu.body = "\n".join(p["text"] for p in parts)
    for m in mats if not letters else [mats[0]] * len(cu.body): cu.materials.append(m)
    i = 0; voice = []
    for p in parts:                                    # one colour per singer; with letters, the slot number says which letter it is
        for _ in range(len(p["text"]) + 1):
            if i < len(cu.body_format): cu.body_format[i].material_index = i if letters else VOICES.index(p["voice"]); voice.append(VOICES.index(p["voice"]))
            i += 1
    tmp = bpy.data.objects.new("tmp", cu); sc.collection.objects.link(tmp)
    mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    if letters and letters["out"] == "split": crack(mesh)
    if letters: rig(mesh, mats, voice)
    for poly in mesh.polygons:                         # everything not facing the camera is "side"
        if poly.normal.z < .7: poly.material_index += len(VOICES)
    ob = bpy.data.objects.new("text", mesh); sc.collection.objects.link(ob)
    bpy.context.view_layer.update(); return ob

def crack(mesh):
    """Breaks every letter in two along a slanted line, so the halves can fall apart."""
    bm = bmesh.new(); bm.from_mesh(mesh); rnd = random.Random(len(mesh.vertices)); half = bm.verts.layers.int.new("half"); by = {}
    for f in bm.faces: by.setdefault(f.material_index, []).append(f)
    for i, faces in by.items():
        vs, es = {v for f in faces for v in f.verts}, {e for f in faces for e in f.edges}; xs, ys = [v.co.x for v in vs], [v.co.y for v in vs]
        a = math.radians(rnd.choice((-1, 1)) * rnd.uniform(12, 32)); mid = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0); no = (math.cos(a), math.sin(a), 0)
        cut = bmesh.ops.bisect_plane(bm, geom=[*vs, *es, *faces], plane_co=mid, plane_no=no)["geom_cut"]
        bmesh.ops.split_edges(bm, edges=[e for e in cut if isinstance(e, bmesh.types.BMEdge)])
        by[i] = mid, no
    for f in bm.faces:
        mid, no = by[f.material_index]; c = f.calc_center_median()
        for v in f.verts: v[half] = int((c.x - mid[0]) * no[0] + (c.y - mid[1]) * no[1] > 0)
    bm.to_mesh(mesh); bm.free()

RIG = {}
def rig(mesh, mats, voice):
    """Notes which letter every point belongs to, so letters can move on their own."""
    P, L, V = len(mesh.polygons), len(mesh.loops), len(mesh.vertices)
    get = lambda src, name, n, kind: (lambda a: (src.foreach_get(name, a), a)[1])(np.empty(n, kind))
    slot, total, vert = get(mesh.polygons, "material_index", P, np.int32), get(mesh.polygons, "loop_total", P, np.int32), get(mesh.loops, "vertex_index", L, np.int32)
    which = np.zeros(V, np.int32); which[vert] = np.repeat(slot, total)
    co = get(mesh.vertices, "co", V * 3, np.float32).reshape(-1, 3)
    mesh.materials.clear(); [mesh.materials.append(m) for m in mats]
    mesh.polygons.foreach_set("material_index", np.array(voice, np.int32)[slot])
    for name in ("heat", "fade"): mesh.attributes.new(name, "FLOAT", "POINT")
    n = len(voice); lo, hi = np.full((n, 3), np.inf), np.full((n, 3), -np.inf); np.minimum.at(lo, which, co); np.maximum.at(hi, which, co)
    RIG.update(co=co, which=which, lo=lo, hi=hi, half=get(mesh.attributes["half"].data, "value", V, np.int32) if "half" in mesh.attributes else None)

smooth = lambda a: (lambda x: x * x * (3 - 2 * x))(np.clip(a, 0, 1))
out3 = lambda a: 1 - (1 - np.clip(a, 0, 1)) ** 3
def timing(card):
    """When each letter arrives: with its word, plus a small delay from letter to letter."""
    body = "\n".join(p["text"] for p in card["parts"]); words, w, inside = card["words"], -1, False; at, word = np.zeros(len(body)), np.full(len(body), -1)
    for i, ch in enumerate(body):
        if ch.isspace(): inside = False; continue
        if not inside: inside = True; w += 1; first = i
        j = min(w, len(words) - 1); word[i] = j; length = next((k for k in range(i, len(body)) if body[k].isspace()), len(body)) - first
        gap = (words[j + 1] if j + 1 < len(words) else words[j] + .7 / max(card["letters"].get("speed", 1), 1)) - words[j]; spread = {"breath": .8, "veil": .6, "gather": .5, "frost": .6}.get(card["letters"]["in"], .28)
        at[i] = words[j] + (i - first) / length * min(gap * spread, .9)
    return at, word

def pose(card, at, T, total):
    """Moves every letter for time T. Returns new points, heat and fade."""
    L, co, which = card["letters"], RIG["co"], RIG["which"]; n = len(at); rnd = np.random.default_rng(len(card["parts"][0]["text"]) + n); r1, r2 = rnd.uniform(-1, 1, n), rnd.random(n)
    mv, rot, size, heat, fade = np.zeros((n, 3)), np.zeros((n, 3)), np.ones(n), np.zeros(n), np.ones(n); low = np.zeros(n, bool); age = T - at; k = L.get("speed", 1)
    if L["in"] == "forge":      # lies flat, red-hot, and is raised; cools down to metal
        e = out3(age / (.6 / k)); rot[:, 0] = -82 * (1 - e); mv[:, 1] = -.12 * (1 - e); heat = np.clip(1 - age / (1.5 / k), 0, 1) ** 1.6; fade = np.clip(age / .12, 0, 1); low[:] = True
    elif L["in"] == "strike":   # comes down hard from the camera's side
        e = out3(age / .2); mv[:, 2] = 2.6 * (1 - e); rot[:, 0] = 20 * (1 - e); size = 1 + .5 * (1 - e); heat = np.clip(1 - age / 1.0, 0, 1) ** 1.5; fade = np.clip(age / .1, 0, 1)
    elif L["in"] == "meet":     # every second letter comes from above, the others from below, and they close up
        e = out3(age / (.5 / k)); d = np.where(np.arange(n) % 2, 1, -1); mv[:, 1] = .55 * d * (1 - e); rot[:, 0] = 70 * d * (1 - e); heat = np.clip(1 - age / 1.1, 0, 1) ** 1.5; fade = np.clip(age / .16, 0, 1)
    elif L["in"] == "breath":   # floats up out of nothing
        e = smooth(age / (1.15 / k)); mv[:, 1] = -.24 * (1 - e); mv[:, 2] = -.7 * (1 - e); rot[:, 2] = 9 * r1 * (1 - e); heat = .75 * (1 - e); fade = e
    elif L["in"] == "gather":   # ash settles into letters: text_fx.py uncovers them, here they only glow and cool down
        heat = .55 * np.clip(1 - (age - .15) / 1.3, 0, 1) ** 1.4; mv[:, 1] = .05 * (1 - out3(age / .9))
    elif L["in"] == "frost":    # freezes into shape: text_fx.py lets the ice grow
        heat = .7 * np.clip(1 - (age - .1) / 1.5, 0, 1) ** 1.5
    elif L["in"] == "veil":     # turns into view like cloth in the wind
        e = out3(age / (.85 / k)); rot[:, 1] = 84 * (1 - e); mv[:, 0] = .16 * (1 - e); mv[:, 1] = .07 * np.sin(np.pi * np.clip(e, 0, 1)); heat = .8 * (1 - e); fade = np.clip(age / .35, 0, 1)
    if L.get("sway"): mv[:, 1] += L["sway"] * np.sin(T * 1.7 - np.arange(n) * .42) * np.clip(age, 0, 1); rot[:, 2] += 60 * L["sway"] * np.sin(T * 1.2 - np.arange(n) * .35)
    s = (T - (total - L["out_s"])) / L["out_s"]
    if s > 0:
        if L["out"] == "topple":  # falls backwards like a banner, letter by letter
            q = np.clip((s - .42 * r2) / .5, 0, 1); rot[:, 0] -= 90 * q ** 2.2; rot[:, 2] += 14 * r1 * q ** 2; fade = fade * (1 - smooth((q - .45) / .4)); low[:] = True
        elif L["out"] == "sink":  # the ground takes it
            q = np.clip((s - .3 * r2) / .7, 0, 1); mv[:, 1] -= .62 * q ** 2; rot[:, 2] += 10 * r1 * q; fade = fade * (1 - smooth((q - .25) / .7))
    lo, hi = RIG["lo"], RIG["hi"]
    if L["out"] == "split":     # each letter cracks in two, and the halves fall apart
        mv, rot, size, heat, fade, low, lo, hi = (np.concatenate([a, a]) for a in (mv, rot, size, heat, fade, low, lo, hi)); which = which + n * RIG["half"]; h = np.repeat([-1, 1], n)
        q = np.tile(np.clip((s - .28 * r2) / .72, 0, 1), 2); f = np.clip((q - .22) / .78, 0, 1); mv[:, 0] += h * (.028 * out3(q / .10) + .16 * f); mv[:, 1] -= .95 * f ** 2; rot[:, 2] -= h * 62 * f ** 1.4; rot[:, 0] -= 30 * f ** 2
        heat = np.maximum(heat, np.where(q > 0, .55 * np.exp(-q * 11), 0)); fade = fade * (1 - smooth((q - .55) / .45)); n *= 2
    x, y, z = np.radians(rot).T; cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    R = np.array([[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx], [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx], [-sy, cy * sx, cy * cx]]).transpose(2, 0, 1)
    pivot = np.nan_to_num(np.stack([(lo[:, 0] + hi[:, 0]) / 2, np.where(low, lo[:, 1], (lo[:, 1] + hi[:, 1]) / 2), np.zeros(n)], 1), posinf=0, neginf=0)
    p = np.einsum("nij,nj->ni", R[which], co - pivot[which]) * size[which, None] + (pivot + mv)[which]
    return p.astype(np.float32), heat[which].astype(np.float32), fade[which].astype(np.float32)

ease = lambda a: 1 - (1 - min(max(a, 0), 1)) ** 3
t0, count = time.time(), 0
for card in job["cards"]:
    n, out = card["frames"], card["out"]
    if all(os.path.exists(f"{out}/{f:04d}.png") for f in range(n)): continue
    os.makedirs(out, exist_ok=True)
    env.image = bpy.data.images.load(card["background"], check_existing=True)
    st = card.get("look", job["style"]); letters = card.get("letters"); ob = text_object(card["parts"], st, letters); spot = card["area"]
    cam.data.shift_x, cam.data.shift_y = .5 - spot["x"], (spot["y"] - .5) * H / W     # moves the text without skewing it
    fit = min(st["max_size"] * card["scale"], view_w * spot["width"] / ob.dimensions.x, view_h * .62 / ob.dimensions.y)
    if letters:                                        # where each word sits on screen, for the sparks and ash that build.py adds
        at, word = timing(card); boxes = []
        for w in range(word.max() + 1):
            lo, hi = RIG["lo"][word == w].min(0) * fit, RIG["hi"][word == w].max(0) * fit
            boxes.append([(spot["x"] + lo[0] / view_w) * W, (spot["y"] - hi[1] / view_h) * H, (spot["x"] + hi[0] / view_w) * W, (spot["y"] - lo[1] / view_h) * H, float(at[word == w].min())])
        json.dump(boxes, open(f"{out}/words.json", "w"))
    for f in range(n):
        path = f"{out}/{f:04d}.png"
        if os.path.exists(path): continue              # an interrupted render picks up where it stopped
        u = f / max(n - 1, 1)
        if letters:
            p, heat, fade = pose(card, at, f / fps, (n - 1) / fps); ob.data.vertices.foreach_set("co", p.ravel())
            ob.data.attributes["heat"].data.foreach_set("value", heat); ob.data.attributes["fade"].data.foreach_set("value", fade); ob.data.update(); size, tilt = 1, st.get('lean', 0)
        elif card["motion"] == "slam": a = ease(f / (fps * .25)); size, tilt = 1.5 - .5 * a, 0
        elif card["motion"] == "drift":              # like a breath: floats up slowly, hardly tilting
            a = ease(f / (fps * 1.3)); size, tilt = .95 + .05 * a, -6 * (1 - a); ob.location.y = -.16 * (1 - a) + .06 * u
        else:                        a = ease(f / (fps * .45)); size, tilt = .85 + .15 * a, -50 * (1 - a)
        ob.scale = [fit * size * (1 + .03 * u)] * 3
        ob.rotation_euler = (math.radians(tilt), math.radians(st.get('turn', 8) * (u - .5)), 0)
        sweep.location.x = -6 + 12 * u
        sc.render.filepath = path[:-4] + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(path[:-4] + ".part.png", path); count += 1
    mesh = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(mesh)
print(f"RENDERED {count} frames in {time.time() - t0:.0f}s ({(time.time() - t0) / max(count, 1):.2f}s each)")
