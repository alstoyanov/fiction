# The Grail of Silence: what each song shows, and when. Shared descriptions are always the same words, so the same person or thing comes back.
# Camelot, the hall, the round table, the throne, the crown and the lake use the exact words of Crown of Avalon: the quest happens in the same world, between its golden age and its fall.
import json, pathlib
ROOT = pathlib.Path(__file__).parent.parent
ARTHUR = "King Arthur, a man of about forty with dark-blond hair and a short beard touched with grey, in steel mail under a deep blue surcoat and a crimson cloak"
LANCE = "Sir Lancelot, a tall knight of about thirty with shoulder-length black hair and a short black beard, in burnished steel armour under a white surcoat"
PERC = "Sir Percival, a young knight of about nineteen with untidy fair hair and an open beardless face, in plain dull steel mail under a faded green surcoat"
GALA = "Sir Galahad, a young knight of about twenty with short pale-gold hair and calm grey eyes, clean-shaven, in polished silver-white armour under a plain white surcoat"
GUIN = "Guinevere, a woman of about twenty-five with long auburn hair in loose braids, in an emerald-green silk gown with gold embroidery and a thin gold circlet"
BEARER = "the Grail bearer, a tall slender woman in a long flowing white gown and a white veil, her face hidden in soft light"
GRAIL = "the Grail, a simple wide cup of pale gold on a short stem, without jewels or engraving, glowing with a soft white-gold light"
CHAPEL = "a tiny ancient chapel of rough grey stone with a single dark arched doorway, alone in a clearing of tall dark pines"
INSIDE = "the bare interior of a tiny ancient stone chapel, a plain block of stone at the far end, one narrow window letting in a single shaft of white light"
POOL = "a perfectly still black pool in a clearing of a dark forest"
CRAG = "a dark castle of black stone on a high crag above a dead plain"
TABLE = "a huge round table of pale carved stone ringed by tall oak chairs"
CROWN = "a plain gold crown with five tall points"
CASTLE = "Camelot, a pale stone castle with one tall central tower, on a steep lone hill above a river bend"
THRONE = "a carved oak throne with dragon-headed armrests on three stone steps"
HALL = "the great hall of Camelot, tall stone arches hung with crimson and gold banners"
ROUND = "the round hall of Camelot, a circular stone hall with tall arched windows"
LAKE = "a vast still lake under silver mist, with a green island and an old apple orchard rising from the mist far out on the water"
KNIGHTS = "knights in bright steel and surcoats of crimson, sapphire, emerald and gold"
C, R, L = "C", "R", "L"
def cap(s): return s[0].upper() + s[1:]

# References: made first, attached wherever the words appear
REFS = [("A", "King Arthur", "A portrait of " + ARTHUR + ", wearing " + CROWN + ", seen from the waist up in three-quarter view, in a plain dark stone room, warm golden light from one side."),
        ("B", "Lancelot", "A portrait of " + LANCE + ", seen from the waist up in three-quarter view, in a plain dark stone room, warm light from one side."),
        ("C", "Percival", "A portrait of " + PERC + ", seen from the waist up in three-quarter view, in a plain dark stone room, soft daylight from one side."),
        ("D", "Galahad", "A portrait of " + GALA + ", seen from the waist up in three-quarter view, in a plain dark stone room, soft white light from one side."),
        ("E", "the Grail bearer", "A portrait of " + BEARER + ", seen from the waist up, in a plain dark stone room, the light seeming to come from her."),
        ("F", "the Grail", "Close view of " + GRAIL + ", standing on a block of dark stone, the whole cup in the frame, deep darkness around it."),
        ("G", "the chapel", cap(CHAPEL) + ", seen from the edge of the clearing at blue twilight."),
        ("H", "Guinevere", "A portrait of " + GUIN + ", seen from the waist up in three-quarter view, in a plain dark stone room, soft candlelight from one side."),
        ("I", "Camelot", cap(CASTLE) + ", seen from across the river in clear morning light, green fields and a road leading up to the gate.")]
ATTACH = [("King Arthur, a man", "A"), ("Sir Lancelot, a tall knight", "B"), ("Sir Percival, a young knight", "C"), ("Sir Galahad, a young knight", "D"), ("the Grail bearer, a tall", "E"),
          ("the Grail, a simple wide cup", "F"), ("tiny ancient chapel of rough grey stone", "G"), ("bare interior of a tiny ancient stone chapel", "G"), ("Guinevere, a woman", "H"), ("Camelot, a pale stone castle", "I")]

def P(s):
    """'0:a 4:b >12:c 9+3:d t20:e' -> [("0","a"),("=4","b"),(">=12","c"),("=9+3","d"),("t20","e")]: at a line, after it, into it, or at a time"""
    out = []
    for x in s.split():
        w, k = x.split(":")
        out.append((w if w == "0" or w[0] == "t" else (">=" + w[1:]) if w[0] == ">" else "=" + w, k))
    return out
