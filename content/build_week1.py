"""Week-1 content plan for Hollyhop Village (Brand A).

Each video: hook (first 2 s on-screen text), shots, caption, hashtags, CTA.
Shot types:
  V = real AI video clip (Wan/LTX on Kaggle, ~3-5 s)
  I = still image animated with slow pan/zoom (cheap; fills time between video clips)
Character tags in prompts ({M}, {B}, {O}) are expanded with the fixed anchors from the brand bible,
so the characters look the same in every clip.
Run: python build_week1.py  -> week1.json + week1.md
"""
import json, datetime

STYLE = ("cozy 2D anime illustration style, soft painterly shading, warm golden window light, "
         "blue evening snow, gentle film grain, wholesome storybook feel, vertical 9:16")
NEG = "blurry, distorted, deformed hands, extra fingers, low quality, text, watermark, logo, scary, horror"
CH = {
    "{M}": "a 9-year-old girl with a short dark-brown bob, warm brown skin, amber eyes, red knitted scarf with one white stripe, mustard-yellow duffle coat, green mittens",
    "{B}": "a small fluffy orange-cream fox with one floppy ear, tiny blue knitted pom-pom hat, a small bell on a ribbon",
    "{O}": "a tall thin grandfather with a white curly beard, round brass glasses, brown wool waistcoat, rolled sleeves, pencil behind his ear",
}
CTA = {
    "free": "Free Christmas activity pack for your family — link in bio.",
    "otto": "Otto's templates are in the free pack — link in bio.",
    "shop": "The full Hollyhop Christmas pack is in our shop — link in bio.",
}
TAGS_BASE = ["#christmas", "#cozychristmas", "#christmasanimation", "#familychristmas", "#hollyhopvillage"]

