# Ashes of Albion: Visual Guide

How the twelve lyric videos look and fit together. 214 images in all; each song's prompts are in its own folder.

## The Idea

The album is a story about forgetting, so the pictures forget too. We see the same valley, the same hill and the same few objects from song to song, and each time less of them is left. **The first image of the album and the last one show the same view at dawn**: first covered in the wreck of a battle, at the end just grass.

Two figures carry the two voices:

- **Her voice is the spirit of the land**, a veiled woman in faint moonlit blue. In Celtic tradition the land itself is a woman, and a king rules only while he's bound to her. She fades a little with each song. In song 11 she's dust in a beam of light, and in song 12 there's only mist where she stood.
- **His voice is the witness.** It's seen most clearly in an old bard, who picks up a scrap of the dragon banner in song 1, plays to people who don't stop in song 6, and gives the scrap to a child in song 10. In song 11 only his broken lute is left.

*The Queen in Exile* is the exception: there the female voice is Guinevere herself, and his voice is the memory of a knight in faint bronze light.

## The Twelve Songs

| # | Song | When | Light and colour | Images |
|---|------|------|------------------|--------|
| 1 | [Where the Banners Fell](01-where-the-banners-fell/image-prompts.md) | One day, dawn to night, at Camlann | Cold grey light, wet earth brown and iron, faint crimson and tarnished gold | 18 |
| 2 | [The Broken Crown](02-the-broken-crown/image-prompts.md) | Days later, inside Camelot | Dim daylight through tall narrow windows, cold stone grey, dark oak and tarnished gold | 16 |
| 3 | [Ashes of Camelot](03-ashes-of-camelot/image-prompts.md) | The next autumn, after the fire | Charcoal black, ash white and a few dull ember reds, flat overcast light | 17 |
| 4 | [The Queen in Exile](04-the-queen-in-exile/image-prompts.md) | The winter after | Pale winter light, frost white, slate blue and bone, low exposure, muted | 17 |
| 5 | [The Last Pilgrim](05-the-last-pilgrim/image-prompts.md) | Autumn, years later | Muted autumn ochre and dun brown sinking into violet dusk, soft low light | 16 |
| 6 | [No Grail, No King](06-no-grail-no-king/image-prompts.md) | A generation later, an ordinary grey day | Drab peat brown, smoke grey and wet straw, flat light with no visible sun | 16 |
| 7 | [The Iron Reign](07-the-iron-reign/image-prompts.md) | The new order, a sunless season | Iron grey, blue-black and rust, hard cold light | 18 |
| 8 | [Fields Without Honor](08-fields-without-honor/image-prompts.md) | A war without a date, on the same field as song 1 | Mud brown and bruised yellow-grey, dirty low light | 18 |
| 9 | [The Silence of the Gods](09-the-silence-of-the-gods/image-prompts.md) | A winter of unanswered prayers | Pale dusty light on cold stone, bone white and lead grey, deep shadow | 24 |
| 10 | [The Once Was King](10-the-once-was-king/image-prompts.md) | Long afterwards, around a fire | Warm amber firelight against deep night blue | 19 |
| 11 | [Songs No One Sings](11-songs-no-one-sings/image-prompts.md) | Centuries later, no season | Almost monochrome silver and black, dust in dim light, colour nearly gone | 17 |
| 12 | [Ashes of Albion](12-ashes-of-albion/image-prompts.md) | Now, or any time at all | Natural muted greens and soft grey, quiet overcast morning, low exposure, peaceful and neutral | 18 |

The colour drains away towards song 11, with one warm exception (song 10, by the fire). Song 12 brings back natural green, because the land never noticed.

## What Keeps Coming Back

| What | How it changes |
|------|----------------|
| **The valley of Camlann** | 1 after the battle → 8 fought over again for no reason → 12 plain grass |
| **Camelot's hill** | 3 burnt → 4 a ruin behind Guinevere → 6 overgrown → 7 a black fortress → 10 one low wall and sheep → 11 lines in the grass → 12 a green hill |
| **The dragon banner** | 1 fallen → 3 burnt → 6 a cart cover → 8 bleached blank |
| **The scrap of banner** | 1 the bard finds it → 6 on his lute → 10 given to a child → 11 one last thread |
| **The crown** | 2 broken in two → 4 only a reflection → 7 the halves melted down, replaced by iron → 10 plaited straw → 11 the straw falling apart |
| **The throne** | 2 empty → 3 burnt → 7 replaced by iron plates → 10 overgrown in a forest |
| **The round table** | 2 empty chairs → 3 split by fire → 6 a market stall |
| **Mordred's visor** | 1 on his face → 7 on every soldier → 8 left on an empty chair |
| **The standing stones** | 1 on the ridge → 9 under the stars → 12 just boulders |
| **The Grail's circle in the dust** | 5 in a chapel niche → 9 on the altar |
| **The war horn** | 9 on the cliff: the last call, unanswered |

## How to Generate the Images

1. **Make the reference images first** (marked ⭐ in the prompt files):

   - The spirit: song 1, image 07
   - Guinevere: song 4, image 07
   - Percival: song 5, image 11
   - The bard: song 6, image 09
   - The dragon banner: song 1, image 08
   - The crown: song 2, image 02
   - The throne: song 2, image 04
   - The valley: song 1, image 01
   - Camelot's hill: song 3, image 01
   - The standing stones: song 1, image 02
   - The round table: song 2, image 03
   - The black fortress: song 7, image 02
   - Mordred's visor: song 1, image 10

2. **Attach the references** where a prompt says *Attach*, and add this line to the prompt: `Keep the [spirit / hill / crown…] exactly as in the attached image, but change the scene as described.` This is what makes the twelve videos look like one film.
3. **Stay with one image tool** for the whole album, in 16:9 and at the largest size it offers. 2688×1512 works well. For Midjourney, add your usual `--ar 16:9 --style raw`.
4. **Finish a whole song before the next one** and look at its images side by side. Redo the one that doesn't belong.

**Reject an image if:**

- the empty area is bright or busy. That's where the lyrics go, and it matters most.
- there's rain, snow, sparks, ash or a flying bird in it. They'd hang frozen in the air. I add moving ones.
- there's any writing in it, or a modern object.
- a face is the first thing you notice (except Guinevere and Percival).

**Good images have layers:** something close, something in the middle, something far away. The camera moves use that depth.

## How the Videos Use Them

- Every shot lasts between about 4 and 20 seconds and moves: a slow camera move with real depth, plus mist, ash, dust, rain, snow or firelight.
- A few images carry a part of 20 to 23 seconds. They get two shots, the second one closer and with a different camera move.
- Songs 2 to 12 open with music only, so their first two images have no lyrics. Longer instrumental breaks have their own images too.
- The chorus comes back to the same pictures with a closer framing and a different camera move, like a refrain.
- The lyrics look the same on the whole album: forged bronze Celtic letters for him, flowing moonlit blue for her.
