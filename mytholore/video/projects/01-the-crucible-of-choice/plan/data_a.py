# Shared descriptions: always the same words, so the same person or thing comes back
MAN="a lean man of about thirty with short dark hair and a short dark beard, in a worn charcoal hooded coat"
JUDGE="an old judge of about sixty with short grey hair and a short grey beard, in a plain black robe"
BOY="a small thin boy of about six with dark hair, in an oversized grey jumper"
HALL="a vast dark gothic stone hall with tall pointed arches"
CAGE="a tall black wrought-iron cage with a pointed gothic dome and thin vertical bars"
CLOCK="a large round iron clock with plain marks instead of numbers"
DESK="a heavy dark oak desk"
PEN="a black fountain pen with a gold nib"
KEY="an old iron key with a round bow"
BOOK="a worn black leather notebook"
CLAY="a life-size grey clay figure of a man, unfinished, with the handprints of other people pressed into its shoulders and chest"
CHAIR="a worn brown leather armchair with the deep hollow of a body in its seat"
BLADE="a plain straight iron sword blade"
DOOR="a heavy black oak door with iron bands"
C,R,L="C","R","L"
A={}
# plan: (where it starts, picture). "0" = start of the song, a lyric = that line, ">lyric" = the instrumental after that line, "#2" = its second time
A[1]=dict(slug="01-the-architects-cage",title="The Architect's Cage",place="The hall with the cage",light="Charcoal black and ash grey, one thin line of molten orange light",
 idea="He wakes in a dark room and wants to know who locked him in. The pictures give the answer before he does: the drawings, the trowel, the fingerprints in the mortar are all his. At the end the cage is still standing, but its door is open by the width of a finger, and that gap is the only light.",
 imgs=[
 ("clock",f"{CLOCK} on a bare stone wall, at the far left of the frame, seen close from below, an empty dark stone room behind, a faint orange edge of light on the iron rim.",R),
 ("cage",f"{HALL}, and in the middle of it, low in the frame, {CAGE}, its door shut, a faint orange glow inside it.",C),
 ("room",f"{MAN}, sitting on the floor of a bare stone room without windows or doors, at the far right of the frame, his back against the wall, knees drawn up, face in shadow.",L),
 ("plans",f"{DESK} seen from its front edge, along the bottom of the frame, covered with unrolled building plans that show a fine white line drawing of a gothic cage, {PEN} and a steel compass lying on them, one low lamp, a dark stone room behind.",C),
 ("mason",f"{MAN}, seen from behind, laying a stone in a half-built wall at the far right of the frame, a trowel in his hand, wet mortar, dark hall beyond.",L),
 ("prints","Close view of a rough stone wall along the bottom of the frame, with a man's fingerprints pressed deep into the wet grey mortar between the stones, the wall rising into darkness.",C),
 ("inside",f"Seen from inside {CAGE}, {MAN}, seen from behind, low in the frame, both hands on the bars, a vast dark hall outside.",C),
 ("key",f"Close view of an open, dusty hand with {KEY}, red-brown with rust, lying in the palm, at the far right of the frame, black iron bars out of focus behind.",L),
 ("ajar",f"Close view of the door of {CAGE}, at the far left of the frame, standing open by the width of a finger, a thin line of molten orange light in the gap, dark hall beside it.",R),
 ("museum","A long dark gothic corridor like a museum, empty glass cases with small blank brass plaques along both walls, low in the frame, leading to a dead end of bare stone.",C),
 ("window","A tall pointed window closed up with bricks, a little pale light leaking through the cracks, at the far right of the frame, and beside it a tall mirror hidden under a grey cloth.",L),
 ("stairs",f"A narrow spiral staircase disappearing upwards into the dark at the far left of the frame, and at its foot {CLOCK}, taken down and leaning against the bottom step.",R),
 ("hammer","A heavy sledgehammer leaning against a stone wall at the far right of the frame, one long crack in the wall with thin orange light in it.",L),
 ("break",f"{MAN}, seen from behind, low in the frame, a sledgehammer raised over his shoulder in front of a huge cracked stone wall, fallen stones at his feet, orange light coming through the cracks.",C),
 ("mirror",f"A tall cracked mirror at the far left of the frame, and in it {MAN} with a trowel in his hand, looking back calmly, dust on the glass, dark room beside it.",R),
 ("open",f"{HALL} seen from high above, {CAGE} small and low in the frame, {MAN} sitting inside it, the cage door slightly open and one long line of orange light falling from it across the floor.",C)],
 plan=[("0","clock"),(">Every night.","cage"),("I woke up in a room","room"),("Wait, rewind it","plans"),("I'm the mason","mason"),("Tick... every second","prints"),("I AM THE ARCHITECT","inside"),("Nobody threw away","key"),("(Built it with","ajar"),
  ("Second floor of","museum"),("there's a window that","window"),("there's a clock that I","stairs"),("I called it my dep","mason"),("Tick... every second#2","prints"),("I AM THE ARCHITECT#3","inside"),("Nobody threw away#2","key"),("(Built it with#3","ajar"),
  ("If I built it","hammer"),("So I'm pulling out","plans"),("take a hammer","break"),("nobody to hate but","mirror"),("I AM THE ARCHITECT#5","cage"),("Nobody threw away#3","inside"),("(Built it with#5","ajar"),("Tick.#3","open")])