# (format, title, hook, [(type, prompt, narration)], caption, extra_tags, cta)
V = [
 # ---------------- DAY 1 ----------------
 ("Tiny Stories", "Ep 1: The Star That Wouldn't Shine", "Our star went dark…",
  [("I", "{M} and {B} looking up at a giant snowy fir tree in a village square at dusk, the star on top is dark", "In Hollyhop Village, the big tree's star went dark."),
   ("V", "{M} climbing a small wooden ladder beside a giant fir tree, {B} holding the ladder nervously, snow falling", "Mira had a plan. Bramble… had doubts."),
   ("V", "{O} handing {M} a tiny brass key that glows warmly, close-up, snow drifting", "Grandpa Otto found the problem: the star just needed winding."),
   ("V", "a golden star on top of a fir tree lighting up and glowing warmly over a snowy village street, lanterns flicker on", "One turn… and the whole village glowed.")],
  "Episode 1 of our little Christmas village ✨ What should Mira fix next?", ["#christmasstory", "#animation"], "free"),
 ("Bramble vs.", "Bramble vs. the Cookie Jar", "He thinks nobody is watching 👀",
  [("V", "{B} tiptoeing across a cozy kitchen counter toward a glass cookie jar, warm lamp light", ""),
   ("V", "{B} stuck head-first inside a glass cookie jar, tail wagging, crumbs everywhere, funny expression", "")],
  "Every family has one cookie thief 🍪🦊", ["#funnyanimals", "#cookie"], "free"),
 ("Countdown", "19 Days to Christmas", "19 days to go ❄️",
  [("V", "slow camera push over a snowy village street at blue hour, warm windows, lanterns on strings, a bakery with a striped awning", "Nineteen days to Christmas in Hollyhop. Did you know the first Christmas lights were real candles on the branches?")],
  "19 sleeps ❄️ Save this to count down with us.", ["#christmascountdown"], "free"),
 ("Otto's Workshop", "Paper Snowflake in 3 Folds", "3 folds. 1 snowflake.",
  [("V", "{O} at a wooden workbench folding a square of white paper into a triangle, warm lamp light, close-up on hands", "Fold your square in half… then in half again… then into thirds."),
   ("V", "{O} snipping small shapes into folded paper with scissors, paper scraps falling", "Snip little shapes along the edges."),
   ("V", "{O} unfolding a delicate paper snowflake and holding it up to the window, {M} gasping happily", "And unfold. Every one is different.")],
  "Make these tonight with the kids ❄️ Template in the free pack.", ["#papercraft", "#christmascrafts", "#kidscrafts"], "otto"),
 ("Family Challenge", "Guess the Christmas Word", "Can your family get this?",
  [("I", "a cozy living room with a crackling fireplace, three stockings, a sleeping fox on a rug", "I hang by the fire, I'm empty at night, but full in the morning. What am I?"),
   ("V", "a red knitted stocking hanging by a fireplace filling up with small wrapped gifts, warm glow", "A stocking! Did you get it?")],
  "Comment your answer before the reveal 👇 More riddles in the free pack.", ["#christmasriddles", "#familygames"], "free"),
 # ---------------- DAY 2 ----------------
 ("Tiny Stories", "Ep 2: The Lost Mitten", "Mira lost something…",
  [("I", "{M} standing in the snow with one bare hand, looking worried, village street behind", "Mira lost a mitten. Her favourite one."),
   ("V", "{B} sniffing along fresh footprints in the snow, nose down, tail up", "Bramble took the case."),
   ("V", "a snowman in the village square wearing a green mitten as a nose, {M} laughing", "Someone had found it first."),
   ("V", "{M} and {B} giving the snowman a carrot nose in exchange for the green mitten, snowflakes falling", "A fair trade.")],
  "Episode 2 🧤 Has a snowman ever stolen from you?", ["#christmasstory", "#snowman"], "free"),
 ("Bramble vs.", "Bramble vs. the Snowman", "He did NOT expect that 😂",
  [("V", "{B} growling playfully at a small snowman in the snow", ""),
   ("V", "snow sliding off a tree branch and burying {B} completely, only the blue pom-pom hat sticking out", "")],
  "Snowman: 1. Bramble: 0. ⛄", ["#funnyanimals", "#snowday"], "free"),
 ("Countdown", "18 Days to Christmas", "18 days ❄️",
  [("V", "a frozen pond at sunset with skaters' tracks in the ice, lanterns around the edge, gentle snowfall, slow pan", "Eighteen days. In Hollyhop, the pond freezes just in time for the Christmas skate.")],
  "18 sleeps. Who's skating this year? ⛸️", ["#christmascountdown"], "free"),
 ("Otto's Workshop", "The 2-Minute Paper Star", "Easiest star ever ⭐",
  [("V", "{O} weaving two strips of gold paper together at a workbench, close-up on hands", "Two strips of paper, woven together…"),
   ("V", "{O} tucking paper ends to form a small woven paper star, holding it up, warm light", "Tuck the ends, and you have a star for your tree.")],
  "Hang these on the tree tonight ⭐ Templates in the free pack.", ["#christmascrafts", "#papercraft"], "otto"),
 ("Family Challenge", "Draw Bramble in 10 Seconds", "Draw him in 10 seconds ✏️",
  [("I", "a sheet of paper on a desk with a simple cute fox drawing made of circles and triangles", "Circle for the head. Two triangles for ears. One flops down. Go!"),
   ("V", "{B} looking at a child's drawing of himself and wagging his tail proudly", "Bramble approves.")],
  "Post your Bramble in the comments 🦊 Colouring pages in the free pack.", ["#drawingchallenge", "#kidsactivities"], "free"),
 # ---------------- DAY 3 ----------------
 ("Tiny Stories", "Ep 3: The Bakery Mix-Up", "Wrong cake. Big problem.",
  [("I", "a cozy village bakery with a striped awning, warm light, snow outside, trays of gingerbread", "The bakery had one job: the Christmas cake for the village."),
   ("V", "{B} accidentally knocking a bag of flour, a white cloud puffing up, {M} gasping", "Bramble had other ideas."),
   ("V", "{M} and {B} covered in flour, decorating a slightly lopsided cake with sugar stars", "So they made a new one. Together."),
   ("V", "villagers cheering at a lopsided but beautiful Christmas cake in the bakery window", "Best cake Hollyhop ever had.")],
  "Episode 3 🎂 The messiest cakes are the best ones.", ["#christmasstory", "#baking"], "free"),
 ("Bramble vs.", "Bramble vs. the Wrapping Paper", "Who wrapped who? 🎁",
  [("V", "{B} rolling in wrapping paper on a living room floor, tangled, tail sticking out", ""),
   ("V", "a wrapped gift with a tail and a pom-pom hat poking out, the gift wiggles", "")],
  "Help. He's wrapped himself again. 🎁🦊", ["#funnyanimals", "#giftwrapping"], "free"),
 ("Countdown", "17 Days to Christmas", "17 days ❄️",
  [("V", "slow push-in on a clock shop window with a round green door, tiny brass gadgets and toy trains moving inside, snow falling", "Seventeen days. Grandpa Otto's shop window always gets busier this time of year.")],
  "17 sleeps 🕰️ Do you have a favourite Christmas shop window?", ["#christmascountdown"], "free"),
 ("Otto's Workshop", "Gift Tags From Old Cards", "Don't throw old cards away!",
  [("V", "{O} cutting shapes out of old Christmas cards with scissors, close-up", "Old Christmas cards? Cut them into tags."),
   ("V", "{O} punching a hole and tying red string through a homemade gift tag, smiling", "Punch, string, done. Free gift tags.")],
  "Reuse, cute, free 🎁 Printable tags in the free pack.", ["#christmascrafts", "#giftwrapping", "#ecochristmas"], "otto"),
 ("Family Challenge", "Christmas Would You Rather", "Would you rather…? 🎄",
  [("I", "{M} holding a cup of hot cocoa in one hand and a snowball in the other, playful pose, snowy porch", "Would you rather… a snow day, or an extra present?"),
   ("V", "{B} choosing between a cookie and a present, looking back and forth, funny", "Bramble chose cookie. Obviously.")],
  "Snow day or extra present? Comment 👇", ["#wouldyourather", "#familygames"], "free"),
 # ---------------- DAY 4 ----------------
 ("Tiny Stories", "Ep 4: The Quiet Carol", "Nobody could hear her.",
  [("I", "{M} standing in a snowy square holding a small paper songbook, villagers walking past busy", "Mira wanted to sing, but the village was too busy to listen."),
   ("V", "{O} handing {M} a small brass horn-shaped gadget he built, warm light", "So Grandpa built her something."),
   ("V", "{M} singing softly into a brass gadget, golden musical notes floating up into the snowy air, villagers stopping to listen", "A little machine that turned a quiet song… into a glow."),
   ("V", "villagers gathering around {M} in the snowy square holding lanterns, smiling", "And everyone stopped.")],
  "Episode 4 🎶 Some songs just need someone to listen.", ["#christmasstory"], "free"),
 ("Bramble vs.", "Bramble vs. the Ice", "Confidence: 100. Skill: 0. ⛸️",
  [("V", "{B} stepping confidently onto a frozen pond", ""),
   ("V", "{B} sliding across a frozen pond spinning like a top, paws spread, surprised face", "")],
  "We've all been Bramble on the ice ⛸️😂", ["#funnyanimals", "#iceskating"], "free"),
 ("Countdown", "16 Days to Christmas", "16 days ❄️",
  [("V", "a snowy village street at night, a giant fir tree glowing in the square, people's warm silhouettes, slow crane up", "Sixteen days. The tree in the square is taller than the clock tower this year.")],
  "16 sleeps 🎄 How tall is your tree?", ["#christmascountdown"], "free"),
 ("Otto's Workshop", "Pinecone Owls", "Turn a pinecone into an owl 🦉",
  [("V", "{O} gluing felt eyes onto a pinecone at a workbench, close-up", "One pinecone, two felt eyes…"),
   ("V", "{O} placing a small pinecone owl on a windowsill next to {B}, who stares at it suspiciously", "…and a new friend. Bramble isn't sure yet.")],
  "A 5-minute craft for after school 🦉 Templates in the free pack.", ["#naturecrafts", "#christmascrafts"], "otto"),
 ("Family Challenge", "Spot the Difference", "Can you spot 3 differences?",
  [("I", "a cozy Christmas living room with a tree, three presents, a cat-shaped cushion and a clock on the wall", "Look closely… remember this room."),
   ("I", "the same cozy Christmas living room but with two presents, a fox-shaped cushion and the clock missing", "Now — what changed?")],
  "How many did you find? 👀 More puzzles in the free pack.", ["#spotthedifference", "#familygames"], "free"),
 # ---------------- DAY 5 ----------------
 ("Tiny Stories", "Ep 5: Otto's Broken Clock", "The village clock stopped.",
  [("I", "a tall clock tower in a snowy village square, the clock hands stuck, villagers looking up confused", "The village clock stopped. Nobody knew when Christmas Eve would begin."),
   ("V", "{O} and {M} climbing a spiral staircase inside a clock tower with brass gears turning, warm lantern light", "Only one clockmaker could fix it."),
   ("V", "{B} pulling a pinecone out from between two big brass gears, gears start turning again", "The culprit? Bramble's secret snack stash."),
   ("V", "clock tower chiming over a snowy village at night, warm lights, snow falling", "Tick, tock. Christmas was back on schedule.")],
  "Episode 5 🕰️ Bramble, we need to talk.", ["#christmasstory"], "free"),
 ("Bramble vs.", "Bramble vs. the Mirror", "Who is THAT? 🦊",
  [("V", "{B} seeing his reflection in a shiny Christmas bauble, startled, ears up", ""),
   ("V", "{B} bowing politely to his own reflection in a shiny bauble", "")],
  "He's been talking to the bauble for an hour 🎄", ["#funnyanimals"], "free"),
 ("Countdown", "15 Days to Christmas", "15 days ❄️",
  [("V", "a window at night with frost patterns forming slowly, a warm candle glowing inside, snow falling outside", "Fifteen days. In Hollyhop, they say every frost pattern is a tiny letter to Santa.")],
  "15 sleeps ❄️ Save this to count down with us.", ["#christmascountdown"], "free"),
 ("Otto's Workshop", "Salt Dough Ornaments", "3 ingredients. Lasts for years.",
  [("V", "{O} mixing flour, salt and water in a bowl at a wooden table, close-up", "Two cups flour, one cup salt, about three quarters of a cup of water."),
   ("V", "{M} pressing star-shaped cutters into rolled dough, {B} watching closely", "Roll, cut, poke a hole for the ribbon."),
   ("V", "painted salt dough star ornaments hanging on a Christmas tree, warm lights", "Bake low and slow, then paint. Keepsakes for years.")],
  "Our favourite family tradition 🎄 Full recipe card in the free pack.", ["#saltdough", "#christmascrafts", "#familytraditions"], "otto"),
 ("Family Challenge", "Christmas Emoji Quiz", "Guess the movie from emojis 🎬",
  [("I", "a chalkboard in a cozy kitchen with simple drawn symbols: a snowflake, a crown, a heart", "Snowflake, crown, heart. Which Christmas story is it? Pause and guess."),
   ("V", "{M} writing on a chalkboard and {B} tapping it with his paw, both laughing", "Comment your answers — Mira's reading them all.")],
  "Pause and guess ⏸️ Answers in the comments.", ["#emojiquiz", "#familygames"], "free"),
 # ---------------- DAY 6 ----------------
 ("Tiny Stories", "Ep 6: The Letter in the Snow", "A letter… with no address.",
  [("I", "{M} picking up an envelope half-buried in snow, no address written on it", "Mira found a letter in the snow. No address. Just one word: 'Please.'"),
   ("V", "{M} and {B} going door to door in a snowy village street at dusk, knocking", "So they knocked on every door."),
   ("V", "an old woman opening her door, receiving the letter, her eyes lighting up", "It belonged to Mrs. Penn. A letter from her grandson."),
   ("V", "the old woman hugging {M} on a snowy doorstep, {B} wagging his tail, warm light", "Some deliveries are worth the cold.")],
  "Episode 6 ✉️ Call someone you love today.", ["#christmasstory", "#wholesome"], "free"),
 ("Bramble vs.", "Bramble vs. the Bell", "Ring. Ring. RING. 🔔",
  [("V", "{B} batting at a small bell hanging from a Christmas tree branch with his paw", ""),
   ("V", "the whole Christmas tree jingling with bells, {B} hiding behind the sofa, eyes wide", "")],
  "He started it. He regrets it. 🔔🦊", ["#funnyanimals"], "free"),
 ("Countdown", "14 Days to Christmas", "Two weeks! ❄️",
  [("V", "a train with warm windows crossing a snowy bridge toward a small village at dusk, gentle snowfall, wide shot", "Two weeks to go. The Christmas train is already on its way to Hollyhop.")],
  "2 weeks! 🚂 Who's travelling home this Christmas?", ["#christmascountdown"], "free"),
 ("Otto's Workshop", "Paper Chain Countdown", "Make your own advent chain",
  [("V", "{O} cutting strips of red and green paper and looping them into a chain, close-up", "Fourteen strips. One for each day left."),
   ("V", "{M} tearing one paper link off a long red and green chain, excited, {B} jumping", "Every morning, tear one off.")],
  "Start tonight — 14 links! ⛓️ Printable strips in the free pack.", ["#adventcalendar", "#christmascrafts"], "otto"),
 ("Family Challenge", "Christmas Charades", "Act it out — no words! 🎭",
  [("I", "{M} pretending to be a reindeer with mittens as antlers in a cozy living room", "Charades round! Mira's acting something out. Guess!"),
   ("V", "{B} pretending to be a snowman, standing very still with a carrot in his mouth", "Bramble's turn. Easy one.")],
  "Charades tonight? 🎭 Printable charades cards in the free pack.", ["#charades", "#familygames"], "free"),
 # ---------------- DAY 7 ----------------
 ("Tiny Stories", "Ep 7: The Smallest Tree", "Nobody wanted this tree.",
  [("I", "a tiny crooked fir tree alone at the end of a Christmas tree market, snow falling", "At the tree market, one little tree was always left behind."),
   ("V", "{M} and {B} pulling a tiny crooked fir tree home on a wooden sled through snow", "Until Mira chose it."),
   ("V", "{O}, {M} and {B} decorating a tiny crooked tree with paper stars and salt dough ornaments", "They gave it every homemade ornament they had."),
   ("V", "a tiny crooked Christmas tree glowing beautifully in a cozy window, snow outside", "Turns out, it just needed a family.")],
  "Episode 7 🎄 Every tree is perfect to someone.", ["#christmasstory", "#wholesome"], "shop"),
 ("Bramble vs.", "Bramble vs. the Tape", "Who taped the fox? 🦊",
  [("V", "{B} trying to help wrap a gift, sticky tape stuck to his paw", ""),
   ("V", "{B} completely stuck to the gift with tape, {M} laughing in the background", "")],
  "Wrapping help: rejected 😂🎁", ["#funnyanimals", "#giftwrapping"], "free"),
 ("Countdown", "13 Days to Christmas", "13 days ❄️",
  [("V", "close-up of a mug of hot cocoa with marshmallows on a snowy windowsill, steam rising, village lights blurred behind", "Thirteen days. Time for the first hot cocoa of the season. Extra marshmallows.")],
  "13 sleeps ☕ Marshmallows: yes or no?", ["#christmascountdown", "#hotcocoa"], "free"),
 ("Otto's Workshop", "Christmas Bingo Night", "Our favourite family game 🎲",
  [("V", "{O} handing out colourful bingo cards to {M} and {B} at a candlelit table", "Christmas bingo: one caller, everyone else marks their card."),
   ("V", "{M} jumping up shouting happily with a full bingo card, {B} throwing paper snow", "First full line wins the last cookie.")],
  "Our best family night game 🎲 Printable bingo in the full pack.", ["#christmasgames", "#familygames"], "shop"),
 ("Family Challenge", "Week 1 Recap: Which Was Best?", "Pick your favourite 👇",
  [("I", "a collage-style cozy scene: the glowing star, a lopsided cake, a snowman with a mitten nose, a tiny crooked tree", "One week in Hollyhop. The star, the cake, the mitten, the little tree…"),
   ("V", "{M}, {B} and {O} waving from the green door of a clock shop, snow falling, warm light", "Which was your favourite? Tell us, and we'll make more.")],
  "Week 1 done ❄️ Which episode should get a part 2?", ["#christmasstory"], "shop"),
]

