# Crown of Avalon: what each song shows, and when. Shared descriptions are always the same words, so the same person or thing comes back.
# The castle, stones, valley, banner, crown and throne use the exact words of Ashes of Albion, which tells what happens after this album.
MERLIN = "Merlin, a very old man with a long white beard and deep-set eyes, in a hooded deep blue robe, holding a gnarled oak staff"
MORGAN = "Morgan le Fay, a pale woman of about thirty with very long straight black hair, grey eyes and a thin silver circlet, in a deep violet hooded gown embroidered with silver"
BOY = "young Arthur, a lean youth of about sixteen with tousled dark-blond hair, clean-shaven, in a plain brown wool tunic and a worn leather belt"
ARTHUR = "King Arthur, a man of about thirty with short dark-blond hair and a short beard, in bright steel mail under a deep blue surcoat and a crimson cloak"
OLD = "King Arthur, now about forty-five, with greying dark-blond hair and beard, in dented steel armour under a torn deep blue surcoat"
GUIN = "Guinevere, a woman of about twenty-five with long auburn hair in loose braids, in an emerald-green silk gown with gold embroidery and a thin gold circlet"
LANCE = "Sir Lancelot, a tall knight of about thirty with shoulder-length black hair and a short black beard, in burnished steel armour under a white surcoat"
MORDRED = "Mordred, a young knight of about twenty-two with pale skin and straight black hair, in blackened steel armour"
SWORD = "a long straight sword with a gold cross-guard and a round pommel set with a single sapphire"
STONE = "a waist-high block of rough grey granite with a long straight sword driven deep into its top"
TABLE = "a huge round table of pale carved stone ringed by tall oak chairs"
CROWN = "a plain gold crown with five tall points"
BANNER = "a long crimson war banner with a gold dragon"
CASTLE = "Camelot, a pale stone castle with one tall central tower, on a steep lone hill above a river bend"
STONES = "a ring of seven ancient standing stones, one of them leaning"
VALLEY = "a wide valley seen from a low rise, with a tall leaning boulder at the far left, a winding river in the middle and a steep lone hill on the far horizon"
THRONE = "a carved oak throne with dragon-headed armrests on three stone steps"
HALL = "the great hall of Camelot, tall stone arches hung with crimson and gold banners"
LAKE = "a vast still lake under silver mist, with a green island and an old apple orchard rising from the mist far out on the water"
KNIGHTS = "knights in bright steel and surcoats of crimson, sapphire, emerald and gold"
BARD = "an old wandering bard in a patched brown hooded cloak with a small wooden lute on his back"
C, R, L = "C", "R", "L"

# References: made first, attached wherever the words appear
REFS = [("A", "young Arthur", "A portrait of " + BOY + ", seen from the waist up in three-quarter view, in a plain dark stone room, warm light from one side."),
        ("B", "King Arthur", "A portrait of " + ARTHUR + ", wearing " + CROWN + ", seen from the waist up in three-quarter view, in a plain dark stone room, warm golden light from one side."),
        ("C", "Guinevere", "A portrait of " + GUIN + ", seen from the waist up in three-quarter view, in a plain dark stone room, soft candlelight from one side."),
        ("D", "Lancelot", "A portrait of " + LANCE + ", seen from the waist up in three-quarter view, in a plain dark stone room, warm light from one side."),
        ("E", "Morgan le Fay", "A portrait of " + MORGAN + ", seen from the waist up in three-quarter view, in a plain dark stone room, cool silver-blue light from one side."),
        ("F", "Merlin", "A portrait of " + MERLIN + ", seen from the waist up in three-quarter view, in a plain dark stone room, warm firelight from one side."),
        ("G", "Mordred", "A portrait of " + MORDRED + ", seen from the waist up in three-quarter view, in a plain dark stone room, cold light from one side."),
        ("H", "the sword", "Close view of " + SWORD + ", lying on dark blue velvet, the whole sword in the frame, warm light glinting on the gold and the sapphire."),
        ("I", "Camelot", CASTLE[0].upper() + CASTLE[1:] + ", seen from across the river in clear morning light, green fields and a road leading up to the gate.")]
ATTACH = [("young Arthur, a lean youth", "A"), ("King Arthur, a man of about thirty", "B"), ("King Arthur, now about forty-five", "B"), ("Guinevere, a woman", "C"), ("Sir Lancelot, a tall knight", "D"),
          ("Morgan le Fay, a pale woman", "E"), ("Merlin, a very old man", "F"), ("Mordred, a young knight", "G"), ("round pommel set with a single sapphire", "H"), ("Camelot, a pale stone castle", "I")]

def P(s):
    """'0:a 4:b >12:c 9+3:d t20:e' -> [("0","a"),("=4","b"),(">=12","c"),("=9+3","d"),("t20","e")]: at a line, after it, into it, or at a time"""
    out = []
    for x in s.split():
        w, k = x.split(":")
        out.append((w if w == "0" or w[0] == "t" else (">=" + w[1:]) if w[0] == ">" else "=" + w, k))
    return out
cap = lambda s: s[0].upper() + s[1:]
A = {}

