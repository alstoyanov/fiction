# Shared descriptions: the same words every time, so the same person, place or thing comes back
SPIRIT = "the spirit of the land, a translucent woman glowing faintly moonlit blue, with long silver hair, a thin white veil completely hiding her face and a torn white gown"
BARD = "an old wandering bard in a patched brown hooded cloak with a small wooden lute on his back, seen from behind"
GUIN = "Guinevere, a woman of about forty with long auburn hair in a loose braid and a heavy grey-green wool cloak"
PERC = "Percival, a lean knight of about thirty-five with short fair hair, dull worn chainmail and a ragged white surcoat with no emblem"
BANNER = "a long crimson war banner with a faded gold dragon"
CROWN = "a plain gold crown with five tall points"
HILL = "a steep lone hill above a river bend"
CASTLE = "Camelot, a pale stone castle with one tall central tower, on a steep lone hill above a river bend"
STONES = "a ring of seven ancient standing stones, one of them leaning"
VALLEY = "a wide valley seen from a low rise, with a tall leaning boulder at the far left, a winding river in the middle and a steep lone hill on the far horizon"
THRONE = "a carved oak throne with dragon-headed armrests on three stone steps"

C, R, L = "C", "R", "L"
A = {}
A[1] = dict(slug="01-where-the-banners-fell", title="Where the Banners Fell", when="One day, dawn to night, at Camlann", light="Cold grey light, wet earth brown and iron, faint crimson and tarnished gold",
 idea="The battle is already over. We cross the field from dawn to night and see what's left: banners, iron, two dead men who were a king and his son. An old bard finds a scrap of the dragon banner and takes it with him. He and that scrap carry the story through the rest of the album.",
 shots=[
 ("intro", f"First light over the field of Camlann after a great battle: {VALLEY}, a pale castle just visible on that hill, the valley floor scattered with the dark shapes of broken spears and shields in low mist, completely still and deserted.", C, "push", {"fog": .9, "crows": .2}),
 ("title", f"Rows of tattered war banners on leaning poles along the bottom of the frame, crimson, blue and ochre cloth torn and hanging, and on the low ridge behind them, clearly visible, {STONES}, heavy grey sky.", C, "right", {"fog": .7, "ash": .5}),
 ("v1a", "A burnt-out siege camp at the edge of a battlefield, blackened timbers with a few dull glowing coals along the bottom of the frame, a broken sword upright in scorched earth at the far left, dark empty plain behind.", R, "left", {"fog": .6, "ash": .5, "flicker": .5}),
 ("v1a2", "Low camera in long pale grass on a silent battlefield, iron helmets and round Celtic shields half hidden in the grass along the bottom of the frame, dark hills far behind.", C, "down", {"fog": .7, "dust": .5}),
 ("v1b", "An enormous unmoved grey sky over a thin strip of dark churned earth with spears and broken cart wheels along the very bottom of the frame, one faint line of cold light on the horizon.", C, "up", {"fog": .5, "crows": .3}),
 ("v1b2", "An open, empty iron gauntlet lying palm up on wet black earth at the far right of the frame, close view, fallen banners blurred in the mist far behind.", L, "push", {"fog": .5, "dust": .5}),
 ("pre", f"{SPIRIT[0].upper()+SPIRIT[1:]}, standing at the far left of the frame among tall standing stones in the mist, dark battlefield behind her.", R, "orbit", {"fog": .9, "dust": .8}),
 ("chA", f"{BANNER[0].upper()+BANNER[1:]}, torn and hanging from a broken pole at the far left of the frame, filling the left edge, behind it an endless field of fallen banners reaching to a distant castle on a steep lone hill.", R, "push", {"fog": .7, "ash": .7}),
 ("chB", "Dozens of fallen war banners lying in the mud, low angle, heavy wet cloth in faded crimson, blue and ochre along the bottom of the frame, broken poles pointing in every direction, misty plain and dark sky behind.", C, "pull", {"fog": .7, "ash": .5}),
 ("v2a", "Mordred, a fallen knight in black plate armour with a closed, pointed black visor, lying on his back among other still, nameless soldiers in the mist, low along the bottom of the frame, a black cloak spread under him.", C, "right", {"fog": .6, "crows": .4}),
 ("v2b", "Arthur, an old king with a grey beard in battered golden armour and no crown, lying with closed eyes on the shore of a dark lake, low in the frame, both hands resting on the hilt of a long sword, black water and mist stretching away behind him.", C, "orbit", {"fog": .8}),
 ("v2b2", "A black, mirror-still lake at dusk with a small empty wooden boat low in the frame, a far misty island with a ruined tower on the horizon, dark empty sky above.", C, "up", {"fog": .7, "dust": .4}),
 ("v3a", "A bare, twisted oak at the far right of the frame with a few black crows perched quietly on its branches, dark battlefield with puddles reflecting a stormy sky, broken spears in the mud.", L, "right", {"rain": .7, "fog": .5, "crows": 1}),
 ("v3b", "A rusting helmet and a round shield sinking into wet black earth, low in the frame, small green shoots already growing around them, dark field and storm sky out of focus behind.", C, "down", {"rain": .5, "fog": .5}),
 ("bridge", f"{SPIRIT[0].upper()+SPIRIT[1:]}, seen from behind at the far right of the frame, walking away into thick mist between ancient standing stones, the hem of her gown dissolving into the mist, darkness around her.", L, "orbit", {"fog": 1, "dust": .8}),
 ("fcA", "Nightfall over an endless dark plain of leaning banner poles, one tiny hooded figure with a lantern and a lute on his back crossing the field alone at the lower right, no other light anywhere.", C, "push", {"fog": .8, "ash": .6}),
 ("fcB", "Close view of an old weathered hand in a frayed brown sleeve lifting a small torn scrap of crimson cloth with gold thread out of the mud, low at the far right of the frame, lantern light on the fingers, night behind.", L, "pull", {"fog": .6, "ash": .4, "flicker": .5}),
 ("outro", "An empty field at night under thick mist, nothing left except one weathered standing stone, small, at the bottom of the frame, with a very faint moonlit blue glow beside it, almost total darkness everywhere else.", C, "pull", {"fog": 1}),
 ])