# ---------------- SHORT-DRAMA PASS (owner direction 2026-12-05) ----------------
# Tiny Stories rewritten as a 7-episode drama with stakes, twists, cliffhangers and one running
# mystery: "who keeps leaving tiny brass keys around the village?" (answer in Ep 7).
_DRAMA_STORIES = {
 0: ("Tiny Stories", "Ep 1: The Star That Wouldn't Shine", "The star went dark… tonight of all nights.",
  [("V", "close-up of {M} gasping, looking up, her face lit only by blue snow light, worried", "Tonight was the tree lighting. And the star… had gone dark."),
   ("I", "a whole snowy village crowd in the square looking up at a giant fir tree with a dark star on top, lanterns low", "The whole village was waiting. If it stayed dark, no lighting this year."),
   ("V", "{M} climbing a tall wooden ladder against a giant fir tree, the ladder wobbling, {B} holding the bottom with wide frightened eyes", "Mira climbed. The ladder shook. Bramble couldn't look."),
   ("V", "close-up of {M}'s mitten finding a tiny glowing brass key tied to the star with red ribbon, snow drifting", "Then she found something tied to the star… a tiny brass key. But who put it there?"),
   ("V", "a golden star on top of a fir tree bursting into warm light over a snowy village, crowd cheering below, lanterns flicker on", "One turn… and Hollyhop glowed."),
   ("I", "a dark window high in the village clock tower at night, a faint silhouette watching, snow falling", "But someone was watching… from the clock tower.")],
  "Episode 1 ✨ Who left the key? Follow so you don't miss Episode 2.", ["#christmasstory", "#shortdrama"], "free"),
 5: ("Tiny Stories", "Ep 2: The Mitten Thief", "Someone stole Mira's mitten… and left a clue.",
  [("V", "close-up of {M} holding up one bare cold hand in the snow, shocked expression", "Mira's favourite mitten was gone. In its place… another tiny brass key."),
   ("V", "{B} sniffing fresh footprints in the snow at dusk, nose down, footprints lead into darkness", "Bramble found footprints. Big ones. Leading toward the woods."),
   ("V", "{M} and {B} creeping behind a snowy hedge, peeking out nervously, lantern glow", "They followed… slowly… quietly…"),
   ("V", "reveal of a smiling snowman in the village square wearing a green mitten as a nose, {M} bursting into laughter", "The thief? A snowman. Wearing her mitten as a nose."),
   ("I", "two tiny brass keys side by side in {M}'s palm, glowing softly", "But that's two keys now. Two. Who is leaving them?")],
  "Episode 2 🧤 Two keys… what do they open? Episode 3 tomorrow.", ["#christmasstory", "#shortdrama"], "free"),
 10: ("Tiny Stories", "Ep 3: The Cake Disaster", "The village cake is RUINED. 3 hours to fix it.",
  [("V", "close-up of a beautiful Christmas cake crashing to the bakery floor, flour exploding into the air, {B} frozen in shock", "The village Christmas cake. On the floor. And Bramble… was holding the plate."),
   ("V", "the baker clutching his head in a cozy bakery, clock on the wall showing three hours to the party", "The party was in three hours. No cake, no party."),
   ("V", "{M} and {B} covered in flour mixing batter at speed, flour flying, determined faces, clock ticking", "So Mira made a plan. Fast."),
   ("V", "{B} pulling a tiny brass key out of the cake batter with his teeth, {M} staring", "Then — another key. Baked inside the old cake."),
   ("V", "villagers cheering at a lopsided but beautiful Christmas cake in the bakery window, warm light", "The new cake was lopsided. Everyone said it was the best ever. But three keys… and three locks somewhere.")],
  "Episode 3 🎂 Three keys. Where are the locks? 👀", ["#christmasstory", "#shortdrama"], "free"),
 15: ("Tiny Stories", "Ep 4: The Silent Song", "Nobody could hear her… until THIS.",
  [("V", "close-up of {M} singing alone in a busy snowy square, villagers rushing past without looking, her voice small", "Mira sang for the village. Nobody stopped. Nobody heard."),
   ("I", "{M} sitting alone on a snowy bench, head down, paper songbook in her lap", "She almost gave up."),
   ("V", "{O} kneeling beside {M} holding out a small brass horn-shaped gadget with a keyhole, warm lantern light", "Grandpa Otto brought something. It had a keyhole."),
   ("V", "{M} turning one of her tiny brass keys in the gadget, golden musical notes bursting up into the snowy air", "One of her keys fit."),
   ("V", "villagers stopping and gathering around {M} in the square holding lanterns, faces lit gold, smiling", "And the whole village stopped to listen. One key used. Two to go.")],
  "Episode 4 🎶 One lock found. Where are the other two?", ["#christmasstory", "#shortdrama"], "free"),
 20: ("Tiny Stories", "Ep 5: The Clock Stopped", "The clock stopped. Christmas Eve is in danger.",
  [("V", "close-up of the giant village clock hands frozen, snow on the clock face, ominous quiet", "The village clock stopped. If it doesn't ring, Christmas Eve can't begin."),
   ("V", "{O} and {M} running up a spiral staircase inside a clock tower, brass gears looming, lantern swinging", "Only one clockmaker could fix it. And he needed help."),
   ("V", "{B} squeezing between two huge brass gears, pulling out a stash of pinecones, gears creaking", "The culprit? Bramble's secret snack stash. Jammed in the gears."),
   ("V", "{M} discovering a small brass door inside the clock tower with a keyhole, holding up a brass key", "But behind the gears… a tiny locked door."),
   ("I", "{M}'s hand turning a brass key in a tiny door, light spilling out, door just beginning to open", "The second key fit. The door opened… just a crack.")],
  "Episode 5 🕰️ What's behind the door? Episode 6 tomorrow.", ["#christmasstory", "#shortdrama"], "free"),
 25: ("Tiny Stories", "Ep 6: The Letter With No Name", "A letter… with no address. Just one word.",
  [("V", "close-up of an envelope half-buried in snow with one handwritten word: Please, {M} picking it up", "Behind the little door was a letter. No name. Just one word: 'Please.'"),
   ("V", "{M} and {B} going door to door in a snowy street at dusk, doors closing on them one by one", "They knocked on every door. No one knew it."),
   ("I", "a small dark cottage at the end of the street with one candle in the window", "Every door… but one."),
   ("V", "an old woman opening her door, reading the letter, tears of joy, {M} and {B} on the snowy step", "It was from Mrs. Penn's grandson. He was coming home for Christmas."),
   ("V", "close-up of {M} holding the last tiny brass key, looking up at the clock shop's round green door", "One key left. And Mira knew exactly where it fit.")],
  "Episode 6 ✉️ The last key… tomorrow is the finale.", ["#christmasstory", "#shortdrama", "#wholesome"], "free"),
 30: ("Tiny Stories", "Ep 7 FINALE: The Last Key", "The last key opens… THIS.",
  [("V", "close-up of {M}'s hand turning a tiny brass key in the round green door of a clock shop at night", "The last key. Grandpa Otto's own door."),
   ("V", "the green door swinging open, warm golden light pouring onto the snow, {M} and {B} gasping", "Inside…"),
   ("V", "a cozy workshop filled with handmade paper stars, salt-dough ornaments and a tiny crooked Christmas tree glowing, {O} smiling", "Every craft. Every game. A whole Christmas, made by hand."),
   ("V", "{O} kneeling and hugging {M} while {B} jumps into the tiny tree, ornaments jingling", "'The keys were mine,' said Grandpa. 'I wanted you to find Christmas yourself.'"),
   ("I", "the whole village through the clock shop window, warm and glowing, snow falling, three silhouettes waving", "And next week… a new mystery comes to Hollyhop.")],
  "FINALE 🎄 Grandpa's whole Christmas workshop is in our shop — link in bio.", ["#christmasstory", "#shortdrama", "#wholesome"], "shop"),
}
# Ep 1 was posted on launch day (Dec 5), so the week starts at Ep 2: Ep N+1 moves into Ep N's slot.
for _i in (0, 5, 10, 15, 20, 25):
    V[_i] = _DRAMA_STORIES[_i + 5]