A[1] = dict(slug="01-the-prophecy-of-the-sword", title="The Prophecy of the Sword", place="The standing stones at night, a broken land, Merlin's fire",
 light="Deep sapphire night and molten gold firelight, touches of crimson",
 idea="Before there is a king, there is a prophecy. Merlin reads it in the fire, and Morgan, the voice from Avalon, spins it into thread. Between their visions we see the broken land waiting for him, and a boy asleep in a stable who knows nothing yet.",
 imgs=[("stones", f"{cap(STONES)} on a dark ridge at night, a small bright fire burning in the middle of the ring, a deep sapphire sky with a thin moon.", C),
  ("spin", f"{MORGAN}, sitting at a wooden spindle in a dark stone room at the far right of the frame, spinning a fine thread that glows gold, one candle.", L),
  ("fire", f"Close view of a wide stone basin of golden fire in a dark chamber, the old hands of a man spread above it, the light on his long white beard, at the far left of the frame.", R),
  ("warlords", "Rival chieftains in furs and bronze, standing round a campfire on a windy moor at dusk, swords half drawn, glaring at each other, at the far right of the frame, a crimson sunset.", L),
  ("banners", f"Rows of torn crimson, blue and ochre war banners on leaning poles in a muddy field at a cold dawn, low in the frame, {VALLEY}.", C),
  ("throne", f"{cap(THRONE)}, empty, in a ruined hall with ivy on the walls, a beam of gold light falling on it, at the far left of the frame.", R),
  ("merlin", f"{MERLIN}, standing in the middle of {STONES} at night, his staff raised, at the far left of the frame, the fire lighting him from below.", R),
  ("child", f"{MERLIN}, at the door of a small thatched farmhouse at night, handing a sleeping baby wrapped in deep blue wool to a farmer's wife holding a lantern, at the far right of the frame.", L),
  ("vision", "Close view of tall golden flames in a dark stone chamber, and inside the flames the faint glowing shapes of a crown and an upright sword, at the far right of the frame.", L),
  ("stonesword", f"{cap(STONE)}, standing alone in the middle of {STONES} at first light, low mist around it, the sapphire on the pommel catching the dawn, at the far left of the frame.", R),
  ("sunrise", f"{cap(CASTLE)}, dark and half ruined, seen from far away as a brilliant gold sunrise breaks behind it, low in the frame, the sky above turning from sapphire to gold.", C),
  ("boy", f"{BOY}, carrying two wooden buckets across a muddy stable yard at the far right of the frame, horses behind him, warm morning light.", L),
  ("dream", f"{BOY}, asleep on straw in a stable loft at the far left of the frame, moonlight through the wooden slats and a faint gold glow on his face.", R),
  ("oldking", "An old dying king with a long grey beard lying in a great bed in a candlelit chamber, a gold crown resting on the pillow beside him, crimson curtains, at the far right of the frame.", L),
  ("land", f"{cap(VALLEY)} at sunrise, wind moving through long golden grass in the foreground, the river shining, low in the frame.", C),
  ("lake", f"{cap(LAKE)}, at dawn, the mist glowing silver and pale gold, low in the frame.", C),
  ("morgan", f"{MORGAN}, standing at the edge of a misty lake at the far right of the frame, holding a silver bowl of still water, her eyes closed.", L),
  ("crown", f"Close view of {CROWN} lying half buried in dark earth and dry leaves, one point catching a ray of gold light, at the far right of the frame.", L)],
 plan=P("0:stones 1:spin 3:fire 4:warlords 5:banners 6:throne 8:merlin 10:child 12:vision 14:stonesword 18:sunrise 22:boy 24:dream 26:oldking 27:land 30:spin "
        "32:stonesword 34:merlin 36:sunrise 40:lake 42:morgan 44:stones 46:crown 48:dream"))

A[2] = dict(slug="02-the-sword-in-the-stone", title="The Sword in the Stone", place="A market town on a bright winter morning",
 light="Crisp winter morning, frost white and brilliant sapphire sky, crimson and gold pennants",
 idea="The town is full of lords who came to try the sword, and they all fail. Then the square empties for the tournament, and a servant boy sent back for a forgotten sword finds the stone with nobody around it. The colours open up as the blade comes free.",
 imgs=[("square", f"A frosty town square ringed by timber-framed houses with crimson and gold pennants, {STONE} standing in the middle on a stone step, a crowd in coloured cloaks around it, low in the frame, a brilliant blue sky.", C),
  ("close", f"Close view of the gold grip and sapphire pommel of a sword driven into rough grey granite, frost on the stone, at the far right of the frame, the square blurred behind.", L),
  ("strain", f"A huge bearded knight in a crimson surcoat heaving at a sword stuck in a block of grey granite, his face straining, at the far left of the frame, a crowd watching.", R),
  ("lords", "A line of richly dressed lords and kings in furs, velvet and gold chains waiting their turn in a frosty square, at the far right of the frame.", L),
  ("slip", "Close view of a steel gauntlet slipping off the gold grip of a sword stuck in grey granite, at the far left of the frame, frost on the stone.", R),
  ("tourney", "A tournament field outside a town wall, striped crimson, gold and blue tents and pennants, knights on armoured horses, crowds along the barriers, low in the frame, bright winter sun.", C),
  ("kay", f"A young knight in a gold surcoat on horseback shouting and pointing back towards the town at {BOY}, who stands by the horse's head, at the far right of the frame.", L),
  ("lane", f"{BOY}, running down an empty frosty lane between timber houses at the far left of the frame, his breath white in the cold air.", R),
  ("crowd", f"{BOY}, standing unnoticed at the back of a crowd of nobles in bright cloaks, at the far right of the frame, looking past them.", L),
  ("steps", f"{BOY}, seen from behind, stepping up alone to {STONE} in an empty frosty square, small in the middle of the frame, the houses all around.", C),
  ("grasp", f"Close view of a young man's bare hand closing around the gold grip of a sword in grey granite, at the far right of the frame, a ray of sunlight on it.", L),
  ("draw", f"{BOY}, pulling the sword out of the grey granite stone in one easy motion, a shaft of brilliant sunlight breaking through the clouds onto him, at the far left of the frame.", R),
  ("blade", f"{cap(SWORD)}, held up high in a young man's hand against a brilliant blue sky, the blade flashing in the sun, at the far left of the frame.", R),
  ("frozen", "A crowd of lords and townspeople in bright cloaks frozen in astonishment in a frosty square, faces turned in one direction, low in the frame.", C),
  ("kneel", f"Knights in coloured surcoats going down on one knee in a frosty square before {BOY}, who stands holding the sword, seen from behind the knights, at the far right of the frame.", L),
  ("merlin", f"{MERLIN}, watching from a dark doorway at the edge of the square at the far left of the frame, smiling faintly.", R),
  ("morgan", f"{MORGAN}, watching from a high narrow window at the far right of the frame, half in shadow.", L),
  ("empty", "Close view of the top of a block of grey granite with a narrow empty slot where a sword stood, frost melting around it in a ray of sunlight, at the far left of the frame.", R),
  ("wakes", "A frosty old market town at sunrise seen from a hill, smoke rising from the chimneys, crimson and gold pennants on the towers, the sky gold and blue, low in the frame.", C)],
 plan=P("0:square 1:close 3:square 5:strain 6:lords 7:slip 9:close 11:square 13:strain 15:lords 17:slip 19:tourney 20:kay 22:lane 23:crowd 25:steps 27:merlin 29:square "
        "31:close 33:morgan 35:lords 37:steps 38:grasp 39:draw 41:frozen 43:blade 45:empty 47:kneel 49:blade 51:draw 53:kneel 55:wakes"))

