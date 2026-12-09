"""Build the PAID "Hollyhop Christmas Family Activity Pack" ($19 / launch $14).
Printable PDF, US Letter + A4 versions in the same run.

Reuses the sampler's look (same fonts/colours/border) so the free and paid
products feel like one brand. Run: python3 build_family_pack.py
-> hollyhop_family_pack_letter.pdf, hollyhop_family_pack_a4.pdf

v3: the art-v2 Kaggle job (pipeline/kaggle/art/gen_art.py) was meant to add
9 more character/scene colouring pages, but the lineart constraint didn't
hold for the SDXL job — all 9 came back full-colour/partially-coloured, not
blank line art. Rather than block on a regeneration, they were relabelled
honestly as bonus full-colour illustrations alongside the 7 original
wall-art prints (captions rewritten from "colour this in" to plain scene
descriptions). Current scope: 2 true colouring pages + 16 bonus
illustrations, up from the v2 claim of 11 + 7.
"""
import os, random, string, subprocess, base64, math

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "..", "art")
RED, GREEN, GOLD, NAVY, CREAM = "#c8102e", "#1f6f50", "#d9a441", "#1d2b4f", "#fff8ee"


def art(name, fallback_svg):
    p = os.path.join(ART, name)
    if os.path.exists(p):
        return f'<img class="art" src="data:image/png;base64,{base64.b64encode(open(p, "rb").read()).decode()}">'
    return fallback_svg


def snowflake(x, y, r, c="#cfe3f5", w=3):
    lines = []
    for k in range(6):
        a = math.pi / 3 * k
        x2, y2 = x + r * math.cos(a), y + r * math.sin(a)
        lines.append(f'<line x1="{x}" y1="{y}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
        for f in (0.45, 0.7):
            bx, by = x + r * f * math.cos(a), y + r * f * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.pi / 4
                lines.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx + r*0.22*math.cos(b):.1f}" y2="{by + r*0.22*math.sin(b):.1f}" stroke="{c}" stroke-width="{w*0.8}" stroke-linecap="round"/>')
    return "".join(lines)


def village_svg(seed=4, n_flakes=28):
    random.seed(seed)
    flakes = "".join(snowflake(random.randint(20, 580), random.randint(20, 260), random.randint(6, 14), "#ffffff", 2) for _ in range(n_flakes))
    houses = ""
    for i, (x, w, h) in enumerate([(30, 90, 90), (130, 110, 120), (250, 80, 80), (340, 120, 140), (470, 100, 100)]):
        base = 420
        houses += (f'<rect x="{x}" y="{base-h}" width="{w}" height="{h}" fill="#2c3d6b"/>'
                   f'<polygon points="{x-8},{base-h} {x+w/2},{base-h-50} {x+w+8},{base-h}" fill="#f4f7fb"/>'
                   f'<rect x="{x+w/2-12}" y="{base-h+25}" width="24" height="26" fill="{GOLD}"/>'
                   f'<rect x="{x+w/2-9}" y="{base-34}" width="18" height="34" fill="{GREEN if i%2 else RED}"/>')
    tree = (f'<polygon points="300,140 250,250 350,250" fill="{GREEN}"/><polygon points="300,190 235,310 365,310" fill="{GREEN}"/>'
            f'<rect x="292" y="310" width="16" height="22" fill="#6b4226"/>'
            f'<polygon points="300,118 306,134 323,134 309,144 314,160 300,150 286,160 291,144 277,134 294,134" fill="{GOLD}"/>')
    return (f'<svg viewBox="0 0 600 460" class="hero"><rect width="600" height="460" fill="{NAVY}"/>{flakes}'
            f'<ellipse cx="300" cy="460" rx="420" ry="70" fill="#f4f7fb"/>{houses}{tree}'
            f'<rect y="420" width="600" height="40" fill="#f4f7fb"/></svg>')


def page(inner, cls=""):
    return f'<section class="page {cls}">{inner}<footer>Hollyhop Village · Christmas Family Activity Pack · for personal use, do not resell or redistribute</footer></section>'


# ---------------------------------------------------------------- cover ----
def cover():
    return page(f'''<div class="center">{art("cover.png", village_svg())}
    <h1>Hollyhop Village</h1><h2>Christmas Family Activity Pack</h2>
    <p class="lead">50+ pages of crafts, games and puzzles with Mira, Bramble &amp; Grandpa Otto ❄</p></div>''', "cover")


