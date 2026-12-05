"""Build the FREE "Hollyhop Family Christmas Mini Pack" (printable PDF, US Letter + A4).

Pages that need character art (cover art, 2 colouring pages, spot-the-difference) have an
<img> slot that is filled from products/art/*.png when those images exist (made on Kaggle);
until then a vector placeholder is used, so the pack is printable today.

Run: python build_sampler.py  -> hollyhop_mini_pack_letter.pdf, hollyhop_mini_pack_a4.pdf
"""
import os, random, string, subprocess, base64

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "..", "art")
RED, GREEN, GOLD, NAVY, CREAM = "#c8102e", "#1f6f50", "#d9a441", "#1d2b4f", "#fff8ee"


def art(name, fallback_svg):
    p = os.path.join(ART, name)
    if os.path.exists(p):
        return f'<img class="art" src="data:image/png;base64,{base64.b64encode(open(p, "rb").read()).decode()}">'
    return fallback_svg


def snowflake(x, y, r, c="#cfe3f5", w=3):
    import math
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


def village_svg():
    random.seed(4)
    flakes = "".join(snowflake(random.randint(20, 580), random.randint(20, 260), random.randint(6, 14), "#ffffff", 2) for _ in range(28))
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
    return f'<section class="page {cls}">{inner}<footer>Hollyhop Village · Free Family Christmas Mini Pack · for personal use</footer></section>'


def cover():
    return page(f'''<div class="center">{art("cover.png", village_svg())}
    <h1>Hollyhop Village</h1><h2>Family Christmas Mini Pack</h2>
    <p class="lead">Crafts, games and riddles from Mira, Bramble and Grandpa Otto ❄</p></div>''', "cover")


def snowflake_page():
    steps = ["Start with a square of thin paper.", "Fold it in half corner to corner (a triangle).",
             "Fold in half again (a smaller triangle).", "Fold into thirds, like a fan, and trim the bottom straight.",
             "Cut small shapes along both edges. Never cut all the way across!", "Unfold slowly. Every snowflake is different."]
    li = "".join(f"<li>{s}</li>" for s in steps)
    sq = '<svg viewBox="0 0 300 300" class="cutsq"><rect x="10" y="10" width="280" height="280" fill="none" stroke="#999" stroke-dasharray="8 6" stroke-width="2"/><text x="150" y="158" text-anchor="middle" font-size="16" fill="#999">cut out this square</text></svg>'
    return page(f'<h2 class="title">Otto’s 3-Fold Paper Snowflake</h2><ol class="steps">{li}</ol>'
                f'<div class="row">{sq}{sq}</div><p class="tip">Tip from Grandpa Otto: baking paper or printer paper both work. Tape them to the window!</p>')


def strips_page(title, labels, colors):
    strips = "".join(f'<div class="strip" style="background:{colors[i % len(colors)]}">{l}</div>' for i, l in enumerate(labels))
    return page(f'<h2 class="title">{title}</h2><p class="lead small">Cut along the lines. Loop each strip through the last one and glue or tape the ends.</p><div class="strips">{strips}</div>')


def riddles_page():
    rs = [("I hang by the fire, I’m empty at night, but full in the morning. What am I?", "A stocking"),
          ("I have a trunk but no wheels, and I’m dressed up once a year. What am I?", "A Christmas tree"),
          ("What falls in winter but never gets hurt?", "Snow"),
          ("I’m tall when I’m young and short when I’m old, and I glow on the table. What am I?", "A candle"),
          ("What has keys but can’t open a single door — and plays carols?", "A piano"),
          ("What do you call a snowman in July?", "A puddle!")]
    items = "".join(f'<div class="riddle"><span class="num">{i}</span>{q}</div>' for i, (q, _) in enumerate(rs, 1))
    ans = " · ".join(f"{i}. {a}" for i, (_, a) in enumerate(rs, 1))
    return page(f'<h2 class="title">Bramble’s Christmas Riddles</h2><div class="riddles">{items}</div><p class="answers">Answers: {ans}</p>')