A[3] = dict(slug="03-crowned-in-camelot", title="Crowned in Camelot", place="Camelot in its first summer",
 light="Brilliant summer gold, white stone, sapphire and crimson banners",
 idea="The brightest song of the album. Camelot is rebuilt, the tribes kneel, the knights ride in and Guinevere arrives. Morgan stands in the corner of the bright pictures, and the last ones turn to sunset.",
 imgs=[("castle", f"{cap(CASTLE)} in brilliant morning sun, new crimson and gold banners rising on every tower, low in the frame, a deep blue summer sky.", C),
  ("rebuild", f"{cap(HALL)}, half repaired, masons on wooden scaffolding, sunlight pouring through the tall windows onto fresh white stone, at the far left of the frame.", R),
  ("crowning", f"{MERLIN}, placing {CROWN} on the head of {ARTHUR}, who kneels before him in a sunlit hall, at the far right of the frame.", L),
  ("throne", f"{ARTHUR}, wearing {CROWN}, seated on {THRONE} in {HALL}, the hall full of people in bright colours, at the far left of the frame.", R),
  ("tribes", f"Chieftains in furs and bronze from scattered tribes laying their swords at the foot of {THRONE}, seen from the side, at the far right of the frame, gold light.", L),
  ("crowd", f"A joyful crowd in bright summer colours filling the courtyard of Camelot, holding up flowers and green branches, low in the frame, banners above.", C),
  ("crownclose", f"Close view of {CROWN} on a deep blue velvet cushion, sunlight blazing on the gold, at the far right of the frame.", L),
  ("ride", f"{cap(KNIGHTS)}, riding across a stone bridge towards {CASTLE}, pennants flying, low in the frame, gold afternoon light.", C),
  ("table", f"{cap(TABLE)}, in a round stone hall, beams of summer light falling from tall windows onto it, low in the frame.", C),
  ("vow", f"{cap(KNIGHTS)}, standing round {TABLE} with their hands on their sword hilts, {ARTHUR} among them, at the far left of the frame.", R),
  ("guin", f"{GUIN}, arriving on a white horse at the gate of Camelot, a procession of riders behind her, at the far right of the frame, flowers on the road.", L),
  ("hands", f"{ARTHUR} and {GUIN} standing hand in hand at the top of the steps of {THRONE}, the hall cheering below, at the far left of the frame.", R),
  ("feast", "A great summer feast in a hall of white stone, long tables of fruit and gold cups, musicians with lutes and harps, dancers in bright silk, low in the frame.", C),
  ("shadow", f"{MORGAN}, standing still in a shadowed archway at the far right of the frame, watching a bright, crowded feast hall beyond.", L),
  ("lake", f"{cap(LAKE)}, at a calm golden evening, the water like glass, low in the frame.", C),
  ("night", f"{ARTHUR}, alone at a tall window at night at the far right of the frame, holding {CROWN} in both hands and looking down at it, moonlight and one candle.", L),
  ("banner", f"{cap(BANNER)}, unfurling from the top of a white tower against a deep blue sky, at the far left of the frame.", R),
  ("sunset", f"{cap(CASTLE)}, glowing gold and rose in a blazing sunset, long shadows over the river, low in the frame.", C)],
 plan=P("0:castle t19:banner 4:rebuild 6:crowning 8:tribes 10:throne 12:crownclose 14:crowd 16:throne 18:castle 20:crowning 22:ride 24:table 26:vow 28:ride 30:shadow "
        "32:crowd 34:banner 36:throne 38:castle 40:guin 41:feast 42:hands 44:shadow 46:night 48:lake 50:feast 52:hands 54:castle 56:night 58:sunset"))