def contents_page():
    sections = ["Colouring pages (2)", "Christmas Bingo — 12 cards + caller card", "Charades — 40 cards",
                "Would-You-Rather — 30 cards", "Spot-the-Difference (3)", "Mazes (3)", "Word search (2) + crossword",
                "Craft templates: snowflake, woven star, pinecone owls, salt-dough recipe",
                "24 printable gift tags", "Letter to Santa + Nice List certificate",
                "Christmas Eve box checklist + family traditions planner",
                "Bonus illustrations (16) — full-colour Hollyhop Village art, frame them or hang them on the fridge"]
    li = "".join(f"<li>{s}</li>" for s in sections)
    return page(f'<h2 class="title">What’s inside</h2><ul class="toc">{li}</ul>'
                f'<p class="tip">Print once, use every year — or hand pages out separately for different ages.</p>')


# ------------------------------------------------------------- colouring ---
def colouring_page(title, img, note):
    return page(f'<h2 class="title">{title}</h2>{art(img, "")}<p class="tip">{note}</p>', "colour")


# ------------------------------------------------------------- wall art ----
def wallart_page(title, img, note):
    return page(f'<h2 class="title">{title}</h2>{art(img, "")}<p class="tip">{note}</p>', "colour")


def wallart_pages():
    title = page(f'<h2 class="title">Bonus Illustrations</h2>'
                 f'<p class="lead">Full-colour Hollyhop Village art — frame them, pop them in a card, or hang them on the fridge.</p>')
    prints = [
        ("A Hollyhop Evening", "wallart_village_night.png", "The village at blue hour, snow falling."),
        ("Grandpa Otto's Workshop", "wallart_workshop.png", "Where every clock in the village gets fixed."),
        ("Lighting the Tree", "wallart_treelighting.png", "Mira and Bramble watch the big tree come alive."),
        ("Over the Rooftops", "wallart_sleigh_flight.png", "Somewhere out there, a sleigh is flying."),
        ("A Window at Night", "wallart_window.png", "One candle, one window, all the quiet of Christmas Eve."),
        ("Christmas Morning", "wallart_breakfast.png", "Cocoa, a frosted window, and the whole day ahead."),
        ("Caroling at the Door", "wallart_trio_carol.png", "Mira, Bramble and Grandpa Otto, out singing in the snow."),
        ("Mira Builds a Snowman", "line_mira_snowman.png", "The last snowball, patted into place."),
        ("Mira Goes Sledding", "line_mira_sled.png", "Whoosh — down the hill she goes, scarf flying."),
        ("Bramble's Nap", "line_bramble_nap.png", "Fast asleep in front of the fire."),
        ("Bramble Chases a Snowflake", "line_bramble_chase.png", "One snowflake, infinite chase."),
        ("Grandpa Otto's Workshop (Interior)", "line_otto_workshop.png", "So many gears and clocks in one room."),
        ("Grandpa Otto Bakes Gingerbread", "line_otto_baking.png", "Fresh out of the oven, cooling on the tray."),
        ("The Village Square", "line_village_square.png", "The big tree lights up every night at six o'clock."),
        ("The Christmas Market", "line_market.png", "Garlands, lanterns, and the smell of cinnamon."),
        ("Santa's Sleigh", "line_sleigh.png", "Somewhere out there, tonight, it's flying."),
    ]
    return [title] + [wallart_page(t, img, n) for t, img, n in prints]


# ----------------------------------------------------------------- bingo ---
BINGO_WORDS = ["Santa", "Reindeer", "Snowman", "Stocking", "Candy Cane", "Wreath", "Star", "Mittens", "Cookie",
               "Sleigh", "Bell", "Present", "Elf", "Hot Cocoa", "Fireplace", "Carol", "Snowflake", "Pine Tree",
               "Ornament", "Gingerbread", "Lantern", "Mistletoe", "Icicle", "Angel", "Chimney"]


def bingo_card(seed):
    random.seed(seed)
    words = random.sample(BINGO_WORDS, 24)
    words.insert(12, "FREE SPACE")
    cells = "".join(f'<div class="bcell{" free" if w=="FREE SPACE" else ""}">{w}</div>' for w in words)
    return f'<div class="bingo"><div class="bhead">Hollyhop Christmas Bingo</div><div class="bgrid">{cells}</div></div>'


def bingo_pages():
    cards = [bingo_card(s) for s in range(12)]
    pages = []
    for i in range(0, 12, 2):
        pages.append(page(f'<div class="bpair">{cards[i]}{cards[i+1]}</div>'))
    caller = "".join(f'<div class="caller">{w}</div>' for w in BINGO_WORDS)
    pages.append(page(f'<h2 class="title">Caller Card — read these out in any order</h2><div class="callergrid">{caller}</div>'
                       f'<p class="tip">Mark your card as each word is called. First to fill a row, column or the whole card calls "Hollyhop!"</p>'))
    return pages