A[2] = dict(slug="02-the-broken-crown", title="The Broken Crown", when="Days later, inside Camelot", light="Dim daylight through tall narrow windows, cold stone grey, dark oak and tarnished gold",
 idea="Camelot still stands, but nobody is in charge of it. The crown lies in two halves on the steps of the throne, and nobody dares to pick it up. Rumours start, lords arrive, and the hall empties again. The camera keeps coming back to the two halves.",
 shots=[
 ("intro", "A long empty throne hall seen through tall half-open oak doors, thin grey light on a polished stone floor, and in the floor only, not in the room, the faint blue reflection of a veiled woman.", C, "push", {"dust": .7}),
 ("title", f"Close view of {CROWN}, broken cleanly into two halves, lying on grey stone steps at the bottom of the frame, dark hall out of focus behind.", C, "orbit", {"dust": .8}),
 ("v1a", "A huge round oak table in a dim stone hall, its high-backed chairs all empty, one overturned, a single glove and a sheathed sword left behind on the wood, along the lower half of the frame.", C, "right", {"dust": .8}),
 ("v1b", f"{THRONE[0].upper()+THRONE[1:]} at the far right of the frame, empty and covered in dust and cobwebs, a crimson cloth slipping from its seat, long dark hall behind.", L, "push", {"dust": .9}),
 ("pre", f"{SPIRIT[0].upper()+SPIRIT[1:]}, standing beside an empty oak throne at the far left of the frame, her hand held just above the armrest without touching it.", R, "orbit", {"dust": .8, "fog": .4}),
 ("chA", f"Low view across grey stone steps: the two halves of {CROWN} at the bottom of the frame, a narrow shaft of pale light falling just beside them and missing them.", C, "left", {"dust": 1}),
 ("chB", "A bare stone wall with a long pale outline in the dust where a great sword once hung, two empty iron hooks, an empty scabbard on the floor below, at the far left of the frame.", R, "push", {"dust": .7}),
 ("v2a", "Two servants in plain wool whispering in a dark castle corridor at the far right of the frame, faces turned away, one small candle between them, long black corridor beside them.", L, "left", {"dust": .5, "flicker": .7}),
 ("v2b", "A black barge with three veiled women in dark robes gliding over a still grey lake, small and low in the frame, a misty island of apple trees on the horizon.", C, "right", {"fog": .9}),
 ("brk", "A great empty castle hall with long rows of unlit iron candle stands on both sides, tall narrow windows, long pale rectangles of daylight on the bare floor, seen from a gallery above, low in the frame.", C, "down", {"dust": .9}),
 ("v3a", "Five rough lords in fur cloaks standing in a throne hall with their backs to one another, faces in shadow, hands on their sword hilts, low along the bottom of the frame, tall dark windows above.", C, "orbit", {"dust": .6, "flicker": .4}),
 ("v3b", "A great dragon carved into a castle wall at the far left of the frame, a deep crack running through its chest, an empty round socket where a jewel used to be.", R, "up", {"dust": .7}),
 ("bridge", f"{SPIRIT[0].upper()+SPIRIT[1:]}, seen from behind, small at the centre bottom of the frame, walking out through the tall doors of a dark throne hall into pale mist.", C, "pull", {"fog": .7, "dust": .5}),
 ("fcA", f"The two halves of {CROWN} on stone steps in cold moonlight, thick with dust, a spider's web stretched between them, at the far right of the frame, black hall behind.", L, "push", {"dust": .6}),
 ("fcB", "The throne hall at night, abandoned in a hurry: overturned chairs, a fallen candlestick and dead leaves across the floor along the bottom of the frame, doors standing open to the dark.", C, "pull", {"fog": .5, "dust": .5}),
 ("outro", "Close view of an old weathered hand in a frayed brown sleeve drawing a plain dark cloth over two halves of a gold crown on a stone step, low at the far right of the frame, deep darkness around.", L, "down", {"dust": .5}),
 ])