# Every song has the same shape: intro, verse, pre-chorus, chorus, verse, pre-chorus, chorus, verse, bridge, final chorus, outro.
# One shot every two lines: the intro, lines 1-3-5-7 of each verse and chorus, the first line of a pre-chorus and the outro, lines 1 and 3 of the bridge.
EVERY = {"intro": [], "verse": [0, 2, 4, 6], "pre-chorus": [0], "chorus": [0, 2, 4, 6], "final chorus": [0, 2, 4, 6], "bridge": [0, 2], "outro": [0]}
def S(slug, keys):
    L = json.load(open(ROOT / slug / "lyrics.json", encoding="utf-8")); runs = []
    for c in L:
        if not runs or runs[-1][0] != c["section"]: runs.append((c["section"], []))
        runs[-1][1].append(c["id"])
    at = ["0"] + [str(ids[i]) for sec, ids in runs for i in EVERY[sec.rstrip(" 0123456789")] if i < len(ids)]
    keys = keys.split(); assert len(keys) == len(at), (slug, len(keys), len(at))
    return P(" ".join(f"{a}:{k}" for a, k in zip(at, keys)))

A = {}
A[1] = dict(slug="01-the-empty-throne", title="The Empty Throne", place="Camelot at dusk, whole and hollow",
 light="Deep blue dusk and fading gold, long shadows, one pale light far away",
 idea="Nothing is broken, and yet something is gone. The fire burns, the banners hang, the table stands, and no one sits at it. Arthur sits alone on his throne. Far off, beyond the windows, a pale light has begun to glow. The song ends with the doors of the hall open and a road leading away.",
 imgs=[("hall", f"{cap(HALL)}, empty at dusk, the last gold light falling through high windows, long shadows across the stone floor, low in the frame.", C),
  ("fire", "A great stone hearth with a low fire burning in the corner of an empty hall, at the far left of the frame, deep blue shadows beyond.", R),
  ("banners", "Crimson and gold banners hanging perfectly still from tall stone arches, seen from below, at the far right of the frame, dusk light on their folds.", L),
  ("table", f"{cap(TABLE)}, in {ROUND}, every chair empty, one shaft of gold light falling across the stone, low in the frame.", C),
  ("chairs", "Close view of a row of tall empty oak chairs around a round stone table, one pushed back as if someone has just left, at the far left of the frame.", R),
  ("crown", f"{cap(CROWN)} resting on a deep blue velvet cushion on a stone ledge, unworn, at the far right of the frame, candlelight on the gold.", L),
  ("window", "A tall arched window of a dark castle hall at night, and far beyond it, over the dark hills, a single pale white-gold glow, at the far left of the frame.", R),
  ("throne", f"{cap(THRONE)}, empty, in the dim great hall, a shaft of pale light falling on its seat, low in the frame.", C),
  ("arm", "Close view of the dragon-headed oak armrest of an empty throne, dust on the carving, at the far left of the frame, a pale light beyond.", R),
  ("castle", f"{cap(CASTLE)}, at deep blue dusk, a few windows lit, the river below still, low in the frame.", C),
  ("feast", "A long feast table in a candlelit hall laid with untouched food and full goblets, the benches empty, at the far left of the frame.", R),
  ("minstrel", "A minstrel sitting alone on a bench in the corner of a great hall, a harp resting silent against his shoulder, at the far right of the frame, candlelight.", L),
  ("knights", f"{cap(KNIGHTS)}, sitting in silence around a round stone table, each looking into the distance, their faces lit by candles, low in the frame.", C),
  ("flame", "A tiny far-off flame of white light on a dark moor at night, seen from the top of a castle wall, low in the frame, deep blue sky full of stars.", C),
  ("arthur", f"{ARTHUR}, sitting alone on {THRONE} in the dim great hall, his chin on his hand, at the far right of the frame.", L),
  ("face", f"Close view of the face of {ARTHUR}, thoughtful, eyes lowered, warm candlelight on one side, at the far left of the frame.", R),
  ("doors", "The great doors of a castle hall standing open onto a pale dawn, light spreading across the stone floor, low in the frame.", C),
  ("road", f"A long empty road leading away from {CASTLE} into misty hills at dawn, low in the frame.", C)],
 plan=S("01-the-empty-throne", "hall fire banners table chairs window throne crown arm castle feast minstrel knights flame window throne crown arm castle "
        "arthur face window crown crown flame doors road throne flame road"))