A[2]=dict(slug="02-clay-or-sculptor",title="Clay or Sculptor",place="The potter's cellar",light="Wet clay grey and charcoal black, a low orange glow from a kiln",
 idea="A room below the hall, where he was made. Other people's hands left their marks in him when he was too soft to argue. The clay figure stands for him: it starts as a thing on a wheel, wakes up, and at the end it's gone, with only wet footprints leading out of the door.",
 imgs=[
 ("wheel","A dark vaulted cellar studio, a potter's wheel with a shapeless lump of wet grey clay on it, low in the frame, tool racks on the walls, the faint orange glow of a kiln far behind.",C),
 ("figure",f"{CLAY}, standing in a dark vaulted cellar, low in the frame, the orange glow of a kiln behind it.",C),
 ("table","A long wooden table along the bottom of the frame with a few small things laid out like evidence: a child's worn shoe, a wooden toy horse, a cracked plate, a small tin box, one lamp above, darkness behind.",C),
 ("kitchen",f"{BOY}, barefoot, seen from behind at the far left of the frame, standing very still in the doorway of a dark old kitchen, a line of warm light under a closed door at the far end.",R),
 ("class","An empty old classroom, rows of wooden desks along the bottom of the frame, on every desk the same small grey clay figure with its hands folded, tall dark windows behind.",C),
 ("thumbs","Close view of the grey clay shoulder and neck of a statue at the far right of the frame, covered with deep thumbprints and finger marks of different sizes, darkness behind.",L),
 ("leaving","A potter's wheel with wet clay on it, at the far left of the frame, and far behind it the dark outline of a tall person walking away through a stone arch.",R),
 ("raise",f"{CLAY}, at the far right of the frame, looking down at its own raised hands, dark cellar behind, a soft orange edge of light.",L),
 ("touch","Close view of two hands almost touching, along the bottom of the frame, one of wet grey clay, one a real man's hand with clay on the fingers, darkness above.",C),
 ("night",f"{MAN}, at {DESK} at night, at the far right of the frame, writing in {BOOK} by the light of one candle, and behind him in the dark a row of motionless grey clay figures.",L),
 ("vessel","A tall grey clay vessel at the far left of the frame with a net of fine cracks, warm orange light glowing out through the cracks, dark stone shelf.",R),
 ("fallen",f"Two large old clay hands, broken off and lying on a stone floor along the bottom of the frame, and behind them, small, {CLAY}, standing free.",C),
 ("kiln","An open brick kiln at the far right of the frame, deep orange heat inside, shelves of unfinished clay heads in the shadow beside it.",L),
 ("tools","Close view of potter's tools on a dusty stone floor along the bottom of the frame, a cutting wire, a curved blade and a wooden knife, a man's hand reaching down to pick one up.",C),
 ("carve",f"{MAN}, with his sleeves rolled up and clay to the elbows, carving the shoulder of {CLAY}, both at the far left of the frame, warm kiln light from one side.",R),
 ("self",f"{MAN}, at the far right of the frame, the left half of his body still grey clay, the right half alive, shaping his own chest with his living hand, dark cellar behind.",L),
 ("steps","An empty potter's wheel in a dark vaulted cellar, low in the frame, wet clay footprints leading from it across the stone floor to an open door with pale light.",C)],
 plan=[("0","wheel"),(">I want to know if","figure"),("Let's start with","table"),("learned that love was","kitchen"),("learned the teacher","class"),("every lesson was","thumbs"),("But the potter put","leaving"),("Am I the clay","raise"),("They pressed their","touch"),
  ("Okay, cross-examine","table"),("see, the clay doesn't","night"),("so maybe I was soft","vessel"),("But the potter put#2","leaving"),("Am I the clay#2","figure"),("They pressed their#2","touch"),("I forgive the hands","fallen"),(">But forgiving them","kiln"),
  ("So I'm picking up","tools"),("and I'm carving out","carve"),("every morning back","night"),("I'm not the clay","self"),("They pressed their#3","carve"),("I'm the sculptor","raise"),("And the wheel is","steps")])
