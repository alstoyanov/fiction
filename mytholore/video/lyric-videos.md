# Lyric Videos: How to Build Them

How to turn a finished song into a 1080p lyric video: still background images brought to life with camera moves, weather and transitions, with 3D lyrics rendered in Blender and timed to the vocals. No video-generation model and no paid service, apart from the image tool you already use.

```
track .md ──► parse ──► lyrics.json ─┐
song.wav ────────────────────────────┴► align ──► timing.json ──► proof.mp4 (you check the timing)
                                                       │
background images + project.json ─────────────────────┴► Blender (3D text) ──► ffmpeg ──► finished .mp4 + captions.srt
```

**Tested on a full song:** *Take the Mask Off* (4½ minutes), using only the full-mix WAV and six images. The full render took 36 minutes on this computer. Most lines, including the fast rap, aligned well without a vocals track. The trouble was around pauses, spoken lines and words Suno improvised, so don't skip step 4. The duet *Where the Banners Fell* (5 minutes, 18 images, 23 shots) is the full example of everything under **Duets**, **How Lines Come and Go**, **Moving Shots** and **Transitions**: copy its `project.json` for the other *Ashes of Albion* songs.

## Who Does What
| You | Claude (or you, by running the scripts) |
|-----|------------------------------------------|
| Export the song from Suno as WAV, plus the vocals-only stem if your plan offers stems | Parse the lyrics from the track file |
| Generate the background images | Align the lyrics to the audio and fix flagged lines |
| Watch the proof video and note wrong lines ("#23 is late", "#31 isn't sung") | Correct `timing.json` from your notes |
| Approve the look from a short preview | Set the 3D style, render and assemble the video |

## One-Time Setup
Run these from `mytholore/video/` in PowerShell.

**Create the scripts first.** They're in the appendix. Ask Claude to extract them, or paste this:
```powershell
@'
import re, pathlib
md = pathlib.Path("lyric-videos.md").read_text(encoding="utf-8")
pathlib.Path("scripts").mkdir(exist_ok=True)
for name, code in re.findall(r"^### `(scripts/\w+\.py)`\n+````python\n(.*?)^````", md, re.S | re.M):
    pathlib.Path(name).write_text(code, encoding="utf-8"); print(name)
'@ | python -
```

Then:

1. **Install the Python packages** in their own environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\python -m pip install stable-ts pillow fonttools transformers opencv-python-headless
   ```
   The first alignment also downloads a 1.5 GB speech model (`medium.en`) to `C:\Users\<you>\.cache\whisper`.
2. **Add a font** to `fonts/`. Use fonts with an open licence (the OFL fonts on Google Fonts allow this), and pick **bold, thick** ones: thin strokes disappear once they're 3D. Blender only uses a variable font's default weight, so make a fixed bold version first:
   ```powershell
   .venv\Scripts\python -m fontTools varLib.instancer "fonts\Cinzel[wght].ttf" wght=800 -o fonts\Cinzel-ExtraBold.ttf
   ```
3. **Keep the big files out of git.** Add these lines to `mytholore/.gitignore` (audio is already ignored):
   ```
   video/.venv/
   video/projects/**/cache/
   video/projects/**/timeline/
   video/projects/**/*.mp4
   video/projects/**/proof.ass
   video/projects/**/job*.json
   video/depth/
   ```

## Folder Layout
One folder per song:
```
video/
├── lyric-videos.md          ← this file
├── scripts/                 ← the eight scripts from the appendix
├── fonts/
└── projects/<album-slug>/<NN-track-slug>/
    ├── song.wav             ← you: the final master, the same file you release
    ├── vocals.wav           ← you, optional: the vocals-only stem, same length as song.wav
    ├── bg/01.png, 02.png…   ← you: the backgrounds
    ├── project.json         ← the look: title, background times, style
    ├── lyrics.json          ← made by step 2
    ├── timing.json          ← made by step 3, corrected in step 4. Worth committing
    ├── cache/, timeline/    ← rendered frames. Safe to delete when the video is done
    └── out/                 ← the finished video, the preview and captions.srt
```

## Building a Video
The examples use *Burn the Palace*, track 5. In each new terminal, set these two first. The second stops accented letters like ō from crashing the scripts when their output is saved or piped:
```powershell
$p = "projects\03-burn-the-palace\05-burn-the-palace"
$env:PYTHONIOENCODING = "utf-8"
```

### 1. Add the audio and backgrounds
Put `song.wav`, `vocals.wav` (if you have it) and the images in the project folder. See **Background Images** below.

### 2. Parse the lyrics
```powershell
.venv\Scripts\python scripts\parse_lyrics.py ..\personal\03-burn-the-palace\tracks\05-burn-the-palace.md $p
```
This reads the lyrics block under `## 3.`, or the whole file if it's a plain `.txt` or `.md` with `[Verse 1 – Male Vocal]` style tags. It drops the sound and music tags, and keeps the section and **who sings each part** (`[Male Rap]`, `[Female Vocal]`, `[Both]`, `[Choir]`…), which sets the colours later.

Then listen to the song once with `lyrics.json` open, because Suno doesn't always sing what you wrote:
- **Line not sung:** delete its whole entry.
- **Line sung twice:** duplicate the entry and give the copy a new `id`, such as 231.
- **Different words:** change them in both `sung` and `parts`.
- **Phonetic respelling** (`Ragna-rok`): keep it in `sung`, which is used for timing, and put the correct spelling in `parts` › `text`, which is what appears on screen.

### 3. Align the lyrics to the song
```powershell
.venv\Scripts\python scripts\align.py $p
```
This prints each line with its start, end and a confidence from 0 to 1, and marks doubtful lines `<-- CHECK`. Short shouts are often flagged even when they're right. A value near zero suggests the line was never sung (the one unsung line in testing scored 0.05). Listen, and if it isn't there, delete it from `lyrics.json`, delete `timing.json` and align again, because an unsung line also steals time from the line after it.

From here on, the video takes its words from `timing.json`, so fix any later typos there, not in `lyrics.json`. Some extras per line:
- **`"hold": 2.5`** keeps a line on screen that many seconds after it ends (normally 0.6). Good for short spoken lines before a pause.
- **`\n` inside `parts` › `text`** sets the row break by hand: `"TAKE THE\nMASK OFF!"`. Stacking short chorus lines in two rows makes them much bigger.
- **`"words": [12.3, 12.8, …]`** gives the second each word is sung. Letters then arrive with their word. Without it, the words are spread evenly over the line.
- **`"check": "who"`** shows a red question mark in the proof video, for lines you aren't sure about. The finished video ignores it.

If many lines are wrong, use the vocals stem. Without stems from Suno, the free tool Demucs can make a good enough one from the full mix (tested: 93 seconds for a 4½-minute song on this computer). It matters most for songs with long pauses, where it shows exactly when the voice starts and stops.

Check three things the aligner can't know:

- **Is the intro really sung?** If the song opens with music only, delete those lines from `lyrics.json` first, or they push everything after them out of place.
- **Long instrumental breaks:** the first line after a break can land inside the break. Correct its `start` in `timing.json`.
- **Very similar choruses:** if a whole song comes out wrong, align it section by section, each with its own start and end time.

### 4. Check the timing with the proof video
```powershell
.venv\Scripts\python scripts\proof.py $p
```
`proof.mp4` takes seconds to make: plain numbered lines, a clock, the line that comes next, and who is singing: him in amber on top, her in blue below, both in green in the middle, a choir in yellow. A song with one singer uses amber for him, and blue, green and pink for a crowd (`crowd`), a judge (`judge`) and a machine voice (`robot`). Watch it all the way through and write notes like `#23 starts 0.4 late`, `#40 ends too early` or `#31 is her, not him`. Correct `start` and `end` (in seconds) in `timing.json`, and make the proof again until it's right. **Do this before rendering:** fixing a time here is free, but changing it later means rendering that line again.

### 5. Set the look and preview it
Write `project.json` (see **The 3D Text**), then render a few seconds at half size, ideally where a verse turns into a chorus:
```powershell
.venv\Scripts\python scripts\build.py $p --preview 55 70
```
Open `out\preview.mp4` and check it on your phone as well. If you can't read a line at a glance there, fix that first.

### 6. Render the full video
```powershell
.venv\Scripts\python scripts\build.py $p
```
- **Time:** a 4½-minute song took **36 minutes** (29 for the text, 7 to assemble). With moving shots, letter effects and transitions, the 5-minute duet took a little over an hour. A slower test run suggests it could take up to 90. Plug the laptop in and close other programs that use the GPU.
- **Interrupted?** Run it again and it continues where it stopped. Lines you haven't changed come from the cache, but changing the `style` renders everything again.
- **Disk:** allow about 4 GB per song while working. Delete `cache/` and `timeline/` when you're happy with the video.

### 7. Check and publish
- [ ] Watch the whole video once with sound. The text stays in time right to the end.
- [ ] No typos, missing lines or leftover tags like `[Both]`.
- [ ] Every line is readable over its background.
- [ ] The title, credits and links match `release/release-notes.md`.
- [ ] Upload `captions.srt` with the video, so viewers get proper subtitles.
- [ ] Use the AI disclosure wording from `release-notes.md`, and check YouTube's current rules on AI content.

## Background Images
**How many:** for a simple video, 3–6 per song, changing at the big turns (verse 1, chorus, verse 2, bridge, final chorus). One image for four minutes gets dull. One for every line is distracting, and they're hard to keep consistent. For a video with moving shots that change every 10–20 seconds, make 15–20 and reuse some from closer up (see `crop`).

**Size:** widescreen **16:9, ideally 3840×2160**. The build scales and crops anything else, but the slow zoom looks smoother from a large image. Upscale small ones first.

**Prompts:** start from the song's cover prompt (§4 of its track file), so the video matches the cover art, and make three changes:
1. Replace `square format` with `wide cinematic 16:9 composition`.
2. Add `large calm dark empty area across the centre of the frame, main subject low in the frame or to one side`. That's where the lyrics go, and it matters more than anything else here.
3. Keep `no text, no lettering`.

Keep the style line identical across all of a song's images and change only the scene. For *Burn the Palace*:

| Section | Scene |
|---------|-------|
| Verse 1 | A crowd with hammers and torches marching up the hill to an iron gate |
| Chorus | The palace in flames against the night sky |
| Verse 2 | A long hall of portraits, smoke creeping along the ceiling |
| Bridge, verse 3 | The stone throne, untouched, in the middle of the fire |
| Final chorus | The burning palace seen from far away, the whole city lit up |

## The 3D Text
Everything about the look is in `project.json`. These values are the tested **gold** look:
```json
{
 "title": {"text": "BURN THE PALACE", "start": 1.0, "end": 5.0},
 "darken": -0.06,
 "backgrounds": [
  {"file": "bg/01.png", "start": 0},
  {"file": "bg/02.png", "start": 48.5, "fade": 0.2, "text": {"x": 0.63, "y": 0.47, "width": 0.62}}
 ],
 "style": {
  "font": "Cinzel-ExtraBold.ttf", "max_size": 0.9, "extrude": 0.12, "bevel": 0.018,
  "metallic": 0.85, "roughness": 0.3, "bump": 0.12, "emission": 0.12, "glow": 0.45,
  "light": 1.0, "env_strength": 1.2, "key": [1, 0.85, 0.65], "rim": [1, 0.25, 0.08], "samples": 16,
  "side": [0.16, 0.03, 0.01],
  "voices": {
   "lead": [1, 0.72, 0.4], "male": [1, 0.72, 0.4], "female": [0.85, 0.9, 1],
   "both": [1, 0.9, 0.7], "choir": [1, 0.35, 0.15]
  }
 }
}
```
Colours are red, green, blue from 0 to 1. The example times are placeholders: take them from `timing.json`. The title can go anywhere there's a gap in the vocals, and works best on a big musical hit. Leave `title` out if there's no gap.

**For each background,** `fade` is the crossfade in seconds (normally 1.5; use 0.2 for a hard cut on a chorus), and `text` moves the lyrics clear of the subject. `x` and `y` are the centre of the text and `width` is the most it can take up, all as fractions of the screen. The same image can be listed twice, for example for both choruses.

| Setting | What it does |
|---------|--------------|
| `voices` | One colour per singer. Keep all five. In a duet, a shared line shows each singer's words in their own colour |
| `side` | The colour of the letters' depth. Keep it dark: it outlines the letters |
| `metallic`, `roughness` | Metal (0.85 / 0.3) or matte (0 / 0.85) |
| `bump` | Surface texture: 0 is smooth, 1 is rough stone |
| `emission`, `glow` | How much the letters light themselves, and the halo around them |
| `light` | Strength of the lights. **Metal needs about 1.0.** Matte letters burn out at 1.0 and go murky at 0.25, so start at 0.5 |
| `key`, `rim` | Colour of the main light and of the edge light. Match `rim` to the album's accent colour |
| `darken` | Darkens the backgrounds. Try -0.15 if an image is too bright to read over |
| `gamma` | Goes next to `darken`. 1.1 to 1.2 lifts dark images so they still show on a phone |

**What the build does on its own:**
- The letters reflect the background image behind them, so they look like part of the scene.
- A glint travels across every line.
- Verses tilt up into place. Titles and choruses hit harder and appear larger.
- Each line gets a soft shadow and a glow.
- Long lines are broken at commas and pauses.

**Starting point for each album** (*Burn the Palace* and *Masks and Mirrors* are tested; adjust the others in preview):

| Album | Font | Look |
|-------|------|------|
| The Crucible of Choice | Anton or Oswald Bold | Dark steel, cold white key light |
| Love Is a Verb | Cormorant Garamond Bold | Old gold, warm candle light. Two clearly different colours for him and her |
| Burn the Palace | Cinzel ExtraBold | Gold with an ember-red rim (the tested look) |
| Masks and Mirrors | Cinzel ExtraBold | Porcelain silver for the rap, gold for the crowd (tested: copy the `style` from *Take the Mask Off*). Playfair Display's thin strokes turn into spikes in 3D |
| The Thing I Built | Cinzel ExtraBold | Bone white with a blood-red rim, `light` 0.5. Blackletter for the title on the cover only: it's too hard to read as lyrics |
| Questions Without Answers | Cinzel or Marcellus | Pale silver, cool blue rim, more glow |

Cinzel covers every character in the current lyrics, including ō. It has no `ǫ` or `ḥ`, so a Norse or Egyptian album may need another font.

### Duets: A Different Look for Each Singer
Add `singers` inside `style`. Each singer overrides any of the settings above, plus:

| Setting | What it does |
|---------|--------------|
| `font`, `color` | Their own typeface and one colour |
| `motion` | `rise` (tilts up), `slam` (hits hard) or `drift` (floats up like a breath) |
| `fade` | Frames to fade in and out, such as `[8, 16]` |
| `weight`, `leading`, `scale` | Thicker letters, row spacing, size |
| `shift` | Moves their lines, such as `[0.05, 0]` for slightly right |

**Check who really sings what.** Suno's `[Both]` and `[Dual Vocals]` often turn into taking turns. Put each singer's words in their own entry in `timing.json`, so a line on screen never mixes voices. For lines they really sing together, use the voice `both` and give it a third look under `singers`, as in *The Broken Crown*: silver letters with a gold edge, with `meet` and `split`. For *Where the Banners Fell*, pitch was the best clue: his voice sat around 90–140 Hz in the verses and hers around 235–265 Hz, though he climbs into her range when he belts.

### How Lines Come and Go
Add `effects` next to `backgrounds`, and the letters move one by one in 3D, each word arriving when it's sung. Without it, every line moves as one block.
```json
"effects": {
 "title":         {"in": "forge",  "out": "topple", "out_s": 1.8, "speed": 0.6, "scale": 1.3},
 "male":          {"in": "forge",  "out": "ash",    "out_s": 1.1},
 "male/chorus":   {"in": "strike", "scale": 1.12},
 "female":        {"in": "breath", "out": "mist",   "out_s": 1.2, "sway": 0.012},
 "female/chorus": {"in": "veil"},
 "13":            {"out": "topple", "out_s": 1.3}
}
```
The name says which lines it's for: a singer, a singer in one section, or one line by its `id`. Where several fit, the most exact one wins, so the list above gives line 13 its own ending and leaves the rest alone.

| Arriving (`in`) | Leaving (`out`) |
|-----------------|-----------------|
| `forge`: raised red-hot, then cools to metal | `ash`: crumbles and blows away |
| `strike`: hits hard from the front, with sparks | `topple`: the letters fall over like banners |
| `breath`: floats up out of nothing | `mist`: dissolves upwards |
| `veil`: turns into view like cloth | `sink`: the ground takes it |
| `meet`: letters close up from above and below | `ripple`: breaks up like a reflection in water |
| `gather`: ash blows in and settles into the letters | `split`: every letter cracks in two and the halves fall |
| `frost`: the letters freeze into shape, ice crystals first | `burn`: burns away from below, and the ash falls |
| | `snow`: breaks into snow that the wind carries off |
| | `leaves`: breaks into autumn leaves |
| | `wash`: runs down like paint in the rain |
| | `rust`: rust spreads over the letters and they flake away |
| | `slash`: a blade cuts through the line, and the halves slide off |
| | `echo`: repeats fainter and further away, like a call nobody answers |
| | `embers`: breaks into sparks that rise as from a campfire |
| | `worn`: wears off like an old inscription |
| | `seeds`: drifts off like dandelion seeds |

`out_s` is how long leaving takes, `speed` slows the arrival (0.6) or hurries it (1.5), and `sway` keeps the letters gently moving. Leaving is cut short when the next line comes quickly, so two lines never overlap. The build also raises `speed` by itself on such lines, so the last word can still be read. Words sung too close to the end of a line come a little early, together, so that the finished line stands still for a second before it goes. Change that time with `read` in `project.json`, for example `"read": 1.4`. To keep a very short line on screen longer, add `"hold": 0.7` (seconds) to it in `timing.json`. Time the transitions between the lines as well: full mist or a dark cloth under a pale line makes it unreadable.

These settings in `style`, or under one singer, belong to it: `hot` (the colour of a hot letter), `heat` (how strongly it glows), `glint` (the light that travels across), `lean` and `turn` (degrees the line tilts back and turns, so its depth shows). For a stronger 3D look, raise `extrude` to about 0.18. Two more go next to `backgrounds`: `row` is the most characters on one row (normally 36; 22 gives larger text in two rows), and `vignette` is how dark the corners are (`"PI/5"` normally, `"PI/7"` is lighter).