A[2] = dict(slug="02-the-vision-of-the-grail", title="The Vision of the Grail", place="The round hall of Camelot at night",
 light="Candle gold, then a white-gold light that fills the hall",
 idea="The knights sit in a silence so deep the candles do not flicker. Then a light rises above the round table, and the Grail passes through the hall, covered in white silk, carried by a woman whose face no one can see. Every knight sees something different: Arthur awe, Lancelot shame, Percival wonder. Only Galahad looks straight into the light. At dawn the knights ride out.",
 imgs=[("candles", "Close view of tall candles burning perfectly still on a round stone table at night, not one flame moving, at the far left of the frame.", R),
  ("hall", f"{cap(ROUND)} at night, {KNIGHTS} seated around {TABLE} in candlelight, utterly still, low in the frame.", C),
  ("glow", f"A soft white-gold glow beginning to rise above the centre of {TABLE}, the knights around it still in shadow, low in the frame.", C),
  ("light", f"A column of pure white-gold light standing in the middle of {ROUND}, reaching up into the high arches, knights seated around it, low in the frame.", C),
  ("grail", f"{cap(GRAIL)}, covered by a cloth of white silk, hanging in the air above the centre of a round stone table, light pouring from beneath the cloth, low in the frame.", C),
  ("bearer", f"{cap(BEARER)}, walking slowly through a round stone hall at night carrying {GRAIL} in both hands, the seated knights turning to watch, at the far left of the frame.", R),
  ("faces", "The faces of knights at a round table lit white-gold from in front, eyes wide with awe, at the far right of the frame, darkness behind them.", L),
  ("arthur", f"{ARTHUR}, standing at his chair at a round stone table, one hand on the stone, his face lit white-gold, at the far left of the frame.", R),
  ("lancelot", f"{LANCE}, seated at a round stone table, half in shadow, his head turned away from a bright light, one hand pressed to his chest, at the far right of the frame.", L),
  ("hands", "Close view of a knight's armoured hand reaching toward a beam of white light and stopping just short of it, at the far left of the frame.", R),
  ("kneel", f"{cap(KNIGHTS)}, kneeling around {TABLE} with heads bowed, a white-gold light above them, low in the frame.", C),
  ("fade", f"{cap(ROUND)} as the light fades, a last soft glow over the empty centre of the round table, the candles burning again, low in the frame.", C),
  ("window", "The tall arched windows of a round stone hall glowing white from inside, seen from a dark castle courtyard at night, low in the frame.", C),
  ("castle", f"{cap(CASTLE)}, at night, a faint beam of pale gold light rising from its tower into a sky full of stars, low in the frame.", C),
  ("percival", f"{PERC}, seated at a round stone table, his young face open with wonder, lit white-gold, at the far right of the frame.", L),
  ("galahad", f"{GALA}, seated calmly in a high chair at a round stone table, looking straight into a bright light without shielding his eyes, at the far left of the frame.", R),
  ("ride", f"The open gate of {CASTLE}, at a misty dawn, knights riding out one by one along the road in different directions, low in the frame.", C)],
 plan=S("02-the-vision-of-the-grail", "candles hall glow light faces bearer light grail kneel fade arthur percival hands window bearer light grail kneel fade "
        "lancelot faces percival castle hands galahad light grail fade window ride"))

A[4] = dict(slug="04-the-knight-who-cannot-kneel", title="The Knight Who Cannot Kneel", place="Lancelot's road: dark forests, burnt fields, a ruined chapel at night",
 light="Storm grey and steel blue, with a far-off gold light he cannot reach",
 idea="The greatest knight in the world rides alone. Wherever he goes the gold light is just ahead, between the trees, behind a chapel door, and he cannot step into it. At night the Grail passes him while he sleeps. At the end, at a cold dawn, he finally kneels in the mud and lays his sword down.",
 imgs=[("oath", f"{LANCE}, kneeling before {ARTHUR} on {THRONE} in the bright great hall of Camelot, crimson and gold banners above, at the far right of the frame.", L),
  ("waste", f"A ruined land of burnt fields and broken fences under a heavy grey sky, {LANCE} small on a dark horse on the road, low in the frame.", C),
  ("war", f"{LANCE}, charging on a grey warhorse among {KNIGHTS}, banners streaming, gold dust in the low sun, at the far left of the frame.", R),
  ("hands", f"Close view of the armoured hands of {LANCE}, gripping the hilt of a sword laid across his knees, at the far left of the frame, cold light.", R),
  ("face", f"Close view of the face of {LANCE}, streaked with dirt, eyes closed in pain, at the far right of the frame, steel blue shadows.", L),
  ("far", "A faint gold light glowing in the window of a small chapel far away in a dark forest at night, low in the frame.", C),
  ("stand", f"{LANCE}, standing rigid in a dark forest clearing before a shaft of gold light falling between the trees, unable to step into it, at the far left of the frame.", R),
  ("kneeltry", f"{LANCE}, on worn stone steps, one knee half bent and his body stiff, unable to kneel, a gold light above him, at the far right of the frame.", L),
  ("helm", f"The plumed steel helmet of {LANCE} lying in wet moss on a forest floor, at the far right of the frame, cold grey light.", L),
  ("door", f"{LANCE}, standing before the closed door of a ruined stone chapel at night, gold light leaking through the cracks around the door, at the far left of the frame.", R),
  ("ride", f"{LANCE}, riding alone through an ancient dark forest of huge oaks, mist between the trunks, at the far left of the frame.", R),
  ("abbey", f"{LANCE}, walking alone through a ruined abbey with no roof, grey sky above the broken arches, low in the frame.", C),
  ("reach", f"{LANCE}, reaching one armoured hand toward a gold light beyond a broken stone arch, his feet not moving, at the far left of the frame.", R),
  ("forest", "A dark forest at night, a narrow path vanishing between the trees into mist, low in the frame.", C),
  ("sleep", f"{LANCE}, asleep against a fallen stone column outside a ruined chapel at night, a warm gold light glowing in the chapel behind him, at the far right of the frame.", L),
  ("pass", f"Seen through a broken stone arch, {BEARER}, carrying {GRAIL} in a soft white glow, and in the dark foreground a knight asleep in shadow, at the far left of the frame.", R),
  ("kneel", f"{LANCE}, kneeling at last in the mud at a cold dawn, head bowed, his sword laid on the ground before him, at the far left of the frame.", R),
  ("dawn", "The edge of a dark forest at a pale cold dawn, a thin line of gold on the horizon, low in the frame.", C)],
 plan=S("04-the-knight-who-cannot-kneel", "oath waste war hands face far stand kneeltry helm door ride abbey reach forest far stand kneeltry helm door "
        "sleep pass waste face kneeltry stand reach door helm kneel dawn"))

