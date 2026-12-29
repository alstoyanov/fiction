import re; from gen import *
m=lambda t:f"{int(t//60)}:{int(t%60):02d}"
RN={k:(name,p) for k,name,p in REFS}
def refs(sc): return sorted({k for w,k in ATTACH if w in sc})
rows=[]; total=0; allsh=0
for n,a in A.items():
    S,D=shots(n); total+=len(a["imgs"]); allsh+=len(S); rows.append((n,len(a["imgs"]),D))
    o=[f"# {n}. {a['title']}: Image Prompts","",f"**{len(a['imgs'])} images, {len(S)} shots, {m(D)} long.** {a['place']}. *{a['light']}.*","",a["idea"],"",
       f"Save the images as `01` to `{len(a['imgs']):02d}` in this song's `bg` folder, or generate them in this order and put them in a folder named `{n:02d}`. Make the [reference images](../references.md) first and attach the ones listed. The idea and the tips are in the [visual guide](../visual-guide.md).",""]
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
r=["# The Grail of Silence: Reference Images","",f"Make these {len(REFS)} images first, before any song. Every later prompt that shows one of them says which to attach. Add this line when you attach one: `Keep the person / cup / building exactly as in the attached image, but change the scene as described.`","",
   "Save them in a `references` folder next to this file, named by their letter (`A.png`, `B.png` …).",""]
SAME={"A":"If you still have Crown of Avalon's reference `B` (King Arthur), attach it: this is the same king about ten years older.",
      "B":"If you still have Crown of Avalon's reference `D` (Lancelot), use that one instead of making a new one.",
      "H":"If you still have Crown of Avalon's reference `C` (Guinevere), use that one instead. She appears only once, in song 8.",
      "I":"If you still have Crown of Avalon's reference `I` (Camelot), use that one instead: it's the same castle.",
      "E":"Her face should never be visible: she is the Grail's voice, not a person we get to know."}