A[3] = dict(slug="03-ashes-of-camelot", title="Ashes of Camelot", when="The next autumn, after the fire", light="Charcoal black, ash white and a few dull ember reds, flat overcast light",
 idea="Fire has gone through Camelot. We see the places from song 2 again, burnt: the gate, the throne, the round table. Guinevere walks through them alone, and at the end she leaves.",
 shots=[
 ("intro", f"{CASTLE}, burnt and roofless, seen from across the river under a heavy grey sky, small and low in the frame, black scorch marks on the pale walls.", C, "push", {"fog": .6, "ash": .7}),
 ("title", "The great gate of a burnt castle, broken doors hanging open and a raised portcullis, seen from the path below, drifts of grey ash across the threshold along the bottom of the frame.", C, "push", {"ash": .9, "fog": .5}),
 ("v1a", "An abandoned castle courtyard after a fire, toppled statues of knights in the ash along the bottom of the frame, an empty wall walk above with no guards.", C, "right", {"ash": .8, "fog": .4}),
 ("v1b", "An enormous cold fireplace in a ruined hall at the far left of the frame, its stones burnt black, a single iron pot on its side, a long dark corridor leading away beside it.", R, "left", {"ash": .6, "dust": .5}),
 ("pre", f"{SPIRIT[0].upper()+SPIRIT[1:]}, at the far right of the frame in a burnt stone corridor, her gown turning to grey ash where it touches the floor.", L, "orbit", {"ash": .9, "fog": .5}),
 ("chA", f"{THRONE[0].upper()+THRONE[1:]}, scorched black and covered in pale ash, standing in a great hall with no roof, low in the frame, grey sky above.", C, "push", {"ash": 1, "fog": .4}),
 ("chB", f"The burnt remains of {BANNER}, hanging from a charred roof beam at the far left of the frame, edges black, the dragon barely visible, ruined hall and open sky behind.", R, "up", {"ash": 1, "embers": .2}),
 ("brk", "The inside of a burnt castle tower seen straight up from the floor, a broken wooden spiral stair clinging to the black round walls, a circle of pale grey sky at the top.", C, "up", {"ash": 1}),
 ("v2a", f"{GUIN}, walking alone through a huge burnt chamber with tall empty windows, small at the lower right of the frame, seen from the side, her shadow long on the ash.", L, "left", {"ash": .6, "dust": .5}),
 ("v2b", "A huge round oak table split in two by fire in a ruined hall, burnt high-backed chairs around it, along the lower half of the frame, ash on everything.", C, "orbit", {"ash": .7}),
 ("v3a", "A tall pale stone tower with a wide crack running from top to bottom, at the far right of the frame, ivy starting to climb it, grey clouds behind.", L, "up", {"fog": .5, "crows": .4}),
 ("v3b", "A shepherd family sheltering in the corner of a ruined castle chapel with a small cooking fire, seen from far away, low in the frame, sheep among the fallen stones, nobody looking at the ruins.", C, "push", {"fog": .5, "flicker": .6}),
 ("bridge", f"{SPIRIT[0].upper()+SPIRIT[1:]}, standing at the top of a broken stone staircase that ends in the open air, at the far left of the frame, empty grey sky beyond.", R, "up", {"fog": .8, "ash": .5}),
 ("fcA", f"{CASTLE}, a black broken silhouette at dusk, the central tower fallen, seen from across the river, low in the frame, last grey light behind it.", C, "pull", {"fog": .7, "ash": .7}),
 ("fcB", "Close view of a woman's open hands letting pale ash run through her fingers, grey-green wool sleeves, at the far right of the frame, dark ruins out of focus behind.", L, "push", {"ash": 1}),
 ("outro", f"{GUIN}, seen from behind, walking away alone down the road from a ruined castle gate, small and low in the frame, first frost on the fields ahead of her.", C, "pull", {"fog": .7, "ash": .4}),
 ("outro2", f"Thick fog swallowing a ruined castle on {HILL}, only the top of one broken tower still showing above it, small and low in the frame, dusk.", C, "up", {"fog": 1, "ash": .3}),
 ])