A[5] = dict(slug="05-the-path-of-thorns", title="The Path of Thorns", place="Percival's road: wide valleys, a thorn forest, streams and hills",
 light="Moss green and dusk violet, thin gold breaking through",
 idea="Percival is no legend. He grew up in the forest and doesn't know what he's looking for, and that's why he keeps going. Roads without signs, a wall of thorns, the dented armour of greater knights left in the grass. The song ends on a hilltop at dawn, and he is still walking.",
 imgs=[("dusk", "A wide empty valley at dusk under a violet sky, a road winding away into the distance, low in the frame.", C),
  ("road", f"{PERC}, leading his horse along a winding road through a wide empty valley, at the far left of the frame.", R),
  ("cross", "A crossroads of muddy tracks on an open moor in mist, with no signpost, low in the frame.", C),
  ("camp", f"{PERC}, sitting alone by a small fire at night in a dark valley, at the far left of the frame.", R),
  ("face", f"Close view of the face of {PERC}, uncertain, looking up, at the far right of the frame, soft green light.", L),
  ("brook", f"{PERC}, crossing a shallow stream on foot and leading his horse, at the far right of the frame.", L),
  ("thorns", "A dense wall of black thorn briars across a narrow forest path, gold light glowing beyond it, low in the frame.", C),
  ("push", f"{PERC}, pushing through a wall of thorn briars, his surcoat torn, arms raised to shield his face, at the far left of the frame.", R),
  ("hands", f"Close view of the scratched bare hands of {PERC}, parting thorny branches, at the far right of the frame, gold light beyond.", L),
  ("path", "A narrow forest path at night, lit along its length by a thin line of pale gold light, low in the frame.", C),
  ("home", "A small woodland cottage at the edge of a deep forest at dawn, smoke rising from its chimney, at the far right of the frame.", L),
  ("knights", f"{cap(KNIGHTS)}, riding past on a road in a proud column, and at the far left of the frame {PERC}, watching from the roadside.", R),
  ("stumble", f"{PERC}, fallen to one knee on a stony slope, catching his breath, at the far right of the frame.", L),
  ("drink", f"{PERC}, kneeling at a still stream and drinking water from his cupped hands, at the far right of the frame.", L),
  ("fallen", "The dented armour and broken lance of a great knight lying abandoned in long grass, at the far left of the frame.", R),
  ("tower", "A ruined watchtower on a hill against a violet dusk sky, empty, low in the frame.", C),
  ("dawn", f"{PERC}, standing at the edge of a forest as a gold dawn breaks across the valley, at the far left of the frame.", R),
  ("hill", f"{PERC}, standing on a hilltop seen from behind, looking out over misty valleys at sunrise, at the far right of the frame.", L)],
 plan=S("05-the-path-of-thorns", "dusk road cross camp face brook thorns push hands path home knights stumble drink brook thorns push hands path "
        "fallen tower cross face path dawn thorns push dawn drink hill"))