V[30] = ("Tiny Stories", "Hollyhop Mystery Recap: The 7 Keys", "7 keys. 7 days. Did you spot them all? 🗝️",
  [("I", "seven tiny glowing brass keys laid out in a row on a snowy wooden windowsill, warm lantern light", "Seven days. Seven tiny brass keys."),
   ("I", "{M} and {B} looking up at the round green door of a clock shop at night, snow falling", "A star, a mitten, a cake, a song, a clock, a letter… and a door."),
   ("I", "{O} smiling warmly in his clock workshop full of handmade paper stars and ornaments", "Grandpa Otto hid them all, so Mira would find Christmas herself."),
   ("I", "the snowy village at night from above, warm windows, a single new mysterious light glowing in the woods", "But tonight… a new light appeared in the woods.")],
  "Recap 🗝️ Which key was your favourite? New mystery starts tomorrow.", ["#christmasstory", "#shortdrama"], "shop")

# Drama hooks for the other formats (curiosity in the first 1.5 s)
_HOOKS = {
 1: "He thinks nobody is watching… 👀", 6: "Bramble vs. snowman. Who wins? 😳", 11: "Wait for the ending… 🎁",
 16: "He was SO confident… ⛸️", 21: "Who is THAT in the bauble?! 🦊", 26: "Don't. Touch. The bell. 🔔", 31: "This is why we can't wrap gifts 😂",
 2: "Something strange is happening in Hollyhop… ❄️ 19 days", 7: "Why is the pond glowing? ❄️ 18 days",
 12: "Look closely at the shop window… 🕰️ 17 days", 17: "The tree grew overnight?! 🎄 16 days",
 22: "There's a message in the frost… ❄️ 15 days", 27: "Who's on the Christmas train? 🚂 2 weeks", 32: "13 days… and one marshmallow too many ☕",
 3: "Only 1 in 3 people get this right ❄️", 8: "The star that takes 2 minutes ⭐", 13: "Stop throwing old cards away!",
 18: "A pinecone becomes… what? 🦉", 23: "3 ingredients. Lasts 20 years.", 28: "The chain that counts to Christmas ⛓️", 33: "The game that ends every family fight 🎲",
 4: "Only smart families get this 🤔", 9: "10 seconds. Draw him. GO ✏️", 14: "You can only pick ONE 🎄",
 19: "3 things changed. Can you find them? 👀", 24: "Pause NOW and guess ⏸️", 29: "No words allowed 🤫", 34: "Which episode broke your heart? 💔",
}
for _i, _h in _HOOKS.items():
    f, t, _, s, c, tg, cta = V[_i]
    V[_i] = (f, t, _h, s, c, tg, cta)