A[4] = dict(slug="04-the-round-table-oath", title="The Round Table Oath", place="The round hall of Camelot, and the roads of the kingdom",
 light="Warm hearth gold and polished steel, crimson and sapphire surcoats",
 idea="No head of the table, no man above another. The knights come from everywhere, the brightest of them last. In the middle of the oath the first shadow falls: Guinevere's eyes on Lancelot, and a crack in the stone no one has noticed.",
 imgs=[("hall", f"{cap(TABLE)}, in a round stone hall with a great blazing hearth, the chairs empty, candles on the walls, low in the frame.", C),
  ("rim", "Close view of the carved rim of a round stone table, knotwork patterns cut in pale stone, candlelight, at the far right of the frame.", L),
  ("swords", "Twelve swords laid on a round stone table with their points meeting in the middle like the spokes of a wheel, seen from above, candlelight and firelight.", C),
  ("oath", f"{cap(KNIGHTS)}, standing round {TABLE} with their right hands raised, firelight on their faces, low in the frame.", C),
  ("arthur", f"{ARTHUR}, standing among his knights at {TABLE}, in a chair no higher than theirs, at the far left of the frame, firelight.", R),
  ("arrive", "Knights from distant lands riding across a high green moor at dawn, each with different armour and bright surcoats, at the far right of the frame.", L),
  ("forge", "A blacksmith in a leather apron hammering a glowing sword blade on an anvil in a dark forge, at the far left of the frame, orange light.", R),
  ("gate", f"{LANCE}, riding a white horse through the gate of Camelot at the far right of the frame, people turning to look, gold morning light.", L),
  ("lance", f"{LANCE}, standing in a beam of gold light in {HALL}, at the far left of the frame, calm and proud.", R),
  ("joust", f"{LANCE}, on a white horse, striking an opponent from the saddle at a tournament, crimson and gold tents behind, at the far right of the frame.", L),
  ("kneel", f"{LANCE}, kneeling before {ARTHUR}, who is raising him to his feet by the shoulders, in {HALL}, at the far left of the frame.", R),
  ("gallery", f"{GUIN}, watching from a high stone gallery at the far right of the frame, her eyes following someone in the hall below, her face half in shadow.", L),
  ("shield", "Knights in bright surcoats escorting a line of villagers and carts along a forest road, protecting them, at the far left of the frame, dappled sunlight.", R),
  ("ride", f"{cap(KNIGHTS)}, riding out of {CASTLE} at dawn into green hills, banners, low in the frame.", C),
  ("crack", "Close view of a thin dark crack running across the pale carved stone of a round table, candlelight, at the far right of the frame.", L),
  ("above", f"{cap(TABLE)}, seen from directly above, a perfect circle of knights standing round it, their shadows in a ring.", C),
  ("embers", "A great stone hearth with the fire burning low to red embers in a dark round hall, swords lying on the table in front of it, at the far left of the frame.", R)],
 plan=P("0:swords t10:above 4:hall 5:rim 6:arthur 8:oath 10:swords 12:rim 14:oath 16:above 18:arthur 20:swords 22:arrive 23:forge 24:ride 26:gate 27:lance 28:joust 29:kneel "
        "30:gallery 32:oath 34:above 36:lance 38:swords 40:shield 42:ride 44:forge 46:crack 48:gallery 50:oath 52:crack 54:above 56:swords 58:embers"))

A[5] = dict(slug="05-guineveres-song", title="Guinevere's Song", place="The queen's rooms and the rose garden of Camelot",
 light="Rose gold candlelight, emerald silk and spring garden colours",
 idea="The golden court, seen by the one person in it who feels alone. Every picture is beautiful, and in every one she is a little apart from the others. Lancelot appears only as a glance across a courtyard.",
 imgs=[("candles", "A golden hall lit by hundreds of candles, dancers in silk turning, their shadows on the walls, low in the frame, warm rose and gold light.", C),
  ("dressing", f"{GUIN}, standing still while two maids lace a long silk train behind her, in a bright chamber at the far right of the frame.", L),
  ("mirror", f"{GUIN}, looking at herself in a tall bronze mirror at the far left of the frame, a maid placing the gold circlet on her head behind her.", R),
  ("court", "Court musicians with lutes, harps and flutes playing in a sunny hall, ladies and knights in bright silks listening, low in the frame.", C),
  ("window", f"{GUIN}, standing at a tall arched window at the far right of the frame, looking out over green hills, her hand on the stone.", L),
  ("garden", f"{GUIN}, walking alone through a rose garden in full bloom at the far left of the frame, red and white roses, warm afternoon light.", R),
  ("council", f"{ARTHUR}, bent over a table of maps with his advisers at the far left of the frame, and far behind him in the doorway {GUIN} waiting, unseen.", R),
  ("yard", "Knights practising with swords in a sunny castle courtyard, seen from a high window, low in the frame, sand and bright surcoats.", C),
  ("glance", f"{LANCE}, in the courtyard below, lowering his sword and looking up towards a high window, at the far right of the frame, sunlight.", L),
  ("rose", "Close view of a woman's hand with a gold ring holding a single deep red rose, a thorn pressing the finger, at the far right of the frame, soft light.", L),
  ("gallery", f"{GUIN}, walking alone down a long sunlit gallery at the far left of the frame, courtiers watching her from the alcoves.", R),
  ("throne", f"{GUIN}, sitting on a smaller throne beside an empty {THRONE.split(' on ')[0]}, in a vast golden hall, at the far right of the frame.", L),
  ("night", f"{GUIN}, sitting on a window seat at night with her hair loose, a candle beside her and the moon over Camelot, at the far left of the frame.", R),
  ("harp", f"{GUIN}, playing a small harp alone in an empty room at the far right of the frame, evening light through the window.", L),
  ("crownoff", f"Close view of a thin gold circlet lying on an emerald silk cushion beside a candle, at the far left of the frame.", R),
  ("veil", f"{GUIN}, seen through a thin gold silk curtain in a candlelit room, standing alone, at the far right of the frame.", L),
  ("lastrose", f"A single red rose lying on the seat of an empty throne in a dark golden hall, one candle, at the far left of the frame.", R)],
 plan=P("0:candles t16:mirror 5:dressing 7:court 9:candles 11:window 13:veil 15:garden 17:court 19:rose 21:throne 23:council 25:window 27:yard 29:glance 31:rose "
        "33:garden 35:candles 37:rose 39:throne 41:gallery 43:mirror 45:gallery 47:night 49:harp 51:veil 53:garden 55:glance 57:crownoff 59:throne 61:lastrose"))