A[6] = dict(slug="06-the-silent-chapel", title="The Silent Chapel", place="A chapel deep in a pine forest, outside and in",
 light="Cold silver and slate blue, one shaft of white light",
 idea="At the end of the road, where even the wind stops, stands a tiny chapel. No candle burns, yet there is light. The proud knights can't bear the silence and leave. Percival walks in, doesn't kneel, doesn't ask, and stands in the light until he almost disappears into it. At dawn the door is open.",
 imgs=[("road", "A forest road fading into deep silent pines, mist hanging perfectly still between the trunks, low in the frame.", C),
  ("pines", "Tall dark pines around a forest clearing at twilight, utterly still, low in the frame, a pale silver sky above.", C),
  ("chapel", f"{cap(CHAPEL)}, seen from the edge of the clearing at blue twilight, low in the frame.", C),
  ("candle", "Close view of a cold unlit candle on a rough stone ledge, a soft light falling on it from nowhere, at the far left of the frame.", R),
  ("inside", f"{cap(INSIDE)}, low in the frame.", C),
  ("doorway", f"The dark arched doorway of {CHAPEL}, close, at the far right of the frame.", L),
  ("shaft", "Close view of a single shaft of white light falling onto a bare stone floor in a dark chapel, at the far left of the frame.", R),
  ("altar", "Close view of a plain block of grey stone in a dark chapel, empty, a soft glow on its top with no source, at the far right of the frame.", L),
  ("window", "A narrow stone window seen from inside a dark chapel, pale silver light coming through, at the far right of the frame.", L),
  ("enter", f"{PERC}, stepping through the doorway into a dim stone chapel, seen from inside, outlined against the pale twilight, at the far left of the frame.", R),
  ("stand", f"{PERC}, standing still in {INSIDE}, his hands open at his sides, eyes closed, in the shaft of light, at the far right of the frame.", L),
  ("face", f"Close view of the face of {PERC}, calm, eyes closed, a line of white light across it, at the far left of the frame.", R),
  ("wall", "Close view of a rough grey stone wall of an old chapel, moss in the cracks, a soft light grazing it, at the far right of the frame.", L),
  ("leave", f"{cap(KNIGHTS)}, riding away from a forest clearing, looking back over their shoulders, at the far right of the frame.", L),
  ("outside", f"A knight in steel sitting outside the doorway of {CHAPEL}, his head in his hands, at the far left of the frame.", R),
  ("night", f"{cap(CHAPEL)}, at night under a sky full of stars, a faint white glow in the doorway, low in the frame.", C),
  ("fade", f"{PERC}, standing in the middle of a dark chapel, his whole figure turning faint and pale in a shaft of white light, low in the frame.", C),
  ("dawn", f"{cap(CHAPEL)}, at dawn, mist lifting off the clearing, its door open, low in the frame.", C)],
 plan=S("06-the-silent-chapel", "road pines chapel candle inside doorway inside shaft altar window enter stand face wall doorway inside shaft altar window "
        "leave outside wall night fade shaft stand fade inside face dawn"))

A[7] = dict(slug="07-the-unworthy-hands", title="The Unworthy Hands", place="The dead plain below the Grail castle, where the knights fail",
 light="Crimson dusk and iron grey, a cold white light far off",
 idea="They came with strength, names and wounds that proved their worth, and none of it counts. Hands reach for the light and turn pale. Lancelot gets one step from the Grail and falls in its doorway. The others go one by one: into shadow, into madness, into the mist.",
 imgs=[("waste", "A dead plain at dusk, bare black trees, a dry riverbed, a deep crimson sky, low in the frame.", C),
  ("parade", f"{cap(KNIGHTS)}, riding out proudly in a long column with banners in bright sun, at the far left of the frame.", R),
  ("bridge", "A knight in steel crossing a narrow stone bridge over a deep gorge, his cloak pulled by the wind, low in the frame.", C),
  ("wound", "A weary knight sitting on a rock binding his arm with a strip of cloth, his armour dented, at the far right of the frame, dusk light.", L),
  ("gate", f"The tall closed gate of {CRAG}, under a crimson dusk, low in the frame.", C),
  ("far", f"{cap(CRAG)}, with one cold white light in its highest window, low in the frame, iron grey clouds.", C),
  ("hands", "Many armoured hands reaching up from the bottom of the frame toward a white light above, the steel turning pale where the light touches it, low in the frame.", C),
  ("reach", "A knight on his knees at the far right of the frame, reaching toward a white glow just beyond his fingers, his hand turning pale.", L),
  ("grail", f"{cap(GRAIL)}, standing on a plain stone table in a dark stone chamber, no one near it, low in the frame.", C),
  ("fall", "An empty steel helmet and a pair of gauntlets lying in grey ash on a stone floor, at the far left of the frame.", R),
  ("near", f"{LANCE}, standing at the threshold of a chamber filled with white light, one step from it, frozen, at the far right of the frame.", L),
  ("shame", f"Close view of the face of {LANCE}, his eyes shut tight, white light on one side of it, at the far left of the frame.", R),
  ("down", f"{LANCE}, fallen face down on the stone floor in the doorway of a bright chamber, at the far right of the frame.", L),
  ("shadow", "The silhouette of a knight walking away down a long dark stone corridor into blackness, at the far left of the frame.", R),
  ("broken", "A knight sitting in the dust with his head in his hands, his sword thrown aside, at the far right of the frame, crimson dusk.", L),
  ("lost", "A knight wandering in a thick grey fog on a moor, small and alone, low in the frame.", C),
  ("dust", "A rusted helmet half sunk in dry earth, grass growing through its visor, at the far left of the frame.", R),
  ("vanish", "A line of knights walking away over a ridge at dusk, the last ones fading into mist, low in the frame.", C)],
 plan=S("07-the-unworthy-hands", "waste parade bridge wound gate far hands reach grail fall near shame down grail far hands reach grail fall "
        "shadow broken lost waste grail shame dust hands down fall vanish"))