for k,name,p in REFS: r+=[f"## {k} · {name[0].upper()+name[1:]}",""]+([SAME[k],""] if k in SAME else [])+["```",f"{p} {STYLE}","```",""]
(ROOT/"references.md").write_text("\n".join(r).rstrip()+"\n",encoding="utf-8",newline="\n")
g=["# The Grail of Silence: Visual Guide","",f"How the eleven lyric videos look, and how they become one film of about {round(sum(d for _,_,d in rows)/60)} minutes. {total} images in all, plus {len(REFS)} [reference images](references.md). Each song's prompts are in its own folder. Song 3, *The Oath of the Quest*, has no audio yet, so it has no prompts.","",
"## The Idea","",
"*The Grail of Silence* happens inside the world of *Crown of Avalon*, between Camelot's golden age and its fall, so the castle, the great hall, the round table, the dragon throne, the crown and the lake are described in exactly the same words. The look is the same too: photorealistic, cinematic, medieval Celtic Britain, rich in colour.","",
"But this album is about silence and light, so the colour has one more job: **the light is the Grail.** Every picture has a darker part and a light the knights move toward. The colour follows the quest:","",
"- **Act I (songs 1 and 2): blue dusk, then white gold.** Camelot whole and hollow at dusk, then the vision filling the round hall with light.",
"- **Act II (songs 4 to 6): storm grey, moss green, cold silver.** Lancelot in dark forests, Percival on wild roads, the silver stillness of the chapel.",
"- **Act III (songs 7 to 9): crimson and midnight, then pearl.** The knights failing at a blood-red dusk, Lancelot at a black pool by moonlight, then Galahad's calm white dawn.",
"- **Act IV (songs 10 to 12): light, then silver, then grey-blue.** The pictures lose their place and become light, a silver morning by the sea, and Camelot quiet in the evening. The last picture echoes the first: the throne in a shaft of light.","",
"**Who sings is who we see.** His voice belongs to the knights: Arthur, Lancelot, Percival and Galahad. Her voice belongs to the Grail itself, so when she sings we see its light, the cup, or the Grail bearer, a woman in white whose face is never shown.","",
"## The Eleven Songs","","| # | Song | Place | Light and colour | Images |","|---|------|-------|------------------|--------|"]
for n,k,D in rows: a=A[n]; g.append(f"| {n} | [{a['title']}]({a['slug']}/image-prompts.md) | {a['place']} | {a['light']} | {k} |")
g+=["","## What Keeps Coming Back","","| What | How it changes |","|------|----------------|",
"| **The throne** | 1 empty in a shaft of pale light → 12 empty at dawn, the same picture, the album's first and last |",
"| **The round table** | 1 every chair empty → 2 the knights around the vision → 8 a thin crack in the stone → 12 one chair with a white cloth over it |",
"| **The light** | 1 a far glow beyond the window → 2 a column in the round hall → 4 just out of Lancelot's reach → 6 one shaft in the chapel → 10 everything |",
"| **The Grail** | 2 under white silk → 4 carried past the sleeping Lancelot → 7 alone on a stone table → 10 pouring light → 11 rising into it |",
"| **The Grail bearer** | 2 walking through the round hall → 4 glimpsed through a broken arch |",
"| **Galahad** | 2 the only one looking into the light → 9 walking where others fell → 10 merging with the light → 11 his armour empty on the floor |",
"| **Percival** | 2 wonder → 5 the thorns → 6 standing in the chapel light → 10 watching from the doorway → 12 home, quieter |",
"| **Lancelot** | 2 turning away → 4 unable to kneel, until the last picture → 7 falling in the doorway → 8 his own reflection |","",
"## One Long Video","",
"Each song's last picture leads into the next song's first one:","","| Join | Picture |","|------|---------|",
"| 1 → 2 | The road leading away at dawn → candles burning still in the round hall |",
"| 2 → 4 | The knights riding out at dawn → Lancelot remembering his oath in the bright hall |",
"| 4 → 5 | The forest edge at a cold dawn → a wide valley at dusk |",
"| 5 → 6 | Percival on a hilltop → the road fading into the silent pines |",
"| 6 → 7 | The chapel door open at dawn → the dead plain at a crimson dusk |",
"| 7 → 8 | Knights vanishing into the mist → the black pool under the moon |",
"| 8 → 9 | Lancelot walking away at dawn → the pearl-white shore |",
"| 9 → 10 | The sea blazing with light → deep darkness and one point of light |",
"| 10 → 11 | Pure white light → the white city above the sea |",
"| 11 → 12 | An empty horizon → Camelot in the evening |","",
"## How to Generate the Images","",
"1. **Make the [reference images](references.md) first.** They fix Arthur, Lancelot, Percival, Galahad, the Grail bearer, the Grail and the chapel.",
"2. **Attach them** wherever a prompt says *Attach*, with the line given in the reference file.",
"3. **Stay with one image tool** for the whole album, in 16:9 and at the largest size it offers.",
"4. **Finish a whole song before the next one** and look at its images side by side. Redo the one that doesn't belong.","",
"**Reject an image if:**","",
"- the empty area is bright or busy. That's where the lyrics go. The light can be strong, but keep it away from that area.",
"- the light looks like a fantasy painting or a special effect. It should be real light: sunrise, candles, light through a window, mist lit from behind.",
"- there are sparks, petals, snow or dust frozen in mid-air. I add moving ones.",
"- there's any writing, a cross, a halo or another religious sign in it. The Grail is a plain cup.","",
"## How the Videos Use Them","",
f"- The images give {allsh} shots, and every one of them moves: a slow camera move with real depth, plus mist, dust, light beams, candle flicker or a soft glow.",
"- The chorus comes back to the same pictures with a different camera move.",
"- The lettering is the same as in Crown of Avalon: bronze letters for his voice, pale blue italic for hers. There's no third colour: every line belongs to him or to her."]
(ROOT/"visual-guide.md").write_text("\n".join(g)+"\n",encoding="utf-8",newline="\n"); print(total,allsh,rows)