A[4] = dict(slug="04-the-queen-in-exile", title="The Queen in Exile", when="The winter after", light="Pale winter light, frost white, slate blue and bone, low exposure, muted",
 idea="Guinevere's own song, so she leads and we see only her. The male voice answers as the memory of a knight in faint bronze light, always far behind her: the mirror image of the blue spirit. She walks through winter until the snow takes her footprints.",
 shots=[
 ("intro", f"{GUIN}, close view from behind at the far left of the frame, frost on her hood and braid, looking out over an empty white moor.", R, "push", {"fog": .7, "snow": .3}),
 ("title", f"A vast winter moor with a thin road, {GUIN}, very small and low in the frame, walking away from a far ruined castle on {HILL}.", C, "pull", {"fog": .6, "snow": .4}),
 ("v1a", f"{GUIN}, crossing an old stone bridge over a half-frozen river, low in the frame, bare trees and a leaning milestone, grey winter fields behind.", C, "right", {"fog": .6, "snow": .4}),
 ("v1b", "An open carved wooden chest abandoned in the snow at the far right of the frame, crimson silk and a thin gold circlet spilling out, all covered in frost, empty white land behind.", L, "push", {"snow": .5, "fog": .4}),
 ("pre", "The memory of a tall knight in a long cloak, a transparent figure in faint warm bronze light, standing motionless in a snow-covered field at the far right of the frame, face in shadow, dark winter forest behind.", L, "orbit", {"snow": .5, "fog": .7}),
 ("chA", f"{GUIN}, standing at the edge of a frozen lake at the bottom of the frame, and in the dark ice her reflection, wearing a golden crown and a royal gown.", C, "push", {"snow": .4, "fog": .5}),
 ("chB", f"{GUIN}, in close profile at the far left of the frame, first grey strands in her hair, cold wind pulling her hood, eyes lowered, dark snowy hills behind.", R, "left", {"snow": .6}),
 ("chB2", f"{GUIN}, walking over a snowfield in low winter sun, small at the lower left of the frame, and on the snow beside her a long shadow that wears a tall crown, although her head is bare.", R, "orbit", {"snow": .3, "fog": .4}),
 ("v2a", f"{GUIN}, outside a small village of low thatched houses at dusk in the snow, at the lower right of the frame, warm light in the windows, two villagers passing without looking at her.", L, "right", {"snow": .5, "flicker": .4}),
 ("v2a2", "The closed wooden door of a small thatched house at night at the far left of the frame, a line of warm light beneath it, footprints in the snow leading up to the step and away again.", R, "push", {"snow": .5, "flicker": .4}),
 ("v2b", "A single lit arched window high in a dark castle wall at the far left of the frame, two figures standing close together as silhouettes behind the glass, cold night and snow-covered roofs around it.", R, "push", {"snow": .5, "flicker": .4}),
 ("v3a", f"A field of unmarked graves under snow, each with an old sword as its marker, along the bottom of the frame, {GUIN}, standing alone among them, small, grey sky above.", C, "up", {"snow": .4, "fog": .6, "crows": .2}),
 ("v3b", f"{GUIN}, sitting on a stone bench in the cloister of an abandoned abbey, at the far right of the frame, snow blown in across the floor, empty arches beside her.", L, "left", {"snow": .4, "dust": .3}),
 ("bridge", "A single line of footprints crossing a wide untouched snowfield and stopping in the middle, seen from above, low in the frame, nobody there, grey fog all around.", C, "push", {"fog": 1, "snow": .4}),
 ("fcA", f"{GUIN}, seen from behind, walking into thick grey winter fog, half dissolved in it already, small and low in the frame.", C, "pull", {"fog": 1, "snow": .4}),
 ("fcB", "An empty grey-green wool cloak hanging on a bare thorn tree at the far right of the frame, frost on its folds, white emptiness behind it.", L, "orbit", {"fog": .8, "snow": .5}),
 ("outro", "A wide snowfield at dusk with faint, half-filled footprints at the bottom of the frame, no people, no buildings, grey land melting into grey sky.", C, "pull", {"fog": .9, "snow": .7}),
 ])