A[8] = dict(slug="08-the-mirror-of-sin", title="The Mirror of Sin", place="A black pool in a forest at night, and what Lancelot remembers",
 light="Midnight blue and black, cold moonlight, his memories in warm rose gold",
 idea="No enemy, no battle: only a pool so still it is a mirror. Lancelot kneels at its edge and sees everything he hid: the pride, the love that broke the round table. Her voice is the mirror. He falls beside the water, and at dawn he walks away, knowing.",
 imgs=[("pool", f"{cap(POOL)} at night, the moon reflected in it, the water utterly still, low in the frame.", C),
  ("arrive", f"{LANCE}, without his sword or shield, walking into a moonlit forest clearing, at the far left of the frame.", R),
  ("kneel", f"{LANCE}, kneeling at the edge of {POOL}, looking down into the water, at the far right of the frame, moonlight.", L),
  ("reflect", f"Close view of the reflection of {LANCE} in black water, his face dark and unclear, at the far left of the frame.", R),
  ("hidden", "Close view of two hands touching in candlelight in a dark stone corridor, a knight's hand and a woman's hand with a thin gold ring, at the far right of the frame, warm rose gold light.", L),
  ("eyes", f"Close view of the eyes of {LANCE} reflected in black water, at the far right of the frame.", L),
  ("mirror", f"{LANCE}, standing at the edge of {POOL}, and in the water below him his reflection wears blackened, dented armour, at the far left of the frame.", R),
  ("pride", f"{LANCE}, raising his sword in triumph in a tournament field, a crowd cheering, crimson banners, warm rose gold light, at the far left of the frame.", R),
  ("moon", f"{cap(POOL)} seen from above, a perfect black mirror with the moon in it, thin ice at its edges, low in the frame.", C),
  ("close", f"Close view of the face of {LANCE}, eyes red, staring down, cold moonlight, at the far right of the frame.", L),
  ("shield", f"The shield and sword of {LANCE} lying in the grass behind him at the edge of a forest clearing, at the far left of the frame, moonlight.", R),
  ("table", f"{cap(TABLE)}, a thin crack running across its stone, warm candlelight, low in the frame.", C),
  ("guin", f"{GUIN}, at a candlelit window of a castle at night, looking out, seen from below, at the far right of the frame.", L),
  ("fall", f"{LANCE}, collapsed face down at the edge of {POOL}, one hand in the water, at the far left of the frame.", R),
  ("ripples", "Close view of black water breaking into rings around a knight's hand, the moon's reflection shattering, at the far left of the frame.", R),
  ("dark", f"A forest clearing in deep darkness, only moonlight on {POOL}, a knight a small shape at its edge, low in the frame.", C),
  ("grey", f"{cap(POOL)} at a grey dawn, mist on the water, {LANCE} sitting with his back against a tree, at the far right of the frame.", L),
  ("away", f"{LANCE}, walking away from a forest pool through the trees at dawn, small, low in the frame.", C)],
 plan=S("08-the-mirror-of-sin", "pool arrive kneel reflect hidden eyes mirror pride moon close shield pride table guin eyes mirror reflect moon close "
        "fall ripples dark close reflect eyes mirror ripples moon grey away"))