def wordsearch_page():
    words = ["SNOW", "STAR", "GIFT", "TREE", "BELL", "COCOA", "MITTEN", "SLEIGH", "COOKIE", "LANTERN"]
    n = 12; g = [[""] * n for _ in range(n)]; random.seed(7)
    dirs = [(0, 1), (1, 0), (1, 1)]
    for w in words:
        for _ in range(500):
            dr, dc = random.choice(dirs); r, c = random.randrange(n), random.randrange(n)
            if r + dr * (len(w) - 1) >= n or c + dc * (len(w) - 1) >= n: continue
            if all(g[r + dr * k][c + dc * k] in ("", w[k]) for k in range(len(w))):
                for k in range(len(w)): g[r + dr * k][c + dc * k] = w[k]
                break
    cells = "".join(f'<div class="cell">{ch or random.choice(string.ascii_uppercase)}</div>' for row in g for ch in row)
    return page(f'<h2 class="title">Hollyhop Word Search</h2><div class="grid">{cells}</div>'
                f'<p class="wordlist">{" · ".join(words)}</p>')


def tags_page():
    msgs = ["To:<br>From:", "Merry Christmas!", "Made with love", "Do not open until Christmas!", "To:<br>From:", "Happy Holidays from Hollyhop"]
    tags = ""
    for i, m in enumerate(msgs):
        c = [RED, GREEN, GOLD][i % 3]
        tags += (f'<div class="tag" style="border-color:{c}"><svg viewBox="0 0 60 60" class="tagflake">{snowflake(30, 30, 24, c, 3)}</svg>'
                 f'<div class="hole"></div><p>{m}</p></div>')
    return page(f'<h2 class="title">Printable Gift Tags</h2><div class="tags">{tags}</div><p class="tip">Punch the circle and thread with ribbon.</p>')


def colouring_page(title, img, note):
    return page(f'<h2 class="title">{title}</h2>{art(img, "")}<p class="tip">{note}</p>', "colour")


def more_page():
    items = ["12 colouring pages with Mira, Bramble & Otto", "Christmas bingo (12 cards + caller card)",
             "40 charades cards & 30 would-you-rather cards", "Mazes, crossword, spot-the-difference",
             "24 gift tags, Santa letter & Nice-List certificate", "6 bonus wall-art prints"]
    li = "".join(f"<li>{x}</li>" for x in items)
    return page(f'''<div class="center"><h2 class="title">Loved this? There’s a lot more.</h2>
    <p class="lead">The full <b>Hollyhop Christmas Family Activity Pack</b> has 50+ pages:</p><ul class="more">{li}</ul>
    <div class="code">Use code <b>HOLLYHOP20</b> for 20% off (until Dec 20)</div>
    <p class="lead small">Find it at the link in our bio — @hollyhopvillage on TikTok, Instagram, YouTube & Facebook.</p></div>''')