A[3]=dict(slug="03-the-comfort-of-the-victim",title="The Comfort of the Victim",place="The warm waiting room",light="Dull amber lamplight in brown and charcoal shadow, cold blue only outside the door",
 idea="The only warm room on the album, and the most dangerous one. Soft chairs, low lamps and a heater, and everyone in it has stopped moving. The warmth gets heavier with every chorus, until he opens the door to a cold blue night. From here on the album has cold air in it.",
 imgs=[
 ("entry","The inside of a dim old waiting room seen from its open door, soft armchairs and low amber lamps in a half circle, low in the frame, thick dark curtains, nobody there.",C),
 ("chair",f"{CHAIR}, at the far right of the frame, under a low amber lamp, dark wallpaper behind, a pair of shoes neatly beside it.",L),
 ("people","A dim waiting room with several people sitting in soft armchairs along the bottom of the frame, all wearing the same plain white mask, hands in their laps, low amber lamps behind them.",C),
 ("list","Close view of a man's hand holding a long narrow strip of paper covered with neat coloured stripes, at the far left of the frame, it hangs down to the floor and runs on across the carpet into the dark.",R),
 ("heater","An old iron stove glowing dull orange at the far right of the frame, a coffee pot on top of it, a row of empty cups beside it, brown shadow everywhere else.",L),
 ("dust",f"{MAN}, sitting motionless in {CHAIR}, at the far left of the frame, a thin layer of grey dust on his shoulders and hands, amber light.",R),
 ("sink",f"{MAN}, sinking deep into a huge soft armchair that closes around him like arms, low in the frame, only his head and hands still visible, amber lamplight, darkness above.",C),
 ("grave","A soft patterned blanket spread over a long low mound in the middle of a carpeted room, along the bottom of the frame, two lamps beside it like candles.",C),
 ("window2","Seen from inside a warm dark room, a tall window at the far right of the frame with a cold blue street behind it, where small dark figures climb a steep lit staircase.",L),
 ("hotel","A long hotel corridor with a deep red-brown carpet and closed numberless doors, low in the frame, amber wall lamps, one lamp already out, the far end in darkness.",C),
 ("photo","Close view of old framed photographs on a dark wall at the far left of the frame, in each one the same man has faded to an empty pale shape while the people beside him are still clear.",R),
 ("bandage","Close view of a man's forearm on the arm of a leather chair, at the far right of the frame, a clean white bandage half unwound from it, the skin below it healed, amber light.",L),
 ("columns","Close view of two narrow strips of paper lying side by side on a dark wooden table, along the bottom of the frame, one long and one short, a man's hand resting between them, one lamp.",C),
 ("door3",f"{DOOR}, standing open in the wall of a dim amber room, at the far left of the frame, cold blue night and a snow-covered path outside, the light of the two worlds meeting on the floor.",R),
 ("out",f"{MAN}, seen from behind, walking out of a bright amber doorway into a cold blue winter night, small and low in the frame, his long shadow in front of him on the snow.",C),
 ("empty",f"{CHAIR}, empty, in a dark room where the lamps have gone out, at the far right of the frame, a paper strip left on the seat, a closed door behind with a thin blue line of light under it.",L)],
 plan=[("0","entry"),(">Nobody here ever","chair"),("Welcome to the waiting","people"),("I got a list","list"),("and yeah, it's warm","heater"),("It doesn't hurt","dust"),("It's so warm","sink"),("Oh, the comfort","grave"),
  ("Let me tell you","chair"),("I get to watch","window2"),("but the rent is","hotel"),("it cost the friend","photo"),("It doesn't hurt#3","dust"),("It's so warm#2","sink"),("Oh, the comfort#2","grave"),("It was real","bandage"),
  ("So I'm reading","columns"),("but every year I","bandage"),("and it's cold outside","door3"),("It was warm in","people"),("Oh, the comfort#3","out"),("Keep the chair","empty")])