### Moving Shots
Give a background a `move` or `fx`, and `animate.py` turns the still into a moving shot. A small free model estimates how far away everything is, so near things move more than far things:
```json
{"file": "bg/08.jpeg", "start": 85.6, "fade": 0.5, "move": "push+left", "fx": {"fog": 0.7, "ash": 0.7}, "sky": 2, "cloth": [[0.0, 0.1, 0.3, 0.8]]}
```
- **`move`:** `push`, `pull`, `left`, `right`, `up`, `down` or `orbit`, or two together, such as `push+left`. `"amount": 2` doubles the distance.
- **`depth`:** how much more near things move than far things. 1 is normal, 0.2 is nearly flat. Lower it when something thin and tall, like a sword or a pole, bends during the move.
- **`roll`:** how many degrees the camera turns during the shot, such as 2 or -2.
- **`fx`:** `fog`, `ash`, `embers`, `rain`, `snow`, `dust`, `crows`, `flicker` (fire and candles), `wisps` (glowing blue motes), `aura` (pale glowing things pulse, good for spirits), `lightning`, `beams` (light falling in through bright windows), `gleam` (a glint wanders over gold), `leaves`, `smoke`, `coals` (dark rubble still glows) and `glitter` (snow and ice sparkle), each from 0 to 1. `"beams_to": [0.4, 1.2]` sets the point the beams lean towards.
- **`expose`:** how bright the picture is, `1` is normal. Use `0.6` to `0.8` on snow, fog and pale skies, or the lyrics get lost on them.
- **`smoke_from`:** where smoke rises, as `[x, y, size]` points. Put them a little below the rooftops: the smoke comes up from behind the skyline. It needs open sky that reaches the top of the picture.
- **`coals_in`:** areas that still glow, written like `cloth`. Keep them on rubble. On statues or people the red glow looks like blood.
- **`sky`:** how fast the clouds drift. 1 is calm, 3 is stormy.
- **`water`:** areas that move like water, written like `cloth`.
- **`cloth`:** areas that ripple like fabric, as `[left, top, right, bottom]` fractions of the picture.
- **`crop`:** use only part of the picture, as `[left, top, right, bottom]` fractions. `[0.2, 0.2, 0.9, 0.9]` gives a second, closer shot from the same image.

Change shots every 10–20 seconds, in the gaps between lines. Ask the image tool for clear layers and for **no** rain, snow, sparks or flying birds, because they'd hang frozen in the air.

### Transitions
Add `"transition": "burn", "fade": 1.8` to a background to choose how it arrives. `fade` is how long the change takes.

| Name | What happens | Good for |
|------|--------------|----------|
| `fade` | A plain crossfade | Anywhere |
| `mist` | Fog rolls through | Spirits, quiet sections |
| `burn` | A glowing edge eats the picture | War, fire |
| `depth` | The new place arrives from far to near | Verses |
| `banner` | Torn red cloth sweeps past | Into a chorus |
| `crows` | A flock hides the change | After a chorus, death |
| `lightning` | A soft flash | Storms, big hits |
| `ripple` | Like a disturbed reflection | Lakes |
| `rack` | Out of focus and back | Close-ups |
| `zoom` | A rush forward | Within a chorus |
| `crack` | A crack runs down the picture and the halves fall apart | Something broken, into a chorus |
| `shaft` | A beam of light sweeps across | Halls and churches, instrumental breaks |
| `shroud` | A dark cloth is drawn over | Endings |
| `ashes` | The picture turns to ash and the wind takes it | Ruins, loss, into a chorus |
| `sketch` | The new place is drawn in chalk on black, then fills in | Title, start of a verse, memories. Needs at least 1.5 seconds |
| `frost` | Ice grows over the lens, then melts off the next place | Winter, loneliness. At least 1.4 seconds |
| `whiteout` | A gust of snow swallows everything | Winter, a hard turn in the story |
| `leaves` | A gust of autumn leaves blows across | Autumn, walking, time passing |
| `wash` | Rain runs down the lens and washes the next picture in | Rain, mud, giving up. At least 0.9 seconds |
| `gate` | An iron gate slams down, and lifts on the next place | Prisons, tyrants, into a chorus. At least 1.3 seconds |
| `charge` | A wall of dust and flung earth rolls past | Battle, into a chorus. At least 1 second |
| `wheel` | The picture breaks into rings that turn against each other and lock into the next place | Time, fate, anything that repeats. At least 1.1 seconds |
| `snuff` | The light goes out like a candle, with a thread of smoke, and the next place lights up | Churches, silence, loss. At least 1.5 seconds. The middle is dark, so put it between lines |
| `flames` | Fire climbs up past the lens | Campfires, war, into a chorus. At least 1 second |
| `strings` | The picture trembles like the strings of a harp, and the next one opens between them | Music, memory. At least 1 second |
| `shade` | The shadow of a cloud passes over | Open land, calm songs. At least 0.9 seconds |

For the best result, give every background except the first a transition and a `move` or `fx`.

## When Something Goes Wrong
| Problem | Fix |
|---------|-----|
| All lines drift further out of time | `song.wav` isn't the same version that was aligned. Replace it, delete `timing.json` and align again |
| `exists (it may hold your edits)` | A safety stop, so corrections aren't lost. Delete the named file only if you want to start over |
| `skipped (no time on screen)` | Two lines start at almost the same moment. Fix their times, or merge them into one entry |
| Text is hard to read | In this order: a calmer image, `darken` -0.15, a darker `side`, a higher `emission` |
| Empty boxes instead of letters | The font lacks that character. Use another font |
| The build can't find Blender | Blender was updated. Change the `BLENDER` path at the top of `build.py` |
| You change `render_text.py` or `animate.py` and nothing happens | The cache doesn't notice changes in these two. Delete `cache/` |
| You write your own Blender script and the images vanish | Blender saves relative paths to the root of the drive (`C:\frames`). Always use full paths |

## Later Improvements
Not built or tested. Add them once the first video works:
- **Beat effects:** a small flash or push on the drum hits in choruses.
- **Vertical clips:** a 1080×1920 version of each chorus for Shorts, Reels and TikTok.

---

## Appendix: The Scripts
Tested as printed here. Extract them with the command in **One-Time Setup**.

### `scripts/parse_lyrics.py`

````python
"""Track .md (or plain lyrics .txt) -> lyrics.json.   python scripts/parse_lyrics.py <track> <project folder>"""
import json, pathlib, re, sys

TAG = re.compile(r"\[([^\]]+)\]")
SECTION = re.compile(r"^(intro|verse|pre-?chorus|chorus|final chorus|bridge|outro|hook|interlude|refrain)\b", re.I)

def voice_of(tag, current):
    t = tag.lower()
    if re.search(r"\b(both|duet|dual)\b", t): return "both"
    if "female" in t: return "female"
    if re.search(r"\bmale\b", t): return "male"
    if re.search(r"\b(choir|crowd|gang|chant)\b", t): return "choir"
    return current                                  # sound effects don't change the singer

def parse(path):
    text = pathlib.Path(path).read_text(encoding="utf-8-sig")
    block = re.search(r"^## 3\..*?^```[^\n]*\n(.*?)^```", text, re.S | re.M)
    if block: text = block.group(1)
    else:                                           # no such block: everything from the first tag to the first --- line
        text = text.replace("\\[", "[").replace("\\]", "]"); text = re.split(r"^---", text[max(text.find("["), 0):], flags=re.M)[0]
        if "[" not in text: sys.exit(f"No lyrics found in {path}")
    section, voice, cards = "", "lead", []
    for raw in text.splitlines():
        parts, pos = [], 0
        def add(text):
            if text.strip(): parts.append({"voice": voice, "text": text.strip()})
        for tag in TAG.finditer(raw):
            add(raw[pos:tag.start()]); pos = tag.end()
            if SECTION.match(tag[1]): section, voice = re.split(r":| [–—-] ", tag[1])[0].strip().lower(), voice_of(tag[1], "lead")
            else: voice = voice_of(tag[1], voice)
        add(raw[pos:])
        if parts:
            cards.append({"id": len(cards) + 1, "section": section, "parts": parts,
                          "sung": " ".join(p["text"] for p in parts)})
    return cards

if __name__ == "__main__":
    cards = parse(sys.argv[1]); out = pathlib.Path(sys.argv[2], "lyrics.json")
    if out.exists(): sys.exit(f"{out} exists (it may hold your edits). Delete it to parse again.")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(cards)} lines -> {out}")
````

### `scripts/align.py`

````python
"""lyrics.json + audio -> timing.json.   python scripts/align.py <project folder> [model]"""
import json, pathlib, sys
import stable_whisper

proj = pathlib.Path(sys.argv[1]); model = sys.argv[2] if len(sys.argv) > 2 else "medium.en"
out = proj / "timing.json"
if out.exists(): sys.exit(f"{out} exists (it may hold your corrections). Delete it to align again.")
cards = json.loads((proj / "lyrics.json").read_text(encoding="utf-8"))
audio = proj / "vocals.wav"                         # a vocals-only stem is far easier to align
if not audio.exists(): audio = proj / "song.wav"
res = stable_whisper.load_model(model, device="cpu").align(
    str(audio), "\n".join(c["sung"] for c in cards), language="en", original_split=True)
if len(res.segments) != len(cards): sys.exit(f"{len(res.segments)} segments for {len(cards)} lines")
for c, s in zip(cards, res.segments):
    p = sum(w.probability for w in s.words) / len(s.words)
    c.update(start=round(s.start, 2), end=round(s.end, 2), p=round(p, 2))
    flag = "  <-- CHECK" if p < .5 or s.end - s.start < .4 else ""
    print(f"#{c['id']:<3} {s.start:7.2f} {s.end:7.2f}  p={p:.2f}  {c['sung']}{flag}")
out.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
````

### `scripts/proof.py`

````python
"""timing.json -> proof.mp4, a plain numbered video for checking timing and singers.   python scripts/proof.py <project folder>
Optional per line in timing.json: "check": "who" shows a red note, for lines you aren't sure about."""
import json, pathlib, subprocess, sys

