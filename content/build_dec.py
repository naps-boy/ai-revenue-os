"""Christmas 2026 strategy videos (CREATIVE_GUIDELINES.md) -> content/dec_w2.json.

One file of plain Python data so stories are easy to read and edit. Run:
    python content/build_dec.py      (writes content/dec_w2.json)

Daily slots (post.yml times, UTC):
  1  08:00  Biblical Christmas story      (AU evening)
  2  13:00  Emotional Christmas story     (US morning, UK lunch)
  3  17:00  What-if / 2026->2027          (US lunch, UK evening)
  4  20:00  Flexible slot                 (US afternoon, UK night)
  5  02:00  Christmas horror / mystery    (9 PM US East)
The 6th daily video is the midnight carol (post-celebrate.yml).
Every core video: hook 0-3s, characters 3-15s, conflict 15-30s, escalate 30-45s,
twist/payoff at the end, then a comment question on the end card.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

LOOK = {
    "bible": "anime screencap, cinematic lighting, dramatic composition, depth of field, ancient middle east, biblical era, highly detailed",
    "emotional": "anime screencap, cinematic lighting, emotional atmosphere, soft bokeh, christmas, highly detailed",
    "whatif": "anime screencap, cinematic lighting, epic scale, dramatic sky, volumetric lighting, highly detailed",
    "flex": "anime screencap, cinematic lighting, vibrant colors, christmas, highly detailed",
    "horror": "anime screencap, horror (theme), dark, eerie atmosphere, fog, cold moonlight, desaturated, cinematic lighting, highly detailed",
    "wish": "anime screencap, cinematic lighting, warm cozy christmas atmosphere, bokeh lights, highly detailed",
}
CAT = {  # format label, narrator voice (Kokoro), music, hashtags
    "bible": ("Biblical", "am_fenrir", "tension_build",
              ["#christmas", "#biblestory", "#nativity", "#jesus", "#christmasstory", "#faith", "#animation"]),
    "emotional": ("Emotional", "af_heart", "heartfelt",
                  ["#christmas", "#christmasstory", "#emotional", "#family", "#storytime", "#animation", "#shortdrama"]),
    "whatif": ("What If", "am_michael", "tension_build",
               ["#christmas", "#whatif", "#jesus", "#2027", "#storytime", "#animation", "#fiction"]),
    "flex": ("Flexible", "af_bella", "cozy_village",
             ["#christmas", "#wouldyou", "#moraldilemma", "#storytime", "#animation", "#shortdrama"]),
    "horror": ("Horror", "am_fenrir", "mystery_musicbox",
               ["#christmas", "#christmashorror", "#scarystories", "#creepy", "#horrortok", "#animation", "#fiction"]),
    "wish": ("Santa Wish", "am_santa", "joyful_payoff",
             ["#merrychristmas", "#christmaswishes", "#santa", "#happynewyear", "#2027", "#sendthis", "#christmas"]),
}
SLOT = {"bible": 1, "emotional": 2, "whatif": 3, "flex": 4, "horror": 5, "wish": 6}
TAIL = "\n\nA new Christmas story every day until Christmas. Follow so you don't miss tomorrow's."

# Recurring character looks (keep the same wording every shot so the art stays consistent)
MARY = "1girl, young woman, long dark brown hair, simple pale blue head covering, plain beige robe, gentle face"
SANTA = "1boy, santa claus, old man, big white beard, red suit with white fur, kind twinkling eyes, looking at viewer"
GABRIEL = "1boy, angel, huge white feathered wings, glowing halo, flowing white robes, radiant light, light rays"


def video(vid, date, cat, title, hook, question, shots, caption, hl=(), extra_tags=()):
    fmt, voice, music, tags = CAT[cat]
    return {
        "id": vid, "date": date, "slot": SLOT[cat], "format": fmt, "category": cat,
        "title": title, "hook": hook, "question": question,
        "look": LOOK[cat], "voice": voice, "music": music, "hl": list(hl),
        "shots": [dict({"type": "V"}, **s) for s in shots],
        "caption": f"{caption}\n\n{question}{TAIL}",
        "hashtags": tags + list(extra_tags),
        "cta": "none", "ai_label": True, "made_for_kids": False,
    }


def wish(vid, date, title, hook, lines, card, caption, sub="Send it now"):
    """6th daily video: short shareable Santa wish. lines = [(prompt, narration), ...] (3 shots)."""
    v = video(vid, date, "wish", title, hook, card, [S(p, n) for p, n in lines], caption)
    v["card_sub"] = sub
    v["caption"] = f"{caption}\n\n{card} 🎄"
    return v


def S(prompt, narration, **fx):
    return dict(prompt=prompt, narration=narration, **fx)


V = []

# ============ DEC 8 (slots 2-5, today) + DEC 9 slot 1 ============
D = "2026-12-09"

V.append(video("B-W2-01", D, "bible", "The Night an Angel Came",
    "An angel appeared to a young girl at night…",
    "Would you have said yes?",
    [
        S(f"{MARY}, alone in a small stone house at night, sitting by a flickering oil lamp, sudden bright light filling the room, looking up startled",
          "In a tiny town called Nazareth, a young girl named Mary was alone. Then the lamp flickered, and the whole room filled with light.",
          flash=True, sfx=["glow@0.1"]),
        S(f"{GABRIEL}, standing inside a small stone room at night, towering, wings spread wide, blinding holy light, low angle",
          "Someone was standing there. Not a man. An angel. His name was Gabriel.", sfx=["thump@0.2"]),
        S(f"{MARY}, kneeling on the floor, frightened, hands over her mouth, wide eyes, divine light on her face, close-up",
          "She was terrified. But his first words were: do not be afraid. You have found favour with God."),
        S(f"{GABRIEL}, gentle expression, reaching out one hand, golden light, soft glow, upper body",
          "You will have a son. And you will name him Jesus. He will be great, and his kingdom will never end."),
        S(f"{MARY}, confused and overwhelmed, looking up, tears in eyes, holding her robe, dramatic shadows",
          "Mary asked the only question that mattered. How can this be? I am a virgin."),
        S(f"{GABRIEL}, raising his arm toward the sky, beams of light breaking through the roof, glowing particles",
          "The angel answered. The Holy Spirit will come upon you. For nothing is impossible with God.", sfx=["glow@0.3"]),
        S(f"{MARY}, standing in a dark doorway at night, looking at a sleeping village, worried, alone, moonlight",
          "She knew what this could cost her. Her engagement. Her reputation. In her world, even her life.",
          light=0.75),
        S(f"{MARY}, bowing her head, hands on her heart, calm determined face, soft golden light around her, peaceful",
          "And still, she said yes. I am the Lord's servant. Let it be to me as you have said.",
          warm=True, sfx=["sting@1.2"]),
    ],
    "The night everything changed. Luke 1:26–38.",
    hl=("angel", "gabriel", "afraid", "jesus", "virgin", "impossible", "life", "yes")))

V.append(video("B-W2-02", "2026-12-08", "emotional", "He Sold It For Her",
    "He sold the one thing he loved… for her.",
    "What's the best gift you never expected?",
    [
        S("1boy, adult man, short black hair, stubble, tired eyes, grey hoodie, sitting alone at a small kitchen table at night, unpaid bills spread out, head in hands, dim lamp",
          "In November, Daniel lost his job. He didn't tell his daughter. He just quietly stopped buying things.", light=0.85),
        S("1girl, child, 7 years old, curly brown hair, pink pajamas, pressing her face against a toy shop window, looking at a doll in a red dress, a santa claus figure waving in the shop window display, snowy street, christmas lights",
          "Lily was seven. All she wanted for Christmas was the doll in the shop window."),
        S("close-up of a price tag hanging from a doll box in a toy shop, christmas decorations, no humans",
          "Eighty dollars. Daniel had twelve.", sfx=["thump@0.1"]),
        S("1boy, adult man, short black hair, stubble, grey hoodie, holding an old worn acoustic guitar, sitting on a bed, sad eyes, window with snow, night",
          "So one night he took down the only thing he still owned that was worth anything. His late father's guitar."),
        S("1boy, adult man, short black hair, stubble, grey hoodie, handing an acoustic guitar across a pawn shop counter, dim shop, looking away",
          "He sold it for ninety dollars. He told himself it was just wood and strings."),
        S("1girl, child, 7 years old, curly brown hair, pink pajamas, christmas morning, opening a gift box with a doll in a red dress, screaming with joy, small christmas tree with a santa claus ornament, warm light",
          "On Christmas morning, Lily screamed when she saw the doll. Daniel smiled like nothing had happened.", warm=True),
        S("1girl, child, 7 years old, curly brown hair, pink pajamas, holding out a tiny badly wrapped gift box with both hands, shy smile, christmas tree lights",
          "Then she handed him a tiny box. Inside was a guitar pick, and four dollars in coins."),
        S("1boy and 1girl, father hugging daughter, adult man with short black hair and stubble crying, girl with curly brown hair in pink pajamas, christmas tree glow, emotional, close-up",
          "I saw you sell it, Daddy. I'm saving my lunch money to buy it back.", sfx=["glow@0.2"]),
    ],
    "He thought she didn't know.",
    hl=("job", "eighty", "twelve", "guitar", "ninety", "box", "daddy", "back")))

V.append(video("B-W2-03", "2026-12-08", "whatif", "What If Jesus Came Back… Homeless?",
    "What if Jesus came back… and nobody noticed?",
    "Would you have stopped?",
    [
        S("crowd, huge gothic cathedral at night in a modern snowy city, hundreds of people in winter coats walking up the steps, christmas lights, wide shot",
          "This is a fictional what-if. Christmas Eve. Thousands of people crowd into the biggest church in the city."),
        S("1boy, man, long brown hair, short beard, thin worn coat, barefoot, sitting alone on snowy church steps, face partly hidden in shadow, people walking past",
          "On the steps sits a man in a thin coat. Barefoot. In the snow.", tint="blue"),
        S("crowd, people with shopping bags walking past a man sitting on church steps, nobody looking at him, a street santa claus ringing a bell in the background, snow falling, motion blur",
          "Hundreds walk past him. Some step over his feet. Nobody looks at his face."),
        S("1boy, young man, trendy jacket, laughing, filming with a smartphone pointed at a man sitting on snowy steps, smartphone screen glow",
          "One guy films him for views. Homeless guy on Christmas, he laughs. Eleven likes."),
        S("crowd, inside a grand cathedral, people holding candles singing, golden light, choir, christmas tree at the altar",
          "Inside, they sing: O come, let us adore him. Louder than ever."),
        S("1girl, child, little girl, red coat, kneeling in snow, wrapping her scarf around a barefoot man's shoulders, offering half a sandwich, kind face",
          "Only one person stops. A little girl. She gives him her scarf, and half her sandwich.", warm=True),
        S("empty snowy church steps at midnight, a red scarf folded neatly on the steps, bare footprints in the snow stopping in the middle of a square, no humans, bells",
          "At midnight the bells ring. The steps are empty. The scarf is folded. The footprints stop in the middle of the square.",
          light=0.8, sfx=["bell@0.4", "sting@2.0"]),
        S("1girl, child, little girl, red coat, holding a small handwritten note, glowing soft light around her, snow, amazed face, close-up",
          "Pinned to the scarf is one line. I was a stranger, and you took me in.", sfx=["glow@0.2"]),
    ],
    "A fictional what-if story for Christmas. Matthew 25:35.",
    hl=("barefoot", "nobody", "likes", "adore", "stops", "scarf", "empty", "stranger")))

V.append(video("B-W2-04", "2026-12-08", "flex", "The Wallet on Christmas Eve",
    "You find $3,000 on Christmas Eve. But…",
    "Do you return it? Yes or no?",
    [
        S("pov, hands, picking up a black leather wallet from the snow on a city sidewalk at night, a santa claus decoration on a shop window, christmas lights reflected in the snow",
          "Christmas Eve. You're broke. And there's a wallet lying in the snow."),
        S("close-up, open leather wallet stuffed with hundred dollar bills, snowflakes falling on it, no humans",
          "Inside, three thousand dollars. In cash.", sfx=["sparkle@0.2"]),
        S("2girls, two small children sitting next to a tiny bare christmas tree in a small apartment, no presents, looking at the door, warm lamp",
          "That's rent. That's presents. That's a real Christmas for your kids."),
        S("close-up, id card inside an open leather wallet, snow, dramatic lighting, no humans",
          "Then you see the name on the ID.", sfx=["thump@0.1"]),
        S("1boy, middle-aged man, expensive suit, slicked back hair, cold smile, sitting in a glass office, smartphone in hand, city view",
          "It's the man who fired you last month. Two weeks before Christmas. By text message."),
        S("huge mansion with giant christmas light display at night, giant glowing santa claus and reindeer on the roof, snow, luxury cars in the driveway, no humans",
          "His address is right there. Ten minutes away. Big house. Bigger lights."),
        S("1boy, man in a cheap winter coat seen from behind, standing at the door of a mansion, hand raised to knock, holding a wallet, snow, dramatic lighting",
          "Nobody saw you pick it up. Nobody would ever know.", light=0.8),
    ],
    "No right answers. Only your answer.",
    hl=("broke", "wallet", "three", "thousand", "fired", "nobody", "know")))

V.append(video("B-W2-05", "2026-12-08", "horror", "The 3:33 Christmas Train",
    "A train that stopped running in 1946… came back.",
    "Would you go to that station?",
    [
        S("abandoned old train station in a snowy forest at night, old clock showing 3:33, broken lamps, fog, no humans",
          "There's an old station outside town. It closed in 1946. But every Christmas Eve, at 3:33 a.m., a train stops there.",
          tint="blue", light=0.8),
        S("1boy, teenage boy, messy blond hair, red puffer jacket, holding up a smartphone filming, standing alone on a snowy train platform at night, breath visible",
          "Jake didn't believe it. He went there to film it for his followers."),
        S("old black steam train emerging from thick fog at night, headlight beam cutting through the fog, snowy tracks, no humans",
          "At exactly 3:33, the fog lit up. No sound. No shaking tracks. Just a train.", sfx=["whoosh@0.2", "thump@0.8"],
          shake=4),
        S("crowd, inside an old 1940s train carriage, silent passengers in 1940s coats and hats, pale faces, all staring at the viewer, dim yellow light",
          "The doors opened. Every passenger was dressed like it was 1946. And every one of them was staring at him.",
          light=0.8, sfx=["gasp@0.4"]),
        S("1boy, tall train conductor in an old uniform and cap, face hidden in deep shadow, holding out a gloved hand, dark carriage",
          "The conductor held out his hand. Ticket, please."),
        S("close-up of a glitching smartphone screen at night, cracked glass, static, snow, no humans",
          "Jake looked at his phone. The date had changed. December 24th. 1946.", sfx=["sting@0.3"]),
        S("solo, empty snowy train platform at dawn, a smartphone lying in the snow, a dark silhouette of santa claus standing far away at the end of the platform watching, no footprints",
          "The next morning, the platform was empty. Only his phone was lying in the snow.", tint="blue"),
        S("old yellowed missing person poster pinned on a station wall, black and white photo of a teenage boy with messy hair, dim light, no humans",
          "Inside the station, an old poster had appeared. Missing since Christmas Eve, 1946. It was Jake's face.",
          light=0.75, sfx=["sting@0.6"]),
    ],
    "Some trains should never be caught. A fictional Christmas horror story.",
    hl=("1946", "3:33", "train", "staring", "ticket", "missing", "face")))


# ============================ DEC 9 (slots 2-5) ============================
D = "2026-12-09"

V.append(video("B-W2-06", D, "emotional", "Two Plates",
    "She set the table for two. He'd been gone a year.",
    "Do you know someone spending Christmas alone?",
    [
        S("1girl, old woman, grey hair in a bun, knitted cardigan, setting a small kitchen table for two with plates and candles on christmas eve, snow outside the window, warm lamp",
          "Every Christmas Eve for fifty-one years, Martha set the table for two."),
        S("old framed wedding photo of a young couple on a kitchen shelf, candle light, christmas decorations, no humans",
          "Two plates. Two candles. Two glasses. Even this year. Even though Harold was gone."),
        S("1girl, old woman, grey hair in a bun, knitted cardigan, sitting alone at a table looking at an empty chair across from her, tears, a small santa claus figurine on the table, snow outside, dim light",
          "She sat down. She looked at his empty chair. And for the first time, she let herself cry.", light=0.85),
        S("close-up of an old wooden front door with a christmas wreath, someone knocking from outside, warm light under the door, no humans",
          "Then, at seven o'clock, someone knocked.", sfx=["thump@0.2", "thump@0.6"]),
        S("1boy, child, 8 years old boy, red santa hat, puffy jacket, holding a plate of burnt cookies, standing at a snowy doorstep at night, shy smile",
          "It was the boy from next door. Eight years old. In a Santa hat. Holding a plate of burnt cookies."),
        S("1boy, child, 8 years old boy, red santa hat, looking up shyly, snow falling, porch light, close-up",
          "My mom works tonight, he said. I saw two plates through your window. Is someone coming?"),
        S("1girl, old woman, grey hair in a bun, knitted cardigan, smiling through tears at the doorway, gesturing inside, warm light from the house",
          "Martha looked back at the empty chair. Then at him. Yes, she said. You are.", warm=True),
        S("1girl and 1boy, old woman and little boy in a santa hat sitting at a candlelit table eating cookies and laughing, christmas tree, warm golden light",
          "That night, the second plate wasn't empty. For the first time in a year.", sfx=["glow@0.2"]),
    ],
    "Fifty-one Christmases. One empty chair. One knock."))

V.append(video("B-W2-07", D, "whatif", "What If Every Christmas Wish Came True?",
    "What if every Christmas wish came true at once?",
    "What would your one wish be?",
    [
        S("crowd, huge city square at night on christmas eve, giant clock tower showing almost midnight, thousands of people looking up, snow, christmas lights",
          "This is a fictional what-if. Christmas Eve, 11:59. Every person on Earth makes one wish."),
        S("night sky over a city, a wave of golden light sweeping across the sky, silhouette of santa claus and his sleigh flying across the full moon, no humans",
          "At midnight, a light sweeps across the sky. And every single wish comes true.", flash=True, sfx=["glow@0.1"]),
        S("1girl, child, hugging a puppy in a bedroom full of new toys and wrapped presents, christmas tree, joyful, warm light",
          "At first it's beautiful. Kids get their puppies. Families get their lost ones back home.", warm=True),
        S("city street completely jammed with hundreds of identical orange sports cars, snow, christmas lights, overhead view, no humans",
          "Then it gets weird. Two million people wished for a Lamborghini. The roads are gone.", sfx=["thump@0.3"]),
        S("1boy, man in a suit standing in a grocery store staring at a sandwich price tag in shock, bundles of cash in his arms, santa hat on the shop worker behind him",
          "Everyone wished to be rich. So by breakfast, money is worthless. A sandwich costs a million dollars."),
        S("tropical beach city with palm trees buried under deep snow, people in swimsuits shivering, giant snowman, comedic, wide shot, crowd",
          "Millions wished for a white Christmas. Miami is under nine feet of snow."),
        S("1girl, child, little girl sitting beside a hospital bed holding her sleeping mother's hand, small christmas tree on the table, dim blue light",
          "But in a hospital room, one little girl didn't wish for anything for herself.", tint="blue", light=0.85),
        S("2girls, mother waking up in a hospital bed hugging her little daughter, tears of joy, golden sunlight through the window, christmas",
          "She wished for her mom to wake up. In a world gone crazy, it was the only wish that really mattered.",
          warm=True, sfx=["glow@0.2"]),
    ],
    "Be careful what the whole world wishes for. A fictional what-if."))

V.append(video("B-W2-08", D, "flex", "Santa's Performance Review",
    "Santa got called into a meeting with HR…",
    "What would you write to Santa this year?",
    [
        S("1boy, santa claus sitting nervously in an office chair across a desk from a stern elf manager with glasses and a laptop, modern office, christmas decorations, comedic",
          "This year, Santa got called into a meeting with HR."),
        S("1boy, stern elf manager with glasses pointing at a chart on a screen, office, comedic, christmas",
          "Mister Claus. You worked one night last year. One. Then took eleven months of vacation."),
        S("1boy, santa claus caught eating a cookie, cookie crumbs on his beard, embarrassed face, office, comedic",
          "You ate four hundred million cookies on the job. That's a health and safety violation."),
        S("group of reindeer holding protest signs in the snow outside a workshop, angry faces, comedic, no humans",
          "The reindeer have joined a union. They want dental."),
        S("1boy, stern elf manager holding up a smartphone showing a delivery drone, raised eyebrow, office, comedic",
          "And people get packages in one day now. You deliver once a year. Explain that."),
        S("1boy, santa claus calmly sliding a single folded handwritten letter across a desk, gentle smile, warm light",
          "Santa didn't argue. He just slid one letter across the table."),
        S("close-up of a child's handwritten letter with a crayon drawing of a family, tear drop stain, christmas, no humans",
          "Dear Santa. I don't need toys. Can you just make my daddy come home for Christmas?"),
        S("1boy, stern elf manager wiping a tear, closing his laptop, santa claus smiling beside him, office, warm light",
          "The meeting ended early. HR approved the overtime.", warm=True, sfx=["glow@0.3"]),
    ],
    "Even Santa has a boss. Turns out the boss has a heart."))

V.append(video("B-W2-09", D, "horror", "The Tree in the Attic",
    "The Christmas tree came with the house…",
    "Would you keep the tree or burn it?",
    [
        S("dusty old attic with a single decorated christmas tree standing in a beam of moonlight, old vintage ornaments, cobwebs, no humans",
          "The Millers bought an old house in November. In the attic, they found a Christmas tree. Already decorated.", light=0.85),
        S("close-up of vintage christmas ornaments, each a tiny old family photograph with the faces scratched out, dusty branches, no humans",
          "Every ornament was a tiny photo of a family of four. Every face was scratched out.", sfx=["sting@0.4"]),
        S("1boy, father in a winter coat dragging a decorated christmas tree to a trash bin outside a house at night, snow",
          "Dad threw it in the trash that night."),
        S("dark living room at dawn, the same old christmas tree standing in the corner fully lit, its plug lying on the floor unconnected, no humans",
          "The next morning, it was standing in the living room. Lights on. Plugged into nothing.", sfx=["thump@0.2"]),
        S("1girl, child, young girl in pajamas holding a small photo ornament in shaking hands, staring at it in fear, dark room, tree lights",
          "Their daughter Emma found a new ornament. A photo of her family. Taken last night. From inside her room.", light=0.8),
        S("a small vintage santa claus figure sitting on top of a christmas tree in a dark room, its head turned to the side, smiling, glowing eyes, no humans",
          "At the top, where the star should be, sat a little Santa. Every night, its head turned a little more toward the stairs.",
          light=0.75),
        S("dark staircase at night, christmas lights glowing faintly at the bottom, pine needles scattered on the steps, no humans",
          "On Christmas Eve, Emma heard the ornaments jingling. Coming up the stairs.", tint="blue", sfx=["bell@0.3", "gasp@1.5"]),
        S("dusty attic at morning, the old christmas tree back in its corner, one new ornament with a photo of a young girl with her face scratched out, no humans",
          "In the morning, the tree was back in the attic. With one new ornament. Emma's face. Scratched out.",
          light=0.75, sfx=["sting@0.6"]),
    ],
    "Some decorations come with the house. A fictional Christmas horror story."))


# ============================ SANTA WISHES (slot 6, ~23:00 UTC) ============================
W = [
    ("2026-12-08", "To Everyone Who Survived 2026", "Santa has a message for you…",
     [(f"{SANTA}, sitting in a big armchair by a crackling fireplace, leaning toward viewer, upper body",
       "Hey. Yes, you. Santa's got a message just for you."),
      (f"{SANTA}, holding out a small glowing gift box toward viewer, warm golden light, close-up",
       "Merry Christmas. You survived every hard day of 2026. Even the ones nobody knew about."),
      (f"{SANTA}, raising a mug of hot cocoa in a toast, snow falling outside a window, christmas tree, smiling",
       "So here's my wish. A happy new year, and every one of your dreams coming true in 2027.")],
     "Send this to someone who needs it", "Santa's wish for you this Christmas."),
    ("2026-12-09", "Merry Christmas… Early", "Why is Santa wishing you Merry Christmas this early?",
     [(f"{SANTA}, peeking mischievously from behind a door, playful grin, christmas lights",
       "Psst. I'm wishing you Merry Christmas early this year."),
      (f"{SANTA}, winking and pointing at viewer, cheeky smile, christmas tree background",
       "Not because I'm organized. Because you're exactly the kind of person who deserves to send me a present."),
      (f"{SANTA}, holding open an empty gift sack toward viewer, hopeful grin, comedic, snowy workshop",
       "Merry Christmas! My address is the North Pole. No pressure.")],
     "Tag the friend who owes you a gift", "Santa is shooting his shot this year.", "Tag them below"),
    ("2026-12-10", "For Everyone Far From Home", "If you're far from home this Christmas…",
     [(f"{SANTA}, standing on a snowy hill at night looking up at a full moon, seen from the side, stars",
       "If you're far from home this Christmas, this one is for you."),
      ("full moon over a snowy village at night, warm windows glowing below, christmas lights, no humans",
       "Somewhere, someone is looking at this same moon tonight, and missing you."),
      (f"{SANTA}, gentle smile, hand on heart, warm candle light, close-up",
       "Merry Christmas. Call them tonight. Distance is only miles.")],
     "Send this to someone far away", "Distance is only miles."),
    ("2026-12-11", "Santa's List Update", "Santa checked his list. About you…",
     [(f"{SANTA}, holding up an extremely long paper scroll that rolls across the floor, reading it with glasses, workshop",
       "I checked my list twice this year. And I found your name."),
      (f"{SANTA}, peering over his glasses at viewer, eyebrow raised, comedic",
       "You're not on the naughty list. But you're not on the nice list either."),
      (f"{SANTA}, laughing heartily, holding his belly, christmas tree, comedic",
       "You're on the we'll-talk-about-it list. Merry Christmas anyway!")],
     "Tag someone on the we'll-talk list", "Santa has notes.", "Tag them below"),
    ("2026-12-12", "Before You Open Any Gift", "Before you open any gift this year…",
     [(f"{SANTA}, holding a wrapped gift but pausing, thoughtful expression, fireplace glow",
       "Before you open any gift this year, wait."),
      ("1girl, mother, middle-aged woman, warm smile, setting food on a family christmas table, kitchen, warm light",
       "Thank the person who gave you life. The one who still asks if you've eaten."),
      (f"{SANTA}, warm smile, both hands open toward viewer, soft golden light",
       "Merry Christmas to every mom and dad out there. You are the gift.")],
     "Send this to your mom or dad", "The real gift was there all along."),
    ("2026-12-13", "To Everyone Single This Christmas", "To everyone spending Christmas single…",
     [(f"{SANTA}, sitting alone on a park bench in the snow, holding a box of french fries, comedic",
       "To everyone spending Christmas single this year."),
      (f"{SANTA}, eating a french fry triumphantly, pointing at viewer, comedic, snow",
       "No one steals your fries. No one forgets your gift. Honestly? That's a win."),
      (f"{SANTA}, winking, giving a thumbs up, christmas lights bokeh",
       "Merry Christmas. And may 2027 bring you someone worth sharing your fries with.")],
     "Tag your single friend", "Santa says it's a win.", "Tag them below"),
    ("2026-12-14", "This Is Your Sign", "This is the sign you were waiting for.",
     [(f"{SANTA}, looking directly at viewer, serious kind face, glowing snowflakes around him, close-up",
       "This is the sign you were waiting for."),
      ("golden light breaking through dark clouds over a snowy town at dawn, christmas star in the sky, no humans",
       "Whatever you've been praying for all year, 2027 is the year it's answered."),
      (f"{SANTA}, smiling, hands together, warm candle light, christmas tree",
       "Merry Christmas, and a blessed new year. Type Amen if you receive it.")],
     "Type Amen if you receive it", "Receive it.", "Comment below"),
]
for i, (d, title, hook, lines, card, cap, *sub) in enumerate(W, 1):
    V.append(wish(f"W-{d[5:7]}{d[8:]}", d, title, hook, lines, card, cap, **({"sub": sub[0]} if sub else {})))


if __name__ == "__main__":
    ids = [v["id"] for v in V]
    assert len(ids) == len(set(ids)), "duplicate id"
    for v in V:
        assert len(v["hook"]) <= 60, (v["id"], "hook too long")
        assert (3 if v["category"] == "wish" else 5) <= len(v["shots"]) <= 10, (v["id"], "shot count")
    out = os.path.join(HERE, "dec_w2.json")
    json.dump(V, open(out, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
    print("wrote", out, len(V), "videos")
