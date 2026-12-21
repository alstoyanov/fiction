import re; from gen import *
m=lambda t:f"{int(t//60)}:{int(t%60):02d}"
RN={k:(name,p) for k,name,p in REFS}
def refs(sc): return sorted({k for w,k in ATTACH if w in sc})
rows=[]; total=0; allsh=0
for n,a in A.items():
    S,D=shots(n); total+=len(a["imgs"]); allsh+=len(S); rows.append((n,len(a["imgs"]),D))
    o=[f"# {n}. {a['title']}: Image Prompts","",f"**{len(a['imgs'])} images, {len(S)} shots, {m(D)} long.** {a['place']}. *{a['light']}.*","",a["idea"],"",
       f"Save the images as `01` to `{len(a['imgs']):02d}` in this song's `bg` folder. Make the [reference images](../references.md) first and attach the ones listed. The idea and the tips are in the [visual guide](../visual-guide.md).",""]
    for i,(k,sc,sp) in enumerate(a["imgs"],1):
        ss=[s for s in S if s[0]==k]; ly=[]; sec=[]
        for s in ss:
            for c in s[3]:
                w=re.sub(r"[,…]+$","",c["sung"]).strip()
                if w not in ly: ly.append(w)
                if c["section"] not in sec: sec.append(c["section"])
        if not sec: sec=["opening"] if ss and ss[0][1]==0 else ["music only"]
        o.append(f"## {i:02d} · {', '.join(sec)} · {', '.join(m(s[1]) for s in ss)}")
        if ly: o.append("*"+" / ".join(ly[:6]).replace("*","")+(" / …" if len(ly)>6 else "")+"*")
        r=refs(sc)
        if r: o+=["","**Attach:** "+", ".join(f"{RN[x][0]} (`{x}`)" for x in r)]
        o+=["","```",f"{sc[0].upper()+sc[1:]} {SPACE[sp]} {a['light']}. {STYLE}","```",""]
    (ROOT/a["slug"]/"image-prompts.md").write_text("\n".join(o).rstrip()+"\n",encoding="utf-8",newline="\n")
# references
r=["# Burn the Palace: Reference Images","","Make these seven images first, before any song. Every later prompt that shows one of them says which to attach. Add this line when you attach one: `Keep the person / chair / square exactly as in the attached image, but change the scene as described.`","",
   "Save them in a `references` folder next to this file, named by their letter (`A.png`, `B.png` …).",""]
SAME={"B":"Attach `A`, so she has the same face.","D":"Attach `C`, so he has the same face.","G":"She is not the sister: give her a clearly different face."}
for k,name,p in REFS: r+=[f"## {k} · {name[0].upper()+name[1:]}",""]+([SAME[k],""] if k in SAME else [])+["```",f"{p} {STYLE}","```",""]
r+=["## For Tripo AI (optional)","","Tripo needs one person, whole body, standing straight, in plain light, with nothing behind them. Attach `A`, `C` or `D` and use:","","```",
    "The same person as in the attached image, full body from head to boots, standing straight facing the camera, arms slightly away from the body, the whole figure in the frame, flat even studio light, plain light grey background, no shadows, photorealistic. No text.","```",""]