def expand(p):
    for k, v in CH.items():
        p = p.replace(k, v)
    return f"{p}, {STYLE}"

def build(start=datetime.date(2026, 12, 6)):
    out = []
    for i, (fmt, title, hook, shots, cap, tags, cta) in enumerate(V):
        day = i // 5
        out.append({
            "id": f"A-W1-{i+1:02d}",
            "date": (start + datetime.timedelta(days=day)).isoformat(),
            "slot": i % 5 + 1,
            "format": fmt, "title": title, "hook": hook,
            "shots": [{"type": t, "prompt": expand(p), "negative": NEG, "narration": n} for t, p, n in shots],
            "caption": f"{cap}\n\n{CTA[cta]}",
            "hashtags": TAGS_BASE + tags,
            "cta": cta, "ai_label": True, "made_for_kids": False,
        })
    return out

if __name__ == "__main__":
    vids = build()
    json.dump(vids, open("week1.json", "w"), indent=2, ensure_ascii=False)
    nv = sum(s["type"] == "V" for v in vids for s in v["shots"])
    ni = sum(s["type"] == "I" for v in vids for s in v["shots"])
    with open("week1.md", "w") as f:
        f.write(f"# Hollyhop Village — Week 1 (35 videos)\n\nAI video clips needed: {nv} (≈{nv/7:.0f}/day). Still images: {ni}.\n\n")
        for v in vids:
            f.write(f"## {v['id']} · {v['date']} · slot {v['slot']} · {v['format']}\n**{v['title']}** — hook: *{v['hook']}*\n\n")
            for j, s in enumerate(v["shots"], 1):
                f.write(f"{j}. [{'video' if s['type']=='V' else 'image'}] {s['narration'] or '(no narration — music + sound only)'}\n")
            f.write(f"\nCaption: {v['caption']}\n\nHashtags: {' '.join(v['hashtags'])}\n\n")
    print(len(vids), "videos;", nv, "video clips;", ni, "images")