A[5] = dict(slug="05-the-last-pilgrim", title="The Last Pilgrim", when="Autumn, years later", light="Muted autumn ochre and dun brown sinking into violet dusk, soft low light",
 idea="Percival comes home from the Grail with nothing he can tell anyone. Everything around him is alive and ordinary, and he's always slightly outside it. From road to village to night, he never stops walking.",
 shots=[
 ("intro", f"{PERC}, stepping out of a small boat onto a misty shore at dawn, small at the lower left of the frame, still grey water behind him.", R, "push", {"fog": .9}),
 ("title", "An old road through autumn moorland, a tall wayside stone cross worn completely smooth at the far left of the frame, fallen leaves in the ruts, low hills fading into mist.", R, "right", {"fog": .7, "dust": .4}),
 ("v1a", f"{PERC}, seen from behind, walking down a sunken lane between old oaks in autumn, low in the frame, the lane curving away into shadow.", C, "push", {"fog": .5, "dust": .6}),
 ("v1b", f"A quiet river valley at harvest time with tiny people cutting barley, and {PERC}, standing apart on the near hillside at the far right of the frame, watching.", L, "left", {"dust": .6, "fog": .3}),
 ("pre", f"{SPIRIT[0].upper()+SPIRIT[1:]}, standing knee-deep in a slow dark river at the far left of the frame, one finger raised to her veiled lips, autumn trees behind.", R, "orbit", {"fog": .8, "dust": .6}),
 ("chA", f"A long straight road over empty brown hills, {PERC}, alone on it, small and low in the frame, enormous dim sky above.", C, "pull", {"fog": .6, "dust": .4}),
 ("chB", "Close view of two empty cupped hands with worn chainmail at the wrists, at the far right of the frame, a last trace of soft golden light fading in the palms, darkness around.", L, "push", {"dust": 1}),
 ("chB2", f"{PERC}, seen from behind, standing at the gate of a small deserted farmstead at dusk, low at the lower right of the frame, the house dark, weeds in the yard.", L, "left", {"fog": .7, "dust": .4}),
 ("v2a", f"A small village market in autumn with blurred people moving past, {PERC}, standing completely still among them, low at the lower right of the frame, looking at nothing.", L, "right", {"dust": .6}),
 ("v2b", "A sword and an unlit lantern leaning against an old tree at the far left of the frame, left behind, deep autumn leaves around them, dark wood beyond.", R, "down", {"dust": .5, "fog": .5}),
 ("v3a", f"Villagers leaning in around a tavern hearth, listening and waiting, {PERC}, in their middle staring past them into the dark, his face clearly visible in the firelight, low along the bottom of the frame.", C, "push", {"flicker": .8, "dust": .6}),
 ("v3b", "A still forest pool at the bottom of the frame, a knight kneeling at its edge, and in the water only the empty sky where his face should be.", C, "down", {"fog": .6, "dust": .4}),
 ("bridge", "A long thin white veil drifting on a dark river at dusk, low in the frame, faintly glowing moonlit blue, nobody near it, black trees on the far bank.", C, "right", {"fog": .9}),
 ("fcA", "An ancient standing stone shaped by weather like a walking hooded man, covered in moss, at the far right of the frame, violet dusk over the moor behind it.", L, "orbit", {"fog": .7, "dust": .3}),
 ("fcB", f"{PERC}, seen from behind, walking away into the night on a moorland road, almost a shadow, small and low in the frame, last violet light on the horizon.", C, "pull", {"fog": .8}),
 ("outro", "A small empty stone chapel at night, an arched niche in its wall with a clean circle in the dust where a cup once stood, at the far left of the frame, darkness beside it.", R, "push", {"dust": .8}),
 ])