A[6] = dict(slug="06-whispers-of-avalon", title="Whispers of Avalon", place="The lake and the isle of Avalon, between the worlds",
 light="Luminous silver mist, teal water, violet twilight and moon blue",
 idea="Morgan's song, and the most magical one. The lake and the isle are lit like a dream. She weaves, watches and reaches into Camelot through the mist, into the sleep of the king and queen and the restless nights of Lancelot.",
 imgs=[("veil", f"{cap(LAKE)}, at violet twilight, a wall of silver mist standing over the water like a curtain, low in the frame.", C),
  ("shore", "A reedy lake shore at dusk, a small wooden boat pulled up on the pebbles, teal water and silver mist, at the far left of the frame.", R),
  ("isle", "The isle of Avalon rising from silver mist on a teal lake, an old apple orchard and a small round stone tower on it, a pale full moon above, low in the frame.", C),
  ("glass", "A perfectly still lake at night, the moon and the dark trees reflected in it like a mirror, low in the frame, violet and silver.", C),
  ("edge", f"{MORGAN}, walking barefoot along the shore at the far right of the frame, half in mist and half in moonlight.", L),
  ("face", f"Close view of {MORGAN}, her grey eyes looking straight ahead, silver mist behind her, at the far left of the frame.", R),
  ("bowl", f"{MORGAN}, looking down into a silver bowl of water that glows with a faint gold light, at the far right of the frame, a dark stone room.", L),
  ("loom", f"{MORGAN}, weaving at a tall wooden loom at the far left of the frame, the threads glowing silver and gold, violet shadows.", R),
  ("orchard", "An apple orchard in white blossom on the isle of Avalon at dawn, women in white robes walking between the trees, teal mist, low in the frame.", C),
  ("sleep", f"{ARTHUR} and {GUIN}, asleep in a great bed in a dark chamber of Camelot, a thin violet mist curling in through the open window, at the far right of the frame.", L),
  ("wall", f"{LANCE}, standing alone on the castle wall at night at the far left of the frame, looking out at violet mist rolling over the land.", R),
  ("stream", "A dark fast stream rushing between mossy rocks in a moonlit forest, teal and silver light on the water, at the far right of the frame.", L),
  ("ripple", f"Close view of a woman's pale fingertip touching the surface of still dark water, a single ring of ripples spreading out in silver, at the far right of the frame.", L),
  ("dagger", f"{MORGAN}, smiling faintly, one hand open in front of her and a thin silver dagger held behind her back in the other, at the far left of the frame, mist.", R),
  ("boat", "A small boat with a single glowing lantern gliding through silver mist on dark teal water, no one rowing, low in the frame.", C),
  ("stones", f"{cap(STONES)} under a full moon, silver mist flowing between them, at the far left of the frame.", R),
  ("waits", f"{MORGAN}, seen from behind, standing still on the shore of a misty lake at the far right of the frame, looking out towards a faint island.", L),
  ("camelot", f"{cap(CASTLE)}, seen from far away across the misty lake at night, its windows glowing gold, low in the frame.", C)],
 plan=P("0:veil t16:shore 3:isle 5:glass 7:bowl 9:ripple 11:camelot 13:veil 15:loom 17:isle 19:orchard 21:edge 23:face 25:bowl 27:dagger 29:ripple 31:loom 33:isle 35:glass 37:veil "
        "39:sleep 40:wall 41:glass 43:stream 45:camelot 47:boat 49:stones 51:dagger 53:loom 55:face 57:orchard 59:waits"))

A[7] = dict(slug="07-the-forbidden-flame", title="The Forbidden Flame", place="Camelot at night: the throne room, corridors and the rose garden",
 light="Deep crimson and amber torchlight against midnight blue shadows",
 idea="Everything happens at night and almost in the dark: a glance, two hands that nearly touch, a step through a door. The pictures never show more than that. Arthur is always somewhere else, in another room, unseeing.",
 imgs=[("throne", f"A dark throne room at night, {THRONE} empty, two torches burning crimson and amber, deep blue shadows, at the far left of the frame.", R),
  ("pillar", f"{LANCE}, standing in the shadow of a tall stone pillar in a torchlit throne room at the far right of the frame, looking across the room.", L),
  ("vow", f"{LANCE}, kneeling with his sword held upright before {ARTHUR} in a sunlit hall, at the far left of the frame, the memory of a bright day.", R),
  ("candle", "Close view of a single candle flame burning tall and still in a dark room, deep crimson and blue, at the far right of the frame.", L),
  ("feast", f"{GUIN} and {LANCE}, seen across a crowded candlelit feast, their eyes meeting over the heads of the guests, low in the frame.", C),
  ("hands", "Close view of a woman's hand with a gold ring and a man's bare hand resting on a stone balustrade at night, almost touching, torchlight, at the far right of the frame.", L),
  ("corridor", f"{GUIN}, walking down a dark corridor with a candle at the far left of the frame, faces of courtiers watching from the alcoves.", R),
  ("whisper", "Two courtiers in rich clothes whispering behind their hands in a torchlit doorway, looking sideways, at the far right of the frame.", L),
  ("garden", f"{GUIN} and {LANCE}, standing close together in a moonlit rose garden at night, not touching, at the far left of the frame, deep blue and silver.", R),
  ("alcove", f"{GUIN} and {LANCE}, in a dark stone alcove lit by one torch, their foreheads nearly touching, eyes closed, at the far right of the frame.", L),
  ("council", f"{ARTHUR}, working late at a table covered with maps in a distant room, alone with one candle, at the far left of the frame, unaware.", R),
  ("hearth", "A hearth fire blazing high in an empty stone room at night, crimson and amber light on the walls, at the far right of the frame.", L),
  ("door", f"Close view of a knight's boot stepping across the threshold of a heavy wooden door left half open at night, warm candlelight spilling out, at the far left of the frame.", R),
  ("tower", f"{cap(CASTLE)} at night, seen from far below, one high window glowing warm crimson in the dark tower, a deep blue sky, low in the frame.", C),
  ("embrace", f"The silhouettes of {GUIN} and {LANCE} in an embrace against the glow of a fire, in a dark room, at the far right of the frame.", L),
  ("watch", f"{MORGAN}, watching from the dark at the end of a torchlit corridor, at the far left of the frame, only her face lit.", R),
  ("dawn", f"{cap(CASTLE)} under a blood-red dawn sky, the towers dark against it, low in the frame.", C),
  ("smoke", "Close view of a torch just put out in an iron bracket on a stone wall, a thin line of smoke rising from it, cold blue dawn light, at the far left of the frame.", R)],
 plan=P("0:candle t8:throne 3:pillar 5:throne 7:vow 9:feast 11:hands 13:candle 15:alcove 17:garden 19:hearth 21:corridor 22:whisper 25:council 27:hands 29:door 31:candle "
        "33:alcove 35:garden 37:hearth 39:pillar 40:corridor 41:feast 43:watch 45:embrace 47:tower 49:hearth 51:embrace 53:council 55:dawn 57:smoke"))