(ROOT/"references.md").write_text("\n".join(r).rstrip()+"\n",encoding="utf-8",newline="\n")
T0=0
g=["# Burn the Palace: Visual Guide","",f"How the twelve lyric videos look, and how they become one film of about {round(sum(d for _,_,d in rows)/60)} minutes. {total} images in all, plus seven [reference images](references.md). Each song's prompts are in its own folder.","",
"## The Idea","",
"Every song happens in or around one square: the cobbles, the fountain, the bell tower, and the palace on the hill with its balcony. The album starts with ten thousand people kneeling there and ends with them standing in the rain around an empty stone chair.","",
"- **Seen from the cobbles, then from the balcony.** In songs 1 to 5 the camera is down among the kneeling people and the palace is always high and far away. From song 6, when she sits in the chair, we see the square from the balcony, the way the Old Man did. Song 12 brings the camera back down.",
"- **Ember red is fire, and fire is power.** A red window in song 1, the forge in 3, a whole palace burning in 5. After that the red shrinks back to lamps and the press, and song 12 is the only one without any fire at all, just rain and a pale dawn.",
"- **The two of them are always the same people.** She is a printer with ink on her hands; from song 6 she wears a black high-collared coat. He is a blacksmith with a hammer; from song 7 he wears the old guard's coat with the painted chair on the chest, and in song 10 he takes it off.",
"- **Nothing graphic.** Doors, boots, lamps, a hammer raised, a dropped cap, a coffin under a sheet. The pictures stop just before anything happens, and show faces afterwards.","",
"## The Twelve Songs","","| # | Song | Place | Light and colour | Images |","|---|------|-------|------------------|--------|"]
for n,k,D in rows: a=A[n]; g.append(f"| {n} | [{a['title']}]({a['slug']}/image-prompts.md) | {a['place']} | {a['light']} | {k} |")
g+=["","## What Keeps Coming Back","","| What | How it changes |","|------|----------------|",
"| **The kneeling square** | 1 seen from among the bowed heads → 2 one person stands, then all → 6 seen from the balcony, kneeling again → 12 nobody kneels |",
"| **The hand on the neck** | 1 she presses his head down → 11 the same hand, at the trial, and it falls away |",
"| **The balcony** | 1 the Old Man looks down → 6 she sits there → 8 she stands at the rail → 12 keys left on the empty rail |",
"| **The stone chair** | 5 untouched in the fire → 6 carried up and sat in → 9 offered to him → 12 lowered into the square, children climbing on it |",
"| **The press** | 1 secret pamphlets → 4 speeches → 7 lists → 11 his name, set backwards → 12 every list, and her own name at the bottom |",
"| **The hammer** | 3 in the hallway at three a.m. → 5 on the gate → 12 one swing at the chair, then put down |",
"| **The coat** | 8 the old guard's coat with a painted patch → 8 the crest still under the stitches → 10 dropped on the cobbles |",
"| **The flag** | 4 a bedsheet with a painted empty chair, on coffins and washing lines → 8 the same chair as a patch on his coat |",
"| **The girl who stands** | 1 her at seventeen, kneeling → 10 a girl with ink on her hands, standing alone, as she once did |","",
"## One Long Video","",
"Each song's last picture leads into the next song's first one:","","| Join | Picture |","|------|---------|",
"| 1 → 2 | The empty square at dusk → the rooftops covered in paper at dawn |",
"| 2 → 3 | The two of them standing in the square → guards with lamps at three in the morning |",
"| 3 → 4 | Brother and sister on the stairs → coffins in a grey cemetery |",
"| 4 → 5 | A candle in the attic → the palace on fire |",
"| 5 → 6 | The chair alone in the burned throne room → the burned palace in morning smoke |",
"| 6 → 7 | The square kneeling again, seen from the balcony → the press printing a list |",
"| 7 → 8 | Backwards type in the tray → the kneeling rows and his men shouting |",
"| 8 → 9 | The needle sewing the patch back on → lightning over the palace |",
"| 9 → 10 | Dawn on the city wall → pages pasted on the walls of the east side |",
"| 10 → 11 | Guards coming down the palace steps → the ceiling of his cell |",
"| 11 → 12 | Her hand slipping off his neck → the keys left on the balcony rail in the rain |","",
"## How to Generate the Images","",
"1. **Make the [reference images](references.md) first.** They fix her, him, the chair, the square and the girl with ink.",
"2. **Attach them** wherever a prompt says *Attach*, with the line given in the reference file. This is what makes twelve songs look like one film.",
"3. **Stay with one image tool** for the whole album, in 16:9 and at the largest size it offers.",
"4. **Finish a whole song before the next one** and look at its images side by side. Redo the one that doesn't belong.","",
"**Reject an image if:**","",
"- the empty area is bright or busy. That's where the lyrics go, and this album has a lot of rap.",
"- there are sparks, ash or embers frozen in mid-air. I add moving ones.",
"- there's any writing in it: lists, pamphlets, posters and walls are the risky ones. The pages should look printed but be unreadable.",
"- there's a real flag, a crown, a coat of arms or a religious sign.",
"- fire is everywhere outside song 5. Elsewhere it should be one light, not the whole picture.","",
"## How the Videos Use Them","",
f"- The images give {allsh} shots, and every one of them moves: a slow camera move with real depth, plus smoke, embers, rain or flickering light.",
"- The chorus comes back to the same pictures with a closer framing and a different camera move.",
"- Rap lines are fast and long, so they are shown in pairs or split in two, and each line stays on screen until the next one replaces it.",
"- Her voice, his voice and the crowd each get their own colour."]
(ROOT/"visual-guide.md").write_text("\n".join(g)+"\n",encoding="utf-8",newline="\n"); print(total,allsh,rows)