proj = pathlib.Path(sys.argv[1])
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BorderStyle, Outline, Alignment, MarginL, MarginR
Style: D,Arial,44,&H00FFFFFF,&H00000000,1,2,5,40,40
[Events]
Format: Layer, Start, End, Style, Text
"""
#          label  colour (BGR)  row
LOOK = {"male": ("HIM", "50B4FF", 270), "female": ("HER", "FFC890", 400), "both": ("BOTH", "90FF90", 335), "choir": ("CHOIR", "60E0FF", 335),
        "lead": ("HIM", "50B4FF", 270), "crowd": ("CROWD", "FFC890", 400), "judge": ("JUDGE", "90FF90", 400), "robot": ("MACHINE VOICE", "FF90D0", 400)}
cards = json.loads((proj / "timing.json").read_text(encoding="utf-8")); ev = []
def put(a, b, x, y, size, color, text): ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},D,{{\\pos({x},{y})\\fs{size}\\c&H{color}&}}{text}")
for i, c in enumerate(cards):
    a, b = c["start"], c["end"]; label, color, y = LOOK.get(c["parts"][0]["voice"], ("", "FFFFFF", 335))
    text = " ".join(f"{{\\c&H{LOOK.get(p['voice'], ('', 'FFFFFF'))[1]}&}}{p['text']}" for p in c["parts"]).replace("\n", " ")
    put(a, b, 640, y, 44 if len(c["sung"]) < 46 else 36, color, text)
    put(a, b, 640, y - 48, 24, color, f"#{c['id']}  {label}  ({c['section']})")
    if c.get("check"): put(a, b, 640, 490, 28, "5050FF", f"?  not sure: {c['check']}")
    if i + 1 < len(cards):
        n = cards[i + 1]; l, k, _ = LOOK.get(n["parts"][0]["voice"], ("", "FFFFFF", 0)); put(a, n["start"], 640, 610, 26, k, f"{{\\alpha&H70&}}next:  #{n['id']}  {l}  {n['sung']}")
if cards: n = cards[0]; l, k, _ = LOOK.get(n["parts"][0]["voice"], ("", "FFFFFF", 0)); put(0, n["start"], 640, 610, 26, k, f"{{\\alpha&H70&}}next:  #{n['id']}  {l}  {n['sung']}")
(proj / "proof.ass").write_text(head + "\n".join(ev), encoding="utf-8")
clock = r"drawtext=fontfile='C\:/Windows/Fonts/consola.ttf':text='%{pts\:hms}':x=20:y=20:fontsize=28:fontcolor=yellow"
name = r"drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='" + proj.resolve().name.replace("'", "") + r"':x=w-tw-20:y=22:fontsize=22:fontcolor=gray"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=0x202020:s=1280x720:r=24", "-i", "song.wav",
                "-vf", f"ass=proof.ass,{clock},{name}", "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "proof.mp4"], cwd=proj, check=True)
print(proj / "proof.mp4")
````

### `scripts/build.py`

````python
"""timing.json + project.json -> the finished video.
python scripts/build.py <project folder>                      full video
python scripts/build.py <project folder> --preview 60 80      seconds 60-80 at half size"""
import argparse, concurrent.futures, hashlib, itertools, json, os, pathlib, shutil, subprocess
import cv2, numpy as np
from PIL import Image

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
FPS, LEAD, TAIL, FADE, XFADE = 24, .15, .6, 4, 1.5    # LEAD: text appears this early. TAIL: and stays this long after.
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--preview", nargs=2, type=float)
args = ap.parse_args()
VIDEO = pathlib.Path(__file__).resolve().parents[1]; proj = pathlib.Path(args.project).resolve()
W, H = (960, 540) if args.preview else (1920, 1080)
conf = json.loads((proj / "project.json").read_text(encoding="utf-8")); style = conf["style"]
style["font"] = str(VIDEO / "fonts" / style["font"])
cards = json.loads((proj / "timing.json").read_text(encoding="utf-8"))
song = proj / "song.wav"; (proj / "out").mkdir(exist_ok=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(song)]))
total = round(dur * FPS)
bgs = conf["backgrounds"]

# 1. Captions for YouTube
def ts(t): ms = round(t * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
(proj / "out/captions.srt").write_text("\n".join(
    f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{' '.join(p['text'] for p in c['parts']).replace(chr(10), ' ')}\n" for i, c in enumerate(cards, 1)), encoding="utf-8")

# 2. Cards: when each one is on screen, and how it moves
if conf.get("title"): cards.append({"section": "title", "parts": [{"voice": "both", "text": conf["title"]["text"]}], **conf["title"]})
cards.sort(key=lambda c: c["start"])
WEAK = set("a an the and but or of in on at to for from with my your his her i i'm it's that who".split())     # bad words to end a row on
ROW = conf.get("row", 36)                              # longest line that stays on one row
def wrap(parts):                                      # balanced rows, breaking at punctuation when it can
    out = []
    for p in parts:
        if "\n" in p["text"]: out += [{"voice": p["voice"], "text": l.strip()} for l in p["text"].split("\n")]; continue     # broken by hand
        words = p["text"].rstrip(",;").split(); n = len(p["text"]); rows = min(2 if ROW < n <= 76 else -(-n // 36), len(words)); best = None
        for cuts in itertools.combinations(range(1, len(words)), rows - 1):
            edges = [0, *cuts, len(words)]; lines = [" ".join(words[a:b]) for a, b in zip(edges, edges[1:])]
            cost = max(map(len, lines)) - sum(8 for l in lines[:-1] if l[-1] in ",.;:?!") + sum(8 for l in lines[:-1] if l.split()[-1].lower() in WEAK)
            if best is None or cost < best[0]: best = (cost, lines)
        out += [{"voice": p["voice"], "text": l} for l in best[1]]
    return out
COMES = {"breath": (1.15, .56), "veil": (.85, .42), "forge": (.4, .2), "meet": (.35, .2), "frost": (1.2, .42), "gather": (1.2, .35)}   # seconds until a letter can be read, and how far the letters of the last word are spread out
def in_time(fx, last, leaves, out_s):                 # a short line comes in faster, so that its last word can be read before the first one goes
    if fx["in"] not in COMES: return fx
    k = fx.get("speed", 1); arrive, spread = COMES[fx["in"]]; need = (arrive * .75 + spread * .9) / max(leaves + out_s * .2 - .15 - last, .01)
    return {**fx, "speed": round(min(max(need, k), 3), 2)} if need > k else fx
READ = conf.get("read", 1.0)                          # seconds the finished line stands still before it leaves
def lands(fx): a, b = COMES.get(fx["in"], (.2, .2)); k = fx.get("speed", 1); return a * .75 / k + b * .9 / max(k, 1)   # from the start of the last word until it can be read
def together(at, leaves, fx):                         # words sung too close to the end come a little early, as one phrase, instead of flashing up and going
    if fx["in"] in COMES and at[-1] + lands(fx) + READ > leaves: fx = {**fx, "speed": max(fx.get("speed", 1), 1.7)}
    by = max(leaves - READ - lands(fx), at[0] + .05); late = [i for i, x in enumerate(at) if x > by]; step = .06
    for j, i in enumerate(late): at = at[:i] + [min(at[i], max(by - step * (len(late) - 1 - j), (at[i - 1] + step) if i else at[0]))] + at[i + 1:]
    if fx["in"] in COMES and leaves - at[-1] - lands(fx) < .8: fx = {**fx, "speed": max(fx["speed"], 2.6)}      # a very short line: be quick about it
    return at, fx
fx_for = conf.get("effects", {})                      # how lines come and go: by singer, "singer/section", or line number (the last one wins)
def effect(c):
    v = "title" if c["section"] == "title" else c["parts"][0]["voice"]; e = {}
    for k in (v, f"{v}/{c['section'].split()[0]}", f"{v}/{c['section']}", str(c.get("id"))): e |= fx_for.get(k, {})
    return e if e.get("in") else None
for i, c in enumerate(cards):                         # two or three words with the next line right behind them: start a little early, if it's quiet before them
    n = len(c.get("words") or []); room = c["start"] - (cards[i - 1]["end"] if i else 0) - .8; until = (cards[i + 1]["start"] if i + 1 < len(cards) else dur) - c["start"]
    if 0 < n < 4 and effect(c) and until < 1.9 and room > 0: d = min(room, 1.9 - until, .4); cards[i] = {**c, "start": c["start"] - d, "words": [x - d for x in c["words"]]}
jobs, place = [], []
for i, c in enumerate(cards):
    nxt = cards[i + 1]["start"] if i + 1 < len(cards) else dur
    f0 = max(round((c["start"] - LEAD) * FPS), 0)
    f1 = min(round((c["end"] + c.get("hold", TAIL)) * FPS), round((nxt - LEAD) * FPS), total)
    fx = effect(c)
    if fx:                                            # letters come and go one by one: leave time for it, but clear the screen before the next line
        gap = nxt - c["end"]; out_s = min(fx.get("out_s", 1.0), max(gap + .30, .45)); out_s = min(out_s, max(nxt - .12 - (c.get("words") or [0])[-1] - .55, .35)) if c.get("words") else out_s; rest = max(.35, min((c.get("words") or [0])[-1] + lands(fx) + READ - c["end"], 1.5)); f1 = min(round((min(c["end"] + c.get("hold", rest), nxt - .12 - out_s) + out_s) * FPS), round((nxt - .06) * FPS), total)
        f1 = max(f1, min(round((c["end"] + .1) * FPS), round((nxt - .04) * FPS)))
    if f1 - f0 < 2: print(f"skipped (no time on screen): {c['parts']}"); continue
    if args.preview and not (f1 / FPS > args.preview[0] and f0 / FPS < args.preview[1]): continue
    big = c["section"] in ("title", "chorus", "final chorus", "hook", "refrain")
    b = [b for b in bgs if b["start"] <= max(c["start"], bgs[0]["start"])][-1]
    card = {"parts": wrap(c["parts"]), "frames": f1 - f0, "motion": "slam" if big else "rise", "scale": 1.25 if big else 1,
            "background": str(proj / b["file"]), "area": {"x": .5, "y": .5, "width": .86, **b.get("text", {})}}
    own = style.get("singers", {}).get(c["parts"][0]["voice"]) if len({p["voice"] for p in c["parts"]}) == 1 and c["section"] != "title" else None
    fade = [FADE, FADE]
    if own:                                           # this singer has a look of their own
        look = {**style, **own}; look.pop("singers"); look["font"] = str(VIDEO / "fonts" / pathlib.Path(look["font"]).name)
        dx, dy = own.get("shift", [0, 0]); card["area"]["x"] += dx; card["area"]["y"] += dy; fade = own.get("fade", fade)
        card |= {"look": look, "motion": own.get("motion", card["motion"]), "scale": own.get("scale", card["scale"])}
    if fx:
        n = len(" ".join(p["text"] for p in c["parts"]).split()); at = c.get("words") or [c["start"] + (c["end"] - c["start"]) * .8 * k / n for k in range(n)]
        at, fx = together(list(at), f1 / FPS - out_s, fx); fx = in_time(fx, at[-1], f1 / FPS - out_s, out_s)
        card |= {"letters": {**fx, "out_s": round(out_s, 3)}, "words": [round(max(x - f0 / FPS - .06, 0), 3) for x in at]}
        if "scale" in fx: card["scale"] = fx["scale"]
    key = hashlib.sha1(json.dumps([card, style, FPS, W]).encode()).hexdigest()[:16]
    card["out"] = (proj / "cache" / key).as_posix(); jobs.append(card); place.append((f0, f1 - f0, card["out"], fade, card))

# 3. Blender renders whatever isn't in the cache yet
def blender(k):                                       # several at once: each takes every third card
    part = jobs[k::WORKERS]
    if not part: return
    job = proj / f"job{k}.json"; job.write_text(json.dumps({"fps": FPS, "size": [W, H], "style": style, "cards": part}), encoding="utf-8")
    run = subprocess.Popen([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(VIDEO / "scripts/render_text.py"), "--", str(job)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace"); tail = []
    for line in run.stdout:
        tail = (tail + [line])[-15:]
        if line.startswith("RENDERED"): print(line.strip(), flush=True)
    if run.wait(): raise SystemExit("".join(tail))
    job.unlink()
WORKERS = 3
with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool: list(pool.map(blender, range(WORKERS)))

# 4. One PNG per video frame: hard links to the cache where nothing changes, so they take little extra space
tl = proj / "timeline"; shutil.rmtree(tl, ignore_errors=True); tl.mkdir()
blank = proj / "cache" / f"blank{W}.png"; blank.parent.mkdir(exist_ok=True); Image.new("RGBA", (W, H)).save(blank)
used = set(); import text_fx
def finish(job):                                      # sparks, ash and mist, kept in memory only for the frames that have them
    i, (f0, n, out, _, card) = job; return [(f0 + k, x if isinstance(x, pathlib.Path) else cv2.imencode(".png", (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])[1]) for k, x in text_fx.process(card, FPS, W, H, i + 1)]
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    for frames in pool.map(finish, [(i, p) for i, p in enumerate(place) if "letters" in p[4]]):
        for f, x in frames:
            if f >= total: continue
            dst = tl / f"{f:05d}.png"
            if f in used:                             # the last of one line is still in the air when the next begins
                top = text_fx.read(x) if isinstance(x, pathlib.Path) else cv2.imdecode(x, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
                im = text_fx.over(text_fx.read(dst), top); dst.unlink(); text_fx.write(dst, im)
            elif isinstance(x, pathlib.Path): os.link(x, dst)
            else: dst.write_bytes(x.tobytes())
            used.add(f)
for f0, n, out, (fin, fout), card in place:
    if "letters" in card: continue
    for k in range(n):
        src, dst = f"{out}/{k:04d}.png", tl / f"{f0 + k:05d}.png"
        alpha = min((k + 1) / fin, (n - k) / fout, 1); used.add(f0 + k)
        if alpha < 1:
            im = Image.open(src); im.putalpha(im.getchannel("A").point(lambda v: round(v * alpha))); im.save(dst, compress_level=1)
        else: os.link(src, dst)
for f in set(range(total)) - used: shutil.copy(blank, tl / f"{f:05d}.png")     # copies: Windows allows 1023 links per file

# 5. Backgrounds move and crossfade; shadow + glow + text go on top; audio underneath
t0, t1 = args.preview or (0, dur)                     # a preview only builds the shots it shows
shots = []
for i, b in enumerate(bgs):
    start = b["start"] if i else 0; end = bgs[i + 1]["start"] + bgs[i + 1].get("fade", XFADE) if i + 1 < len(bgs) else dur + .5
    if end > t0 and start < t1: shots.append((i, b, start, round((end - start) * FPS)))
def clip(shot):                                       # shots with a "move" or "fx" go through animate.py, once
    i, b, start, n = shot
    if not ("move" in b or "fx" in b): return None
    import animate
    spec = {k: b[k] for k in ("move", "amount", "depth", "roll", "fx", "sky", "water", "crop", "cloth", "fog_color", "beams_to", "smoke_from", "coals_in", "expose") if k in b}; img = proj / b["file"]
    out = proj / "cache" / f"shot_{hashlib.sha1(json.dumps([spec, n, FPS, W, i]).encode() + img.read_bytes()).hexdigest()[:16]}.mp4"
    if not out.exists(): part = out.with_suffix(".part.mp4"); animate.animate(img, part, n, FPS, W, H, spec, seed=i + 1); os.replace(part, out); print(f"animated shot {i + 1} ({b['file']})", flush=True)
    return out
if any("move" in b or "fx" in b for _, b, *_ in shots):
    import animate
    for _, b, *_ in shots: animate.depth_of(proj / b["file"])
with concurrent.futures.ThreadPoolExecutor(3) as pool: clips = list(pool.map(clip, shots))
inputs, chains, last = [], [], ""
def blend(j):                                         # the few frames where two shots meet, made in Python
    import transitions, animate
    (i, b, start, _), (ia, ba, sa, _) = shots[j], shots[j - 1]; name = b["transition"]; n = round(b.get("fade", XFADE) * FPS)
    out = proj / "cache" / f"cut_{hashlib.sha1(json.dumps([name, n, W, clips[j - 1].name, clips[j].name, round((start - sa) * FPS)]).encode() + pathlib.Path(transitions.__file__).read_bytes()).hexdigest()[:16]}.mp4"
    if out.exists(): return out
    def frames(clip, skip):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{skip / FPS:.4f}", "-i", str(clip), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); return x if len(x) == n else np.concatenate([x, np.repeat(x[-1:], n - len(x), 0)])
    A, B = frames(clips[j - 1], round((start - sa) * FPS)), frames(clips[j], 0); d = [cv2.resize(animate.depth_of(proj / s["file"]), (W, H)) for s in (ba, b)]
    tmp = out.with_suffix(".part.mp4"); ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for k in range(n):
        im = transitions.ALL[name](A[k].astype(np.float32) / 255, B[k].astype(np.float32) / 255, (k + .5) / n, k / FPS, dA=d[0], dB=d[1], seed=i + 1)
        ff.stdin.write((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit("ffmpeg failed while writing " + str(out))
    tmp.replace(out); return out
cuts = {}
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    cuts = dict(zip(js := [j for j in range(1, len(shots)) if shots[j][1].get("transition") and clips[j] and clips[j - 1]], pool.map(blend, js)))
if cuts and len(cuts) == len(shots) - 1:              # every change is a made one: simply play shot, change, shot, change
    parts, N = [], lambda j: round(shots[j][1].get("fade", XFADE) * FPS)
    for j, (i, b, start, n) in enumerate(shots):
        if j: parts.append((cuts[j], 0, N(j)))
        a = N(j) if j else 0; z = round((shots[j + 1][2] - start) * FPS) if j + 1 < len(shots) else n
        parts.append((clips[j], a, z))
    off = round((t0 - shots[0][2]) * FPS); last = "b0"
    for q, (f, a, z) in enumerate(parts): inputs += ["-i", str(f)]; chains.append(f"[{q}:v]trim=start_frame={a}:end_frame={z},setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS},setsar=1,format=yuv420p[p{q}]")
    chains.append("".join(f"[p{q}]" for q in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0,trim=start_frame={off},setpts=PTS-STARTPTS[b0]"); count = len(parts)
else: count = len(shots)
for j, ((i, b, start, n), c) in enumerate(zip(shots, clips) if count == len(shots) else []):
    inputs += ["-i", str(c or proj / b["file"])]
    z = f"1+0.08*on/{n}" if i % 2 == 0 else f"1.08-0.08*on/{n}"
    look = "" if c else (f"scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos,crop=3840:2160,"
                         f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},")
    chains.append(f"[{j}:v]{look}trim=start_frame={round(max(t0 - start, 0) * FPS)},setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS},setsar=1,format=yuv420p[b{j}]")
    if j: chains.append(f"[{last}][b{j}]xfade=transition=fade:duration={b.get('fade', XFADE)}:offset={max(start - t0, 0)}[x{j}]")
    last = f"x{j}" if j else "b0"
k = W / 1920; t = count
ends = (",fade=t=in:d=1" if t0 == 0 else "") + (f",fade=t=out:st={dur - t0 - 2}:d=2" if t1 >= dur else "")
chains += [f"[{last}]eq=brightness={conf.get('darken', -.06)}:gamma={conf.get('gamma', 1)},vignette={conf.get('vignette', 'PI/5')}[bg]",
           f"[{t}:v]format=rgba,split=3[t][s][g]",
           f"[s]colorchannelmixer=rr=0:gg=0:bb=0:aa={style.get('shadow', .85)},gblur=sigma={14 * k}[shadow]",
           f"[g]gblur=sigma={22 * k},colorchannelmixer=aa={style['glow']}[glow]",
           f"[bg][shadow]overlay[o1];[o1][glow]overlay[o2];[o2][t]overlay{ends},format=yuv420p[v]"]
final = proj / "out" / ("preview.mp4" if args.preview else f"{proj.name}.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-framerate", str(FPS), "-start_number", str(round(t0 * FPS)), "-i", str(tl / "%05d.png"),
                "-ss", str(t0), "-i", str(song), "-filter_complex", ";".join(chains), "-map", "[v]", "-map", f"{t + 1}:a", "-t", str(t1 - t0),
                "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(final)], check=True)
print(final)
````

### `scripts/render_text.py`

````python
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
````

### `scripts/text_fx.py`

````python
"""What the 3D letters leave in the air: sparks when a word lands, ash or mist when a line goes. build.py calls it.

in   forge, strike (sparks)   meet (warm and cold sparks)   breath, veil (drifting motes)   gather (ash blows in and settles into the letters)
     frost (the letters freeze into shape)