A[8] = dict(slug="08-the-queens-lament", title="The Queen's Lament", place="Guinevere's rooms at night",
 light="Cold moonlit blue with candle gold, violet shadows",
 idea="One night, alone. The same rooms as her song, now cold and blue, with gold only in the candle and in the crown she can't put down. Arthur appears once, trusting and kind, which is the hardest picture in the album.",
 imgs=[("mirror", f"{GUIN}, looking into a tall bronze mirror at night at the far right of the frame, her reflection pale and unfamiliar, moonlight and one candle.", L),
  ("gold", "Close view of heavy gold necklaces and a thin gold circlet lying tangled on dark velvet like a chain, moonlight, at the far left of the frame.", R),
  ("hallway", f"{GUIN}, passing down a long dim hallway at the far right of the frame, two ladies whispering together behind her.", L),
  ("crowned", f"{GUIN}, on the day of her crowning, radiant in a sunlit hall full of flowers and gold light, at the far left of the frame, a memory.", R),
  ("judged", f"{GUIN}, walking through a hall where courtiers fall silent and turn to look at her, low in the frame, cold light.", C),
  ("shadow", f"The tall shadow of a woman on a moonlit stone wall, and beside it the faint shadow of a man, though she stands alone, at the far left of the frame.", R),
  ("braziers", f"{GUIN}, walking slowly between two rows of burning braziers in a dark corridor, at the far right of the frame, gold and blue light.", L),
  ("trust", f"{ARTHUR}, holding both of {GUIN}'s hands and smiling at her warmly, in a candlelit room, at the far left of the frame.", R),
  ("awake", f"{GUIN}, lying awake in a great bed with {ARTHUR} asleep beside her, moonlight across them, at the far right of the frame.", L),
  ("storm", f"{GUIN}, at a tall window at the far left of the frame, storm clouds lit violet over the dark land outside.", R),
  ("floor", f"{GUIN}, kneeling alone on the cold floor of an empty moonlit hall, her gown spread around her, low in the frame.", C),
  ("circlet", f"Close view of a woman's hands setting a thin gold circlet down on a stone table beside a candle, at the far right of the frame.", L),
  ("candle", "A single candle burning on a stone table in a dark blue room, an empty chair beside it, at the far left of the frame.", R),
  ("below", f"{LANCE}, standing alone in the dark courtyard far below at night, looking up towards a lit window, at the far right of the frame.", L),
  ("tear", f"Close view of the face of {GUIN} in candlelight, a tear on her cheek, her eyes looking down, at the far left of the frame.", R),
  ("rose", "Close view of a withered red rose lying on a moonlit stone window sill, at the far right of the frame.", L),
  ("alone", f"{GUIN}, standing alone in the middle of a vast golden hall at night, tiny in the frame, the moon through the high windows.", C)],
 plan=P("0:candle 1:mirror 3:mirror 4:gold 5:hallway 7:crowned 9:judged 10:shadow 11:candle 13:storm 15:braziers 17:gold 19:tear 21:braziers 23:judged 25:trust 27:awake 29:below "
        "31:storm 33:shadow 35:circlet 37:tear 39:floor 41:storm 43:mirror 45:below 47:floor 49:candle 51:storm 53:rose 55:circlet 57:tear 59:alone"))

A[9] = dict(slug="09-the-fall-of-brotherhood", title="The Fall of Brotherhood", place="The round hall, the queen's pyre and the siege",
 light="Burning orange torchlight and cold steel blue, crimson",
 idea="The secret is out, and the round table breaks. Mordred whispers, swords come out across the stone, Lancelot cuts his way to the queen and rides off with her. In the last pictures Arthur stands alone in the hall where it all began.",
 imgs=[("hall", f"{cap(TABLE)}, in a round stone hall lit by torches, the chairs half empty, cold blue light from the windows, low in the frame.", C),
  ("silence", f"{cap(KNIGHTS)}, sitting round {TABLE} in tense silence, none of them looking at each other, torchlight, low in the frame.", C),
  ("whisper", f"{MORDRED}, leaning in to whisper into a knight's ear in a torchlit doorway, at the far right of the frame, smiling.", L),
  ("mordred", f"{MORDRED}, standing in shadow at the far left of the frame, his face lit orange by a torch, watching.", R),
  ("accuse", f"{MORDRED}, pointing across {TABLE} at {LANCE}, knights rising from their chairs, at the far right of the frame.", L),
  ("drawn", "Swords drawn across a round stone table, knights in bright surcoats facing each other, the blades crossing in the torchlight, low in the frame.", C),
  ("corridor", f"{LANCE}, fighting his way down a torchlit corridor against knights in crimson surcoats, at the far left of the frame, light flashing on the steel.", R),
  ("pyre", f"{GUIN}, in a plain white gown, standing between guards beside an unlit pyre in a castle yard at dawn, at the far right of the frame, a silent crowd.", L),
  ("rescue", f"{LANCE}, on a white horse, pulling {GUIN} up into the saddle as guards scatter, at the far left of the frame, orange dawn light.", R),
  ("ride", f"{LANCE} and {GUIN}, riding away together on one white horse across a dark moor, Camelot behind them, low in the frame, steel blue dawn.", C),
  ("siege", "Two armies camped on opposite banks of a river below a strong castle, rows of tents and banners, campfires, low in the frame, cold evening.", C),
  ("grief", "A knight in a crimson surcoat kneeling on wet ground, holding the helmet of a fallen brother against his chest, at the far right of the frame, cold light.", L),
  ("arthur", f"{OLD}, standing alone at {TABLE} in an empty hall, one hand resting on the stone, at the far left of the frame, cold light.", R),
  ("crack", "A round stone table split in two by a deep crack, one half sunk lower than the other, in a dark hall, low in the frame.", C),
  ("chairs", "Overturned oak chairs and a broken shield lying on a stone floor beside a round table, at the far right of the frame, torchlight.", L),
  ("banner", f"{cap(BANNER)}, torn and lying trampled on a stone floor, at the far left of the frame, cold blue light.", R),
  ("echo", "An empty round stone hall with tall shafts of cold light falling across a broken round table, low in the frame.", C)],
 plan=P("0:hall 1:silence 3:hall 4:silence 5:whisper 7:mordred 9:accuse 11:drawn 13:drawn 15:corridor 17:chairs 19:banner 21:drawn 23:corridor 25:pyre 26:rescue 27:ride 29:siege "
        "31:drawn 33:grief 35:siege 37:chairs 39:arthur 41:crack 43:banner 45:arthur 47:crack 49:grief 51:siege 53:banner 55:arthur 57:echo"))