CSS = f"""
@page {{ size: SIZE; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: 'DejaVu Sans', sans-serif; color: {NAVY}; }}
.page {{ width: 100%; height: 100vh; padding: 0.6in 0.6in 0.5in; position: relative; page-break-after: always; background: {CREAM};
        border: 10px solid {RED}; outline: 4px solid {GREEN}; outline-offset: -18px; }}
footer {{ position: absolute; bottom: 0.28in; left: 0; right: 0; text-align: center; font-size: 9pt; color: #8a8f9c; }}
h1 {{ font-family: 'DejaVu Serif', serif; font-size: 40pt; margin: 18px 0 0; color: {RED}; }}
h2 {{ font-family: 'DejaVu Serif', serif; color: {GREEN}; }}
.cover h2 {{ font-size: 22pt; margin: 6px 0; }}
.title {{ font-size: 22pt; text-align: center; margin: 0 0 14px; }}
.center {{ text-align: center; }}
.hero, .art {{ width: 100%; max-height: 5.3in; object-fit: cover; border-radius: 14px; }}
.lead {{ font-size: 13pt; }} .small {{ font-size: 10.5pt; }}
.steps {{ font-size: 12pt; line-height: 1.6; }}
.row {{ display: flex; gap: 0.3in; justify-content: center; }} .cutsq {{ width: 3.1in; }}
.tip {{ text-align: center; font-style: italic; color: {GREEN}; }}
.strips {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px 18px; margin-top: 10px; }}
.strip {{ height: 0.62in; border: 2px dashed #ffffffaa; color: #fff; font-weight: bold; font-size: 15pt; display: flex; align-items: center; justify-content: center; border-radius: 4px; }}
.riddles {{ display: grid; gap: 12px; }} .riddle {{ background: #fff; border-left: 8px solid {GOLD}; padding: 12px 16px; font-size: 13pt; border-radius: 8px; }}
.num {{ display: inline-block; width: 28px; height: 28px; border-radius: 50%; background: {RED}; color: #fff; text-align: center; line-height: 28px; margin-right: 10px; font-weight: bold; }}
.answers {{ position: absolute; bottom: 0.55in; left: 0.6in; right: 0.6in; transform: rotate(180deg); font-size: 9pt; color: #777; text-align: center; }}
.grid {{ display: grid; grid-template-columns: repeat(12, 1fr); width: 6.2in; margin: 0 auto; border: 3px solid {GREEN}; }}
.cell {{ aspect-ratio: 1; display: flex; align-items: center; justify-content: center; font: bold 16pt 'DejaVu Sans Mono', monospace; border: 1px solid #e3d9c6; background: #fff; }}
.wordlist {{ text-align: center; font-size: 12.5pt; font-weight: bold; color: {RED}; margin-top: 14px; }}
.tags {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.25in; }}
.tag {{ position: relative; height: 2.2in; border: 4px dashed; border-radius: 18px; background: #fff; text-align: center; padding-top: 0.25in; }}
.tagflake {{ width: 0.8in; }} .tag p {{ font-size: 14pt; font-weight: bold; margin: 6px; }}
.hole {{ position: absolute; top: 12px; left: 12px; width: 16px; height: 16px; border: 2px solid #aaa; border-radius: 50%; }}
.colour .art {{ max-height: 8in; object-fit: contain; background: #fff; border: 3px solid {GREEN}; }}
.more {{ text-align: left; display: inline-block; font-size: 13pt; line-height: 1.8; }}
.code {{ display: inline-block; margin: 14px; padding: 12px 22px; border: 3px dashed {RED}; border-radius: 12px; font-size: 15pt; background: #fff; }}
"""


def build(size, out):
    pages = [cover(), snowflake_page(),
             strips_page("Woven Paper Star Strips", [""] * 8, [GOLD, RED]),
             strips_page("14-Day Advent Chain", [f"{d} days to go!" if d > 1 else "Christmas Eve!" for d in range(14, 0, -1)], [RED, GREEN]),
             colouring_page("Colour Mira", "line_mira.png", "Mira’s scarf is red with a white stripe. What colour will you make her coat?"),
             colouring_page("Colour Bramble", "line_bramble.png", "Bramble’s hat is blue with a pom-pom. Don’t forget his little bell!"),
             riddles_page(), wordsearch_page(), tags_page(), more_page()]
    html = f"<html><head><meta charset='utf-8'><style>{CSS.replace('SIZE', size)}</style></head><body>{''.join(pages)}</body></html>"
    hp = os.path.join(HERE, f"_{size.split()[0]}.html"); open(hp, "w").write(html)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", f"file://{hp}"], check=True, capture_output=True)
    print("wrote", out)


if __name__ == "__main__":
    build("letter", os.path.join(HERE, "hollyhop_mini_pack_letter.pdf"))
    build("A4", os.path.join(HERE, "hollyhop_mini_pack_a4.pdf"))