A[9] = dict(slug="09-the-chosen-vessel", title="The Chosen Vessel", place="Galahad's road: a white dawn, the sea shore, the gate of the Grail castle",
 light="Pearl white and soft gold, pale blue sky, calm",
 idea="After all the storm, calm. Galahad rides where the mighty fell, and nothing touches him. No banners, no songs, empty hands. He walks through the gate where the others turned back, then fades into the morning mist on the shore. The colour changes here: from struggle to light.",
 imgs=[("shore", "A long empty sea shore at dawn, the water mirror-calm and pearl white, low in the frame.", C),
  ("road", f"{GALA}, riding a white horse along a quiet road at a pale gold dawn, at the far left of the frame.", R),
  ("village", f"{GALA}, walking through a small village street where no one turns to look at him, at the far right of the frame, soft morning light.", L),
  ("fallen", f"{GALA}, walking calmly past knights lying asleep in a misty hollow, at the far left of the frame.", R),
  ("path", f"{GALA}, walking slowly along a path of pale light through a dark forest, low in the frame.", C),
  ("hands", f"Close view of the open empty hands of {GALA}, palms up, soft white light resting on them, at the far left of the frame.", R),
  ("stand", f"{GALA}, standing perfectly still on a sea shore at dawn, the waves calm, at the far right of the frame.", L),
  ("face", f"Close view of the calm face of {GALA}, eyes clear, gentle white light, at the far right of the frame.", L),
  ("meadow", f"A white horse grazing in a meadow of white flowers at dawn, {GALA} standing beside it, at the far right of the frame.", L),
  ("helm", f"{GALA}, lifting off his helmet, soft light on his face, at the far left of the frame.", R),
  ("watch", f"{LANCE}, watching from the shadow at the edge of a forest, a young knight in white far off in the light, at the far right of the frame.", L),
  ("ship", "A small ship with a white sail waiting at a calm shore with no crew aboard, glowing in the morning light, at the far left of the frame.", R),
  ("others", f"{PERC} and an older knight with a brown beard, following a long way behind along a sea shore, at the far right of the frame.", L),
  ("gate", f"{GALA}, at the open gate of {CRAG}, white light streaming out around him, at the far left of the frame.", R),
  ("chamber", f"{GALA}, walking calmly into a stone chamber filled with white light, seen from behind, low in the frame.", C),
  ("mist", f"{GALA}, his figure turning faint in white morning mist on a sea shore, low in the frame.", C),
  ("prints", "Footprints in wet sand ending at the water's edge, at the far left of the frame, soft gold light on the sea.", R),
  ("sea", "The sea at sunrise blazing white and gold, the horizon dissolving into light, low in the frame.", C)],
 plan=S("09-the-chosen-vessel", "shore road village fallen path hands stand face meadow shore helm watch face ship hands stand path meadow shore "
        "others gate chamber mist hands path mist prints ship shore sea"))

A[10] = dict(slug="10-the-grail-revealed", title="The Grail Revealed", place="The chamber of the Grail, and beyond it nothing but light",
 light="Deep sapphire darkness, white gold, and pure light at the end",
 idea="The song has no place, so the pictures slowly lose theirs. The stone chamber, the Grail, Galahad before it; then the walls dissolve, and there are only stars, sea and light. Percival watches from the doorway. The last picture is light itself.",
 imgs=[("dark", "Deep darkness, and far away in the centre a single faint point of white light, low in the frame.", C),
  ("chamber", f"A vast dark stone chamber whose walls can't be seen, a plain stone table in the middle with {GRAIL} on it, low in the frame.", C),
  ("candle", "A single candle flame perfectly still in deep darkness, at the far right of the frame.", L),
  ("grail", f"Close view of {GRAIL}, on dark stone, at the far right of the frame.", L),
  ("walls", "The stone walls of a dark chamber dissolving into soft white light, as if the stone were turning to mist, low in the frame.", C),
  ("hands", f"Close view of the open hands of {GALA}, palms up, a soft white light resting in them, at the far left of the frame.", R),
  ("pour", f"White-gold light flowing upward out of {GRAIL} like a slow fountain, filling the darkness, low in the frame.", C),
  ("stars", "A deep sapphire night sky full of stars above a still sea, the horizon gone, low in the frame.", C),
  ("sea", "A calm sea dissolving into pure white light at the horizon, low in the frame.", C),
  ("one", f"{GALA}, seen from far behind, his outline merging into a great white light, low in the frame.", C),
  ("galahad", f"{GALA}, standing before a plain stone table with {GRAIL} on it, seen from behind, the light outlining him, at the far left of the frame.", R),
  ("face", f"Close view of the face of {GALA}, lit white, eyes closed, peaceful, at the far right of the frame.", L),
  ("drop", "Close view of a single drop falling into perfectly still dark water, rings of light spreading, at the far left of the frame.", R),
  ("rays", "Shafts of white light crossing in a high dark vaulted space, low in the frame.", C),
  ("percival", f"{PERC}, kneeling in the doorway of a chamber blazing with white light, shielding his eyes, at the far left of the frame.", R),
  ("clouds", "An endless sea of white clouds lit gold from below at sunrise, seen from above, low in the frame.", C),
  ("sky", "A vast sky at dawn, deep blue fading to gold and white, no land at all, low in the frame.", C),
  ("white", "Soft white light filling almost the whole frame, a faint gold glow low at its centre, low in the frame.", C)],
 plan=S("10-the-grail-revealed", "dark chamber candle grail walls hands pour stars sea one galahad face drop rays hands pour stars sea one "
        "percival drop clouds sky stars rays pour clouds sea one white"))