A[10] = dict(slug="10-the-battle-of-camlann", title="The Battle of Camlann", place="The valley of Camlann, one day from dawn to dusk",
 light="Blood-red dawn and storm steel blue, fire orange",
 idea="The same valley where Ashes of Albion begins, on the day of the battle. The colours are the strongest of the album here, red sky and steel, and then they burn out. The last picture is the field left behind, which is the first picture of Ashes of Albion.",
 imgs=[("dawn", f"{cap(VALLEY)}, at a blood-red dawn, two armies drawn up in dark lines on either side of the river, low in the frame.", C),
  ("alone", f"{OLD}, on a grey horse alone on a low rise at the far left of the frame, looking down at the armies, the red sky behind him.", R),
  ("banners", f"{cap(BANNER)} and long black banners streaming in a hard wind over two armies, at the far right of the frame, red storm clouds.", L),
  ("adder", "Close view of a knight's hand drawing a sword from its scabbard in long grass at dawn, the steel catching red light, at the far left of the frame.", R),
  ("clash", "Two armies of knights and spearmen crashing together across a shallow river, mud and water thrown up, low in the frame, steel blue and red light.", C),
  ("smoke", "Knights fighting on foot in drifting smoke, shapes of shields and swords, orange fire light behind, at the far right of the frame.", L),
  ("mordred", f"{MORDRED}, on a black horse at the head of his army at the far right of the frame, holding a long sword, black banners behind him.", L),
  ("face", f"{OLD} and {MORDRED}, facing each other on foot in the middle of the battlefield, the fighting around them falling away, low in the frame, red sky.", C),
  ("spear", f"{OLD}, gripping a long spear in both hands, at the far left of the frame, his face set, smoke behind him.", R),
  ("strike", f"The silhouettes of {OLD.split(',')[0]} and {MORDRED.split(',')[0]} striking at each other at the same moment against a blazing red sky, at the far right of the frame.", L),
  ("knees", f"{OLD}, on his knees on the battlefield, leaning on {SWORD} planted in the ground, at the far left of the frame, smoke and red light.", R),
  ("bedivere", f"A knight in a dented helmet supporting {OLD} as they stagger away from the battle, at the far right of the frame, dusk.", L),
  ("crown", f"Close view of {CROWN} lying in trampled mud beside a broken spear, at the far right of the frame, red dusk light.", L),
  ("sunset", "A red sun setting through drifting smoke over a battlefield of broken spears, low in the frame.", C),
  ("hill", f"A sword stuck upright in the ground on top of a low hill, black against a fiery orange sky, at the far left of the frame.", R),
  ("morgan", f"{MORGAN}, standing on a far hill above the battlefield at the far right of the frame, mist around her, watching.", L),
  ("field", f"{cap(VALLEY)}, at dusk after a great battle, the pale castle just visible on that hill, the valley floor scattered with the dark shapes of broken spears and shields in low mist, completely still, low in the frame.", C),
  ("rain", f"{cap(STONES)} on the ridge above a smoking battlefield, at the far left of the frame, a storm sky torn with red.", R)],
 plan=P("0:dawn 1:rain 3:dawn 5:alone 7:banners 9:spear 11:adder 13:clash 15:smoke 17:banners 19:clash 21:smoke 23:alone 25:mordred 27:face 29:morgan 31:clash 33:banners 35:smoke "
        "37:mordred 39:face 41:spear 43:strike 45:knees 47:morgan 49:sunset 51:bedivere 53:crown 55:hill 57:field"))

