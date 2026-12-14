"""Phase 3 content (Dec 14 night - Dec 21, 2026): 3 videos a day, modelled on what is winning on
Shorts/Reels in December 2026 (research Dec 14, see docs/MASTER_PLAN.md):

  slot 3 (17:00 UTC, US lunch)  - Bible "most people get this wrong / why" facts, 3D look
  slot 5 (02:00 UTC, US prime)  - "In Hollyhop Village, <one Christmas rule>" story, first person, twist, 3D look
  slot 6 (23:00 UTC, US evening)- funny 3D Santa, one joke, punchline at the end

Every video is rendered on the 3D (Pixar-style) model. Original scripts, own characters, own music.
Run: python content/build_phase3.py  -> content/phase3.json
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

MIRA = ("a 9-year-old girl with a short dark-brown bob, warm brown skin, amber eyes, a red knitted scarf with one "
        "white stripe, a mustard-yellow duffle coat and green mittens")
BRAMBLE = "a small fluffy orange-cream fox with one floppy ear, a tiny blue knitted pom-pom hat and a small bell on a ribbon"
OTTO = ("a tall thin grandfather with a white curly beard, round brass glasses, a brown wool waistcoat, rolled sleeves "
        "and a pencil behind his ear")
SANTA = "santa claus, jolly old man with a big fluffy white beard, red suit with white fur trim, rosy cheeks, expressive face"

LOOK_SANTA = ("3D animated Christmas movie still, Pixar-style CGI render, soft global illumination, subsurface scattering, "
              "warm cinematic lighting, bokeh christmas lights, ultra detailed, 8k")
LOOK_VILLAGE = ("3D animated Christmas movie still, Pixar-style CGI render, cozy snowy storybook village, warm golden window "
                "light, soft global illumination, subsurface scattering, ultra detailed, 8k")
LOOK_BIBLE = ("3D animated movie still, Pixar-style CGI render, ancient Judea, biblical era clothing, warm cinematic lighting, "
              "soft global illumination, dramatic composition, ultra detailed, 8k")
NEG = ("anime, manga, 2d, flat illustration, sketch, painting, lowres, blurry, deformed face, bad hands, extra fingers, "
       "text, watermark, logo, signature, creepy, uncanny, nsfw, gore")
NEG_BIBLE = NEG + ", modern clothing, santa claus, christmas tree, cartoonish disrespect"
MOVES3 = ["eyes blinking softly", "slight head movement", "warm light flickering"]
MOVES4 = ["eyes blinking softly", "slight smile, head tilting a little", "hand moving gently", "warm light flickering"]


def S(prompt, narration, **kw):
    d = {"type": "V", "prompt": prompt, "narration": narration}
    d.update(kw)
    return d


def video(vid, date, slot, cat, title, hook, question, shots, caption, tags, **kw):
    base = {
        "bible": dict(format="Bible Facts", look=LOOK_BIBLE, voice="am_fenrir", music="tension_build", neg=NEG_BIBLE, moves=MOVES3),
        "town": dict(format="Hollyhop Rule Story", look=LOOK_VILLAGE, voice="af_heart", music="cozy_village", neg=NEG, moves=MOVES3),
        "santa": dict(format="Funny Santa", look=LOOK_SANTA, voice="am_santa", music="joyful_payoff", neg=NEG, moves=MOVES4),
    }[cat]
    v = {"id": vid, "date": date, "slot": slot, "phase": "phase3", "category": f"p3-{cat}", "title": title,
         "hook": hook, "question": question, "hl": [], "shots": shots,
         "caption": caption, "hashtags": tags, "cta": "none", "ai_label": True, "made_for_kids": False, "model": "3d"}
    v.update(base); v.update(kw)
    return v


TAG_BIBLE = ["#jesus", "#christmas", "#bible", "#biblestories", "#christian", "#faith", "#nativity"]
TAG_TOWN = ["#christmas", "#christmasstory", "#storytime", "#animation", "#hollyhopvillage", "#emotional", "#wholesome"]
TAG_SANTA = ["#santa", "#christmas", "#funny", "#comedy", "#santaclaus", "#relatable", "#christmasmemes"]

V = []

# ---------------------------------------------------------------- Dec 14 (tonight, slot 5)
V.append(video("P3-1214-5", "2026-12-14", 5, "town", "Every Present Shows What It Really Cost",
    "In this village, every present shows what it REALLY cost", "What would your tag say?",
    [S(f"close-up of a christmas gift tag hanging from a red present, glowing golden letters appearing on the tag, snowy village window behind, magical sparkles",
       "In Hollyhop Village, every Christmas present has a tag that shows what it really cost. Not the money. The real price."),
     S(f"{MIRA}, opening a small present from a classmate, reading the glowing tag, surprised face, cozy living room, christmas lights",
       "My friend's tag said: three weeks of lunch money. She'd skipped lunch to buy it."),
     S(f"{OTTO}, holding up a hand-carved wooden toy horse with a glowing tag, proud smile, clock workshop, lamp light",
       "Grandpa's tag said: forty nights of carving after I fell asleep."),
     S(f"{MIRA}, holding a tiny lumpy present wrapped in leaves, {BRAMBLE}, sitting beside her looking shy, fireplace glow",
       "Then Bramble gave me his. A lumpy little thing wrapped in leaves.", beat=0.5),
     S(f"close-up of a christmas gift tag glowing with golden letters, tiny paw print on it, snowy background, emotional lighting",
       "The tag said: everything I had.", beat=0.6, sfx=["heartbeat@0"]),
     S(f"{MIRA}, looking at a single shiny acorn in her mittens, tears in her eyes, smiling, {BRAMBLE}, warm firelight",
       "Inside was one acorn. His winter food. The only one he'd found all month."),
     S(f"{MIRA}, hugging {BRAMBLE}, {SANTA}, watching from the snowy window outside and smiling, cozy room, christmas lights",
       "It was the cheapest present I got that year. And the most expensive one anyone ever gave me.")],
    "The cheapest gift. The most expensive tag. 🎁\n\nWhat would your tag say?",
    TAG_TOWN))

# ---------------------------------------------------------------- Dec 15
V.append(video("P3-1215-3", "2026-12-15", 3, "bible", "Jesus Probably Wasn't Born in a Stable",
    "Jesus probably wasn't born in a stable", "Did you know this?",
    [S("a traditional nativity scene with a wooden barn stable, donkey, hay, soft light, classic christmas card look",
       "Every Christmas card shows a wooden stable. But the Bible never says stable."),
     S("an ancient Bethlehem street at night, small stone houses, oil lamps, crowds of travelers, starry sky",
       "Luke says there was no room in the kataluma. That word usually means a guest room, not an inn."),
     S("cross-section view of an ancient Judean stone house, upper guest room full of relatives, lower family room, animal stall area inside the house, oil lamps",
       "Houses in Bethlehem often had a guest room, a family room, and a lower area where animals slept at night, inside the house."),
     S("a stone manger carved into the floor of an ancient house, straw, oil lamp glow, close-up",
       "Mangers were often carved right into that lower floor. Some homes were even built over caves."),
     S("young Mary in simple blue robe holding newborn baby Jesus wrapped in cloth, Joseph kneeling beside, inside a warm stone room, lamp light, other family in background",
       "So Jesus was most likely born inside a crowded family home, among people, with the animals nearby.", beat=0.4),
     S("Mary laying baby Jesus gently into a stone manger, soft golden light, quiet holy atmosphere",
       "Not alone in a cold barn. Surrounded by family who had no other room to give."),
     S("wide shot of ancient Bethlehem at night under a bright star, warm windows glowing",
       "The story didn't get smaller. It got closer. God came into an ordinary, crowded house.")],
    "Not a barn. A crowded family home. Luke 2:7.\n\nDid you know this?",
    TAG_BIBLE))
V.append(video("P3-1215-5", "2026-12-15", 5, "town", "Every 'I Love You' Lights a Bulb",
    "In this village, every 'I love you' lights a bulb on your house", "Who would light up your house?",
    [S(f"a snowy storybook village at night, houses covered in glowing christmas bulbs, one small house completely dark, magical",
       "In Hollyhop Village, every time someone says I love you, a light bulb turns on somewhere on your house."),
     S(f"a huge glowing house covered in thousands of warm christmas lights, families cheering outside, snow",
       "The baker's house glows so bright you can see it from the hills."),
     S(f"{MIRA}, standing in the snow looking sadly at a small dark house with only three tiny glowing bulbs, night",
       "Ours had three bulbs. Just three. I counted them every night."),
     S(f"{MIRA}, peeking through a crack in a workshop door at night, curious, lantern light",
       "On Christmas Eve, I heard Grandpa in his workshop. Talking to someone.", beat=0.5, sfx=["heartbeat@0"]),
     S(f"{OTTO}, sitting alone at a workbench at night, holding an old photo of a smiling woman, whispering, tear on cheek, lamp light",
       "He was holding Grandma's photo. Whispering I love you. Over and over. Every night for six years."),
     S(f"an old attic full of thousands of glowing christmas bulbs, warm light pouring through the roof boards, magical",
       "The lights weren't missing. They were all in the attic, where he whispered it."),
     S(f"{MIRA}, hugging {OTTO}, the whole little house suddenly blazing with warm christmas lights, {SANTA}, smiling from a sleigh in the sky",
       "So I hugged him and said it too. That night our whole house lit up. Brighter than the baker's.")],
    "Three bulbs. Until Christmas Eve. 💡\n\nWho would light up your house?",
    TAG_TOWN))
V.append(video("P3-1215-6", "2026-12-15", 6, "santa", "Santa's Message to Last-Minute Shoppers",
    "Santa's message to everyone who hasn't bought gifts yet", "Tag the last-minute shopper",
    [S(f"{SANTA}, sitting at a desk covered in finished wrapped presents, looking at viewer, unimpressed raised eyebrow, workshop",
       "I've known about Christmas for 1,700 years. You've known for 365 days."),
     S(f"{SANTA}, holding a phone showing a shopping cart, squinting at it, judgmental face, workshop lights",
       "And yet here you are. December 15th. Adding socks to your cart at 2 a.m."),
     S(f"{SANTA}, giving a big thumbs up with a cheeky grin, elves laughing in background, christmas lights",
       "Don't worry. I'll be over here. Done. Relaxed. Eating your cookies. Merry Christmas!")],
    "Santa is done shopping. Are you? 🎅\n\nTag the last-minute shopper",
    TAG_SANTA, card_sub="Tag them below"))

# ---------------------------------------------------------------- Dec 16
V.append(video("P3-1216-3", "2026-12-16", 3, "bible", "The Wise Men Never Came to the Manger",
    "The wise men never came to the manger", "Did you know this?",
    [S("a classic nativity scene with shepherds and three wise men kneeling around a manger together at night",
       "In almost every nativity scene, the wise men kneel beside the shepherds. But that never happened."),
     S("shepherds on a dark hillside at night looking up at a bright angel, sheep around them",
       "The shepherds came the night Jesus was born. The wise men weren't there."),
     S("wise men in rich robes riding camels across a vast desert at night following a bright star",
       "They came from the east, on a journey that could take months."),
     S("wise men standing at the doorway of a small stone house in Bethlehem, a young child inside with his mother, warm lamp light",
       "Matthew says they found the child in a house. Not a manger. And he calls Jesus a child, not a baby.", beat=0.4),
     S("an angry king in a dark palace, ordering soldiers, map of Bethlehem, ominous light",
       "Herod then ordered every boy under two killed, based on when the wise men had seen the star."),
     S("a toddler Jesus with Mary receiving a golden box from a kneeling wise man, warm light, small stone house",
       "That's why many scholars think Jesus could have been a toddler, maybe even two."),
     S("wise men riding away on camels under the stars, star shining above Bethlehem",
       "They traveled for months, maybe years, for one moment with him. Some of us won't cross the street.")],
    "Not a manger. A house. Matthew 2:11.\n\nDid you know this?",
    TAG_BIBLE))
V.append(video("P3-1216-5", "2026-12-16", 5, "town", "'When I Was Your Age' Makes You That Age",
    "In this village, saying 'when I was your age' makes you that age", "What would you do as a kid again?",
    [S(f"{OTTO}, wagging his finger and lecturing, {MIRA}, rolling her eyes, cozy clock workshop, lamp light",
       "In Hollyhop Village, if you say when I was your age, you instantly become that age. For one whole day."),
     S(f"a magical burst of golden sparkles swirling around an old man in a workshop, mid transformation, glowing",
       "Grandpa forgot. He said it at breakfast."),
     S(f"a 9-year-old boy with curly white hair, round brass glasses too big for his face, oversized brown wool waistcoat, standing in a workshop, shocked face",
       "And suddenly he was nine. With his glasses sliding off his nose.", sfx=["glow@0"]),
     S(f"the curly-haired 9-year-old boy with big brass glasses and {MIRA}, sledding down a snowy hill together, laughing wildly, {BRAMBLE}, running beside them",
       "So we sledded. We had a snowball war. He ate four candy canes and nobody stopped him."),
     S(f"the curly-haired 9-year-old boy with big brass glasses sitting quietly in the snow at sunset, looking at an empty bench, thoughtful",
       "At sunset he got quiet. He said he'd forgotten how it feels to play without worrying.", beat=0.5),
     S(f"{OTTO}, old again, sitting in the snow beside {MIRA}, both laughing, snowy hill at dusk, {SANTA}, sledding past in the background",
       "When he turned old again, he didn't lecture me once."),
     S(f"{OTTO}, holding a sled under his arm, winking at viewer, {MIRA}, laughing, village lights",
       "Now every Sunday he says it on purpose. Just to come sledding.")],
    "Grandpa said the forbidden sentence. ❄️\n\nWhat would you do as a kid again?",
    TAG_TOWN))
V.append(video("P3-1216-6", "2026-12-16", 6, "santa", "Santa's Message to Short People",
    "Santa has a message for all my short friends…", "Tag your short friend",
    [S(f"{SANTA}, leaning down toward the camera with a warm smile, hands on knees, workshop full of toys",
       "To all my short friends out there. I see you. I respect you."),
     S(f"{SANTA}, holding up an official-looking scroll application form, raising eyebrows, cheeky grin, elves peeking behind",
       "And I just want you to know: my elves have already sent you an application."),
     S(f"{SANTA}, laughing hard, belly shaking, elves laughing too, christmas lights",
       "Dental plan. Free cookies. And finally, people your own height. Ho ho ho!")],
    "Santa is recruiting. 🎅\n\nTag your short friend",
    TAG_SANTA, card_sub="Tag them below"))

# ---------------------------------------------------------------- Dec 17
V.append(video("P3-1217-3", "2026-12-17", 3, "bible", "There Were Never Three Wise Men",
    "The Bible never says there were three wise men", "How many did you think?",
    [S("three wise men in rich robes riding camels in a line across desert dunes under a star",
       "We all know there were three wise men. Except the Bible never says three."),
     S("an old open scroll of Matthew's gospel on a table, lamp light, ancient writing",
       "Matthew just says magi, from the east. No number. No names."),
     S("three glowing gifts on a table, gold, a jar of frankincense, a jar of myrrh, warm light",
       "We say three because there were three gifts. Gold, frankincense and myrrh."),
     S("a large caravan of many magi with camels, servants and torches arriving at a city at night",
       "Old traditions imagined twelve. And travelers that rich would have come with a whole caravan.", beat=0.4),
     S("a frightened king Herod on his throne hearing news, courtiers whispering, Jerusalem palace",
       "Their arrival was big enough that all of Jerusalem was troubled. Three quiet men wouldn't do that."),
     S("many magi kneeling before a young child and his mother in a small house, gifts laid on the floor",
       "So it may have been a crowd of foreign scholars, bowing to a little boy in a small house."),
     S("star shining over Bethlehem, caravan leaving in the night",
       "The number doesn't matter. What matters is who they found.")],
    "Three gifts. Not three men. Matthew 2:1–11.\n\nHow many did you think?",
    TAG_BIBLE))
V.append(video("P3-1217-5", "2026-12-17", 5, "town", "Every Lie Takes a Needle From Your Tree",
    "In this village, every lie takes a needle off your Christmas tree", "Would your tree survive?",
    [S(f"a beautiful full christmas tree in a cozy living room, one pine needle falling slowly, magical glow",
       "In Hollyhop Village, every time you tell a lie, your Christmas tree loses one needle."),
     S(f"rows of christmas trees in house windows along a snowy street, some full, some thin",
       "You can tell a lot about a family by their tree."),
     S(f"{BRAMBLE}, sitting next to a completely bare christmas tree with no needles, just ornaments on sticks, looking embarrassed, cozy den",
       "Bramble's tree was bare. Not one needle left."),
     S(f"{MIRA}, frowning, hands on hips, standing over {BRAMBLE}, snowy den entrance",
       "I thought he was the biggest liar in the village. So I followed him.", sfx=["heartbeat@0"]),
     S(f"{BRAMBLE}, giving his bowl of food to two tiny shivering fox cubs in the snow, his tummy rumbling",
       "Every day, someone asked him: are you hungry? Every day he said no. And gave them his food.", beat=0.5),
     S(f"{MIRA}, kneeling and hugging {BRAMBLE}, tears in her eyes, snow falling softly",
       "His only lie was I'm not hungry. He told it every single day."),
     S(f"the bare tree suddenly bursting with lush green needles and golden lights, {BRAMBLE}, amazed, {SANTA}, winking from the doorway",
       "On Christmas morning, Santa left him one gift. A brand new tree. Fuller than anyone's.")],
    "The bare tree had a secret. 🎄\n\nWould your tree survive?",
    TAG_TOWN))
V.append(video("P3-1217-6", "2026-12-17", 6, "santa", "Santa Checked the Naughty List",
    "Santa checked his list. You were naughty 3 times…", "Which list are you on?",
    [S(f"{SANTA}, reading a very long scroll list through reading glasses, eyebrows raised, workshop",
       "I checked my list. You were naughty three times this year."),
     S(f"{SANTA}, trying not to laugh, hand over mouth, scroll in other hand, cozy workshop",
       "Twice was bad. But the third one? I laughed for a week."),
     S(f"{SANTA}, stamping the scroll with a big NICE stamp, grinning, elves cheering",
       "So you're on the nice list. Do it again next year. I need the entertainment.")],
    "Santa's list just got updated. 😂\n\nWhich list are you on?",
    TAG_SANTA, card_sub="Comment below"))

# ---------------------------------------------------------------- Dec 18
V.append(video("P3-1218-3", "2026-12-18", 3, "bible", "Why Bethlehem? A 700-Year-Old Promise",
    "Why was Jesus born in Bethlehem? A 700-year-old promise", "Did you know about this prophecy?",
    [S("Mary heavily pregnant riding a donkey on a rocky road, Joseph walking beside, sunset, hills",
       "Mary and Joseph lived in Nazareth. So why was Jesus born ninety miles away, in tiny Bethlehem?"),
     S("an ancient prophet writing on a scroll by lamp light, Micah, old man with a beard",
       "Seven hundred years earlier, a prophet named Micah wrote something strange."),
     S("glowing ancient scroll text, close-up, warm light",
       "Bethlehem, you are small among the clans of Judah. But out of you will come a ruler for Israel."),
     S("Roman soldiers posting a census decree on a stone wall, crowds reading it, ancient town",
       "Then the most powerful man on earth, Caesar Augustus, ordered a census.", beat=0.4),
     S("crowds of families travelling on dusty roads to their hometowns, donkeys, carts",
       "Everyone had to go to their ancestral town. Joseph was from the family of David. David's town was Bethlehem."),
     S("Mary and Joseph arriving at the small town of Bethlehem at night, star in the sky",
       "An emperor's paperwork moved a pregnant girl ninety miles, to exactly the town named seven centuries before."),
     S("baby Jesus in a stone manger, warm golden light, Mary smiling",
       "Small town. Ordinary family. Exactly on time.")],
    "Micah 5:2. Written 700 years before.\n\nDid you know about this prophecy?",
    TAG_BIBLE))
V.append(video("P3-1218-5", "2026-12-18", 5, "town", "Snow Only Falls Where Someone Is Happy",
    "In this village, snow only falls on houses where someone is happy", "What makes your house snow?",
    [S(f"a snowy storybook village street, thick snow on every roof except one small house with green bare roof, magical",
       "In Hollyhop Village, snow only falls on houses where someone is truly happy."),
     S(f"the old baker woman sitting alone at a window in a house with no snow on the roof, sad, looking out",
       "Mrs. Pell's roof hadn't seen snow in three winters. Not since her son moved away."),
     S(f"{MIRA}, and {BRAMBLE}, looking up at the bare roof, then at each other, determined faces",
       "Bramble and I decided to fix it."),
     S(f"{MIRA}, and {BRAMBLE}, throwing handfuls of snow onto a roof from a ladder, failing comically, snow everywhere",
       "First we tried throwing snow up there ourselves. It melted instantly.", sfx=["whoosh@0"]),
     S(f"{MIRA}, writing a letter at a kitchen table by lamp light, stamped envelope, {BRAMBLE}, watching",
       "So I wrote a letter. Not to Santa. To her son.", beat=0.5),
     S(f"a young man with a suitcase knocking on the door of the little house on Christmas Eve, the baker woman opening the door, covering her mouth in joy",
       "On Christmas Eve, someone knocked on her door."),
     S(f"heavy snow suddenly falling only on that one little house, glowing windows, mother and son hugging inside, {MIRA}, and {BRAMBLE}, cheering, {SANTA}, smiling from the sky",
       "It snowed so hard on her roof that night, it fell through the chimney. She didn't mind.")],
    "Three winters without snow. ❄️\n\nWhat makes your house snow?",
    TAG_TOWN))
V.append(video("P3-1218-6", "2026-12-18", 6, "santa", "Santa vs Grandma's Healthy Cookies",
    "Santa has a message for your grandma…", "Tag the grandma who does this",
    [S(f"{SANTA}, holding up a plate of sad dry oat cookies and carrot sticks, unimpressed face, cozy living room at night",
       "Every year, your grandma leaves me cookies. Every year they're healthy."),
     S(f"{SANTA}, taking a bite of a dry cookie, chewing slowly, eyes wide, christmas tree behind",
       "Oats. Raisins. Zero sugar. Grandma. I am seventeen hundred years old."),
     S(f"{SANTA}, sneaking a big chocolate chip cookie from his pocket, winking at viewer, playful grin",
       "Let me live. P.S. I brought my own. Merry Christmas.")],
    "Santa has notes for Grandma. 🍪\n\nTag the grandma who does this",
    TAG_SANTA, card_sub="Tag them below"))

# ---------------------------------------------------------------- Dec 19
V.append(video("P3-1219-3", "2026-12-19", 3, "bible", "What Was the Christmas Star?",
    "What was the Christmas star, really?", "What do you think it was?",
    [S("a very bright star shining over Bethlehem at night, light beam, ancient town below",
       "The wise men followed a star to Jesus. But what was it?"),
     S("two bright planets close together in the night sky over an ancient desert, astronomers pointing",
       "Some astronomers point to Jupiter and Saturn meeting three times in 7 BC. Jupiter was the king's planet."),
     S("a comet with a long glowing tail over ancient Jerusalem at night",
       "Others think it was a comet. Chinese astronomers recorded one around 5 BC."),
     S("magi studying star charts and scrolls on a rooftop observatory, lamps, night sky",
       "But Matthew says something no planet or comet does.", beat=0.5, sfx=["drone@0"]),
     S("a star moving ahead of travelers and stopping directly above a small house, glowing light",
       "The star went ahead of them, and stopped over the place where the child was."),
     S("wise men kneeling in awe outside a small house under a hovering star, joy on their faces",
       "Stars don't stop over one house. Which is why many believe it was a miracle, not just astronomy."),
     S("starry night sky over Bethlehem, one star brighter than all others",
       "Science or miracle, it did its job. It led the right people to the right child.")],
    "Planets, a comet, or a miracle? Matthew 2:9.\n\nWhat do you think it was?",
    TAG_BIBLE))
V.append(video("P3-1219-5", "2026-12-19", 5, "town", "Your Shadow Shows What You Really Want",
    "In this village, your shadow shows what you really want for Christmas", "What would your shadow show?",
    [S(f"a snowy village street at sunset, long shadows on the snow, the shadows shaped like toys, bikes and puppies, magical",
       "In Hollyhop Village, in December, your shadow shows what you really want for Christmas."),
     S(f"children in the snow whose shadows are shaped like bikes, puppies and rockets, laughing",
       "Kids' shadows are easy. Bikes. Puppies. Rockets."),
     S(f"{MIRA}, looking at her own shadow on the snow shaped like a pile of books and a telescope, smiling, sunset",
       "Mine was a telescope. I'd been asking for months."),
     S(f"{OTTO}, walking ahead in the snow, his long shadow on the snow shaped like him holding hands with a woman, {MIRA}, behind him noticing, sunset",
       "Then I looked at Grandpa's shadow. It was holding hands with someone.", beat=0.6, sfx=["heartbeat@0"]),
     S(f"an old framed photo of a smiling grandmother on a mantelpiece, christmas lights, soft focus",
       "It was Grandma. He didn't want anything for Christmas. Only her."),
     S(f"{MIRA}, giving {OTTO}, a wrapped frame, inside a drawing of grandma and grandpa holding hands, Otto crying with joy, cozy firelight",
       "I couldn't bring her back. So I drew them. Holding hands. Just like his shadow."),
     S(f"{OTTO}, and {MIRA}, walking in the snow at sunset, both shadows holding hands with a third shadow, {SANTA}, waving from far away",
       "That evening, his shadow looked happy. And so did he.")],
    "Grandpa's shadow had a secret. 🎄\n\nWhat would your shadow show?",
    TAG_TOWN))
V.append(video("P3-1219-6", "2026-12-19", 6, "santa", "Santa Reads Your Christmas List",
    "Santa is reading your Christmas list out loud…", "What's on your list?",
    [S(f"{SANTA}, unrolling a long christmas list, reading glasses on, touched expression, workshop",
       "Let's see your list. World peace. Wow. That's beautiful."),
     S(f"{SANTA}, keeping reading, eyebrows rising higher and higher, scroll unrolling to the floor",
       "Kindness for everyone. Lovely. And... a PS6. And a car. And another PS6, in case the first one breaks."),
     S(f"{SANTA}, taking off his glasses and staring straight at viewer, deadpan face, elves giggling behind",
       "There it is. Merry Christmas. I'll see what I can do about world peace.")],
    "Santa read the whole list. 📜\n\nWhat's on your list?",
    TAG_SANTA, card_sub="Comment below"))

# ---------------------------------------------------------------- Dec 20
V.append(video("P3-1220-3", "2026-12-20", 3, "bible", "December 25 Isn't in the Bible",
    "The Bible never says Jesus was born on December 25", "Did you know this?",
    [S("a calendar page showing December 25 with a nativity illustration, candle light",
       "The Bible never gives Jesus' birthday. Not the day. Not the month."),
     S("shepherds outside in a field at night watching sheep under the stars",
       "Some point to the shepherds. Sheep out in the fields at night may suggest a warmer season."),
     S("early christians in an ancient room writing on scrolls, oil lamps, fourth century",
       "The first record of Christians celebrating on December 25 is from Rome, in the year 336."),
     S("a winter festival in ancient Rome, torches, crowds, temple",
       "Some say the date replaced a Roman winter festival. Others think it came from counting nine months after March 25.", beat=0.4),
     S("Mary and the angel Gabriel in a small room, bright holy light",
       "That was the date many early Christians believed Mary first heard from the angel."),
     S("a family today lighting candles around a nativity scene at christmas, warm home light",
       "So we don't know the exact day. And the Bible never seemed worried about it."),
     S("baby Jesus in the manger with a soft glow, Mary and Joseph watching, star above",
       "It doesn't tell us when he came. It tells us why.")],
    "No date in the Bible. On purpose? 🎄\n\nDid you know this?",
    TAG_BIBLE))
V.append(video("P3-1220-5", "2026-12-20", 5, "town", "Santa's Naughty List Is in the Newspaper",
    "In this village, Santa's naughty list is printed in the newspaper", "Who would be #1 on your street?",
    [S(f"a village newspaper with a big headline SANTA'S LIST and a long list of names, snowy doorstep, morning light",
       "In Hollyhop Village, every December 20th, Santa's naughty list is printed in the newspaper."),
     S(f"villagers in scarves reading newspapers in the snowy village square, gasping, pointing, funny reactions",
       "The whole village reads it before breakfast."),
     S(f"{BRAMBLE}, seeing his own face on the front page of a newspaper under the word NUMBER ONE, shocked, ears down",
       "This year, number one was Bramble. Reason: stealing.", beat=0.5, sfx=["thump@0"]),
     S(f"angry villagers in the square looking at {BRAMBLE}, {BRAMBLE}, hiding behind {MIRA}, snow",
       "Everyone stared at him. Even the baker."),
     S(f"{MIRA}, reading the small print on the newspaper carefully, finger on the text, surprised face",
       "But I read the small print. Stealing: one blanket from the market, every night, for a month."),
     S(f"an old man asleep on a bench under a bridge covered by a pile of many colorful blankets, {BRAMBLE}, tucking in the last one, snow",
       "They were all on the old man who sleeps under the bridge. Thirty blankets. Thirty nights."),
     S(f"{SANTA}, at the village square crossing out a name in the newspaper and writing NICE, villagers cheering, {BRAMBLE}, blushing",
       "Santa printed a correction the next day. Bramble was moved to the nice list. Number one.")],
    "Bramble made the front page. 📰\n\nWho would be #1 on your street?",
    TAG_TOWN))
V.append(video("P3-1220-6", "2026-12-20", 6, "santa", "Santa's Message to People Who Regift",
    "Santa has a message for everyone who regifts…", "Tag the regifter",
    [S(f"{SANTA}, holding a fancy scented candle in a gift box, narrowing his eyes suspiciously, workshop",
       "To everyone who regifts. I see you."),
     S(f"{SANTA}, holding a big old dusty ledger book open, pointing at a page, smug face",
       "That candle you're wrapping right now? I gave it to your aunt in 2019. She gave it to your cousin. Your cousin gave it to you."),
     S(f"{SANTA}, laughing and holding the candle up like a trophy, elves applauding",
       "That candle has been to more homes than I have. Merry Christmas.")],
    "The candle has seen things. 🕯️\n\nTag the regifter",
    TAG_SANTA, card_sub="Tag them below"))

# ---------------------------------------------------------------- Dec 21
V.append(video("P3-1221-3", "2026-12-21", 3, "bible", "Why King Herod Feared a Baby",
    "Why was the most powerful king in Judea afraid of a baby?", "Why do you think he was so afraid?",
    [S("a powerful king on a golden throne in a dark marble palace, suspicious eyes, guards",
       "Herod had armies, palaces, and Rome on his side. So why was he terrified of a baby?"),
     S("king Herod pacing in a palace at night, shadows, paranoid",
       "History remembers him as deeply paranoid. Ancient records say he executed members of his own family."),
     S("wise men standing before king Herod, asking a question, courtiers shocked",
       "Then foreign wise men arrived and asked: where is the one who has been born king of the Jews?", beat=0.4),
     S("king Herod gripping his throne, face full of fear and anger, dramatic shadows",
       "Born king. Herod wasn't born a king. He was appointed by Rome. This child had a claim he never had.", sfx=["drone@0"]),
     S("Joseph waking up from a dream, an angel glowing in the dark room",
       "An angel warned Joseph in a dream. Leave. Tonight."),
     S("Joseph leading Mary and the young child on a donkey through the desert at night toward Egypt",
       "The family escaped to Egypt as refugees, while Herod's soldiers searched Bethlehem."),
     S("an empty throne in a dusty palace, and a sunrise over a quiet hillside",
       "Herod died soon after. His palaces are ruins. The baby he feared is still worshipped by billions.")],
    "The king who feared a baby. Matthew 2.\n\nWhy do you think he was so afraid?",
    TAG_BIBLE))
V.append(video("P3-1221-5", "2026-12-21", 5, "town", "Wishes Come True for the Person Next to You",
    "In this village, your wish comes true for the person next to you", "Who would you stand next to?",
    [S(f"a tall old clock tower in a snowy village at midnight, glowing clock face, people gathered below, magical sparkles",
       "In Hollyhop Village, if you whisper a wish to the clock tower at midnight, it comes true. For the person standing next to you."),
     S(f"villagers pushing to stand next to the richest-looking man in town under the clock tower, funny chaos, snow",
       "So every year, people fight to stand next to someone who'll wish for something good."),
     S(f"{MIRA}, standing alone at the edge of the crowd under the clock tower, small and quiet, snow",
       "Nobody wanted to stand next to me. I always wished for silly things."),
     S(f"{BRAMBLE}, quietly stepping next to {MIRA}, looking up at her, snow, clock tower glow",
       "This year, Bramble stood next to me.", beat=0.5),
     S(f"{MIRA}, closing her eyes and whispering a wish, hands together, golden sparkles rising toward the clock",
       "I wished for a warm home for the one who stood next to me."),
     S(f"{BRAMBLE}, in a tiny cozy wooden house with a glowing window and a little chimney, built next to Mira's front door, delighted, snow",
       "At midnight, a tiny house with a chimney appeared next to our front door. Just Bramble's size."),
     S(f"{MIRA}, and {BRAMBLE}, sitting on the doorstep between their two houses, sharing cocoa, {SANTA}, sleigh crossing the moon",
       "Bramble had wished too. He wished I'd never be alone. So now we're neighbours. Forever.")],
    "The wish that went to the wrong person. Or the right one. ✨\n\nWho would you stand next to?",
    TAG_TOWN))
V.append(video("P3-1221-6", "2026-12-21", 6, "santa", "Santa vs Trees Up in November",
    "Santa has a message for people who put the tree up in November…", "When did your tree go up?",
    [S(f"{SANTA}, standing next to a christmas tree covered in cobwebs and pumpkins, raising an eyebrow, cozy living room",
       "To everyone who put the tree up in November. Respect. Bold. Your tree has seen Halloween."),
     S(f"{SANTA}, standing next to a completely empty corner with a tree still in its box, arms crossed",
       "And to everyone whose tree is still in the box. It's December 21st. I'm literally packing the sleigh."),
     S(f"{SANTA}, shrugging and smiling warmly at viewer, cozy fire, elves waving",
       "Honestly? I don't care when. Just leave cookies under it. Merry Christmas.")],
    "Team November or team December 24th? 🎄\n\nWhen did your tree go up?",
    TAG_SANTA, card_sub="Comment below"))

if __name__ == "__main__":
    out = os.path.join(HERE, "phase3.json")
    json.dump(V, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(V), "phase 3 videos ->", out)
