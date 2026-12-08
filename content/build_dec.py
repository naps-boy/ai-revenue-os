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
}
SLOT = {"bible": 1, "emotional": 2, "whatif": 3, "flex": 4, "horror": 5}
TAIL = "\n\nA new Christmas story every day until Christmas. Follow so you don't miss tomorrow's."

# Recurring character looks (keep the same wording every shot so the art stays consistent)
MARY = "1girl, young woman, long dark brown hair, simple pale blue head covering, plain beige robe, gentle face"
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


if __name__ == "__main__":
    ids = [v["id"] for v in V]
    assert len(ids) == len(set(ids)), "duplicate id"
    for v in V:
        assert len(v["hook"]) <= 60, (v["id"], "hook too long")
        assert 5 <= len(v["shots"]) <= 10, (v["id"], "shot count")
    out = os.path.join(HERE, "dec_w2.json")
    json.dump(V, open(out, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
    print("wrote", out, len(V), "videos")