A[11] = dict(slug="11-avalons-veil", title="Avalon's Veil", place="The lake shore and the isle of Avalon",
 light="Luminous silver-blue mist, pearl, teal and soft gold",
 idea="After the red of Camlann, everything goes silver and quiet. The sword goes back to the water, three queens come for the king in a black barge, and Morgan, who worked against him all his life, holds his head on the way to Avalon.",
 imgs=[("shore", f"{OLD}, lying on a cloak on the pebbles of a misty lake shore at the far right of the frame, a knight kneeling beside him, silver dawn.", L),
  ("hand", f"Close view of a pale hand resting on the gold grip of {SWORD}, on a dark cloak, at the far left of the frame, silver light.", R),
  ("arm", f"A woman's pale arm in a white sleeve rising from the still surface of a misty lake, holding {SWORD} upright, at the far right of the frame, silver and teal.", L),
  ("barge", "A long black barge with a single glowing lantern at the prow gliding out of silver mist on a teal lake, low in the frame.", C),
  ("queens", f"Three queens in black hooded gowns standing in a black barge, {MORGAN} among them, a king lying across the barge with his head in her lap, at the far left of the frame.", R),
  ("lantern", "Close view of the glowing lantern on the prow of a black barge reflected in dark still water, mist all around, at the far right of the frame.", L),
  ("isle", "The isle of Avalon rising from silver mist at dawn, an old apple orchard in white blossom and a small round stone tower, low in the frame.", C),
  ("bier", f"{OLD}, lying still on a stone bier under apple trees in white blossom, women in white robes standing around him, soft gold light, at the far right of the frame.", L),
  ("morgan", f"{MORGAN}, kneeling beside a sleeping king, her hand on his brow, her face sad and calm, at the far left of the frame, silver light.", R),
  ("watcher", "A lone knight in a dented helmet standing on a misty shore at the far right of the frame, watching a black barge disappear into the mist.", L),
  ("fire", "A few knights and villagers sitting around a small fire at night, talking quietly, at the far left of the frame, deep blue night.", R),
  ("closing", "A wall of silver mist closing over a teal lake like a curtain, the last glint of a lantern inside it, low in the frame.", C),
  ("sleep", f"{OLD}, asleep on a stone bier inside a quiet hill, his hands folded on {SWORD}, soft gold light on his face, at the far right of the frame.", L),
  ("crown", f"Close view of {CROWN} left on the wet pebbles of a lake shore, mist beyond, at the far left of the frame, pearl light.", R),
  ("lake", f"{cap(LAKE)}, at dawn, empty and silver, low in the frame.", C),
  ("sand", "Close view of a man's armoured hand open on a pebbled shore, the fingers loose, silver light on the steel, at the far right of the frame.", L),
  ("fade", "The isle of Avalon almost gone in thick silver mist, only the faint top of a round tower and a few blossoming trees still visible, low in the frame.", C)],
 plan=P("0:lake 1:shore 3:sand 5:hand 7:crown 9:shore 11:barge 13:barge 15:isle 17:closing 19:lantern 21:queens 23:morgan 25:isle 27:bier 29:arm 31:barge 33:lantern 35:isle 37:closing "
        "39:watcher 40:fire 43:sleep 45:bier 47:sleep 49:queens 51:isle 53:morgan 55:lake 57:fade"))

A[12] = dict(slug="12-the-once-and-future-king", title="The Once and Future King", place="The land long after, and the hill where the king sleeps",
 light="Gold dawn breaking over deep blue, emerald hills, hopeful",
 idea="The king sleeps, and the story keeps him alive. An old bard tells it by the fire, the same bard who walks through Ashes of Albion. The last pictures are dawn: the sleeping king opening his eyes, and the land green and lit gold.",
 imgs=[("cave", f"{OLD}, asleep on a stone bier in a great cave under a hill, knights asleep around him against the walls, soft gold light from above, low in the frame.", C),
  ("bard", f"{BARD}, telling a story by a fire to a ring of children at night at the far right of the frame, their faces lit gold.", L),
  ("hill", f"{cap(VALLEY)}, at sunrise, green and peaceful, the steep lone hill on the far horizon crowned with old ruins, low in the frame.", C),
  ("song", "Villagers singing together in a firelit tavern, a man with a fiddle, warm gold light, at the far left of the frame.", R),
  ("stone", f"A waist-high block of rough grey granite with an empty slot in its top, covered in moss and wild flowers, in the middle of {STONES}, gold morning light, low in the frame.", C),
  ("mountains", "Wind moving across golden grass on high mountains at dawn, deep blue valleys below, at the far right of the frame.", L),
  ("lake", f"{cap(LAKE)}, calm in the early morning, low in the frame, the mist turning gold.", C),
  ("kind", "A young woman helping an old man to his feet in a muddy village street, people watching, at the far left of the frame, soft morning light.", R),
  ("banner", f"A small child holding up a faded scrap of crimson cloth with a gold dragon on it, at the far right of the frame, the bard smiling beside her.", L),
  ("storm", "Dark storm clouds rolling over a wide green land, a single ray of gold light breaking through onto a hill, low in the frame.", C),
  ("sword", f"{cap(SWORD)}, lying deep under clear teal water on the bed of a lake, glowing faintly, seen from above, at the far left of the frame.", R),
  ("crown", f"Close view of {CROWN} resting on a stone ledge in a dark cave, beginning to glow gold, at the far right of the frame.", L),
  ("eyes", f"Close view of the face of {OLD}, asleep in a cave, his eyes just opening, a ray of gold light across them, at the far left of the frame.", R),
  ("mouth", f"The silhouette of a king in armour standing at the mouth of a cave in a hillside, looking out at a brilliant gold dawn, at the far right of the frame.", L),
  ("wake", "Knights in old armour stirring and rising in a great cave, dust on their shoulders, gold light pouring in, low in the frame.", C),
  ("dawn", f"{cap(VALLEY)}, at a brilliant gold dawn, the river shining, long shadows on emerald fields, low in the frame.", C),
  ("isle", "The isle of Avalon in a golden dawn, the mist lifting off the lake, the orchard in blossom, low in the frame.", C),
  ("hilltop", "A lone figure standing on a green hilltop at sunrise, seen from behind, looking out over a vast land of rivers and fields, low in the frame.", C)],
 plan=P("0:cave 1:cave 3:bard 5:song 7:stone 9:hill 11:lake 13:cave 15:dawn 17:storm 19:mouth 21:mountains 22:lake 23:kind 25:bard 27:banner 29:sword 31:cave 33:dawn 35:storm "
        "37:mouth 39:storm 41:sword 42:crown 43:eyes 45:wake 47:isle 49:mouth 51:dawn 53:wake 55:hilltop 57:isle"))