A[6] = dict(slug="06-no-grail-no-king", title="No Grail, No King", when="A generation later, an ordinary grey day", light="Drab peat brown, smoke grey and wet straw, flat light with no visible sun",
 idea="Life goes on in a village that has lost its reasons. Pieces of the legend are everywhere, used as ordinary things: the round table is a market stall, the dragon banner covers a cart. Nobody notices, and nobody stops for the bard.",
 shots=[
 ("intro", "A muddy crossroads with a wooden signpost whose boards are all blank, at the far right of the frame, four roads fading into grey mist.", L, "push", {"fog": .8}),
 ("title", f"A poor grey village of low thatched houses along the bottom of the frame, people walking with their heads down, overgrown ruins on {HILL} far behind.", C, "right", {"fog": .6, "crows": .4}),
 ("v1a", "A wide muddy road with tired travellers going in both directions without looking at each other, a cart with a broken wheel at the lower left of the frame.", C, "left", {"fog": .6}),
 ("v1b", "The inside of a small chapel without a roof, weeds on the floor, a bare stone altar low in the frame, completely blank grey sky above.", C, "up", {"fog": .4, "dust": .4}),
 ("pre", f"{SPIRIT[0].upper()+SPIRIT[1:]}, barely visible and very transparent, standing in the middle of a busy village street at the far left of the frame, people passing without seeing her.", R, "orbit", {"fog": .7, "dust": .5}),
 ("chA", "Villagers waiting in silence around a stone well, empty wooden buckets in their hands, low along the bottom of the frame, worn faces, grey houses behind.", C, "push", {"fog": .6}),
 ("chB", "A market stall selling turnips on one large curved piece of an old round oak table with worn silver inlay, at the far right of the frame, muddy square behind.", L, "right", {"fog": .4, "dust": .3}),
 ("brk", "Three crooked scarecrows in torn old surcoats and dented rusty helmets standing in a stubble field, small and low in the frame, flat grey sky.", C, "left", {"fog": .7, "crows": .4}),
 ("v2a", f"{BARD}, standing at a village corner and playing his lute, a scrap of crimson cloth tied to its neck, at the far left of the frame, people walking past without stopping.", R, "left", {"fog": .5}),
 ("v2b", "A broken floor mosaic of a knight on horseback in a farmyard, many of its tiles missing, hens walking over it, low in the frame, barn and mud behind.", C, "down", {"dust": .5}),
 ("v3a", "Rough men with clubs carrying sacks of grain out of a barn at dusk while farmers stand aside and watch, low along the bottom of the frame.", C, "push", {"fog": .5, "flicker": .5}),
 ("v3b", f"{BANNER[0].upper()+BANNER[1:]}, patched and filthy, used as a cover over a loaded farm cart at the far right of the frame, rain-soaked yard behind.", L, "left", {"rain": .5, "fog": .4}),
 ("bridge", f"{SPIRIT[0].upper()+SPIRIT[1:]}, barely visible and very transparent, alone in an old church now used to store hay, at the far right of the frame, dim light through one small window.", L, "orbit", {"dust": 1}),
 ("fcA", "A long line of villagers walking home over a bare ridge at dusk, small dark silhouettes low in the frame, huge empty sky above.", C, "right", {"fog": .6, "crows": .3}),
 ("fcB", "A bare old wishing tree at the far left of the frame, hung with hundreds of rotten, colourless prayer ribbons, empty grey field behind.", R, "orbit", {"fog": .8}),
 ("outro", "A woman carrying two water buckets up a muddy village lane at first light, seen from behind, small and low in the frame, grey morning ahead of her.", C, "push", {"fog": .7}),
 ])