A[11] = dict(slug="11-the-ascension-of-galahad", title="The Ascension of Galahad", place="A white city above the sea, the morning Galahad is taken",
 light="Silver blue and white, a still morning over the sea",
 idea="The world goes on: the river runs, the wind moves the grass. In a white city above the sea, Galahad kneels before the Grail one last time, a column of light rises, and his armour lies empty on the stone. Percival and Bors stand in the doorway. The Grail rises into the light and is gone. The last picture is an empty horizon.",
 imgs=[("city", "A white stone city on a cliff above a calm sea at dawn, silver light, low in the frame.", C),
  ("terrace", f"{GALA}, standing on a pale stone terrace above the sea, the morning light so even that he casts no shadow, at the far left of the frame.", R),
  ("prints", "Footprints on a white stone path that simply stop, at the far left of the frame, silver morning light.", R),
  ("world", "A wide river valley in the morning, the river flowing, wind moving through the grass, low in the frame.", C),
  ("river", "Close view of a clear river running over pale stones in the morning light, at the far right of the frame.", L),
  ("rise", "A column of soft white light rising from a small white stone chapel into the morning sky, low in the frame.", C),
  ("table", "A plain stone table in a sunlit white chapel, empty, only light resting on it, low in the frame.", C),
  ("horse", "A white horse standing riderless on a calm sea shore in the morning, at the far right of the frame.", L),
  ("sea", "A calm sea in the morning, silver light on the water, low in the frame.", C),
  ("sky", "A vast pale sky with high thin clouds, a soft white light, low in the frame.", C),
  ("kneel", f"{GALA}, kneeling before {GRAIL} on a plain stone table in a sunlit white chapel above the sea, at the far right of the frame.", L),
  ("witness", f"{PERC} and an older knight with a brown beard, standing in a chapel doorway, shielding their eyes from a white light, at the far left of the frame.", R),
  ("lift", f"{cap(GRAIL)}, rising slowly into white light above a plain stone table, at the far left of the frame.", R),
  ("armour", f"The white surcoat and silver-white armour of {GALA}, lying empty on a pale stone floor in a pool of light, at the far right of the frame.", L),
  ("search", "Knights on horseback on distant roads across a wide land, small figures still searching, low in the frame.", C),
  ("grieve", f"{PERC}, sitting on stone steps above the shore, looking out to sea, at the far right of the frame.", L),
  ("fog", "White sea mist rolling slowly over a white city on a cliff, low in the frame.", C),
  ("horizon", "A calm empty horizon where sea and sky meet in silver light, nothing else, low in the frame.", C)],
 plan=S("11-the-ascension-of-galahad", "city terrace prints world river rise table horse sea sky kneel witness lift armour rise table horse sea sky "
        "search grieve fog sky rise armour sea horse fog sky horizon"))

A[12] = dict(slug="12-the-return-to-silence", title="The Return to Silence", place="Camelot and its roads after the quest",
 light="Soft grey-blue evening, faint gold, quiet",
 idea="The quest is over and nothing has come back with it. The roads are empty, the chairs at the round table stay empty, and one has a white cloth over it. Arthur feels the absence; Percival walks among people as a quieter man. The world goes on as before, and the album ends where it began: the throne in a shaft of soft light.",
 imgs=[("castle", f"{cap(CASTLE)}, in a soft grey-blue evening, a few windows lit, low in the frame.", C),
  ("roads", "An empty road winding through quiet hills at evening, no one on it, low in the frame.", C),
  ("wind", "Wind moving through tall pale grass on empty open ground at evening, low in the frame.", C),
  ("hall", f"{cap(HALL)}, in shadow and empty, low in the frame.", C),
  ("throne", f"{cap(THRONE)}, in the dim great hall, soft grey light falling on it, low in the frame.", C),
  ("candle", "A candle burning down on a round stone table, a thin line of smoke above it, at the far right of the frame.", L),
  ("table", f"{cap(TABLE)}, every chair empty, a soft evening light through tall windows, low in the frame.", C),
  ("chair", "Close view of empty tall oak chairs at a round stone table, one with a white cloth laid over it, at the far left of the frame.", R),
  ("lake", f"{cap(LAKE)}, in the evening, still and silver, low in the frame.", C),
  ("arthur", f"{ARTHUR}, standing alone at a round stone table looking at the empty chairs, at the far left of the frame.", R),
  ("return", f"{PERC}, riding slowly up the road toward {CASTLE}, tired, at the far right of the frame.", L),
  ("market", f"{PERC}, walking quietly through a busy village market among ordinary people, at the far left of the frame.", R),
  ("percival", f"Close view of the face of {PERC}, calm and quiet, older in the eyes, at the far right of the frame.", L),
  ("window", f"{ARTHUR}, at a tall window of a castle, looking out over the land at dusk, at the far left of the frame.", R),
  ("village", "A peaceful village at evening, smoke from the chimneys, people coming home, low in the frame.", C),
  ("field", "Farmers bringing in the harvest in a golden field at evening, low in the frame.", C),
  ("night", f"{cap(CASTLE)}, under a sky full of stars, all its windows dark, low in the frame.", C),
  ("end", f"{cap(THRONE)}, empty in the great hall at dawn, a single shaft of soft light falling on it, low in the frame.", C)],
 plan=S("12-the-return-to-silence", "castle roads wind hall throne candle table chair castle lake arthur return market percival candle table chair castle lake "
        "window wind village field night hall throne table lake roads end"))