out  ash (crumbles in the wind), burn (burns away from below, and the ash falls), snow (falls apart into snowflakes),
     leaves (blows away as autumn leaves), wash (the rain washes the paint down), rust (rusts through and falls in flakes), slash (a blade cuts through the line and the halves slide off), embers (glows and rises as sparks from a campfire), echo (repeats fainter and further away), worn (worn off like an old inscription), seeds (drifts off like dandelion seeds), topple (dust), mist (dissolves upwards), ripple (like water), sink (dust), split (dust)"""
import json, math, pathlib
import cv2, numpy as np

def noise(h, w, seed, cell=90):
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for o in range(4):
        n = max(int(cell / 2 ** o), 3); out += cv2.resize(rng.random((h // n + 3, w // n + 3), np.float32), (w, h), interpolation=cv2.INTER_CUBIC) / 2 ** o
    return (out - out.min()) / (out.max() - out.min())

def read(path): return cv2.imread(str(path), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255       # BGRA
smooth = lambda a: (lambda x: x * x * (3 - 2 * x))(np.clip(a, 0, 1))

class Dots:
    """Small glowing or ashen particles, drawn as colour plus opacity."""
    def __init__(self): self.p = []
    def add(self, **k): self.p.append(k)
    def draw(self, t, H, W):
        s = W / 1920; sharp = np.zeros((H, W, 4), np.float32); soft = np.zeros((H, W, 4), np.float32); any_ = False
        for p in self.p:
            a = t - p["t"]
            if a < 0 or a > p["life"]: continue
            any_ = True; q = a / p["life"]; drag = (1 - math.exp(-p["drag"] * a)) / p["drag"]
            x = p["x"] + (p["vx"] * drag + p["wx"] * a + p["w"] * math.sin(a * p["f"] + p["ph"])) * s
            y = p["y"] + (p["vy"] * drag + p["g"] * a * a / 2 + p["w"] * .6 * math.cos(a * p["f"] * .8 + p["ph"])) * s
            if "ox" in p: e = (1 - q) ** 1.7; x = p["x"] + (p["ox"] * e + p["w"] * e * math.sin(a * p["f"] + p["ph"])) * s; y = p["y"] + (p["oy"] * e + p["w"] * e * math.cos(a * p["f"] + p["ph"])) * s     # on its way to a letter
            v = p["v"] * min(a / .06, 1) * (1 - q) ** p.get("fade", 1); dst = soft if p.get("soft") else sharp; R = max(p["r"] * s * (1 - .4 * q), .5); col = p["c"]
            if p.get("cool"): col = tuple(c * (1 - q) + k * q for c, k in zip(col, (.10, .11, .13)))
            if not (-20 < x < W + 20 and -20 < y < H + 20): continue
            if p.get("streak"):
                vx, vy = p["vx"] * math.exp(-p["drag"] * a), p["vy"] * math.exp(-p["drag"] * a) + p["g"] * a
                cv2.line(dst, (int(x * 16), int(y * 16)), (int((x - vx * .022 * s) * 16), int((y - vy * .022 * s) * 16)), (*col, v), max(round(R), 1), cv2.LINE_AA, 4)
            else: cv2.ellipse(dst, (int(x * 16), int(y * 16)), (int(R * 16), int(max(R * p.get("flat", 1), .5) * 16)), math.degrees(p["ph"] + a * 2), 0, 360, (*col, v), -1, cv2.LINE_AA, 4)
        if not any_: return None
        soft = cv2.GaussianBlur(soft, (0, 0), 3 * s); return over(soft, sharp)

def over(a, b):
    """b on top of a; straight alpha"""
    A, B = a[..., 3:], b[..., 3:]; o = B + A * (1 - B); return np.dstack([(b[..., :3] * B + a[..., :3] * A * (1 - B)) / np.maximum(o, 1e-4), o])

def process(card, fps, W, H, seed):
    """Yields (frame offset, image or path) for the line itself and for what is still in the air after it."""
    src = pathlib.Path(card["out"]); n = card["frames"]; L = card["letters"]; boxes = json.loads((src / "words.json").read_text()); rng = np.random.default_rng(seed); s = W / 1920
    total = n / fps; o0 = total - L["out_s"]; dots = Dots(); warm, cold = [(.10, .42, 1.0), (.18, .60, 1.0), (.06, .28, .95)], [(1.0, .86, .66), (1.0, .78, .50), (1.0, .95, .86)]
    for x0, y0, x1, y1, t in boxes:
        wide = (x1 - x0) / s
        if L["in"] in ("strike", "forge", "meet"):
            hit = L["in"] != "forge"; hue = warm + cold if L["in"] == "meet" else warm
            for _ in range(int((10 + wide / 9) * (1 if hit else .55))):
                a = rng.uniform(-math.pi, 0); v = rng.uniform(120, 620 if hit else 260)
                dots.add(t=t + (.1 if hit else rng.uniform(.0, .5)), life=rng.uniform(.3, 1.0), x=rng.uniform(x0, x1), y=y1 - rng.uniform(0, .25) * (y1 - y0), vx=math.cos(a) * v, vy=math.sin(a) * v, drag=2.6, g=520 if hit else 60, wx=25,
                         w=4, f=5, ph=rng.uniform(0, 6), r=rng.uniform(.8, 2.0), v=rng.uniform(.6, 1), c=hue[rng.integers(len(hue))], streak=hit)
        elif L["in"] in ("breath", "veil"):
            for _ in range(int(5 + wide / 26)):
                dots.add(t=t + rng.uniform(-.1, .9), life=rng.uniform(1.0, 2.4), x=rng.uniform(x0, x1), y=rng.uniform(y0, y1 + 20 * s), vx=0, vy=rng.uniform(-40, -8), drag=.5, g=0, wx=rng.uniform(-6, 14), w=rng.uniform(4, 16), f=rng.uniform(.8, 2), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.2), v=rng.uniform(.3, .85), c=cold[rng.integers(3)], soft=rng.random() < .5)
    X0, Y0, X1, Y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    last = read(src / f"{max(round(o0 * fps) - 1, 0):04d}.png"); ys, xs = np.nonzero(last[::3, ::3, 3] > .5); ys, xs = ys * 3, xs * 3
    N = noise(H, W, seed, 70); gx = np.clip((np.arange(W, dtype=np.float32) - X0) / max(X1 - X0, 1), 0, 1)[None]
    come = None
    if L["in"] in ("gather", "frost"):                                     # when each point of each letter is there
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); best = np.full((H, W), 1e9, np.float32); come = np.zeros((H, W), np.float32); cool = L["in"] == "frost"; slow = (.6 if cool else .42) / L.get("speed", 1); pale = cool or card["parts"][0]["voice"] == "female"
        for x0, y0, x1, y1, t in boxes:
            far = np.maximum(np.maximum(x0 - xx, xx - x1), 0) + 2 * np.maximum(np.maximum(y0 - yy, yy - y1), 0); near = far < best; best[near] = far[near]; come[near] = (t - .06 + slow * (.55 * np.clip((xx - x0) / max(x1 - x0, 1), 0, 1) + (.25 * noise(H, W, seed + 4, 46) + .55 * np.abs(noise(H, W, seed + 6, 22) * 2 - 1) if cool else .45 * noise(H, W, seed + 4, 46) + .35 * noise(H, W, seed + 6, 9))))[near]
        settled = float(max(b[4] for b in boxes)) + slow * 1.3 + .15
        for i in rng.integers(0, len(xs), min(260, len(xs))) if len(xs) and cool else []:       # ice glints where it freezes
            x, y = float(xs[i]), float(ys[i]); dots.add(t=float(come[ys[i], xs[i]]) + rng.uniform(0, .5), life=rng.uniform(.25, .9), x=x, y=y, vx=0, vy=0, drag=1, g=0, wx=0, w=0, f=1, ph=rng.uniform(0, 6), r=rng.uniform(1, 2.6), v=rng.uniform(.6, 1), c=cold[2], soft=rng.random() < .3)
        for i in rng.integers(0, len(xs), min(1500, len(xs))) if len(xs) and not cool else []:
            x, y = float(xs[i]), float(ys[i]); at = float(come[ys[i], xs[i]]) + .03; life = rng.uniform(.45, 1.2); hot = rng.random() < .25; g = rng.uniform(.55, .9) if rng.random() < .55 else rng.uniform(.06, .22)
            dots.add(t=at - life, life=life, x=x, y=y, vx=0, vy=0, wx=0, g=0, drag=1, ox=-rng.uniform(60, 420), oy=-rng.uniform(-60, 260), w=rng.uniform(10, 46), f=rng.uniform(2, 6), ph=rng.uniform(0, 6), r=rng.uniform(1.4, 4.8), flat=rng.uniform(.35, .9), v=rng.uniform(.6, 1), fade=.15,
                     c=(cold if pale else warm)[rng.integers(3)] if hot else (g * 1.12, g * 1.04, g * .94) if pale else (g * .94, g * .97, g), soft=rng.random() < .15)
    if L["out"] == "burn":                                                 # every row from its own foot up, so the words sung last aren't the first to go
        rows = []
        for a, b in sorted((b[1], b[3]) for b in boxes):
            if rows and a < (rows[-1][0] + rows[-1][1]) / 2: rows[-1][1] = max(rows[-1][1], b)
            else: rows.append([a, b])
        yy = np.arange(H, dtype=np.float32); gy = np.zeros(H, np.float32); best = np.full(H, 1e9, np.float32)
        for a, b in rows: off = np.abs(yy - (a + b) / 2); m = off < best; best[m] = off[m]; gy[m] = np.clip((b - yy[m]) / max(b - a, 1), 0, 1)
        gy = gy[:, None]; when = (.62 * gy + .26 * N + .12 * noise(H, W, seed + 6, 9)) * .82       # from the bottom up
    if L["out"] == "snow": when = (.25 * gx + .40 * N + .35 * noise(H, W, seed + 6, 9)) * .82
    if L["out"] in ("wash", "rust", "slash", "embers", "echo", "worn", "seeds"):                                    # in reading order: the word sung last is the last to go
        tops = []
        for a, b in sorted((b[1], b[3]) for b in boxes):
            if tops and a < sum(tops[-1]) / 2: tops[-1] = (tops[-1][0], max(tops[-1][1], b))
            else: tops.append((a, b))
        line = np.abs(np.arange(H)[:, None] - np.array([[(a + b) / 2 for a, b in tops]])).argmin(1) / max(len(tops) - 1, 1); read_at = (.42 * line[:, None] + (.58 if len(tops) > 1 else 1) * gx).astype(np.float32)
    if L["out"] == "slash":                                                # one stroke through every row, from its first word to its last
        cuts = [((a + b) / 2, (b - a) * .30 * (-1 if i % 2 else 1), .22 * i / max(len(tops) - 1, 1)) for i, (a, b) in enumerate(tops)]; STROKE = .34
        for yc, rise, start in cuts:
            for _ in range(130):
                f = rng.random(); x = X0 + f * (X1 - X0); y = yc + rise * (.5 - f) * 2; a = rng.uniform(-2.4, .5); v0 = rng.uniform(80, 620); dots.add(t=o0 + (start + STROKE * f) * L["out_s"] + rng.uniform(0, .03), life=rng.uniform(.15, .6), x=x, y=y, vx=math.cos(a) * v0 + 160, vy=math.sin(a) * v0, drag=2.2, g=520, wx=0, w=0, f=1, ph=0, r=rng.uniform(.8, 2.6), v=rng.uniform(.7, 1), c=warm[rng.integers(3)], cool=True, soft=rng.random() < .1)
    if L["out"] == "wash":
        c = np.random.default_rng(seed + 9); col = [cv2.resize(c.random((1, n), np.float32), (W, 1), interpolation=cv2.INTER_CUBIC)[0] for n in (14, 80, 320)]; col = .4 * col[0] + .35 * col[1] + .25 * col[2]; col = np.clip((col - col.min()) / (col.max() - col.min()), 0, 1)[None]
        when = (.72 * read_at + .28 * col) * .62; heads = sorted({round(b[1]) for b in boxes}); rowtop = np.zeros(H, np.float32); rowend = np.zeros(H, np.float32); rows = []
        for a, b in sorted((b[1], b[3]) for b in boxes):
            if rows and a < (rows[-1][0] + rows[-1][1]) / 2: rows[-1] = [min(rows[-1][0], a), max(rows[-1][1], b)]
            else: rows.append([a, b])
    if L["out"] == "rust": when = (.60 * read_at + .22 * N + .18 * noise(H, W, seed + 6, 14)) * .82; spot = noise(H, W, seed + 8, 34)
    if L["out"] in ("embers", "seeds"): when = (.52 * read_at + .30 * N + .18 * noise(H, W, seed + 6, 9)) * .82
    if L["out"] == "worn": when = (.46 * read_at + .26 * N + .28 * noise(H, W, seed + 6, 12)) * .72
    if L["out"] in ("ash", "leaves"): when = (.5 * gx + .5 * N) * .82                  # the wind takes it from left to right
    elif L["out"] == "mist": when = (.35 * (1 - gx) + .65 * N) * .6
    if len(xs) and L["out"] in ("ash", "burn", "snow", "leaves", "wash", "rust", "topple", "sink", "split", "mist", "embers", "worn", "seeds"):
        many = {"embers": 1100, "worn": 200, "seeds": 420, "wash": 420, "rust": 620, "ash": 900, "burn": 800, "snow": 900, "leaves": 300, "topple": 260, "sink": 320, "split": 300, "mist": 240}[L["out"]]; pick = rng.integers(0, len(xs), int(min(many, len(xs)) * min(1, .35 + wide_of(X0, X1, s))))
        for i in pick:
            x, y = float(xs[i]), float(ys[i])
            if L["out"] == "ash":
                hot = rng.random() < .22
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(.6, 1.7), x=x, y=y, vx=rng.uniform(0, 60), vy=rng.uniform(-50, 20), drag=1.5, g=rng.uniform(-30, 45), wx=rng.uniform(60, 230), w=rng.uniform(3, 14), f=rng.uniform(2, 5), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.4) * (.7 if hot else 1), flat=rng.uniform(.3, .9), v=rng.uniform(.5, .95), c=warm[rng.integers(3)] if hot else tuple(rng.uniform(.25, .5) * np.array([.92, .97, 1.05])), cool=hot, soft=rng.random() < .12)
            elif L["out"] == "embers":
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .10), life=rng.uniform(.7, 2.3), x=x, y=y, vx=rng.uniform(-30, 30), vy=rng.uniform(-90, -10), drag=1.0, g=rng.uniform(-150, -20), wx=rng.uniform(-12, 34), w=rng.uniform(4, 22), f=rng.uniform(1.5, 4.5), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.2), v=rng.uniform(.6, 1), c=warm[rng.integers(3)], soft=rng.random() < .16)
            elif L["out"] == "seeds":
                g = rng.uniform(.7, 1); big = rng.random() < .55; k = dict(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .10), life=rng.uniform(1.2, 2.8), x=x, y=y, vx=rng.uniform(0, 50), vy=rng.uniform(-50, 0), drag=1.0, g=rng.uniform(-34, 14), wx=rng.uniform(40, 190), w=rng.uniform(8, 26), f=rng.uniform(.8, 2.4), ph=rng.uniform(0, 6))
                if big: dots.add(**k, r=rng.uniform(3.5, 7.5), v=.42, c=(g, g, g * .96), soft=True)
                dots.add(**k, r=rng.uniform(1.0, 2.2), v=.9, c=(g, g, g * .97))
            elif L["out"] == "worn":
                g = rng.uniform(.45, .85); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .10), life=rng.uniform(.7, 1.7), x=x, y=y, vx=rng.uniform(-8, 8), vy=rng.uniform(0, 14), drag=.6, g=rng.uniform(16, 60), wx=rng.uniform(-4, 8), w=rng.uniform(2, 6), f=rng.uniform(1, 2.5), ph=rng.uniform(0, 6),
                         r=rng.uniform(.8, 2.0), v=rng.uniform(.3, .7), c=(g, g * .99, g * .97), soft=rng.random() < .35)
            elif L["out"] == "snow":
                g = rng.uniform(.6, 1); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(1.0, 2.6), x=x, y=y, vx=rng.uniform(-20, 30), vy=rng.uniform(-30, 20), drag=1.0, g=rng.uniform(8, 46), wx=rng.uniform(4, 46), w=rng.uniform(6, 20), f=rng.uniform(1, 2.6), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.6), v=rng.uniform(.55, 1), c=(g, g * .96, g * .90), soft=rng.random() < .25)
            elif L["out"] == "leaves":
                k = rng.uniform(.5, 1.15); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(.9, 2.2), x=x, y=y, vx=rng.uniform(0, 80), vy=rng.uniform(-70, 10), drag=1.2, g=rng.uniform(-20, 50), wx=rng.uniform(110, 330), w=rng.uniform(8, 26), f=rng.uniform(1.5, 4), ph=rng.uniform(0, 6),
                         r=rng.uniform(3, 9.5), flat=rng.uniform(.25, .6), v=rng.uniform(.75, 1), fade=.5, c=tuple(k * v for v in [(.05, .24, .56), (.06, .34, .66), (.05, .14, .44), (.08, .22, .36)][rng.integers(4)]), soft=rng.random() < .08)
            elif L["out"] == "wash":
                g = rng.uniform(.5, .95); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(.0, .45), life=rng.uniform(.5, 1.2), x=x, y=y + rng.uniform(0, 40) * s, vx=0, vy=rng.uniform(20, 120), drag=.4, g=rng.uniform(260, 620), wx=0, w=0, f=1, ph=0,
                         r=rng.uniform(.9, 2.4), v=rng.uniform(.3, .8), c=(g, g * .95, g * .88), streak=True, soft=rng.random() < .15)
            elif L["out"] == "rust":
                g = rng.uniform(.5, 1.1); dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .1), life=rng.uniform(.6, 1.5), x=x, y=y, vx=rng.uniform(-40, 40), vy=rng.uniform(-40, 30), drag=.7, g=rng.uniform(240, 620), wx=rng.uniform(-8, 14), w=rng.uniform(1, 7), f=rng.uniform(2, 6), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.2, 5.2), flat=rng.uniform(.3, .8), v=rng.uniform(.7, 1), fade=.5, c=tuple(g * v for v in [(.06, .17, .42), (.05, .13, .30), (.08, .24, .56), (.10, .11, .13)][rng.integers(4)]), soft=rng.random() < .06)
            elif L["out"] == "burn":
                hot = rng.random() < .30; up = hot and rng.random() < .6
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"] + rng.uniform(0, .08), life=rng.uniform(.7, 1.9), x=x, y=y, vx=rng.uniform(-30, 30), vy=rng.uniform(-70, -20) if up else rng.uniform(-10, 30), drag=1.2, g=-20 if up else rng.uniform(40, 130), wx=rng.uniform(-10, 34), w=rng.uniform(4, 16), f=rng.uniform(1.5, 4), ph=rng.uniform(0, 6),
                         r=rng.uniform(1.0, 3.4) * (.7 if hot else 1), flat=rng.uniform(.3, .9), v=rng.uniform(.5, .95), c=warm[rng.integers(3)] if hot else tuple(rng.uniform(.25, .55) * np.array([.95, .98, 1.0])), cool=hot, soft=rng.random() < .12)
            elif L["out"] == "mist":
                dots.add(t=o0 + float(when[ys[i], xs[i]]) * L["out_s"], life=rng.uniform(.9, 2.2), x=x, y=y, vx=rng.uniform(-10, 10), vy=rng.uniform(-60, -15), drag=.6, g=-8, wx=rng.uniform(-8, 20), w=rng.uniform(5, 18), f=rng.uniform(.8, 2.2), ph=rng.uniform(0, 6),
                         r=rng.uniform(.9, 2.8), v=rng.uniform(.25, .8), c=cold[rng.integers(3)], soft=rng.random() < .5)
            else:
                dots.add(t=o0 + L["out_s"] * rng.uniform(.35, .85), life=rng.uniform(.5, 1.3), x=x, y=Y1 - rng.uniform(-4, 16) * s, vx=rng.uniform(-120, 160), vy=rng.uniform(-110, -10), drag=2.4, g=rng.uniform(10, 70), wx=35, w=5, f=2, ph=rng.uniform(0, 6),
                         r=rng.uniform(1, 3.6), flat=.7, v=rng.uniform(.3, .7), c=tuple(rng.uniform(.2, .42) * np.array([.85, .95, 1.05])), soft=rng.random() < .35)
    end = max([total] + [p["t"] + p["life"] for p in dots.p]); jj, ii = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    for f in range(math.ceil(end * fps)):
        t = f / fps; p = (t - o0) / L["out_s"]; d = dots.draw(t, H, W)
        if f < n:
            path = src / f"{f:04d}.png"
            if d is None and (come is None or t > settled) and (p <= 0 or L["out"] in ("topple", "sink", "split", "none")): yield f, path; continue
            im = read(path)
            if come is not None and t <= settled:
                k = t - come; edge = np.exp(-np.abs(k - .02) / .05) * (im[..., 3] > .05); im[..., :3] += (np.array([.95, .66, .38], np.float32) if pale else np.array([.06, .32, .95], np.float32)) * edge[..., None] * .7; im[..., 3] *= np.clip(k / .05 + .5, 0, 1)
            if p > 0 and L["out"] in ("ash", "burn", "snow", "leaves", "embers", "seeds"):
                k = when - p * .9; edge = np.clip(1 - np.abs(k - .02) / .05, 0, 1) * (im[..., 3] > .05); im[..., :3] = im[..., :3] * (1 - edge[..., None] * .85) + np.array({"snow": [1.0, .95, .88], "seeds": [.96, 1.0, 1.0], "leaves": [.05, .24, .50]}.get(L["out"], [.08, .38, 1.0]), np.float32) * edge[..., None] * .85
                im[..., 3] *= np.clip(k / .035 + .5, 0, 1)
            elif p > 0 and L["out"] == "worn":                              # first the colour, then the letters themselves
                k = when - p * .94 + .10; old = np.clip((p * 2.2 - read_at * .9) / .5, 0, 1); lum = (im[..., :3].mean(2) * .62 + .16)[..., None]; im[..., :3] += (lum * np.array([.98, 1.0, 1.0], np.float32) - im[..., :3]) * (old * .85)[..., None]; im[..., 3] *= smooth(k / .16 + .35)
            elif p > 0 and L["out"] == "echo":                              # the same line again and again, each time further away
                P = pre(im); cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; out = P * (1 - smooth((p - .34 * read_at) / .42))[..., None]
                for j in (1, 2, 3):
                    q = float(np.clip((p - .13 * (j - 1)) / (1 - .13 * (j - 1)), 0, 1)); a = min(q * 5, 1) * (1 - q) ** 1.3 * .62 ** j
                    if a > .004: z = 1 - (.06 + .05 * j) * q; M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z) - (16 + 26 * j) * s * q]]); g = cv2.GaussianBlur(cv2.warpAffine(P, M, (W, H)), (0, 0), .4 + (1.2 + 1.6 * j) * q * s * 2) * a; out = out + g * (1 - out[..., 3:])
                im = unpre(out)
            elif p > 0 and L["out"] == "wash":                              # every row runs down from its own head
                out = np.zeros_like(im); P = pre(im)
                for m, (a, b) in enumerate(rows):
                    late = (.72 * (.42 * m / max(len(rows) - 1, 1) + (.58 if len(rows) > 1 else 1) * gx) + .28 * col) * .62; q = np.clip((p * 1.05 - late) / .43, 0, 1).astype(np.float32); sway = 5 * s * q * np.sin(ii / (21 * s) + t * 3)
                    part = np.zeros_like(P); u, v = max(int(a - 14 * s), 0), min(int(b + 14 * s), H); part[u:v] = P[u:v]; k = 1 + q * (1.1 + 1.5 * col)
                    gone = cv2.remap(part, jj + sway, (a - 14 * s + (ii - a + 14 * s - q * q * 60 * s) / k).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * (1 - smooth((q - .25) / .75))[..., None]; out = gone + out * (1 - gone[..., 3:])
                im = unpre(out)
            elif p > 0 and L["out"] == "slash":
                P = pre(im); out = np.zeros_like(P); light = np.zeros((H, W), np.float32)
                for (yc, rise, start), (a, b) in zip(cuts, tops):
                    u, v = max(int(a - 16 * s), 0), min(int(b + 16 * s), H); row = np.zeros_like(P); row[u:v] = P[u:v]; head = (p - start) / STROKE; q = np.clip((p - start - STROKE * gx) / max(1 - start - STROKE, .1), 0, 1); e = q * q * (2.2 - 1.2 * q); line = lambda x: yc + rise * (.5 - (x - X0) / max(X1 - X0, 1)) * 2
                    for way in (-1, 1):                                    # the upper half slides back, the lower half falls
                        mx, my = jj - way * e * (46 if way < 0 else 30) * s, ii - (e * (-16 if way < 0 else 92)) * s - way * np.minimum(q * 30, 1) * 1.5 * s; half = cv2.remap(row, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); keep = np.clip((my - line(mx)) * way / 1.2 + .5, 0, 1); keep = np.where(q > 0, keep, .5 * (1 + way * np.sign(my - line(mx) + 1e-3)))
                        out = np.maximum(out, half * (keep * (1 - smooth((q - .30) / .70)))[..., None]); rim = np.exp(-np.abs(my - line(mx)) / (2.6 * s)) * half[..., 3] * np.exp(-q * 5) * (q > 0); light = np.maximum(light, rim * .8)
                    if 0 < head < 1.5:                                     # the blade itself: a thin flash with a long tail
                        hx = X0 - 60 * s + min(head, 1.12) * (X1 - X0 + 120 * s); tail = np.clip(1 - (hx - jj) / (.42 * (X1 - X0)), 0, 1) ** 1.6 * (jj <= hx); thin = np.abs(ii - line(jj)); glow = (np.exp(-thin / (2.2 * s)) + .38 * np.exp(-thin / (9 * s))) * tail * float(np.clip((1.5 - head) / .45, 0, 1)); light = np.maximum(light, glow)
                im = out; add = light[..., None] * np.array([.86, .95, 1.0], np.float32); im = np.dstack([np.minimum(im[..., :3] + add, 1.0), np.maximum(im[..., 3], np.clip(light, 0, 1))]); im = unpre(im)
            elif p > 0 and L["out"] == "rust":
                k = when - p * .9; grown = np.clip((p * 2.6 + .25 - when * 1.1 - spot * .9) / .30, 0, 1) * (im[..., 3] > .02); lum = im[..., :3].mean(2); rough = .55 + .9 * noise(H, W, seed + 11, 8)
                im[..., :3] = im[..., :3] * (1 - grown[..., None] * .92) + ((.10 + .62 * lum) * rough * grown)[..., None] * np.array([.14, .40, .95], np.float32); im[..., :3] *= (1 - .7 * np.clip(1 - np.abs(k - .02) / .05, 0, 1))[..., None]; im[..., 3] *= np.clip(k / .02 + .5, 0, 1)
            elif p > 0 and L["out"] == "mist":
                q = smooth((p - when) / .4).astype(np.float32); up = q * 46 * s; sw = (N - .5) * 90 * s * q
                im = cv2.remap(im, jj + sw + 6 * s * q * np.sin(ii / (17 * s) + t * 5), ii + up, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); im[..., 3] *= 1 - q
                b = cv2.GaussianBlur(pre(im), (0, 0), .5 + 11 * s * min(p, 1)); m = np.clip(p * 1.6, 0, 1); im = unpre(pre(im) * (1 - m) + b * m)
            elif p > 0 and L["out"] == "ripple":
                a = float(smooth(p)) * 26 * s; im = cv2.remap(im, jj + a * np.sin(ii / (11 * s) - t * 9), ii + a * .35 * np.sin(jj / (60 * s) + t * 6), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); im[..., 3] *= 1 - smooth((p - .25) / .75)
            yield f, im if d is None else over(im, d)
        elif d is not None: yield f, d

def wide_of(x0, x1, s): return min((x1 - x0) / s / 1300, .65)
def pre(a): return np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
def unpre(a): return np.dstack([a[..., :3] / np.maximum(a[..., 3:], 1e-4), a[..., 3]])
def write(path, im): cv2.imwrite(str(path), (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
````

### `scripts/animate.py`

````python
"""Turns one still image into a moving shot: a camera move with real depth, plus weather. build.py calls it.
Try one image:  python scripts/animate.py <image> <out.mp4> <seconds> '{"move": "push", "fx": {"fog": 0.6, "ash": 0.5}}'

