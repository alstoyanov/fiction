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
r=["# Crown of Avalon: Reference Images","",f"Make these {len(REFS)} images first, before any song. Every later prompt that shows one of them says which to attach. Add this line when you attach one: `Keep the person / sword / castle exactly as in the attached image, but change the scene as described.`","",
   "Save them in a `references` folder next to this file, named by their letter (`A.png`, `B.png` …).",""]
SAME={"B":"Attach `A`, so the king has the face of the boy, fifteen years older. Use this one, older and greyer, for the king in songs 9 to 12 too: those prompts describe him at forty-five.",
      "I":"Attach the first image of Ashes of Albion if you still have it: it's the same castle, years later."}
for k,name,p in REFS: r+=[f"## {k} · {name[0].upper()+name[1:]}",""]+([SAME[k],""] if k in SAME else [])+["```",f"{p} {STYLE}","```",""]
(ROOT/"references.md").write_text("\n".join(r).rstrip()+"\n",encoding="utf-8",newline="\n")
g=["# Crown of Avalon: Visual Guide","",f"How the twelve lyric videos look, and how they become one film of about {round(sum(d for _,_,d in rows)/60)} minutes. {total} images in all, plus {len(REFS)} [reference images](references.md). Each song's prompts are in its own folder.","",
"## The Idea","",
"*Crown of Avalon* tells what happens before *Ashes of Albion*, so the two albums share one world. The castle on its lone hill, the ring of seven standing stones, the valley with the leaning boulder, the crimson dragon banner, the five-pointed crown and the dragon throne are described in exactly the same words as in Ashes of Albion. **The last picture of song 10 is the field of Camlann at dusk, the same view that opens Ashes of Albion at dawn.**","",
"The look is the same as Ashes of Albion: photorealistic, cinematic, medieval Celtic Britain. But where Ashes of Albion drains its colour away, this album is **full of colour**: gold, sapphire, emerald and crimson, glowing light. The colour follows the story:","",
"- **Act I (songs 1 to 3): gold breaking through blue.** Night and prophecy, then a winter morning, then Camelot's brilliant first summer.",
"- **Act II (songs 4 to 6): warm and rich.** Hearth gold and bright surcoats, rose gold and emerald for Guinevere, then the silver, teal and violet of Avalon.",
"- **Act III (songs 7 to 9): crimson and midnight blue.** Torchlight, candles, secrets, then the cold steel blue of the break.",
"- **Act IV (songs 10 to 12): red, then silver, then gold.** A blood-red sky at Camlann, the silver mist of Avalon, and a gold dawn at the end.","",
"**Who sings is who we see.** His voice belongs to Arthur, his knights and Merlin; her voice to Guinevere, Morgan le Fay and Avalon. Morgan appears at the edge of the bright pictures from the start: in a window in song 2, in an archway in song 3, at the end of a corridor in song 7, on a far hill at Camlann. In song 11 she holds the dying king's head on the way to Avalon.","",
"## The Twelve Songs","","| # | Song | Place | Light and colour | Images |","|---|------|-------|------------------|--------|"]
for n,k,D in rows: a=A[n]; g.append(f"| {n} | [{a['title']}]({a['slug']}/image-prompts.md) | {a['place']} | {a['light']} | {k} |")
g+=["","## What Keeps Coming Back","","| What | How it changes |","|------|----------------|",
"| **The sword** | 1 a shape in Merlin's fire → 2 drawn from the stone by a servant boy → 10 planted in the mud at Camlann → 11 given back to the lake → 12 shining under the water |",
"| **The stone** | 1 alone in the ring of standing stones → 2 in the town square, then empty → 12 overgrown with moss and flowers |",
"| **The crown** | 1 half buried in the earth → 3 placed on his head, then weighed in his hands at night → 10 in the mud → 11 left on the shore → 12 glowing in the cave |",
"| **The round table** | 3 new, in summer light → 4 the oath, and a thin crack → 9 split in two |",
"| **The dragon banner** | 3 unfurled over Camelot → 9 trampled → 10 over the armies → 12 a faded scrap in a child's hand, as in Ashes of Albion |",
"| **The rose** | 5 in her hand, then on the empty throne → 8 withered on the sill |",
"| **The lake** | 1 the voice that calls him → 6 Morgan's world → 11 the barge to Avalon → 12 calm at dawn |",
"| **Morgan** | 1 spinning the thread of fate → 2, 3, 7, 10 watching from the edges → 6 her own song → 11 holding the king |","",
"## One Long Video","",
"Each song's last picture leads into the next song's first one:","","| Join | Picture |","|------|---------|",
"| 1 → 2 | The boy asleep in the stable → the frosty town square |",
"| 2 → 3 | The town waking at sunrise → Camelot in the morning sun |",
"| 3 → 4 | Camelot at sunset → the round hall by firelight |",
"| 4 → 5 | The hearth burning low → the golden candlelit hall |",
"| 5 → 6 | A rose on the empty throne → the lake at twilight |",
"| 6 → 7 | Morgan on the shore at night → a candle in the dark |",
"| 7 → 8 | A torch put out at dawn → a candle in the queen's room |",
"| 8 → 9 | The queen alone in the golden hall → the round hall in torchlight |",
"| 9 → 10 | The empty, broken hall → the valley at a blood-red dawn |",
"| 10 → 11 | The field of Camlann at dusk → the lake at dawn |",
"| 11 → 12 | Avalon fading in the mist → the cave where the king sleeps |","",
"## How to Generate the Images","",
"1. **Make the [reference images](references.md) first.** They fix Arthur young and old, Guinevere, Lancelot, Morgan, Merlin, Mordred, the sword and Camelot.",
"2. **Attach them** wherever a prompt says *Attach*, with the line given in the reference file.",
"3. **Stay with one image tool** for the whole album, in 16:9 and at the largest size it offers.",
"4. **Finish a whole song before the next one** and look at its images side by side. Redo the one that doesn't belong.","",
"**Reject an image if:**","",
"- the empty area is bright or busy. That's where the lyrics go. Colour can be rich, but that area should stay dark and calm.",
"- the colour looks like a cartoon or a poster. It should be vivid but real: stained-glass light, polished steel, silk, sunsets.",
"- there are sparks, petals, snow or leaves frozen in mid-air. I add moving ones.",
"- there's any writing in it, or a real coat of arms or religious sign.","",
"## How the Videos Use Them","",
f"- The images give {allsh} shots, and every one of them moves: a slow camera move with real depth, plus mist, dust, embers, petals or flickering light.",
"- The chorus comes back to the same pictures with a closer framing and a different camera move.",
"- The lettering is the same as in Ashes of Albion, so the two albums look like a pair: bronze letters for his voice, pale blue italic for hers, silver when they sing together."]
(ROOT/"visual-guide.md").write_text("\n".join(g)+"\n",encoding="utf-8",newline="\n"); print(total,allsh,rows)