# -------------------------------------------------------------- charades ---
CHARADES = (["Building a snowman", "Wrapping a present (badly)", "A reindeer eating", "Decorating the tree",
             "Santa checking his list", "Shivering in the cold", "Opening a present you don't like",
             "A penguin sliding on ice", "Lighting a fireplace", "Hanging a stocking", "Caroling off-key",
             "An elf wrapping gifts fast", "Drinking hot cocoa that's too hot", "A snowball fight",
             "Putting a star on the tree", "Tiptoeing to the cookies Santa left", "Ice skating for the first time",
             "A grumpy cat knocking an ornament down", "Pulling a cracker/pulling crackers", "Making a snow angel",
             "Getting coal in your stocking", "A chimney that's too narrow", "Untangling Christmas lights",
             "A dog stealing the turkey", "Falling asleep waiting for Santa", "Riding in a sleigh",
             "A very itchy Christmas sweater", "Blowing out candles on a yule log", "Catching snowflakes on your tongue",
             "Shaking a present to guess what's inside"] +
            ["Rudolph's nose lighting up", "Mrs. Claus baking cookies", "A toy soldier marching",
             "Gift-wrapping with too much tape", "A cold nose and red cheeks", "Hammering together a dollhouse",
             "Tiptoeing past a sleeping grandparent", "Hanging mistletoe and waiting", "A very full Christmas stomach",
             "Carrying too many presents at once"])


def card_grid(items, cls, per_page):
    pages = []
    for i in range(0, len(items), per_page):
        chunk = items[i:i + per_page]
        cards = "".join(f'<div class="card {cls}"><span class="cardnum">{i+j+1}</span>{c}</div>' for j, c in enumerate(chunk))
        pages.append(page(f'<div class="cardgrid">{cards}</div>'))
    return pages


def charades_pages():
    title = page(f'<h2 class="title">Charades — 40 cards</h2><p class="lead">Cut the cards apart. Act it out, no talking — everyone else guesses!</p>'
                 f'<p class="tip">Kids pile vs. adults pile works well for mixed ages.</p>')
    return [title] + card_grid(CHARADES, "charade", 8)


# -------------------------------------------------------- would-you-rather-
WYR = (["Get socks every year or one ugly sweater every year?", "Live somewhere it snows all winter or never snows at all?",
        "Eat only gingerbread for a week or only candy canes for a week?", "Open one big present now or five small ones on Christmas Day?",
        "Be Santa's head elf or one of the reindeer?", "Have a snowball fight every day or build a snowman every day?",
        "Sing carols perfectly but quietly or badly but loudly?", "Get a present that talks or a present that flies?",
        "Spend Christmas on a beach or in a snowy cabin?", "Never eat chocolate again or never drink hot cocoa again?",
        "Have Christmas lights that never need untangling or a tree that never drops needles?",
        "Meet Santa or meet Rudolph?", "Have unlimited hot cocoa or unlimited candy canes, for life?",
        "Decorate the whole house alone or with the whole family (but it takes all day)?",
        "Get a present you asked for or a surprise present?", "Have snow every Christmas or a white Christmas just once more?",
        "Wear a Christmas sweater all December or a Santa hat all December?", "Bake cookies with Mrs. Claus or build toys with the elves?",
        "Travel by sleigh or by reindeer-powered sled?", "Find out what's in your present early or wait and be surprised?",
        "Have it snow indoors for one day or be warm outdoors all winter?", "Get a lump of coal as a joke gift or socks as a joke gift?",
        "Watch a Christmas movie marathon or go ice skating all day?", "Have an advent calendar with chocolate or one with tiny toys?",
        "Write your own letter to Santa or have someone write it for you?", "Spend Christmas morning opening gifts fast or slowly, one at a time?",
        "Have a pet reindeer or a pet penguin?", "Make a gingerbread house that's perfect or one that's a fun disaster?",
        "Have Christmas dinner be all dessert or all your favourite savoury food?", "Get to pick the family movie every year or the family game every year?"])


def wyr_pages():
    title = page(f'<h2 class="title">Would You Rather? — 30 cards</h2><p class="lead">Cut apart, pick a card, answer out loud — then ask why!</p>')
    return [title] + card_grid(WYR, "wyr", 6)


