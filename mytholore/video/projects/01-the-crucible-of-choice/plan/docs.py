import sys,re; from gen import *
m=lambda t:f"{int(t//60)}:{int(t%60):02d}"
refset={(rn,rk):name for _,name,rn,rk in REFS}; rows=[]; total=0; allsh=0
def refs(n,k,sc):
    own=[];att=[]
    for w,name,rn,rk in REFS:
        if w in sc and (rn,rk)!=(n,k) and name not in [a[0] for a in att]: att.append((name,rn,num(rn,rk)))
    return att
for n,a in A.items():
    S,D=shots(n); total+=len(a["imgs"]); allsh+=len(S); rows.append((n,len(a["imgs"]),D))
    o=[f"# {n}. {a['title']}: Image Prompts","",f"**{len(a['imgs'])} images, {len(S)} shots, {m(D)} long.** {a['place']}. *{a['light']}.*","",a["idea"],"",
       f"Save the images as `01` to `{len(a['imgs']):02d}` in this song's `bg` folder. The idea, the things that keep coming back and tips are in the [visual guide](../visual-guide.md).",""]
    for i,(k,sc,sp) in enumerate(a["imgs"],1):
        ss=[s for s in S if s[0]==k]; att=refs(n,k,sc); ly=[]; sec=[]
        for s in ss:
            for c in s[3]:
                w=re.sub(r"[,…]+$","",c["sung"]).strip()
                if w not in ly: ly.append(w)
                if c["section"] not in sec: sec.append(c["section"])
        if not sec: sec=["opening"] if ss[0][1]==0 else ["last image"] if ss[-1][2]>D-1 else ["music only"]
        o.append(f"## {i:02d} · {', '.join(sec)} · {', '.join(m(s[1]) for s in ss)}"+("  ⭐" if (n,k) in refset else ""))
        if ly: o.append("*"+" / ".join(ly[:8]).replace("*","")+(" / …" if len(ly)>8 else "")+"*")
        if (n,k) in refset:
            nm=[r[1] for r in REFS if (r[2],r[3])==(n,k)]; o+=["",f"**Reference image for {nm[0]}.** Take extra care with this one: later images copy it."+(" Attach the album cover too, and ask for the same cage without the lettering." if k=="cage" else "")]
        if att: o+=["","**Attach:** "+", ".join(f"{name} ([song {rn}](../{A[rn]['slug']}/image-prompts.md), image {x:02d})" if rn!=n else f"{name} (image {x:02d})" for name,rn,x in att)]
        o+=["","```",f"{sc[0].upper()+sc[1:]} {SPACE[sp]} {a['light']}. {STYLE}","```",""]
    (ROOT/a["slug"]/"image-prompts.md").write_text("\n".join(o).rstrip()+"\n",encoding="utf-8",newline="\n")