A[4]=dict(slug="04-fork-in-the-ash",title="Fork in the Ash",place="The crossroads",light="Ash grey and black under a dark sky, two low lines of molten orange fire",
 idea="Outside for the first time, and the ground is still warm from the old life. Two roads, both lined with fire. The pictures keep cutting between what each road would cost, faster and faster, until the heartbeat slows and he puts his hand on the ground.",
 imgs=[
 ("fork","A burnt black plain at night, a road splitting into two in the middle of the bottom of the frame, low orange fire along the edges of both roads running to the horizon, a huge dark sky.",C),
 ("stand",f"{MAN}, seen from behind, small and low in the frame, standing where a road splits in two on a burnt grey plain, low fire along both roads.",C),
 ("left","A quiet straight road at the far left of the frame, leading to a small wooden house with a porch and one lit window, low fire creeping through the dry grass beside it, dark land around.",R),
 ("right","A narrow road at the far right of the frame that ends in the open air at the edge of a cliff, a far glowing orange horizon behind it, darkness below.",L),
 ("heart",f"Close view of the chest of a man in a worn charcoal coat, one fist pressed against it, at the far right of the frame, faint orange light between the fingers, darkness behind.",L),
 ("ground","A wide field of warm grey ash with a web of thin glowing orange cracks, seen from low down along the bottom of the frame, black smoke-dark sky above.",C),
 ("walls",f"{MAN}, small and low in the frame, between two long low walls of fire that meet behind him, the road behind him gone, dark sky.",C),
 ("crack","A deep split in black burnt earth running from the bottom edge of the frame to the far horizon, orange light deep inside it, the two sides moving apart.",C),
 ("doors",f"A huge dark round room with a hundred identical narrow doors in rows, each with a thin line of light around it, and {MAN}, seen from behind, small and low in the frame, in the middle.",C),
 ("tower",f"{MAN}, sitting alone at a long empty dinner table in a high tower room, at the far left of the frame, rich dark furniture, a lit city far below behind the glass.",R),
 ("old",f"{MAN}, twenty years older and grey at the temples, on the edge of a bed at night, at the far right of the frame, an unpacked travel bag on the floor, a little moonlight.",L),
 ("selves",f"A long row of men lying side by side under grey sheets on a stone floor, along the bottom of the frame, only their shoes showing, all the same worn shoes, one candle at the end.",C),
 ("statue",f"A grey stone statue of {MAN}, frozen in the middle of a step at a crossroads, at the far left of the frame, fire reflected on one side of it.",R),
 ("palm","Close view of a man's open hand pressed flat into warm grey ash, along the bottom of the frame, faint orange glow in the ground around the fingers.",C),
 ("mark",f"{MAN}, kneeling, at the far right of the frame, grey ash smeared across his face like a soldier's paint, eyes open and calm, two lines of fire far behind.",L),
 ("walk",f"{MAN}, seen from behind, walking down one of two burning roads, small and low in the frame, the other road fading into smoke behind him.",C),
 ("tracks","A single line of footprints in smooth grey ash leading away into the dark, low in the frame, the last small flames going out on both sides.",C)],
 plan=[("0","fork"),("Both of them burning","stand"),("Heart rate's at","ground"),("left road's the safe","left"),("right road's the","right"),("and I'm counting","heart"),("Can't breathe","stand"),("Standing at the fork","walls"),("No path without","crack"),("Standing at the fork#2","fork"),
  ("Mind's a browser","doors"),("in this one I'm rich","tower"),("in this one I'm forty","old"),("simulations stacking","selves"),("and I'm frozen","statue"),("Can't breathe#2","heart"),("Standing at the fork#3","walls"),("No path without#2","crack"),("Standing at the fork#4","stand"),
  ("Breathe.","palm"),(">and the one you","ground"),("So I kneel down","palm"),("and I take a handful","mark"),("but a man who never","statue"),("Standing at the fork#5","walls"),("Standing at the fork#6","walk"),("END","tracks")])