# -------------------------------------------------------- spot-the-diff ----
def scene(seed, diffs):
    random.seed(seed)
    flakes = [(random.randint(20, 580), random.randint(20, 150), random.randint(5, 11)) for _ in range(16)]
    flake_svg = "".join(snowflake(x, y, r, "#dce8f7", 2) for x, y, r in flakes)
    houses = ""
    for x, w, h, roof in [(20, 70, 60, RED), (480, 85, 70, GREEN), (560, 60, 50, RED)]:
        base = 260
        houses += (f'<rect x="{x}" y="{base-h}" width="{w}" height="{h}" fill="#2c3d6b"/>'
                   f'<polygon points="{x-6},{base-h} {x+w/2},{base-h-28} {x+w+6},{base-h}" fill="#f4f7fb"/>'
                   f'<rect x="{x+w/2-8}" y="{base-h+14}" width="16" height="18" fill="{GOLD}"/>'
                   f'<rect x="{x+w/2-5}" y="{base-20}" width="10" height="20" fill="{roof}"/>')
    extra = ""
    for kind, x, y in diffs:
        if kind == "star":
            extra += f'<polygon points="{x},{y-14} {x+4},{y-4} {x+14},{y-4} {x+6},{y+3} {x+9},{y+13} {x},{y+6} {x-9},{y+13} {x-6},{y+3} {x-14},{y-4} {x-4},{y-4}" fill="{GOLD}"/>'
        elif kind == "bird":
            extra += f'<path d="M{x-10},{y} Q{x},{y-8} {x+10},{y} Q{x},{y-4} {x-10},{y}" fill="{NAVY}"/>'
        elif kind == "present":
            extra += f'<rect x="{x-9}" y="{y-9}" width="18" height="18" fill="{RED}"/><rect x="{x-9}" y="{y-2}" width="18" height="4" fill="{GOLD}"/>'
        elif kind == "candycane":
            extra += f'<path d="M{x},{y+14} v-10 a6 6 0 1 1 12 0" stroke="{RED}" stroke-width="4" fill="none"/>'
    return (f'<svg viewBox="0 0 600 300" class="scene">'
            f'<defs><linearGradient id="sky{seed}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#2c3d6b"/><stop offset="100%" stop-color="{CREAM}"/></linearGradient></defs>'
            f'<rect width="600" height="300" fill="url(#sky{seed})"/>{flake_svg}{houses}'
            f'<rect y="260" width="600" height="40" fill="#eef2f7"/>'
            f'<polygon points="80,260 55,180 105,180" fill="{GREEN}"/><polygon points="80,220 45,150 115,150" fill="{GREEN}"/>'
            f'<polygon points="260,260 230,160 290,160" fill="{GREEN}"/><polygon points="260,210 220,130 300,130" fill="{GREEN}"/>'
            f'<polygon points="460,260 430,170 490,170" fill="{GREEN}"/>'
            f'<circle cx="150" cy="235" r="22" fill="#fff" stroke="#ccc"/><circle cx="150" cy="200" r="15" fill="#fff" stroke="#ccc"/>'
            f'{extra}</svg>')


def diff_page(n, seed, diffs_a, diffs_b):
    return page(f'<h2 class="title">Spot the Difference #{n}</h2>'
                f'<p class="lead small">Find {len(diffs_a)} differences between the two village scenes.</p>'
                f'{scene(seed, diffs_a)}<div style="height:10px"></div>{scene(seed, diffs_b)}')


def diff_pages():
    return [
        diff_page(1, 10, [("star", 300, 90), ("present", 150, 235)], [("star", 300, 90), ("present", 150, 235), ("bird", 400, 70)]),
        diff_page(2, 11, [("present", 460, 235), ("candycane", 540, 240)], [("present", 460, 235), ("candycane", 540, 240), ("star", 260, 95)]),
        diff_page(3, 12, [("bird", 200, 60), ("bird", 500, 90)], [("bird", 200, 60), ("bird", 500, 90), ("present", 80, 235)]),
    ]