T0=0; tl=[]
for n,k,D in rows: tl.append((n,T0)); T0+=D
g=["# The Crucible of Choice: Visual Guide","",f"How the ten lyric videos look, and how they become one film of about {round(T0/60)} minutes. {total} images in all; each song's prompts are in its own folder.","",
"## The Idea","",
"The album cover already has the whole story in it: a black iron cage, its door open by the width of a finger, and molten orange light behind it. The videos tell how he gets from the inside of that cage to the outside.","",
"- **Every song is one place.** He moves from room to room through the same dark building, then out onto the road, into the fire, and up to the cliffs. No two songs look alike, but the stone, the iron and the light are always the same.",
"- **Molten orange is the only strong colour.** It stands for his own will. In song 1 it's a thin line in the gap of a door. It grows until song 7, where the whole house burns, becomes a sunrise in song 9, and in song 10 it's one quiet warm line on a blank sheet of paper.",
"- **He's always the same man,** usually seen from behind or with his face in shadow, so the listener can stand in his place. His face is clear only when he finally looks at himself: in the mirror (1), after the ash (4), and with the blade (7).","",
"## The Ten Songs","","| # | Song | Place | Light and colour | Images |","|---|------|-------|------------------|--------|"]
for n,k,D in rows: a=A[n]; g.append(f"| {n} | [{a['title']}]({a['slug']}/image-prompts.md) | {a['place']} | {a['light']} | {k} |")
g+=["","## What Keeps Coming Back","","| What | How it changes |","|------|----------------|",
"| **The cage** | 1 he's inside, the door open a crack → 9 empty and wide open, seen in sunlight → 10 only the shadow of its bars on a wall |",
"| **The key** | 1 rusty in his hand → 9 shining → 10 put away on a shelf |",
"| **The clock** | 1 on the wall of his room → 8 above the courtroom and in an empty station |",
"| **The pen** | 1 lying on the plans → 8 writing the sentence → 9 held up to the sun → 10 waiting above the page |",
"| **The desk** | 1 covered with plans for the cage → 2 the notebook at night → 10 one blank sheet |",
"| **The clay figure** | 2 made by others, then finished by him → 9 a lump of clay among old things → 10 a small head under dust |",
"| **The boy he was** | 2 standing still in a kitchen → 6 holding a map that's too big, then stepping into his footprints → 7 carried out of the fire → 9 he goes back to tell him |",
"| **The armchair** | 3 comfortable → 3 empty, with the lamps out |",
"| **The blade** | 7 glowing on the anvil, then in his hand → 9 laid down on a rock |",
"| **Footprints** | 2 wet clay → 4 ash → 6 snow, and someone small follows them |","",
"## One Long Video","",
"Each song's last picture leads into the next song's first one, so the film never has to go to black:","",
"| Join | Picture | Sound under the join |","|------|---------|----------------------|",
"| 1 → 2 | The orange line on the cage floor → the glow of the kiln | The clock's tick becomes the turning of the potter's wheel |",
"| 2 → 3 | Wet footprints to an open door → the open door of the waiting room | Dripping water, a door, then the hum of a heater |",
"| 3 → 4 | The dark room with a cold line of light under the door → the burnt plain at night | The heater fades, wind, low fire |",
"| 4 → 5 | The last flames go out beside his footprints → complete darkness with threads | Fire dies down to one low held note |",
"| 5 → 6 | One loose thread in his hands → a huge hall full of machines | Silence, then iron starting up |",
"| 6 → 7 | Footprints in the snow under an orange horizon → a burning house on a hill | Wind in snow becomes the roar of a far fire |",
"| 7 → 8 | Grey dawn over the ruin → one beam of light in a courtroom | Smoke and crackle, then footsteps in a large stone room |",
"| 8 → 9 | The clock in the beam of light → sunrise seen through the open cage | The clock stops ticking, wind |",
"| 9 → 10 | He sits down with a closed notebook → the desk and one blank page | Wind goes quiet, a room, a chair |","",
"The joins get about 8 to 10 seconds each: the end of one song rings out, the sound of the place carries over, and the next intro comes up underneath. The songs themselves stay exactly as released.","",
"## How to Generate the Images","",
"1. **Make the reference images first** (marked ⭐ in the prompt files):",""]
seen=set()
for _,name,rn,rk in REFS:
    if name not in seen: seen.add(name); g.append(f"   - {name[0].upper()+name[1:]}: song {rn}, image {num(rn,rk):02d}")
g+=["",
"   For the cage, attach the album cover as well, so it matches what people already know. Ask for the same cage without the title and the logo.","",
"2. **Attach the references** where a prompt says *Attach*, and add this line to the prompt: `Keep the [man / cage / clock…] exactly as in the attached image, but change the scene as described.` This is what makes the ten songs look like one film.",
"3. **Stay with one image tool** for the whole album, in 16:9 and at the largest size it offers. 2688×1512 works well. For Midjourney, add your usual `--ar 16:9 --style raw`.",
"4. **Finish a whole song before the next one** and look at its images side by side. Redo the one that doesn't belong.","",
"**Reject an image if:**","",
"- the empty area is bright or busy. That's where the lyrics go, and rap has a lot of them.",
"- there are sparks, ash, snow or smoke shapes frozen in mid-air. I add moving ones.",
"- there's any writing in it: clocks, plans, maps and books are the risky ones.",
"- orange is everywhere. Except in song 7, it should be one light, not the whole picture.","",
"**Good images have layers:** something close, something in the middle, something far away. The camera moves use that depth.","",
"## How the Videos Use Them","",
f"- The images give {allsh} shots. Almost every shot lasts between 4 and 20 seconds, and every one of them moves: a slow camera move with real depth, plus dust, smoke, embers, snow or flickering light.",
"- The chorus comes back to the same pictures with a closer framing and a different camera move.",
"- Rap lines are fast and long, so long lines are split in two on screen and follow the voice word by word.",
"- His voice, the crowd, the judge and the machine voice each get their own lettering and colour, and never share a line."]
(ROOT/"visual-guide.md").write_text("\n".join(g)+"\n",encoding="utf-8",newline="\n"); print(total,allsh,rows)