move   push, pull, left, right, up, down, orbit, or two together: "push+left"       amount  1 is normal, 2 is twice as far
depth  how much more near things move than far things: 1 is normal, 0.2 nearly flat. Lower it when thin, tall things bend
roll   degrees the camera turns over the shot, such as 2 or -3
fx     fog, ash, embers, rain, snow, dust, wisps (glowing blue motes), crows, flicker (fire and candle light), aura (pale glowing things
       pulse), lightning, beams (light falling in through bright windows), gleam (a glint wanders over gold), leaves, smoke (rises behind
       the skyline from the points in smoke_from), coals (dark rubble still glows inside the areas in coals_in),
       glitter (snow and ice sparkle): each 0 to 1
smoke_from  [[x, y, size], ...]: where smoke rises, as fractions of the picture; size 1 is normal
coals_in    areas that still glow, written like cloth
beams_to  where the beams point, [x, y] as fractions: normally the middle, below the picture
expose how bright the picture is: 1 is as it was made, .7 darker, so pale lyrics show on snow or fog
sky    how fast the clouds drift: 1 is calm, 3 is stormy, negative goes left
water  areas that move like water: [[x0, y0, x1, y1], ...] as fractions of the picture
crop   use only part of the picture, [left, top, right, bottom] as fractions: a second, closer shot from the same image
cloth  areas that ripple like fabric: [[x0, y0, x1, y1], ...] as fractions of the picture"""
import hashlib, json, math, pathlib, subprocess, sys
import cv2, numpy as np

CACHE = pathlib.Path(__file__).resolve().parents[1] / "depth"
MOVES = {  # pan x, pan y, zoom, over the whole shot, as fractions of the frame
    "push": (0, 0, .10), "pull": (0, 0, -.10), "left": (-.035, 0, .03), "right": (.035, 0, .03),
    "up": (0, -.035, .03), "down": (0, .035, .03), "orbit": (.045, 0, 0)}

def depth_of(path):
    """0 = far, 1 = near. Estimated once for each picture by a small free model, on this computer."""
    CACHE.mkdir(exist_ok=True); f = CACHE / (hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()[:16] + ".png")
    if not f.exists():
        from PIL import Image
        from transformers import pipeline
        d = np.asarray(pipeline("depth-estimation", "depth-anything/Depth-Anything-V2-Small-hf")(Image.open(path).convert("RGB"))["predicted_depth"].squeeze().float().numpy())
        lo, hi = np.percentile(d, [1, 99]); cv2.imwrite(str(f), (np.clip((d - lo) / (hi - lo), 0, 1) * 65535).astype(np.uint16))
    return cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535

def cloud(size, seed, octaves=5):
    """Soft noise that tiles, so it can scroll for ever."""
    rng, out = np.random.default_rng(seed), np.zeros((size, size), np.float32)
    for o in range(octaves):
        n = 4 * 2 ** o; g = np.pad(rng.random((n, n), np.float32), 2, mode="wrap"); k = size // n
        out += cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[2 * k:2 * k + size, 2 * k:2 * k + size] / 2 ** o
    return (out - out.min()) / (out.max() - out.min())

class Weather:
    """Everything that floats in front of the camera. Same seed, same motion, so re-renders match."""
    def __init__(self, fx, W, H, seed):
        self.fx, self.W, self.H, self.rng = fx, W, H, np.random.default_rng(seed); r = self.rng
        self.sets = {}
        for k, most in {"ash": 260, "embers": 170, "rain": 900, "snow": 420, "dust": 150, "wisps": 70, "leaves": 26}.items():
            n = int(most * fx.get(k, 0)); self.sets[k] = dict(x=r.random(n), y=r.random(n), z=r.random(n) ** 2, a=r.random(n) * 6.28, b=r.random(n))
        n = int(round(14 * fx.get("crows", 0))); self.crows = dict(x=r.random(n), y=.08 + .26 * r.random(n), z=.35 + .65 * r.random(n), a=r.random(n) * 6.28, d=np.where(r.random(n) < .75, 1, -1))

    def draw(self, t):
        """Returns light to add and a shadow mask, both at full size."""
        W, H = self.W, self.H; add = np.zeros((H, W, 3), np.float32); dark = np.zeros((H, W), np.float32); s = W / 1920
        for k, p in self.sets.items():
            if not len(p["x"]): continue
            x, y, z, a = p["x"], p["y"], p["z"], p["a"]; near = .35 + z
            if k == "rain":   x, y = x + .05 * t * near, y + 1.5 * t * near
            elif k == "snow": x, y = x + .015 * t * near + .012 * np.sin(t * .8 + a), y + .07 * t * near
            elif k == "ash":  x, y = x + .022 * t * near + .010 * np.sin(t * .7 + a), y + .030 * t * near + .006 * np.sin(t * 1.1 + a * 2)
            elif k == "dust": x, y = x + .006 * t * near + .010 * np.sin(t * .4 + a), y - .004 * t + .008 * np.cos(t * .3 + a)
            elif k == "wisps": x, y = x + .008 * t * near + .020 * np.sin(t * .5 + a), y - .016 * t * near + .010 * np.sin(t * .8 + a * 3)
            elif k == "leaves": x, y = x + .075 * t * near + .02 * np.sin(t * .9 + a), y + .035 * t * near + .022 * np.sin(t * 1.7 + a * 2)
            else:             x, y = x + .030 * t * near + .012 * np.sin(t * 1.6 + a), y - .085 * t * near
            x, y = (x % 1.1 - .05) * W, (y % 1.1 - .05) * H
            layer = np.zeros((H, W, 3), np.float32); blur = np.zeros((H, W, 3), np.float32)
            for i in range(len(x)):
                if k == "leaves":                           # curled brown shapes that tumble
                    R = (9 + 22 * z[i]) * s; sp = t * (1.2 + p["b"][i]) + a[i]; ca, sa = math.cos(sp), math.sin(sp); fl = .25 + .75 * abs(math.sin(sp * 1.7 + a[i]))
                    pts = np.array([[-1, 0], [-.45, -.42], [.3, -.36], [1, .05], [.35, .40], [-.4, .34]]) * [R, R * fl] @ np.array([[ca, sa], [-sa, ca]]) + [x[i], y[i]]
                    cv2.fillPoly(dark, [(pts * 16).astype(np.int32)], .85, cv2.LINE_AA, 4); cv2.fillPoly(layer, [(pts * 16).astype(np.int32)], tuple(v * (.5 + .7 * fl) * (.5 + .5 * p["b"][i]) for v in (.15, .27, .42)), cv2.LINE_AA, 4); continue
                c = {"rain": (.20, .19, .17), "snow": (.75, .74, .72), "ash": (.42, .43, .45), "dust": (.22, .27, .32)}.get(k)
                if k == "wisps": f = .5 + .5 * math.sin(t * 1.3 + a[i] * 3); c = (1.0 * f, .74 * f, .42 * f)
                if k == "embers": f = .55 + .45 * math.sin(t * 7 + a[i] * 5); c = (.10 * f, .42 * f, 1.0 * f)
                big = z[i] > .72; dst = blur if big and k != "rain" else layer; pt = (int(x[i] * 16), int(y[i] * 16))
                if k == "rain":
                    L = (26 + 60 * z[i]) * s; q = .35 + .65 * z[i]
                    cv2.line(dst, pt, (int((x[i] - .06 * L) * 16), int((y[i] - L) * 16)), tuple(v * q for v in c), 1, cv2.LINE_AA, 4)
                else:
                    R = (1.0 + (5.5 if big else 2.2) * z[i]) * s * (.8 if k == "embers" else 1); v = .45 if big else .5 + .5 * p["b"][i]
                    stretch = (max(R, .6), max(R * (.45 + .4 * abs(math.sin(t * 1.5 + a[i]))), .5)) if k == "ash" else (max(R, .6),) * 2
                    cv2.ellipse(dst, pt, (int(stretch[0] * 16), int(stretch[1] * 16)), math.degrees(a[i] + t), 0, 360, tuple(u * v for u in c), -1, cv2.LINE_AA, 4)
            add += layer
            if blur.any(): add += cv2.GaussianBlur(blur, (0, 0), 3.2 * s)
            if k == "wisps": add += 2.2 * cv2.GaussianBlur(layer + blur, (0, 0), 9 * s)
            if k == "embers": add += 1.6 * cv2.GaussianBlur(layer, (0, 0), 7 * s)
        c = self.crows
        for i in range(len(c["x"])):
            z = c["z"][i]; x = ((c["x"][i] + c["d"][i] * .022 * t * z) % 1.2 - .1) * W; y = (c["y"][i] + .012 * math.sin(t * .6 + c["a"][i])) * H
            R = 17 * z * s; glide = .5 + .5 * math.sin(t * .5 + c["a"][i]); w = (.25 + .65 * glide) * math.sin(t * 9 * (1.3 - .5 * z) + c["a"][i]) - .15
            pts = lambda d: np.array([[x, y], [x + d * R * .55, y - R * w * .75], [x + d * R * 1.15, y - R * w * .35], [x + d * R * .5, y - R * w * .35 + R * .16]])
            for d in (-1, 1): cv2.fillPoly(dark, [(pts(d) * 16).astype(np.int32)], .55 + .4 * z, cv2.LINE_AA, 4)
            cv2.ellipse(dark, (int(x * 16), int(y * 16)), (int(R * .36 * 16), int(R * .12 * 16)), 0, 0, 360, .55 + .4 * z, -1, cv2.LINE_AA, 4)
        return add, dark

def animate(image, out, frames, fps, W, H, shot, seed=1):
    img = cv2.imdecode(np.fromfile(str(image), np.uint8), cv2.IMREAD_COLOR); h, w = img.shape[:2]
    d = cv2.resize(depth_of(image), (w, h)); x0, y0, x1, y1 = shot.get("crop", (0, 0, 1, 1))
    part = slice(int(y0 * h), int(y1 * h)), slice(int(x0 * w), int(x1 * w)); img, d = img[part], d[part]; h, w = img.shape[:2]
    if w / h > W / H: c = int(h * W / H); x = (w - c) // 2; crop = (slice(None), slice(x, x + c))
    else:             c = int(w * H / W); y = (h - c) // 2; crop = (slice(y, y + c), slice(None))
    img, d = img[crop], d[crop]
    SW = int(W * 1.35); SH = int(H * 1.35); src = cv2.resize(img, (SW, SH), interpolation=cv2.INTER_AREA if w > SW else cv2.INTER_LANCZOS4).astype(np.float32) / 255 * shot.get("expose", 1)
    gw, gh = W // 2, H // 2                                # the motion is worked out at half size, then scaled up
    d = cv2.resize(d, (gw, gh), interpolation=cv2.INTER_AREA)
    d = cv2.GaussianBlur(cv2.dilate(d, np.ones((7, 7))), (0, 0), 4 * W / 1920 + 1)     # edges of near things carry a little background with them
    mid = float(np.median(d)); k = shot.get("amount", 1); px, py, zoom = (k * sum(m) for m in zip(*(MOVES[m] for m in shot.get("move", "push").split("+"))))
    orbit = "orbit" in shot.get("move", ""); roll = math.radians(shot.get("roll", 0))
    X, Y = np.meshgrid((np.arange(gw, dtype=np.float32) + .5) / gw * 2 - 1, (np.arange(gh, dtype=np.float32) + .5) / gh * 2 - 1)
    look = lambda a, x, y: cv2.remap(a, (x + 1) * gw / 2 - .5, (y + 1) * gh / 2 - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    margin = 1 / ((1 - 1.55 * max(abs(px), abs(py)) - .006) * (1 - 1.03 * abs(zoom))) * (1 + 1.8 * abs(math.sin(roll / 2)))     # zoomed in just enough that no edge ever shows
    fx = shot.get("fx", {}); air = Weather(fx, W, H, seed); fog = fx.get("fog", 0); n1, n2 = cloud(512, seed), cloud(512, seed + 7)
    tint = np.array(shot["fog_color"][::-1], np.float32) if "fog_color" in shot else np.clip(cv2.resize(src, (1, 1), interpolation=cv2.INTER_AREA)[0, 0] * 1.3 + .16, 0, .62)
    warm = None
    if fx.get("flicker"):
        g = cv2.resize(src, (gw, gh)); warm = np.clip((g[..., 2] - g[..., 0]) * 2.2, 0, 1) * np.clip(g.max(2) * 1.6 - .35, 0, 1)
        warm = cv2.GaussianBlur(warm, (0, 0), 5) + .6 * cv2.GaussianBlur(warm, (0, 0), 40)
    near = cv2.GaussianBlur(d, (0, 0), 2); beams = gold = None; small = cv2.resize(src, (gw, gh), interpolation=cv2.INTER_AREA)
    if fx.get("beams"):                                     # windows smeared away from the light, towards one point
        bx, by = shot.get("beams_to", (.5, 1.5)); bx, by = bx * 2 - 1, by * 2 - 1; lit = np.clip((cv2.GaussianBlur(small.mean(2), (0, 0), 2) - .42) * 3, 0, 1); beams = np.zeros((gh, gw), np.float32)
        for q in np.linspace(0, 1, 60).tolist(): beams += cv2.remap(lit, ((bx + (X - bx) * (1 + .9 * q)) + 1) * gw / 2 - .5, ((by + (Y - by) * (1 + .9 * q)) + 1) * gh / 2 - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * (1 - q) ** .7
        beams = cv2.GaussianBlur(beams / 60, (0, 0), 3 * W / 1920 + 1); beams = np.clip(beams / max(np.percentile(beams, 99.5), .02), 0, 1) * (1 - .6 * lit); spoke = np.arctan2(X - bx, by - Y) * 5
    if fx.get("gleam"): gold = cv2.GaussianBlur(np.clip((small[..., 2] - small[..., 0] - .10) * 5, 0, 1) * np.clip(small[..., 2] * 2.2 - .35, 0, 1), (0, 0), 1.2)
    cloth = np.zeros((gh, gw), np.float32)
    for x0, y0, x1, y1 in shot.get("cloth", []): cloth[int(y0 * gh):int(y1 * gh), int(x0 * gw):int(x1 * gw)] = 1
    if cloth.any(): cloth = cv2.GaussianBlur(cloth, (0, 0), gw * .018)
    far = (d < .12).astype(np.float32); g = cv2.GaussianBlur(cv2.resize(src, (gw, gh), interpolation=cv2.INTER_AREA).mean(2), (0, 0), 1.2 * W / 1920 + .3)
    edge = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) > .055 * 1920 / W / 1.4        # clouds are soft; castles, hills and branches have sharp edges
    _, lab = cv2.connectedComponents((cv2.dilate(edge.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0).astype(np.uint8), connectivity=4); top = np.unique(lab[:max(gh // 40, 2)])      # the sky: everything joined to the top edge
    open_sky = np.isin(lab, top[top > 0]).astype(np.uint8); open_sky = cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(open_sky, gw // 120 | 1), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.2 * W / 1920 + .4)
    far *= np.cumsum(edge | (far == 0), 0) < 2; far = cv2.erode(far, np.ones((max(gh // 22, 3), max(gw // 26, 3)))); far[int(gh * .62):] = 0
    clouds = cv2.GaussianBlur(far, (0, 0), gw * .010) * np.clip((.62 - np.arange(gh) / gh) / .25, 0, 1).astype(np.float32)[:, None] * shot.get("sky", 0)
    water = np.zeros((gh, gw), np.float32)
    for x0, y0, x1, y1 in shot.get("water", []): water[int(y0 * gh):int(y1 * gh), int(x0 * gw):int(x1 * gw)] = np.linspace(.25, 1, int(y1 * gh) - int(y0 * gh))[:, None]
    if water.any(): water = cv2.GaussianBlur(water, (0, 0), gw * .008)
    aura = None
    if fx.get("aura"):
        g = cv2.resize(src, (gw, gh)); aura = np.clip((g[..., 0] - g[..., 2] + .02) * 5, 0, 1) * np.clip(g.mean(2) * 2.4 - .75, 0, 1) * (cv2.GaussianBlur(d, (0, 0), 6) > .12)
        aura = cv2.GaussianBlur(aura, (0, 0), 4) * .6 + cv2.GaussianBlur(aura, (0, 0), 45) * 1.1
    coals = None
    if fx.get("coals"):                                     # glowing cracks in the dark parts of the rubble, each with its own slow pulse
        area = np.zeros((gh, gw), np.float32)
        for x0, y0, x1, y1 in shot.get("coals_in", [[0, .7, 1, 1]]): area[int(y0 * gh):int(y1 * gh), int(x0 * gw):int(x1 * gw)] = 1
        fine = cv2.resize(cloud(512, seed + 11)[:288], (gw, gh), interpolation=cv2.INTER_CUBIC); vein = cv2.resize(np.random.default_rng(seed + 12).random((gh // 3 + 1, gw // 3 + 1), np.float32), (gw, gh), interpolation=cv2.INTER_CUBIC)
        tone = small.mean(2); busy = cv2.GaussianBlur(np.abs(tone - cv2.GaussianBlur(tone, (0, 0), 2.5)), (0, 0), 5)          # rubble has detail; dark doorways don't
        coals = cv2.GaussianBlur(area, (0, 0), gw * .02) * np.clip((fine - .60) * 6, 0, 1) * np.clip((vein - .62) * 4, 0, 1) * np.clip((.22 - tone) * 9, 0, 1) * np.clip((busy - .018) * 60, 0, 1)
        coals = cv2.GaussianBlur(coals, (0, 0), .7) * 1.2 + .5 * cv2.GaussianBlur(coals, (0, 0), 5 * W / 1920 + 1) + .5 * cv2.GaussianBlur(coals, (0, 0), 22 * W / 1920 + 1)
    ice = None
    if fx.get("glitter"):
        r = np.random.default_rng(seed + 21); tone = small.mean(2) / max(shot.get("expose", 1), .1); ice = (r.random((gh, gw)) > .9965) * np.clip((tone - .28) * 5, 0, 1) * np.clip(1 - (small.max(2) - small.min(2)) * 5, 0, 1) * np.clip((np.arange(gh) / gh - .36) * 8, 0, 1)[:, None]
        ice = ice.astype(np.float32); turn = r.random((gh, gw), np.float32) * 6.28
    bolts = np.random.default_rng(seed + 3).uniform(.12, .92, 2) * frames / fps if fx.get("lightning") else []
    rng = np.random.default_rng(seed); grain = [rng.normal(0, .009, (H, W, 1)).astype(np.float32) for _ in range(6)]
    tmp = pathlib.Path(str(out) + ".part.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    d = mid + (d - mid) * shot.get("depth", 1)
    for f in range(frames):
        t = f / fps; s = f / max(frames - 1, 1) - .5        # s runs from -0.5 to 0.5 at a steady speed
        sx, sy = .0016 * math.sin(t * .9), .0016 * math.sin(t * .7 + 1)      # a hand-held breath
        ang = roll * s; XR = X * math.cos(ang) - Y * math.sin(ang) * H / W; YR = X * math.sin(ang) * W / H + Y * math.cos(ang)
        u, v = XR / margin, YR / margin; e = d
        for _ in range(4):                                  # which point of the picture ends up at this pixel?
            rel = e - mid; z = 1 + zoom * s * (.55 + 1.5 * e)
            m = 2 * s * (rel * 1.5 if orbit else .45 + 1.1 * e)
            u, v = XR / margin / z + px * m + sx * (1 + rel), YR / margin / z + py * m + sy * (1 + rel); e = look(d, u, v)
        if cloth.any():
            c = look(cloth, u, v); ph = u * 16 - t * 3.1 + 2.2 * v
            u = u + c * .0035 * np.sin(ph + 1.3); v = v + c * .0075 * (np.sin(ph) + .5 * np.sin(ph * 1.9 - t))
        if water.any():
            c = look(water, u, v); ph = v * 95 / (.35 + c)
            u = u + c * .0030 * np.sin(ph - t * 2.1 + 1.5 * np.sin(u * 7 + t * .6)); v = v + c * .0042 * np.sin(ph * .7 - t * 1.6 + 2 * np.sin(u * 4 - t * .4))
        grab = lambda u: cv2.remap(src, cv2.resize((u + 1) * SW / 2 - .5, (W, H), interpolation=cv2.INTER_LINEAR), my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        my = cv2.resize((v + 1) * SH / 2 - .5, (W, H), interpolation=cv2.INTER_LINEAR)
        if shot.get("sky"):                                 # clouds: two copies drift and take turns, so it never ends or smears
            c = look(clouds, u, v); a1, a2 = (t / 9) % 1, (t / 9 + .5) % 1; w1 = 1 - abs(2 * a1 - 1)
            im = grab(u - c * .075 * (a1 - .5)) * w1 + grab(u - c * .075 * (a2 - .5)) * (1 - w1)
        else: im = grab(u)
        if aura is not None: im = im + cv2.resize(look(aura, u, v), (W, H))[..., None] * np.array([.34, .25, .14], np.float32) * fx["aura"] * (.45 + .55 * math.sin(t * 1.5))
        if warm is not None:
            fl = .55 * math.sin(t * 7.3) * math.sin(t * 2.9 + 1) + .45 * math.sin(t * 12.1 + 2) * math.sin(t * 4.7)
            im *= 1 + cv2.resize(look(warm, u, v), (W, H))[..., None] * fx["flicker"] * .42 * fl
        if gold is not None:                                # a narrow light passes over the gold every few seconds
            c = look(gold, u, v); band = np.exp(-(((X + .25 * Y) * .5 + .5 - ((t / 6.5 + .15) % 1.5 - .25)) / .075) ** 2); im = im * (1 + cv2.resize(c * (band * 1.5 + .12 * math.sin(t * 2.1)), (W, H))[..., None] * fx["gleam"])
        if beams is not None:
            c = look(beams, u, v) * np.clip(1.5 - 2 * look(near, u, v), 0, 1); sh = .62 + .38 * cv2.remap(n1, ((spoke + t * .035) * 160) % 512, np.full_like(Y, (t * 5) % 512), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) + .22 * np.clip(cv2.remap(n2, ((X * .8 + t * .02) * 256) % 512, ((Y * .8 - t * .012) * 256) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * 2 - 1, -1, 1)
            im = im + cv2.resize(c * sh, (W, H))[..., None] * np.array([.44, .42, .37], np.float32) * fx["beams"] * (1 - .5 * im)
        if ice is not None:
            g = ice * np.clip(np.sin(t * 1.9 + turn), 0, 1) ** 5; g = cv2.GaussianBlur(g, (0, 0), .7) * 2.6 + cv2.GaussianBlur(g, (0, 0), 3 * W / 1920 + .6) * 5; im = im + cv2.resize(look(g, u, v), (W, H))[..., None] * np.array([1.0, .95, .86], np.float32) * fx["glitter"]
        if coals is not None:
            c = look(coals, u, v); c = c * (.62 + .38 * np.sin(t * 1.25 + 14 * look(fine, u, v))); im = im + cv2.resize(c, (W, H))[..., None] * np.array([.05, .27, 1.0], np.float32) * fx["coals"]
        if fx.get("smoke"):
            U, V = (u + 1) / 2, (v + 1) / 2; thick = np.zeros((gh, gw), np.float32)
            for i, (px0, py0, big) in enumerate(shot.get("smoke_from", [[.5, .5, 1]])):
                up = np.clip(py0 - V, 0, 1); mid_ = px0 + .22 * up ** 1.35 + .016 * np.sin(up * 15 - t * .8 + i * 2) * np.minimum(up * 7, 1); wide = big * (.010 + .16 * up)
                n = .6 * cv2.remap(n1, ((U - mid_) * 420 / big + 90 * i) % 512, ((V * 300 / big) + t * 17) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) + .4 * cv2.remap(n2, ((U - mid_) * 1100 / big + 50 * i) % 512, ((V * 800 / big) + t * 38) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
                thick = np.maximum(thick, np.exp(-((U - mid_) / wide) ** 2) * np.clip(n * 1.9 - .30, 0, 1) * np.clip(up / .03, 0, 1) * np.exp(-up * 2.6))
            a = cv2.resize(np.clip(thick * look(open_sky, u, v) * fx["smoke"], 0, .85), (W, H))[..., None]; im = im * (1 - a) + (tint * .34 + .015) * a
        if fog:
            P = lambda n, sc, vx, vy: cv2.remap(n, ((X * 1.78 * sc + vx * t) * 256) % 512, ((Y * sc * 1.9 + vy * t) * 256) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            far = np.clip(1.15 - e, .15, 1); low = .35 + .65 * np.clip((Y + .7) / 1.4, 0, 1)
            a = np.clip(P(n1, .45, .045, .006) * 1.5 - .45, 0, 1) * far + .7 * np.clip(P(n2, .28, .085, -.004) * 1.6 - .6, 0, 1) * low
            a = cv2.resize(np.clip(a * low * fog * .75, 0, .7), (W, H))[..., None]; im = im * (1 - a) + tint * a
        for b in bolts:                                     # two flashes, like real lightning
            q = t - b; flash = (math.exp(-q * 9) + .8 * math.exp(-(q - .22) * 7) * (q > .22)) * (q > 0); im = im * (1 + .75 * flash * fx["lightning"]) + np.array([.085, .07, .055], np.float32) * flash * fx["lightning"]
        add, dark = air.draw(t)
        if dark.any(): im *= 1 - cv2.GaussianBlur(dark, (0, 0), .8)[..., None]
        im = im + add * (1 - .5 * im) + grain[f % 6]
        ff.stdin.write((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit("ffmpeg failed while writing " + str(out))
    tmp.replace(out)

if __name__ == "__main__":
    animate(sys.argv[1], sys.argv[2], round(float(sys.argv[3]) * 24), 24, 1920, 1080, json.loads(sys.argv[4])); print(sys.argv[2])
````

### `scripts/transitions.py`

````python
"""From one shot to the next. build.py calls it; each takes the two pictures (0-1, BGR), progress p (0-1) and the time t.