# ---------------------------------------------------------------- mazes ----
def maze_svg(seed, w=12, h=8, cell=34):
    random.seed(seed)
    W, H = w, h
    walls_v = [[True] * (W + 1) for _ in range(H)]
    walls_h = [[True] * W for _ in range(H + 1)]
    visited = [[False] * W for _ in range(H)]

    def carve(cx, cy):
        visited[cy][cx] = True
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < W and 0 <= ny < H and not visited[ny][nx]:
                if dx == 1: walls_v[cy][cx + 1] = False
                elif dx == -1: walls_v[cy][cx] = False
                elif dy == 1: walls_h[cy + 1][cx] = False
                elif dy == -1: walls_h[cy][cx] = False
                carve(nx, ny)

    carve(0, 0)
    lines = []
    ox, oy = 10, 10
    for y in range(H + 1):
        for x in range(W):
            if walls_h[y][x]:
                lines.append(f'<line x1="{ox+x*cell}" y1="{oy+y*cell}" x2="{ox+(x+1)*cell}" y2="{oy+y*cell}" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>')
    for y in range(H):
        for x in range(W + 1):
            if walls_v[y][x]:
                lines.append(f'<line x1="{ox+x*cell}" y1="{oy+y*cell}" x2="{ox+x*cell}" y2="{oy+(y+1)*cell}" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>')
    vw, vh = ox * 2 + W * cell, oy * 2 + H * cell
    start = f'<circle cx="{ox+cell/2}" cy="{oy+cell/2}" r="10" fill="{RED}"/>'
    end = f'<polygon points="{ox+(W-0.5)*cell-10},{oy+(H-0.5)*cell} {ox+(W-0.5)*cell+10},{oy+(H-0.5)*cell-10} {ox+(W-0.5)*cell+10},{oy+(H-0.5)*cell+10}" fill="{GREEN}"/>'
    return f'<svg viewBox="0 0 {vw} {vh}" class="maze">{"".join(lines)}{start}{end}</svg>'


def maze_pages():
    titles = ["Help Bramble find the way home", "Guide Otto’s sleigh to the village square", "Lead Mira to the Christmas tree"]
    return [page(f'<h2 class="title">Maze: {t}</h2>{maze_svg(20+i, w=11-i, h=7)}<p class="tip">Start at the red dot, end at the green flag.</p>')
            for i, t in enumerate(titles)]


# ----------------------------------------------------------- word search --
def wordsearch_page(title, words, seed):
    n = 12; g = [[""] * n for _ in range(n)]; random.seed(seed)
    dirs = [(0, 1), (1, 0), (1, 1)]
    for w in words:
        for _ in range(500):
            dr, dc = random.choice(dirs); r, c = random.randrange(n), random.randrange(n)
            if r + dr * (len(w) - 1) >= n or c + dc * (len(w) - 1) >= n: continue
            if all(g[r + dr * k][c + dc * k] in ("", w[k]) for k in range(len(w))):
                for k in range(len(w)): g[r + dr * k][c + dc * k] = w[k]
                break
    cells = "".join(f'<div class="cell">{ch or random.choice(string.ascii_uppercase)}</div>' for row in g for ch in row)
    return page(f'<h2 class="title">{title}</h2><div class="grid">{cells}</div><p class="wordlist">{" · ".join(words)}</p>')


# ------------------------------------------------------------- crossword --
CROSS_WORDS = [("SANTA", "Jolly gift-giver in a red suit"), ("SLEIGH", "Santa's ride"), ("ELF", "Santa's little helper"),
               ("CAROL", "A Christmas song"), ("WREATH", "Round hanging decoration"), ("STOCKING", "Hung by the chimney"),
               ("MISTLETOE", "Kiss under this plant"), ("EGGNOG", "Creamy holiday drink")]


def crossword_page():
    # Simple non-overlapping numbered list style crossword (clues + blank grid-style answer boxes), reliably printable
    rows = ""
    for i, (w, clue) in enumerate(CROSS_WORDS, 1):
        boxes = "".join('<div class="xbox"></div>' for _ in w)
        rows += f'<div class="xrow"><span class="xnum">{i}.</span><span class="xclue">{clue}</span><div class="xboxes">{boxes}</div></div>'
    return page(f'<h2 class="title">Christmas Crossword</h2><p class="lead small">Read the clue, write the answer one letter per box.</p>'
                f'<div class="xlist">{rows}</div>'
                f'<p class="answers">Answers: {" · ".join(w for w, _ in CROSS_WORDS)}</p>')


# ------------------------------------------------------------- craft/misc-
def snowflake_craft_page():
    steps = ["Start with a square of thin paper.", "Fold it in half corner to corner (a triangle).",
             "Fold in half again (a smaller triangle).", "Fold into thirds, like a fan, and trim the bottom straight.",
             "Cut small shapes along both edges. Never cut all the way across!", "Unfold slowly. Every snowflake is different."]
    li = "".join(f"<li>{s}</li>" for s in steps)
    sq = '<svg viewBox="0 0 300 300" class="cutsq"><rect x="10" y="10" width="280" height="280" fill="none" stroke="#999" stroke-dasharray="8 6" stroke-width="2"/><text x="150" y="158" text-anchor="middle" font-size="16" fill="#999">cut out this square</text></svg>'
    return page(f'<h2 class="title">Otto’s 3-Fold Paper Snowflake</h2><ol class="steps">{li}</ol>'
                f'<div class="row">{sq}{sq}</div><p class="tip">Tip from Grandpa Otto: baking paper or printer paper both work. Tape them to the window!</p>')