A[5]=dict(slug="05-phantom-threads",title="Phantom Threads",place="Nowhere: complete darkness",light="Almost total black, the threads faint orange-gold, skin in soft grey light",
 idea="The quiet middle of the album. No room, no road, only darkness and threads. Each verse looks at them from a different distance: on his skin, then as wide as the sky, then in his own closed hand. Long, slow shots.",
 imgs=[
 ("dark",f"{MAN}, standing alone in complete darkness, small and low in the frame, dozens of thin glowing orange-gold threads rising from his body straight up into the black.",C),
 ("piano","A black grand piano in complete darkness, at the far left of the frame, thin glowing orange-gold threads rising from its open lid into the black.",R),
 ("wrist","Close view of a man's wrist and hand at the far right of the frame, one thin glowing orange-gold thread tied around the wrist and running upwards out of the picture, black background.",L),
 ("up","Looking straight up into an endless black shaft, hundreds of thin glowing orange-gold threads running together towards one point in the distance, low exposure.",C),
 ("family","A dark wall of old family portraits with the faces in shadow, along the bottom of the frame, one thin glowing thread running through all of them.",C),
 ("lift",f"{MAN}, at the far left of the frame, in profile, slowly raising one hand, a glowing thread pulled tight from the wrist upwards, complete darkness around him.",R),
 ("library","A grand old library with empty leather chairs in warm good lamplight, low in the frame, and above the shelves, in the dark, a net of thin glowing threads.",C),
 ("stars","A clear black night sky full of small stars over a dark plain, the stars joined by very thin orange-gold threads, one thread running down to the ground in the middle.",C),
 ("puppet","An old wooden puppet with a worn blank face, sitting alone on the edge of a dark stage at the far right of the frame, its strings glowing faintly orange-gold, rising into the dark.",L),
 ("lean",f"{MAN}, seen from behind, low in the frame, leaning forward with all his weight against dozens of glowing threads that pull back on him, darkness all around.",C),
 ("fist","Close view of a man's closed hand at the far left of the frame, holding a bundle of thin glowing orange-gold threads, pulling them downwards, darkness behind.",R),
 ("dance",f"The long shadow of {MAN}, dancing on a dark floor along the bottom of the frame, thin glowing threads above it, the man himself only half visible at the edge of the light.",C),
 ("alone",f"{MAN}, standing in complete darkness, at the far right of the frame, only one glowing thread left, lying loosely in his open hands.",L)],
 plan=[("0","dark"),("Sometimes, at night","piano"),("One at the wrist","wrist"),("Running up into","up"),("Genes. Grief","family"),("And when I lift","lift"),("The philosophers argue","library"),("Chains of cause","stars"),("Maybe free will","puppet"),(">so the strings","dark"),("But here is what","lift"),("nobody else can feel","lean"),("So maybe freedom","fist"),("I'm the only one who'll","dance"),("Illusion","alone")])