fade, mist (fog rolls through), burn (an ember edge eats the picture), depth (the new place arrives from far to near), banner (torn cloth sweeps
past the lens), crows (a flock hides the cut), lightning, ripple (like water), rack (out of focus and back), zoom (a rush forward), crack (the picture breaks
in two and falls apart), shaft (a beam of light sweeps across), shroud (a dark cloth is drawn over), ashes (the picture turns to ash and the wind takes it),
sketch (the new place is drawn in chalk on black, then fills in), frost (ice grows over the lens and melts), whiteout (a gust of snow),
leaves (a gust of autumn leaves), wash (rain runs down the lens and washes the picture away),
gate (an iron portcullis slams down, and lifts on the next place), charge (a wall of dust and flung earth rolls past),
wheel (the picture breaks into rings that turn against each other and lock into the next one), snuff (the light goes out like a candle, and a new one is lit),
flames (fire climbs up past the lens), strings (the picture trembles like the strings of a harp), shade (the shadow of a cloud passes)"""
import math
import cv2, numpy as np
from animate import cloud

smooth = lambda a: (lambda x: x * x * (3 - 2 * x))(np.clip(a, 0, 1))
_c = {}
def _n(W, H, seed, k=1.0):
    if (W, H, seed, k) not in _c:
        c = cloud(512, seed); h = max(int(512 * H / W / k), 8); w = max(int(512 / k), 8); _c[W, H, seed, k] = cv2.resize(c[:h, :w], (W, H), interpolation=cv2.INTER_CUBIC)
    return _c[W, H, seed, k]
def _grid(W, H):
    if ("g", W, H) not in _c: _c["g", W, H] = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    return _c["g", W, H]
def _mix(A, B, m): m = m[..., None] if np.ndim(m) == 2 else m; return A * (1 - m) + B * m

def fade(A, B, p, t, **k): return _mix(A, B, float(smooth(p)))

def mist(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920
    n = cv2.remap(_n(W, H, seed, .8), (x + (p * 900 - 450) * s), y - 60 * s * p, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); n2 = cv2.remap(_n(W, H, seed + 5, 1.6), x - 500 * s * p, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    im = _mix(A, B, smooth((p - .5 + (n - .5) * .25) / .26 + .5)); tone = np.clip((A.mean((0, 1)) * (1 - p) + B.mean((0, 1)) * p) * 1.35 + .10, 0, .55)
    c = float(smooth(min(p, 1 - p) * 2.3)); a = np.clip((n * .6 + n2 * .6) * 1.5 - .95 + 1.15 * c, 0, 1) * c; return _mix(im, np.broadcast_to(tone, A.shape).astype(np.float32), a * .97)

def burn(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); n = _n(W, H, seed, .9) * .55 + _n(W, H, seed + 3, 3.2) * .16 + .34 * np.hypot((x / W - .5) * 1.5, y / H - .62); n = (n - n.min()) / (n.max() - n.min())
    e = n - (p * 1.25 - .12); im = _mix(B, A, np.clip(e / .012 + .5, 0, 1)); char = np.clip(1 - e / .13, 0, 1) * (e > 0); im = im * (1 - .88 * char[..., None])
    glow = np.exp(-np.abs(e) / .011) + .40 * np.exp(-np.abs(e) / .045) * (.7 + .3 * np.sin(t * 13 + n * 60)); return im + glow[..., None] * np.array([.05, .30, .95], np.float32) * float(np.clip(min(p, 1 - p) * 9, 0, 1))

def depth(A, B, p, t, dA=None, dB=None, seed=1, **k):
    H, W = A.shape[:2]; d = .5 * dA + .5 * dB if dA is not None else np.linspace(0, 1, H, dtype=np.float32)[:, None].repeat(W, 1)
    w = np.clip(d * .8 + .2 * _n(W, H, seed, 1.5), 0, 1); m = smooth((p * 1.5 - w) / .5); haze = (m * (1 - m) * 4)[..., None] * .30
    im = _mix(A, B, m); return im * (1 - haze) + haze * np.clip(im.mean((0, 1)) * 1.4 + .06, 0, .5)

def banner(A, B, p, t, seed=1, color=(.075, .060, .44), trim=(.12, .42, .62), **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); u, v = x / W, y / H; X0 = 1.75 - p * 3.35                       # right to left, wider than the picture
    wave = .05 * np.sin(v * 5 + t * 5) + .028 * np.sin(v * 13 - t * 7) + .045 * (_n(W, H, seed, .5) - .5)
    q = (u - X0 + wave + .22 * (v - .5)) / 1.22                                                              # 0 to 1 across the cloth
    ragged = .035 * (_n(W, H, seed + 2, 4) - .5) * 2 + .02 * np.sin(v * 41 + 3 * np.sin(v * 17)); a = np.clip((q - ragged * .6) / .012, 0, 1) * np.clip((1 - q - ragged) / .010, 0, 1)
    fold = .5 + .30 * np.sin(q * 15 + 1.8 * np.sin(v * 2.6 + t * 2) + t * 3) + .20 * np.sin(q * 33 - v * 4 + t * 4); weave = .93 + .07 * _n(W, H, seed + 4, 6); sh = (.13 + .62 * np.clip(fold, 0, 1) ** 1.4) * weave
    cloth = sh[..., None] * np.array(color, np.float32); gold = (np.abs((v - .5) * 2) > .83) & (np.abs((v - .5) * 2) < .865); cloth = np.where(gold[..., None], sh[..., None] * np.array(trim, np.float32), cloth)
    under = _mix(A, B, (np.clip((u - (X0 + .61)) / .05 + .5, 0, 1)).astype(np.float32)); shade = cv2.GaussianBlur(a, (0, 0), W * .02)[..., None]
    b = cv2.GaussianBlur(np.dstack([cloth * a[..., None], a]).astype(np.float32), (0, 0), W / 1920 * 3.2); return under * (1 - .45 * shade) * (1 - b[..., 3:]) + b[..., :3]

def crows(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; r = np.random.default_rng(seed); s = W / 1920; dark = np.zeros((H, W), np.float32); near = np.zeros((H, W), np.float32)
    for i in range(150):
        z = .5 + r.random() ** 2 * 5.5; y0, lag, ph, dy, spd = r.random() * 1.1 - .05, r.random(), r.random() * 6.28, r.uniform(-.22, .12), r.uniform(.9, 1.25)
        q = (p * 1.65 - lag * .65) * spd
        if not 0 < q < 1.05: continue
        x = (-.2 + 1.4 * q) * W; y = (y0 + dy * q + .02 * math.sin(q * 9 + ph)) * H; R = 26 * z * s; w = .85 * math.sin(t * (19 - 2 * z) + ph); dst = near if z > 3.4 else dark
        for d in (-1, 1): cv2.fillPoly(dst, [(np.array([[x + R * .25, y], [x + d * R * .45 - R * .1, y - R * w * .8], [x + d * R * 1.2 - R * .35, y - R * w * .45], [x + d * R * .55 - R * .35, y - R * w * .3 + R * .14], [x - R * .3, y + R * .08]]) * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
        cv2.ellipse(dst, (int(x * 16), int(y * 16)), (int(R * .48 * 16), int(R * .14 * 16)), -6, 0, 360, 1.0, -1, cv2.LINE_AA, 4)
    m = np.maximum(cv2.GaussianBlur(dark, (0, 0), 1.2 * s), cv2.GaussianBlur(near, (0, 0), 7 * s)); x, _ = _grid(W, H)
    return _mix(A, B, smooth((p * 1.5 - .25 - x / W * .6) / .3)) * (1 - .96 * m[..., None]) + .012 * m[..., None]

def lightning(A, B, p, t, **k):
    q = p - .30; f = math.exp(-abs(p - .12) * 26) * .7 + (math.exp(-q * 5.5) if q > 0 else 0) + (.8 * math.exp(-(p - .47) * 9) if p > .47 else 0)
    im = A if q < 0 else B; return im * (1 + .8 * f) + np.array([.30, .26, .22], np.float32) * f * .55

def ripple(A, B, p, t, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); dx, dy = x - W * .5, (y - H * .6) * 1.9; r = np.hypot(dx, dy) / W; front = p * 1.15; env = np.exp(-((r - front) / .13) ** 2) * math.sin(math.pi * min(max(p, 0), 1)) ** .5
    k_ = env * np.sin((r - front) * 95) * 16 * W / 1920; ux, uy = dx / (r * W + 1), dy / (r * W + 1); g = lambda I: cv2.remap(I.astype(np.float32), x + ux * k_, y + uy * k_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return _mix(g(A), g(B), smooth((front - r) / .22)) * (1 + .10 * env[..., None] * np.sin((r - front) * 95)[..., None])

def rack(A, B, p, t, **k):
    b = 1 - abs(2 * p - 1); s = A.shape[1] / 1920 * 26 * float(smooth(b)); g = lambda I: cv2.resize(cv2.GaussianBlur(cv2.resize(I, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), (0, 0), max(s / 2, .3)), (I.shape[1], I.shape[0])) if s > 1.2 else I
    return _mix(g(A), g(B), float(smooth((p - .3) / .4)))

def zoom(A, B, p, t, **k):
    H, W = A.shape[:2]
    def rush(I, z, n=9): return sum(cv2.warpAffine(I, np.float32([[zz, 0, W / 2 * (1 - zz)], [0, zz, H * .48 * (1 - zz)]]), (W, H), borderMode=cv2.BORDER_REFLECT) for zz in np.linspace(z, z + (.16 * math.sin(math.pi * p)), n)) / n
    e = p * p * (3 - 2 * p); return _mix(rush(A, 1 + .55 * e * e), rush(B, 1 + .0 + .22 * (1 - e) ** 2), float(smooth((p - .32) / .36)))

def shroud(A, B, p, t, seed=1, **k): return banner(A, B, p, t, seed, (.32, .33, .35), (.32, .33, .35))

def crack(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; r = np.random.default_rng(seed); yy = np.linspace(-.3, 1.3, 23); zig = np.cumsum(r.uniform(-1, 1, 23)); zig = (zig - np.linspace(zig[0], zig[-1], 23)) * .016 + r.uniform(-.012, .012, 23) + .5 + r.choice((-1, 1)) * .07 * (yy - .5)
    line = lambda v: np.interp(v / H, yy, zig).astype(np.float32) * W; n = _n(W, H, seed, 3); o = float(np.clip((p - .26) / .74, 0, 1)) ** 2.1; open_ = (3.5 * float(smooth(p / .26)) * s + o * W * .74); ang = math.radians(9 * o); drop = H * .10 * o
    q = float(np.clip(p / .22, 0, 1)); jolt = math.exp(-p * 16) * math.sin(p * 130) * 7 * s
    def half(sign):                                       # -1: left piece, 1: right piece
        cx, cy = W / 2 + sign * W * .25, H * 1.1; dx, dy = x - sign * open_ - cx, y - drop - cy; c, si = math.cos(sign * ang), math.sin(sign * ang); u, v = cx + dx * c + dy * si, cy - dx * si + dy * c
        u = u.astype(np.float32); v = (v + jolt).astype(np.float32); e = sign * (u - line(v)) + (n - .5) * 5 * s; m = np.clip(e / (1.4 * s) + .5, 0, 1); I = cv2.remap(A.astype(np.float32), u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        rim = np.exp(-np.clip(e, 0, None) / (5 * s)); return I * (1 - .55 * np.exp(-np.clip(e, 0, None) / (26 * s)))[..., None] + rim[..., None] * np.array([.10, .22, .34], np.float32) * (.35 + .65 * n[..., None]), m, v
    L, mL, v = half(-1); R, mR, _ = half(1); shown = np.clip((q * 1.15 * H - y) / (30 * s), 0, 1) if q < 1 else 1.0; m = np.maximum(mL, mR); under = B * (.35 + .65 * float(smooth(p * 1.15))); sh = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 34 * s); under = under * (1 - .7 * sh)[..., None]
    im = _mix(_mix(under, L, mL), R, mR); im = _mix(cv2.remap(A.astype(np.float32), x, y + jolt, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), im, np.broadcast_to(np.float32(shown), (H, W)))
    if p < .4: near = np.abs(x - line(y)); im = im + (np.exp(-near / (3 * s)) * .8 + np.exp(-near / (30 * s)) * .22)[..., None] * np.array([.35, .68, 1.0], np.float32) * np.broadcast_to(np.float32(shown), (H, W))[..., None] * float(np.clip(1 - p / .4, 0, 1)) * min(q * 3, 1)
    return im

def shaft(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); q = x / W + .42 * (y / H - .5); X0 = -.45 + 1.9 * (.35 * p + .65 * float(smooth(p))); d = q - X0; n = cv2.remap(_n(W, H, seed, 1.4), x, (y + 260 * p) % H, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    streak = .75 + .25 * np.sin(q * 70 + 6 * np.sin(q * 11) + t * .8); beam = np.exp(-(d / .085) ** 2) * streak + .45 * np.exp(-(d / .24) ** 2); im = _mix(B, A, smooth(d / .12 + .5))
    return im * (1 + .7 * beam[..., None]) + (beam * (.16 + .24 * n))[..., None] * np.array([.82, .95, 1.0], np.float32) * float(np.clip(min(p, 1 - p) * 8, 0, 1))

def ashes(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; when = (.50 * x / W + .16 * (1 - y / H) + .26 * _n(W, H, seed, .8) + .20 * _n(W, H, seed + 3, 3.5)); lo, hi = float(when.min()), float(when.max()); when = (when - lo) / (hi - lo) * .74
    e = when - p; grey = A.mean(2, keepdims=True); dead = np.clip(1 - e / .26, 0, 1) * (e > -.05); left = _mix(A, grey * np.array([.80, .84, .88], np.float32), dead * .9) * (1 - .45 * np.clip(1 - e / .05, 0, 1))[..., None]
    im = _mix(B, left, np.clip(e / .010 + .5, 0, 1)); im = im + (np.exp(-np.abs(e) / .006) * (.35 + .65 * _n(W, H, seed + 5, 5)))[..., None] * np.array([.05, .26, .85], np.float32) * .8 * float(np.clip(min(p, 1 - p) * 9, 0, 1))
    r = np.random.default_rng(seed); N = 2600; px, py, sz, ph, sp, li = r.random(N), r.random(N), r.random(N) ** 2.2, r.random(N) * 6.28, r.uniform(.6, 1.5, N), r.uniform(.16, .5, N); far, near = np.zeros((H, W, 4), np.float32), np.zeros((H, W, 4), np.float32)
    for i in range(N):
        a = p - when[min(int(py[i] * H), H - 1), min(int(px[i] * W), W - 1)]; q = a / li[i]
        if not 0 < q < 1: continue
        c = float(A[min(int(py[i] * H), H - 1), min(int(px[i] * W), W - 1)].mean()) * .9 + .05 + .10 * (i % 3); hot = i % 9 == 0
        X, Y = px[i] * W + (a * sp[i] * 1.15 + .02 * math.sin(a * 22 + ph[i])) * W, py[i] * H + (-.34 * a * sp[i] + .05 * math.sin(a * 15 + ph[i] * 2)) * H; R = (2.2 + 15 * sz[i]) * s * (1 - .5 * q); col = (.06, .30 * (1 - q) + .05, 1.0 * (1 - q) + .05) if hot else (c * 1.04, c, c * .95)
        cv2.ellipse(near if sz[i] > .55 else far, (int(X * 16), int(Y * 16)), (int(R * 16), int(R * (.25 + .5 * abs(math.sin(a * 25 + ph[i]))) * 16)), math.degrees(ph[i] + a * 12), 0, 360, tuple(map(float, (*col, 1 - q ** 2))), -1, cv2.LINE_AA, 4)
    for L, b in ((far, .6), (near, 3.5)): L = cv2.GaussianBlur(np.dstack([L[..., :3] * L[..., 3:], L[..., 3]]), (0, 0), max(b * s, .4)); im = im * (1 - L[..., 3:]) + L[..., :3]
    return im

def sketch(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; g = np.clip(cv2.cvtColor(np.clip(B, 0, 1).astype(np.float32), cv2.COLOR_BGR2GRAY) ** .6, 0, 1); soft = cv2.GaussianBlur(g, (0, 0), 1.3 * s); lines = np.clip(soft - cv2.GaussianBlur(g, (0, 0), 5 * s), 0, 1) * 7 + np.clip(cv2.GaussianBlur(g, (0, 0), 5 * s) - cv2.GaussianBlur(g, (0, 0), 16 * s), 0, 1) * 2.2
    chalk = np.clip(lines * 1.5 - .20, 0, 1) * (.35 + .65 * np.clip(_n(W, H, seed + 9, .5) * .4 + np.random.default_rng(seed).random((H, W), np.float32) * .9, 0, 1)); hatch = np.clip(np.sin((x + y * .8) * .55 / s + 5 * _n(W, H, seed, 2)) - .45, 0, 1) * np.clip(g - .42, 0, 1) * .55
    drawn = smooth((p * 2.5 - (.62 * x / W + .38 * _n(W, H, seed, .9)) - .12) / .12); filled = smooth((p * 2.6 - 1.35 - .55 * _n(W, H, seed + 2, 1.2) - .5 * np.abs(y / H - .55)) / .4)
    board = np.array([.045, .040, .038], np.float32) + ((chalk + hatch) * drawn)[..., None] * np.array([.80, .84, .86], np.float32)
    return _mix(_mix(A, board, float(smooth(p / .26))), B + (chalk * (1 - filled) * .5)[..., None], filled)

def _ice(W, H, seed):
    """Feathers of ice, drawn once: bright where a crystal is."""
    if ("ice", W, H, seed) not in _c:
        r = np.random.default_rng(seed); im = np.zeros((540, 960), np.float32)
        def grow(x, y, a, n, w):
            if n < 5: return
            x1, y1 = x + math.cos(a) * n, y + math.sin(a) * n; cv2.line(im, (int(x * 16), int(y * 16)), (int(x1 * 16), int(y1 * 16)), w, 1, cv2.LINE_AA, 4); k = int(n / 7)
            for i in range(1, k + 1):
                q = i / (k + .5)
                for s in (-1, 1): grow(x + (x1 - x) * q, y + (y1 - y) * q, a + s * 1.02 + r.normal(0, .05), n * .40 * (1.1 - q) * r.uniform(.7, 1.2), w * .8)
        for _ in range(210): grow(r.uniform(-20, 980), r.uniform(-20, 560), r.uniform(0, 6.28), r.uniform(26, 105), r.uniform(.35, .9))
        _c["ice", W, H, seed] = cv2.resize(im + .6 * cv2.GaussianBlur(im, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_CUBIC)
    return _c["ice", W, H, seed]

def frost(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; ice = _ice(W, H, seed); n = _n(W, H, seed, 1.1); edge = 1 - np.minimum(np.minimum(x, W - x) / W * 2, np.minimum(y, H - y) / H * 1.6 + .1)     # 1 at the edges, 0 in the middle
    come = np.clip(.62 * (1 - edge) + .38 * n - .22 * np.clip(ice, 0, 1), 0, 1); on = smooth((p * 2.35 - come) / .16); off = smooth((p * 2.5 - 1.30 - (.60 * edge + .50 * n)) / .18); m = on * (1 - off)
    im = _mix(A, B, float(smooth((p - .40) / .2))); small = cv2.resize(im.astype(np.float32), (W // 8, H // 8), interpolation=cv2.INTER_AREA); soft = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.6), (W, H), interpolation=cv2.INTER_CUBIC)
    tone = float(np.clip(im.mean() * 1.1 + .10, .12, .42)); glass = soft * .55 + np.array([1.12, 1.0, .86], np.float32) * tone * (.34 + .30 * n + .62 * np.clip(ice, 0, 1.3))[..., None]
    rim = np.clip(on * (1 - on) * 4, 0, 1) * (1 - off) + np.clip(off * (1 - off) * 4, 0, 1) * on; return _mix(im, glass, m) + (rim * np.clip(ice, 0, 1) * .5)[..., None] * np.array([1, .92, .8], np.float32)

def whiteout(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; c = float(smooth(min(p, 1 - p) * 2.6)); wind = lambda q, sx, sy, v: cv2.remap(_n(W, H, q, 1.0), np.abs((x * sx + y * .30 - v * t * W) % (2 * W) - W).astype(np.float32), (y * sy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    g = wind(seed, .45, 1.3, .50) * .6 + wind(seed + 4, .8, 2.2, .85) * .4; a = np.clip((g - .5) * 2.2 - .35 + 1.5 * c, 0, 1) * c; im = _mix(A, B, float(smooth((p - .36) / .28))); tone = float(np.clip(im.mean() * 1.3 + .10, .14, .42))
    im = _mix(im, np.array([1.08, 1.0, .92], np.float32) * tone * (.55 + .95 * g[..., None]), a * .96); r = np.random.default_rng(seed); near, far = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    for i in range(900):
        z = .25 + r.random() ** 3 * 2.4; X = ((r.random() + t * (.45 + .45 * z)) % 1.2 - .1) * W; Y = ((r.random() + t * .16 * z + .03 * math.sin(t * 5 + i)) % 1.1 - .05) * H; v = r.uniform(.25, .8); cv2.ellipse(near if z > 1 else far, (int(X * 16), int(Y * 16)), (int((5 + 7 * z) * z * s * 16) + 8, int(1.9 * z * s * 16) + 6), 14, 0, 360, v, -1, cv2.LINE_AA, 4)
    return im + ((cv2.GaussianBlur(far, (0, 0), .9 * s + .2) + .55 * cv2.GaussianBlur(near, (0, 0), 4 * s)) * c * .6)[..., None] * np.array([1, .96, .9], np.float32)

def leaves(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; r = np.random.default_rng(seed); s = W / 1920; far, near = np.zeros((H, W, 4), np.float32), np.zeros((H, W, 4), np.float32); shape = np.array([[-1, 0], [-.6, -.34], [-.1, -.46], [.45, -.30], [1, .02], [.45, .32], [-.1, .44], [-.6, .30]]); x, y = _grid(W, H)
    for i in range(330):
        z = .5 + r.random() ** 2 * 4.6; y0, lag, ph, spd, dy, g, h = r.random() * 1.2 - .1, r.random(), r.random() * 6.28, r.uniform(.85, 1.3), r.uniform(-.2, .16), r.uniform(.35, 1), r.random(); q = (p * 1.7 - lag * .7) * spd
        if not 0 < q < 1.05: continue
        X = (-.25 + 1.5 * q) * W; Y = (y0 + dy * q + .05 * math.sin(q * 8 + ph)) * H; R = 15 * z * s; a = t * (2 + 3 * h) + ph; f = .2 + .8 * abs(math.sin(a * 1.4)); ca, sa = math.cos(a), math.sin(a)
        pts = shape * [R, R * f] @ np.array([[ca, sa], [-sa, ca]]) + [X, Y]; col = np.array([(.04, .14, .36), (.05, .24, .52), (.04, .09, .30), (.06, .17, .28)][i % 4]) * g * (.6 + .6 * f); cv2.fillPoly(near if z > 3 else far, [(pts * 16).astype(np.int32)], (*map(float, col), 1.0), cv2.LINE_AA, 4)
    im = _mix(A, B, smooth((p * 1.55 - .28 - x / W * .6 - .12 * _n(W, H, seed, 1.5)) / .22))
    for L, b in ((far, .8), (near, 5)): L = cv2.GaussianBlur(np.dstack([L[..., :3] * L[..., 3:], L[..., 3]]), (0, 0), max(b * s, .4)); im = im * (1 - L[..., 3:]) + L[..., :3]
    return im

def wash(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; r = np.random.default_rng(seed); line = lambda n, sd: cv2.resize(np.random.default_rng(sd).random((1, n), np.float32), (W, 1), interpolation=cv2.INTER_CUBIC)[0]
    lag = .62 * line(6, seed) + .38 * line(19, seed + 1); lag = (lag - lag.min()) / (lag.max() - lag.min()); sheet = lambda q, sx, sy, v: cv2.remap(_n(W, H, q, 1.0), (np.abs((x * sx) % (2 * W) - W)).astype(np.float32), np.abs((y * sy - v * t * H) % (2 * H) - H).astype(np.float32), cv2.INTER_LINEAR)
    run = sheet(seed + 4, 2.1, .16, .30) * .6 + sheet(seed + 5, 4.3, .30, .55) * .4; run = cv2.GaussianBlur(run, (0, 0), 3 * s + .3); gx = cv2.Sobel(run, cv2.CV_32F, 1, 0, ksize=5) * (W / 960); gy = cv2.Sobel(run, cv2.CV_32F, 0, 1, ksize=5) * (W / 960); n = max(float(np.abs(gx).std()) * 2.5, 1e-4); gx, gy = np.clip(gx / n, -1.5, 1.5), np.clip(gy / n, -1.5, 1.5)
    d = (p * 1.9 - .28 - .42 * lag)[None] - y / H * .92 + .16 * (run - .5); c = float(np.clip(min(p, 1 - p) * 7, 0, 1)); film = np.exp(-np.abs(np.where(d > 0, d / .42, d / .20))) * c         # the sheet of water: thin ahead of the front, long behind it
    def through(I, pull): return cv2.remap(I.astype(np.float32), (x + gx * film * 34 * s).astype(np.float32), (y + gy * film * 22 * s - pull).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    sag = np.clip((d + .34) / .34, 0, 1.4) ** 2 * H * .085 * (.5 + run); a, b = through(A, sag), through(B, film * 26 * s); m = smooth(d / .20 + .5); im = _mix(a, b, m); soft = cv2.GaussianBlur(cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3 * s + .5)
    im = _mix(im, cv2.resize(soft, (W, H), interpolation=cv2.INTER_LINEAR), np.clip(film * .75, 0, .75).astype(np.float32)); tone = float(np.clip(im.mean() * 1.1 + .08, .10, .42)); im = im * (1 + .16 * film * np.clip(-gx, -1, 1))[..., None] + (film * np.clip(gx - .35, 0, 1) ** 1.5 * tone * .62)[..., None] * np.array([1.06, 1, .95], np.float32); drops = np.zeros((H, W), np.float32)
    for i in range(170):
        X0, v, q = r.random() * W, r.uniform(1.6, 3.0), r.random(); Y0 = ((q + t * v) % 1.25 - .1) * H; L = r.uniform(30, 110) * s; cv2.line(drops, (int(X0 * 16), int(Y0 * 16)), (int((X0 - .06 * L) * 16), int((Y0 - L) * 16)), r.uniform(.15, .5), max(int(r.uniform(1, 2.6) * s + .5), 1), cv2.LINE_AA, 4)
    return im + (cv2.GaussianBlur(drops, (0, 0), .9 * s + .2) * tone * .8 * c)[..., None]

def _iron(W, H, seed):
    if ("iron", W, H, seed) in _c: return _c["iron", W, H, seed]
    S = W / 1920; h = int(H * 1.16); col = np.zeros((h, W, 3), np.float32); al = np.zeros((h, W), np.float32); yy, xx = np.mgrid[0:h, 0:W].astype(np.float32); rust = cv2.resize(_n(W, H, seed, .8), (W, h)); grain = cv2.resize(_n(W, H, seed + 1, 7), (W, h)); foot = h - 96 * S
    def bar(c, w, m, along):                                # a round iron bar: lit from the upper left
        u = c / w; a = np.clip((w - np.abs(c)) / (1.2 * S), 0, 1) * m; lum = .045 + .20 * np.clip(1 - ((u + .38) / .62) ** 2, 0, 1) ** 1.6 + .05 * np.clip((u - .7) / .3, 0, 1); lum = lum * (.55 + .75 * grain); R = np.clip(rust * 2.4 - 1.25, 0, 1) * .5
        k = (lum[..., None] * ((1 - R)[..., None] * np.array([1.12, 1.02, .95], np.float32) + R[..., None] * np.array([.35, .72, 1.55], np.float32))).astype(np.float32); col[:] = col * (1 - a[..., None]) + k * a[..., None]; al[:] = np.maximum(al, a)
    for i in range(7): cy = (i + .35) * 190 * S; bar(yy - cy, 19 * S, (yy < foot).astype(np.float32), xx)
    for i in range(10):
        cx = (i + .5) * W / 10; tip = np.clip((h - yy) / (96 * S), 0, 1); w = np.where(yy < foot, 27 * S, 27 * S * tip * (1 + .5 * np.sin(np.clip(tip, 0, 1) * math.pi)) + .01); bar(xx - cx, w, 1.0, yy)
        for j in range(7):
            cy = (j + .35) * 190 * S; R = np.hypot(xx - cx, yy - cy); a = np.clip((15 * S - R) / (1.2 * S), 0, 1); l = np.clip(.10 + .24 * np.clip(1 - np.hypot(xx - cx + 5 * S, yy - cy + 6 * S) / (13 * S), 0, 1), 0, 1); col[:] = col * (1 - a[..., None]) + (l * a)[..., None] * np.array([1.1, 1, .92], np.float32)
    _c["iron", W, H, seed] = np.dstack([col, al]); return _c["iron", W, H, seed]

def gate(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; s = W / 1920; g = _iron(W, H, 1); h = g.shape[0]; hit, up = .30, .56; after = p - hit
    low = (min(p / hit, 1) ** 2.3) if p < up else 1 - float(smooth((p - up) / (1 - up))) ** 1.15; bounce = .022 * abs(math.sin(after * 34)) * math.exp(-after * 22) if 0 < after < up - hit else 0
    top = int(round((low - bounce) * h * 1.02 - h * 1.02 + (H - h) * 0)); jolt = math.exp(-after * 15) * math.sin(after * 120) * 11 * s if after > 0 else 0
    im = _mix(A, B, float(smooth((p - hit - .03) / .22))); dim = 1 - .55 * float(smooth(1 - abs(p - .44) / .22)); im = im * dim; iron = np.zeros((H, W, 4), np.float32); y0, y1 = max(top, 0), min(top + h, H)
    if y1 > y0: iron[y0:y1] = g[y0 - top:y1 - top]
    v = abs(low - (min(max(p - .02, 0) / hit, 1) ** 2.3)) * h if p < hit else 0
    if v > 2: iron = cv2.blur(iron, (1, max(int(v * .5), 1)))
    sh = cv2.GaussianBlur(np.roll(iron[..., 3], (int(16 * s), int(22 * s)), (0, 1)), (0, 0), 16 * s); im = im * (1 - .6 * sh)[..., None]; im = im * (1 - iron[..., 3:]) + iron[..., :3] * (.75 + .6 * float(np.clip(im.mean() * 2, 0, 1)))
    if jolt: im = cv2.warpAffine(im.astype(np.float32), np.float32([[1, 0, jolt * .4], [0, 1, jolt]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    if 0 < after < .3:
        r = np.random.default_rng(seed); L = np.zeros((H, W, 3), np.float32); a = after * 3.2; X, Y = _grid(W, H)
        for i in range(260):
            cx = (int(r.random() * 10) + .5) * W / 10; an = r.uniform(-math.pi, 0); sp = r.uniform(200, 1500) * s; life = r.uniform(.12, .7); q = a / life
            if q > 1: continue
            x0 = cx + math.cos(an) * sp * a; yy = H * .99 + math.sin(an) * sp * a + 900 * s * a * a; dx, dy = math.cos(an) * sp * .018, (math.sin(an) * sp + 1800 * s * a) * .018; cv2.line(L, (int(x0 * 16), int(yy * 16)), (int((x0 - dx) * 16), int((yy - dy) * 16)), tuple(float(c) * (1 - q) for c in (.25, .62, 1.0)), max(int(2.2 * s + .5), 1), cv2.LINE_AA, 4)
        dust = np.clip(1 - (H - Y) / (H * (.10 + .45 * a)), 0, 1) ** 1.4 * _n(W, H, seed + 7, 1.2) * math.exp(-after * 9) * .42; im = im * (1 - dust[..., None]) + dust[..., None] * np.array([.34, .37, .40], np.float32) + L + cv2.GaussianBlur(L, (0, 0), 7 * s) * .8
    return im

def charge(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; w, h = W // 2, H // 2; s = W / 1920; x, y = _grid(w, h); u, v = x / w, y / h; way = 1 if seed % 2 else -1; run = p * 1.1
    def n(i, k, sx, sy):                              # noise that repeats without a seam, so it can stream past
        c = _c.setdefault(("t", seed + i), cloud(512, seed + i)); z = 512 / w * k; return cv2.remap(c, (((x - way * run * sx * w) * z) % 512).astype(np.float32), (((y + run * sy * h) * z) % 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    big = n(1, .5, 1.5, .10); warp = (n(2, .5, 1.8, .2) - .5) * w * .09; puff = cv2.remap(.58 * n(3, .55, 1.9, .22) + .26 * n(4, .95, 2.3, .34) + .16 * n(5, .25, 2.8, .5), (x + warp).astype(np.float32), (y + warp * .7).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    puff = (puff - puff.mean()) / (puff.std() + 1e-4); big = (big - big.mean()) / (big.std() + 1e-4); q = u if way > 0 else 1 - u; mid = -.95 + p * 2.9                        # the wall of dust: higher at the ground, ragged in front, thin behind
    side = q - mid; wall = np.minimum((.62 - side) / .30, (.80 + side) / .40) + .16 * puff + .20 * big + .35 * (v - .55); a = smooth(wall); a = a * float(np.clip(min(p, 1 - p) * 10, 0, 1))
    z = cv2.GaussianBlur((puff * .6 + big * .5).astype(np.float32), (0, 0), 1.6 * s + .3); light = np.clip(.78 - cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=5) * -.030 * (w / 960) + .10 * puff - .42 * (v - .4), .22, 1.35)
    tone = np.clip((A.mean((0, 1)) + B.mean((0, 1))) * .5, .12, .34); earth = (tone * .45 + np.array([.15, .205, .26], np.float32) * .62)[None, None] * light[..., None]
    im = _mix(A, B, cv2.resize(smooth((-side + .04 * puff + .02) / .16 + .5).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)); im = _mix(im, cv2.resize(earth.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .985)
    r = np.random.default_rng(seed); near, sharp = np.zeros((h, w), np.float32), np.zeros((H, W), np.float32)
    for i in range(420):                              # clods and stones thrown up by the feet
        at, life, z0 = r.uniform(-.05, .80), r.uniform(.16, .42), r.random(); e = (p - at) / life; x0 = -.95 + at * 2.9 + r.uniform(.1, .75); y0, vx, vy, size = r.uniform(.80, 1.15), r.uniform(.3, 1.5), r.uniform(-2.6, -.7), 1.2 + r.pareto(1.9) * 2.2
        if not 0 < e < 1: continue
        X, Y = x0 + vx * life * e, y0 + vy * life * e * 1.6 + 2.6 * (life * e * 1.6) ** 2; dx, dy = vx * .016, (vy + 5.2 * life * e * 1.6) * .026; X, dx = (X, dx) if way > 0 else (1 - X, -dx)
        if z0 < .10: cv2.circle(near, (int(X * w * 16), int(Y * h * 16)), int(min(size * 3.4, 26) * s * 8), 1, -1, cv2.LINE_AA, 4)
        else:
            R = min(size, 12) * s; ang = r.uniform(0, 6.3) + e * r.uniform(-9, 9); c = np.linspace(0, 2 * math.pi, 7, endpoint=False); rough = r.uniform(.6, 1.15, 7); pts = np.stack([np.cos(c) * R * rough, np.sin(c) * R * rough * .75], 1); pts = pts @ np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]]); far = r.uniform(.6, 1)
            at0 = np.array([X * W, Y * H]); hull = np.concatenate([pts + at0, pts * .55 + at0 - [dx * W * .5, dy * H * .5]]).astype(np.float32); cv2.fillConvexPoly(sharp, np.int32(cv2.convexHull(hull) * 16), far, cv2.LINE_AA, 4)
    bits = np.maximum(cv2.GaussianBlur(sharp, (0, 0), 1.1 * s + .2), cv2.resize(cv2.GaussianBlur(near, (0, 0), 5 * s + .3), (W, H), interpolation=cv2.INTER_LINEAR) * .8); im = _mix(im, np.broadcast_to(np.array([.045, .062, .085], np.float32), A.shape), bits)
    j = math.sin(math.pi * p) ** 2 * 7 * s; return cv2.warpAffine(im.astype(np.float32), np.float32([[1, 0, j * math.sin(t * 47)], [0, 1, j * math.sin(t * 61 + 1)]]), (W, H), borderMode=cv2.BORDER_REFLECT)

def wheel(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); s = W / 1920; cx, cy = W * .5, H * .56; dx, dy = x - cx, y - cy; far = np.hypot(dx, dy); edges = [0, 190, 370, 560, 770, 1000, 1500]; out = np.zeros_like(A, np.float32)
    for i in range(6):
        lag = .16 * i / 5; q = float(np.clip((p - lag) / (1 - .16), 0, 1)); e = lambda q: q * q * q * (q * (6 * q - 15) + 10); way = (1 if i % 2 else -1) * (150 - 11 * i); a0 = e(q) * way; speed = (e(min(q + .012, 1)) - e(max(q - .012, 0))) * way; n = int(np.clip(abs(speed) * 1.3, 1, 9)); b = float(smooth((q - .40) / .20)); R0, R1 = edges[i] * s, edges[i + 1] * s
        ring = np.clip((far - R0) / 1.5 + .5, 0, 1) * np.clip((R1 - far) / 1.5 + .5, 0, 1) if i else np.clip((R1 - far) / 1.5 + .5, 0, 1); im = np.zeros_like(A, np.float32)
        for j in range(n):
            a = a0 + speed * ((j + .5) / n - .5)
            for pic, weight, turn in ((A, 1 - b, a), (B, b, a - way)):
                if weight > 0:
                    M = cv2.getRotationMatrix2D((cx, cy), turn, 1 + .10 * math.sin(math.pi * q)); im += cv2.warpAffine(pic.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * (weight / n)
        c = float(smooth(min(q, 1 - q) * 6)); lip = np.exp(-np.abs(far - R1 + 9 * s) / (9 * s)) * .75 + np.exp(-np.abs(far - R0 - 3 * s) / (3 * s)) * (i > 0) * .5; shine = np.exp(-np.abs(far - R0 - 6 * s) / (2.2 * s)) * (i > 0) * np.clip(-dy / np.maximum(far, 1) * .8 + dx / np.maximum(far, 1) * .3, 0, 1)
        out += (im * (1 - c * np.clip(lip, 0, .9))[..., None] + (shine * c * .30)[..., None] * np.array([.75, .85, .95], np.float32)) * ring[..., None]
    return out

def snuff(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; s = W / 1920; x, y = _grid(W, H); cx, cy = W * .5, H * .62; far = np.hypot(x - cx, (y - cy) * 1.25) / W; shake = 1 + .05 * math.sin(t * 23) + .04 * math.sin(t * 37 + 1)
    def lit(pic, R, warm):                            # only what the candle still reaches
        m = np.clip(1 - far / max(R * shake, 1e-3), 0, 1) ** 1.3 if R < 3 else np.ones((H, W), np.float32); m = m * min(R * 6, 1); tint = np.array([.62, .88, 1.10], np.float32) * warm + (1 - warm); return pic * m[..., None] * tint
    def reach(q): return float(.07 + 2.4 * q ** 1.7 + (3 if q > .985 else 0))
    if p < .48: q = 1 - p / .48; im = _mix(lit(A, reach(q), 1 - q), A, float(smooth((q - .72) / .28))) * min(q * 5, 1)
    else: q = (p - .52) / .48; im = np.zeros_like(A) if q <= 0 else _mix(lit(B, reach(q), (1 - q) * .55), B, float(smooth((q - .60) / .40))) * min(q * 5, 1)
    a = math.sin(math.pi * float(np.clip((p - .22) / .60, 0, 1))) ** 1.3                                                       # the thread of smoke it leaves
    if a > .01:
        L = np.zeros((H, W), np.float32); n = 90; up = np.linspace(0, 1, n) * min((p - .22) * 2.6, 1); sway = (np.sin(up * 9 - t * 3.2 + seed) * 26 + np.sin(up * 21 - t * 5.1) * 11) * up * s; pts = np.stack([cx + sway, cy - up * H * .66], 1)
        for i in range(n - 1): cv2.line(L, tuple(int(v * 16) for v in pts[i]), tuple(int(v * 16) for v in pts[i + 1]), float((1 - up[i]) ** .8), max(int((2 + 16 * up[i]) * s), 1), cv2.LINE_AA, 4)
        L = cv2.GaussianBlur(L, (0, 0), 3.5 * s + .3) * .55 + cv2.GaussianBlur(L, (0, 0), 14 * s) * .6; im = im + (np.minimum(L, 1) * a * .42)[..., None] * np.array([.95, .88, .84], np.float32)
    glow = math.exp(-((p - .47) / .10) ** 2); im = im + (np.exp(-np.hypot(x - cx, y - cy) / (5 * s)) * glow * .9 + np.exp(-np.hypot(x - cx, y - cy) / (40 * s)) * glow * .18)[..., None] * np.array([.10, .42, 1.0], np.float32)
    return im

def flames(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; w, h = W // 2, H // 2; x, y = _grid(w, h); u, v = x / w, 1 - y / h; c = _c.setdefault(("f", seed), [cloud(512, seed * 7 + i) for i in range(4)])
    def n(i, fx, fy, up, side=0): return cv2.remap(c[i], ((u * fx + side) * 512 % 512).astype(np.float32), (((-v * fy) + t * up) * 512 % 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    warp = (n(0, .9, .45, .75) - .5) * .22; u = u + warp * np.clip(v + .3, 0, 1); z = .52 * n(1, 1.6, .42, 1.15) + .30 * n(2, 3.4, .95, 1.75, .3) + .18 * n(3, 6.5, 2.0, 2.4, .6); z = np.clip((z - z.mean()) / (z.std() + 1e-4), -2.4, 2.4)
    top, foot = -.30 + 2.25 * p, -1.20 + 2.80 * p; f = np.minimum((top - v) / .50, (v - foot) / .42) + .21 * z; heat = np.clip(f, 0, 1.25); a = smooth(heat / .34); mid = (top + foot) / 2 + .12 * z
    im = _mix(A, B, cv2.resize(smooth((mid - v) / .22 + .5).astype(np.float32), (W, H))); body = np.clip(heat / 1.25, 0, 1) * np.clip(.80 + .20 * z, .3, 1.2)
    fire = np.dstack([.02 + .30 * body ** 3.2, .06 + .68 * body ** 1.5, .30 + .78 * body ** .62]); g = cv2.GaussianBlur((a * body).astype(np.float32), (0, 0), w * .03)
    up = lambda q: cv2.resize(q.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); im = _mix(im, up(fire), up(a) * .93); im = im + up(g)[..., None] * np.array([.02, .13, .34], np.float32) * (1 - up(a)[..., None] * .7)
    r = np.random.default_rng(seed); L = np.zeros((H, W, 3), np.float32); s = W / 1920                                         # sparks ahead of the fire
    for i in range(170):
        at, life = r.uniform(0, .75), r.uniform(.18, .4); e = (p - at) / life; x0, y0 = r.random(), -.42 + 2.35 * at - .35; sw, ph, rise = r.uniform(.005, .03), r.uniform(0, 6), r.uniform(.7, 1.5)
        if 0 < e < 1: X, Y = x0 + sw * math.sin(e * 7 + ph), 1 - (y0 + rise * e); q = (1 - e) * min(e * 8, 1); cv2.line(L, (int(X * W * 16), int(Y * H * 16)), (int((X - sw * .1) * W * 16), int((Y + .012 * rise) * H * 16)), (.14 * q, .52 * q, 1.0 * q), max(int(r.uniform(1.2, 3.6) * s + .5), 1), cv2.LINE_AA, 4)
    return im + L + cv2.GaussianBlur(L, (0, 0), 6 * s) * .8

def strings(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; s = W / 1920; x, y = _grid(W, H); N = 46; gap = W / N; way = 1 if seed % 2 else -1; bow = np.sin(math.pi * np.clip(y / H, 0, 1)).astype(np.float32); i = np.clip(np.floor(x / gap), 0, N - 1)
    late = (i / (N - 1) if way > 0 else 1 - i / (N - 1)) * .46; q = np.clip((p - late) / .54, 0, 1); env = np.exp(-q * 4.2) * np.clip(q * 14, 0, 1) * np.clip((1 - p) * 6, 0, 1)
    dx = (env * 15 * s * bow * np.sin(q * 40 + i * 1.9)).astype(np.float32); off = x - dx - i * gap - gap / 2; b = smooth((q * .78 - np.abs(off) / gap) / .10 + .5 * 0)                   # the new place opens along every string
    P = cv2.remap(A.astype(np.float32), x - dx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); Q = cv2.remap(B.astype(np.float32), x - dx, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); im = _mix(P, Q, b.astype(np.float32))
    blur = 1 + env * 5; line = np.exp(-(off / (1.5 * s * blur)) ** 2) / blur ** .5; seen = np.clip(q * 12, 0, 1) * np.clip((1 - q) * 1.6, 0, 1); shine = .30 + .70 * np.exp(-((y / H - .5 - .35 * np.sin(i * 2.3)) / .22) ** 2)
    return im * (1 - .45 * seen * np.exp(-((off - 3 * s) / (3 * s)) ** 2))[..., None] + (line * seen * shine * .85)[..., None] * np.array([.86, .93, 1.0], np.float32)

def shade(A, B, p, t, seed=1, **k):
    H, W = A.shape[:2]; x, y = _grid(W, H); way = 1 if seed % 2 else -1; u = x / W if way > 0 else 1 - x / W; n = _n(W, H, seed + 2, .7); side = u + .30 * (y / H - .5) + .42 * (n - .5); mid = -.75 + 2.5 * p
    dark = smooth((.62 - np.abs(side - mid)) / .50).astype(np.float32) * .80; sun = np.exp(-((side - mid + .86) / .20) ** 2) * .16 * math.sin(math.pi * p); im = _mix(A, B, smooth((mid - side) / .42 + .5).astype(np.float32))
    return im * (1 - dark[..., None] * np.array([.94, .98, 1.0], np.float32)) * (1 + sun[..., None])

ALL = {f.__name__: f for f in (fade, mist, burn, depth, banner, crows, lightning, ripple, rack, zoom, crack, shaft, shroud, ashes, sketch, frost, whiteout, leaves, wash, gate, charge, wheel, snuff, flames, strings, shade)}
````