def strips_page(title, labels, colors, note):
    strips = "".join(f'<div class="strip" style="background:{colors[i % len(colors)]}">{l}</div>' for i, l in enumerate(labels))
    return page(f'<h2 class="title">{title}</h2><p class="lead small">{note}</p><div class="strips">{strips}</div>')


def owl_eyes_page():
    def ring(x, y):
        return (f'<circle cx="{x}" cy="{y}" r="34" fill="#f4e7c9" stroke="{NAVY}" stroke-width="3"/>'
                f'<circle cx="{x}" cy="{y}" r="12" fill="{NAVY}"/>')
    circles = "".join(ring(85 + (i % 4) * 150, 85 + (i // 4) * 150) for i in range(8))
    return page(f'<h2 class="title">Pinecone Owl Eyes Template</h2>'
                f'<p class="lead small">Cut out these eye circles and glue two onto a pinecone with felt or paper wings. Add a small triangle beak!</p>'
                f'<svg viewBox="0 0 680 320" class="owlgrid">{circles}</svg>')


def recipe_card_page():
    return page(f'''<h2 class="title">Grandpa Otto’s Salt-Dough Ornament Recipe</h2>
    <div class="recipe"><b>You need:</b> 1 cup flour · 1/2 cup salt · 1/2 cup warm water<br><br>
    <b>Steps:</b><ol class="steps">
    <li>Mix flour and salt. Slowly add water, kneading until smooth (add a little more flour if sticky).</li>
    <li>Roll out to 1/4 inch thick. Cut shapes with cookie cutters.</li>
    <li>Poke a small hole near the top with a straw for hanging later.</li>
    <li>Bake at 200°F (95°C) for 2–3 hours until hard, or air-dry for 2–3 days.</li>
    <li>Once fully cool and hard, paint and seal with clear varnish. Thread ribbon through the hole.</li>
    </ol><p class="tip">Grown-up help needed for the oven step!</p></div>''')


def tags_pages():
    msgs = ["To:<br>From:"] * 4 + ["Merry Christmas!"] * 4 + ["Made with love"] * 4 + \
           ["Do not open until Christmas!"] * 4 + ["Happy Holidays from Hollyhop"] * 4 + ["Ho Ho Ho!"] * 4
    pages_out = []
    for p_i in range(0, 24, 6):
        tags = ""
        for i, m in enumerate(msgs[p_i:p_i + 6]):
            c = [RED, GREEN, GOLD][i % 3]
            tags += (f'<div class="tag" style="border-color:{c}"><svg viewBox="0 0 60 60" class="tagflake">{snowflake(30, 30, 24, c, 3)}</svg>'
                     f'<div class="hole"></div><p>{m}</p></div>')
        pages_out.append(page(f'<h2 class="title">Printable Gift Tags</h2><div class="tags">{tags}</div><p class="tip">Punch the circle and thread with ribbon.</p>'))
    return pages_out


def santa_letter_page():
    return page(f'''<h2 class="title">Dear Santa…</h2>
    <div class="letterpaper"><p>Dear Santa,</p><p>My name is ____________________ and I am ______ years old.</p>
    <p>This year I have been (circle one): <b>Nice · Very Nice · Working On It</b></p>
    <p>For Christmas I would really like: ____________________________________</p>
    <p>____________________________________________________________</p>
    <p>I will leave you: ___________________ (cookies?) and _______________ for the reindeer.</p>
    <p>Love,<br>____________________</p></div>''')


def nice_list_page():
    return page(f'''<div class="center"><h2 class="title">Official Nice List Certificate</h2>
    <div class="cert"><p class="lead">This certifies that</p><p class="certname">&nbsp;</p>
    <p class="lead">has been officially added to the<br><b>Hollyhop Village Nice List</b><br>for {str(2026)}</p>
    <p class="lead small">Signed, Grandpa Otto ❄</p></div></div>''')


def checklist_page():
    items = ["Set out cookies &amp; milk (or carrots for the reindeer!)", "Put on cosy pyjamas", "Read one Christmas story together",
             "Turn on the tree lights one last time", "Hang the last stocking", "Leave a note for Santa",
             "Take a family photo by the tree", "Lights out — Santa's on his way!"]
    li = "".join(f'<li><span class="box"></span>{i}</li>' for i in items)
    return page(f'<h2 class="title">Christmas Eve Box Checklist</h2><ul class="checklist">{li}</ul>')


def planner_page():
    rows = ["Our favourite Christmas tradition is…", "A new tradition we want to try this year…",
            "This year's family Christmas movie pick…", "Best Christmas memory from last year…",
            "What we're most looking forward to this year…"]
    li = "".join(f'<div class="plannerline"><b>{r}</b><div class="fill"></div></div>' for r in rows)
    return page(f'<h2 class="title">Family Traditions Planner</h2>{li}')


def thanks_page():
    return page(f'''<div class="center"><h2 class="title">Thank you for printing with Hollyhop Village!</h2>
    <p class="lead">Follow <b>@hollyhopvillage</b> on TikTok, Instagram, YouTube &amp; Facebook for more of Mira, Bramble &amp; Grandpa Otto.</p>
    <p class="lead small">Questions or a broken file? Message us — we'll sort it out.</p></div>''')


CSS = f"""
@page {{ size: SIZE; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: 'DejaVu Sans', sans-serif; color: {NAVY}; }}
.page {{ width: 100%; height: 100vh; padding: 0.55in 0.55in 0.45in; position: relative; page-break-after: always; background: {CREAM};
        border: 10px solid {RED}; outline: 4px solid {GREEN}; outline-offset: -18px; overflow: hidden; }}
footer {{ position: absolute; bottom: 0.22in; left: 0; right: 0; text-align: center; font-size: 8pt; color: #8a8f9c; }}
h1 {{ font-family: 'DejaVu Serif', serif; font-size: 36pt; margin: 14px 0 0; color: {RED}; }}
h2 {{ font-family: 'DejaVu Serif', serif; color: {GREEN}; }}
.cover h2 {{ font-size: 20pt; margin: 6px 0; }}
.title {{ font-size: 20pt; text-align: center; margin: 0 0 10px; }}
.center {{ text-align: center; }}
.hero, .art {{ width: 100%; max-height: 4.8in; object-fit: cover; border-radius: 14px; }}
.lead {{ font-size: 12.5pt; }} .small {{ font-size: 10pt; }}
.toc {{ font-size: 13pt; line-height: 1.9; max-width: 6in; margin: 0 auto; }}
.steps {{ font-size: 11.5pt; line-height: 1.5; }}
.row {{ display: flex; gap: 0.3in; justify-content: center; }} .cutsq {{ width: 2.6in; }}
.tip {{ text-align: center; font-style: italic; color: {GREEN}; }}
.strips {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px 16px; margin-top: 10px; }}
.strip {{ height: 0.55in; border: 2px dashed #ffffffaa; color: #fff; font-weight: bold; font-size: 13pt; display: flex; align-items: center; justify-content: center; border-radius: 4px; }}
.grid {{ display: grid; grid-template-columns: repeat(12, 1fr); width: 5.8in; margin: 10px auto; border: 3px solid {GREEN}; }}
.cell {{ aspect-ratio: 1; display: flex; align-items: center; justify-content: center; font: bold 14pt 'DejaVu Sans Mono', monospace; border: 1px solid #e3d9c6; background: #fff; }}
.wordlist {{ text-align: center; font-size: 11.5pt; font-weight: bold; color: {RED}; margin-top: 10px; }}
.tags {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.2in; }}
.tag {{ position: relative; height: 1.9in; border: 4px dashed; border-radius: 16px; background: #fff; text-align: center; padding-top: 0.2in; }}
.tagflake {{ width: 0.7in; }} .tag p {{ font-size: 12pt; font-weight: bold; margin: 6px; }}
.hole {{ position: absolute; top: 10px; left: 10px; width: 14px; height: 14px; border: 2px solid #aaa; border-radius: 50%; }}
.colour .art {{ max-height: 7.3in; object-fit: contain; background: #fff; border: 3px solid {GREEN}; }}
.bpair {{ display: flex; flex-direction: column; gap: 0.25in; height: 100%; justify-content: center; }}
.bingo {{ border: 3px solid {GREEN}; border-radius: 10px; padding: 8px; background: #fff; }}
.bhead {{ text-align: center; font-weight: bold; color: {RED}; font-size: 13pt; margin-bottom: 4px; }}
.bgrid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 3px; }}
.bcell {{ border: 1px solid {NAVY}; font-size: 7.5pt; text-align: center; display: flex; align-items: center; justify-content: center; height: 0.5in; padding: 2px; }}
.bcell.free {{ background: {GOLD}; font-weight: bold; }}
.callergrid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; font-size: 11pt; }}
.caller {{ background: #fff; border: 1px solid {GREEN}; border-radius: 6px; padding: 6px; text-align: center; }}
.cardgrid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.2in; height: 100%; }}
.card {{ border: 3px dashed {NAVY}; border-radius: 12px; background: #fff; display: flex; align-items: center; justify-content: center; text-align: center; font-size: 11.5pt; padding: 10px; position: relative; }}
.card.wyr {{ font-size: 10.5pt; }}
.cardnum {{ position: absolute; top: 6px; left: 8px; font-size: 9pt; color: #999; }}
.scene {{ width: 100%; max-height: 2.6in; border: 2px solid {GREEN}; border-radius: 8px; background: #fff; }}
.maze {{ width: 100%; max-height: 6.5in; }}
.xlist {{ font-size: 10.5pt; }} .xrow {{ display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }}
.xnum {{ font-weight: bold; width: 18px; }} .xclue {{ flex: 1; }}
.xboxes {{ display: flex; gap: 2px; }} .xbox {{ width: 0.22in; height: 0.22in; border: 1px solid {NAVY}; }}
.answers {{ position: absolute; bottom: 0.5in; left: 0.55in; right: 0.55in; transform: rotate(180deg); font-size: 8pt; color: #777; text-align: center; }}
.owlgrid {{ width: 100%; max-height: 4in; margin-top: 0.3in; }}
.recipe {{ font-size: 12pt; line-height: 1.6; }}
.letterpaper {{ font-size: 13pt; line-height: 2; border: 2px dashed {GOLD}; border-radius: 10px; padding: 0.3in; background: #fff; }}
.cert {{ border: 6px double {GOLD}; border-radius: 10px; padding: 0.5in; background: #fff; }}
.certname {{ font-family: 'DejaVu Serif', serif; font-size: 22pt; margin: 0.3in 0; border-bottom: 2px solid {NAVY}; display: inline-block; min-width: 4in; padding-bottom: 6px; }}
.checklist {{ list-style: none; padding: 0; font-size: 13pt; line-height: 2.2; }}
.checklist .box {{ display: inline-block; width: 18px; height: 18px; border: 2px solid {NAVY}; margin-right: 10px; vertical-align: middle; }}
.plannerline {{ margin-bottom: 0.3in; font-size: 12.5pt; }} .fill {{ border-bottom: 1.5px solid {NAVY}; height: 0.5in; margin-top: 6px; }}
"""


def build(size, out):
    pages = [cover(), contents_page(),
             colouring_page("Colour Mira", "line_mira.png", "Mira’s scarf is red with a white stripe. What colour will you make her coat?"),
             colouring_page("Colour Bramble", "line_bramble.png", "Bramble’s hat is blue with a pom-pom. Don’t forget his little bell!"),
             *bingo_pages(), *charades_pages(), *wyr_pages(), *diff_pages(), *maze_pages(),
             wordsearch_page("Word Search: Around the Village", ["SNOW", "STAR", "GIFT", "TREE", "BELL", "COCOA", "MITTEN", "SLEIGH", "COOKIE", "LANTERN"], 7),
             wordsearch_page("Word Search: Christmas Morning", ["SANTA", "STOCKING", "WREATH", "CANDLE", "ANGEL", "CAROL", "ELF", "RIBBON", "CHIMNEY", "PRESENT"], 9),
             crossword_page(), snowflake_craft_page(),
             strips_page("Woven Paper Star Strips", [""] * 8, [GOLD, RED], "Cut along the lines. Weave the strips over-under to form a star, then glue the ends."),
             strips_page("14-Day Advent Chain", [f"{d} days to go!" if d > 1 else "Christmas Eve!" for d in range(14, 0, -1)], [RED, GREEN], "Cut along the lines. Loop each strip through the last one and glue or tape the ends."),
             owl_eyes_page(), recipe_card_page(), *tags_pages(),
             santa_letter_page(), nice_list_page(), checklist_page(), planner_page(),
             *wallart_pages(), thanks_page()]
    html = f"<html><head><meta charset='utf-8'><style>{CSS.replace('SIZE', size)}</style></head><body>{''.join(pages)}</body></html>"
    hp = os.path.join(HERE, f"_{size.split()[0]}.html"); open(hp, "w").write(html)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", f"file://{hp}"], check=True, capture_output=True)
    print("wrote", out, "-", len(pages), "pages")


if __name__ == "__main__":
    build("letter", os.path.join(HERE, "hollyhop_family_pack_letter.pdf"))
    build("A4", os.path.join(HERE, "hollyhop_family_pack_a4.pdf"))
