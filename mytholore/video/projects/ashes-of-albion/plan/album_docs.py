import sys,pathlib,re
from album_gen import *
m=lambda t:f"{int(t//60)}:{int(t%60):02d}"
USE={"intro":"opening","title":"title card","v1a":"verse 1","v1a2":"verse 1","v1b":"verse 1","v1b2":"verse 1","pre":"pre-chorus","chA":"chorus","chB":"chorus","brk":"instrumental break","brk2":"instrumental break","v2a":"verse 2","v2b":"verse 2","v2b2":"verse 2","v3a":"verse 3","v3b":"verse 3","bridge":"bridge","fcA":"final chorus","fcB":"final chorus","outro":"outro"}
refset={(rn,rk):name for _,name,rn,rk in REFS}; total=0; rows=[]
for n,a in A.items():
    S,D=shots(n); keys=[k for k,*_ in a["shots"]]; total+=len(keys)
    miss=[k for k in keys if k not in {s[0] for s in S}]; assert not miss,(n,miss)
    long=max(b-c for _,_,c,b,_ in S); assert long<=20.2,(n,long); rows.append((n,len(keys),len(S)))
    o=[f"# {n}. {a['title']}: Image Prompts","",f"**{len(keys)} images, {len(S)} shots, {m(D)} long.** {a['when']}. *{a['light']}.*","",a["idea"],"",
       f"Save the images as `01` to `{len(keys):02d}` in this song's `bg` folder. Story, recurring characters and tips are in the [visual guide](../visual-guide.md).",""]
    for i,(k,sc,sp,mv,fx) in enumerate(a["shots"],1):
        ss=[s for s in S if s[0]==k]; own,att=refs(n,k,sc); ly=[]
        for s in ss:
            for c in s[4]:
                w=re.sub(r"[,…]+$","",c["sung"]).strip()
                if w not in ly: ly.append(w)
        o.append(f"## {i:02d} · {USE.get(k) or USE[k[:-1]]} · {', '.join(m(s[2]) for s in ss)}"+("  ⭐" if (n,k) in refset else ""))
        if ly: o.append("*"+" / ".join(ly)+"*")
        if (n,k) in refset: o+=["",f"**Reference image for {refset[(n,k)]}.** Take extra care with this one: later images copy it."]
        if att: o+=["","**Attach:** "+", ".join(f"{name} ([song {rn}](../{A[rn]['slug']}/image-prompts.md), image {x})" if rn!=n else f"{name} (image {x})" for name,rn,x in att)]
        o+=["","```",f"{sc[0].upper()+sc[1:]} {SPACE[sp]} {a['light']}. {STYLE}","```",""]
    (ROOT/a["slug"]).mkdir(exist_ok=True); (ROOT/a["slug"]/"image-prompts.md").write_text("\n".join(o).rstrip()+"\n",encoding="utf-8",newline="\n")
g=["# Ashes of Albion: Visual Guide","",f"How the twelve lyric videos look and fit together. {total} images in all; each song's prompts are in its own folder.","",
"## The Idea","",
"The album is a story about forgetting, so the pictures forget too. We see the same valley, the same hill and the same few objects from song to song, and each time less of them is left. **The first image of the album and the last one show the same view at dawn**: first covered in the wreck of a battle, at the end just grass.","",
"Two figures carry the two voices:","",
"- **Her voice is the spirit of the land**, a veiled woman in faint moonlit blue. In Celtic tradition the land itself is a woman, and a king rules only while he's bound to her. She fades a little with each song. In song 11 she's dust in a beam of light, and in song 12 there's only mist where she stood.",
"- **His voice is the witness.** It's seen most clearly in an old bard, who picks up a scrap of the dragon banner in song 1, plays to people who don't stop in song 6, and gives the scrap to a child in song 10. In song 11 only his broken lute is left.","",
"*The Queen in Exile* is the exception: there the female voice is Guinevere herself, and his voice is the memory of a knight in faint bronze light.","",
"## The Twelve Songs","","| # | Song | When | Light and colour | Images |","|---|------|------|------------------|--------|"]
for (n,k,s) in rows: a=A[n]; g.append(f"| {n} | [{a['title']}]({a['slug']}/image-prompts.md) | {a['when']} | {a['light']} | {k} |")
g+=["","The colour drains away towards song 11, with one warm exception (song 10, by the fire). Song 12 brings back natural green, because the land never noticed.","",
"## What Keeps Coming Back","","| What | How it changes |","|------|----------------|",
"| **The valley of Camlann** | 1 after the battle → 8 fought over again for no reason → 12 plain grass |",
"| **Camelot's hill** | 3 burnt → 4 a ruin behind Guinevere → 6 overgrown → 7 a black fortress → 10 one low wall and sheep → 11 lines in the grass → 12 a green hill |",
"| **The dragon banner** | 1 fallen → 3 burnt → 6 a cart cover → 8 bleached blank |",
"| **The scrap of banner** | 1 the bard finds it → 6 on his lute → 10 given to a child → 11 one last thread |",
"| **The crown** | 2 broken in two → 4 only a reflection → 7 the halves melted down, replaced by iron → 10 plaited straw → 11 the straw falling apart |",
"| **The throne** | 2 empty → 3 burnt → 7 replaced by iron plates → 10 overgrown in a forest |",
"| **The round table** | 2 empty chairs → 3 split by fire → 6 a market stall |",
"| **Mordred's visor** | 1 on his face → 7 on every soldier → 8 left on an empty chair |",
"| **The standing stones** | 1 on the ridge → 9 under the stars → 12 just boulders |",
"| **The Grail's circle in the dust** | 5 in a chapel niche → 9 on the altar |",
"| **The war horn** | 9 on the cliff: the last call, unanswered |","",
"## How to Generate the Images","",
"1. **Make the reference images first** (marked ⭐ in the prompt files):",""]
for _,name,rn,rk in REFS: g.append(f"   - {name[0].upper()+name[1:]}: song {rn}, image {num(rn,rk)}")
g+=["",
"2. **Attach the references** where a prompt says *Attach*, and add this line to the prompt: `Keep the [spirit / hill / crown…] exactly as in the attached image, but change the scene as described.` This is what makes the twelve videos look like one film.",
"3. **Stay with one image tool** for the whole album, in 16:9 and at the largest size it offers. 2688×1512 works well. For Midjourney, add your usual `--ar 16:9 --style raw`.",
"4. **Finish a whole song before the next one** and look at its images side by side. Redo the one that doesn't belong.","",
"**Reject an image if:**","",
"- the empty area is bright or busy. That's where the lyrics go, and it matters most.",
"- there's rain, snow, sparks, ash or a flying bird in it. They'd hang frozen in the air. I add moving ones.",
"- there's any writing in it, or a modern object.",
"- a face is the first thing you notice (except Guinevere and Percival).","",
"**Good images have layers:** something close, something in the middle, something far away. The camera moves use that depth.","",
"## How the Videos Use Them","",
"- Every shot lasts between about 4 and 20 seconds and moves: a slow camera move with real depth, plus mist, ash, dust, rain, snow or firelight.",
"- A few images carry a part of 20 to 23 seconds. They get two shots, the second one closer and with a different camera move.",
"- Songs 2 to 12 open with music only, so their first two images have no lyrics. Longer instrumental breaks have their own images too.",
"- The chorus comes back to the same pictures with a closer framing and a different camera move, like a refrain.",
"- The lyrics look the same on the whole album: forged bronze Celtic letters for him, flowing moonlit blue for her."]
(ROOT/"visual-guide.md").write_text("\n".join(g)+"\n",encoding="utf-8",newline="\n"); print(total,rows)
