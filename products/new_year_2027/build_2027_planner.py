"""Build "2027 Family Reset & Goals Planner" - printable PDF (US Letter + A4).
Clean, modern, undated-where-sensible except the 2027 calendars. No characters.
Run: python3 build_2027_planner.py
"""
import os, calendar, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
INK, TEAL, CORAL, SAND, SOFT, LINE = "#1f2a37", "#127c77", "#e4572e", "#fbf7f1", "#e6f3f1", "#cfd6dd"
BRAND = "Hollyhop Village"
TITLE = "2027 Family Reset & Goals Planner"


def page(inner, cls=""):
    return (f'<section class="page {cls}"><div class="pb">{inner}</div>'
            f'<footer>{BRAND} · {TITLE} · for personal use, please do not resell or share the file</footer></section>')


def fill(h=0.42, cls=""):
    """Ruled area that stretches to fill whatever height is left."""
    return f'<div class="fill {cls}" style="--h:{h}in"></div>'


def lines(n, h=0.42):
    return "".join(f'<div class="ln" style="height:{h}in"></div>' for _ in range(n))


def checks(items):
    return "".join(f'<div class="chk"><span class="box"></span>{i}</div>' for i in items)


def cover():
    return f'''<section class="page cover"><div class="cvin">
    <div class="badge">PRINTABLE · INSTANT DOWNLOAD</div>
    <h1>2027</h1><h2>Family Reset &amp; Goals Planner</h2>
    <p class="lead">One calm plan for the whole household: goals, habits, routines and a year of monthly pages.</p>
    <div class="dots"><i></i><i></i><i></i><i></i></div>
    <p class="small">33 pages · US Letter and A4 included</p></div></section>'''


def howto():
    steps = ["Print the pages you want (the whole book, or just the months you need).",
             "Sit down together once, 30 minutes, with the Family Reset pages.",
             "Pick three family goals for 2027, no more. Fewer goals get done.",
             "Break each goal into one small step per quarter.",
             "Each month, fill the monthly page. Each week, the weekly page.",
             "End the year with the reflection page and say what worked."]
    li = "".join(f'<div class="step"><span class="sn">{i}</span><p>{s}</p></div>' for i, s in enumerate(steps, 1))
    return page(f'<h2 class="title">How to use this planner</h2><p class="sub">Six steps. One evening to start.</p><div class="how">{li}</div>'
                f'<div class="card grow"><h3>Our planning night</h3><div class="pn"><span>Date: ______________</span><span>Time: ________</span><span>Snack: ______________</span></div>'
                f'<small>Who will be there</small>{fill(0.42)}</div>'
                f'<div class="note">Tip: punch holes and keep it in a binder, or clip the pages to a clipboard on the fridge.</div>')


def contents():
    secs = [("Family Reset", "word of the year, wins from 2026, what to let go", "4"),
            ("Our Family Values", "", "5"),
            ("Our Three Goals for 2027", "", "6"),
            ("Quarterly Steps", "one small step per goal, per quarter", "7"),
            ("2027 at a Glance", "the whole year on one page", "8"),
            ("Monthly pages", "January to December 2027", "9–20"),
            ("Weekly Family Planner", "print as many as you need", "21–24"),
            ("Chore &amp; Responsibility Chart", "", "25"),
            ("Weekly Meals &amp; Groceries", "", "26"),
            ("30-Day Habit Tracker", "", "27"),
            ("Kids&rsquo; Goals", "with reward ideas", "28"),
            ("Family Bucket List 2027", "", "29"),
            ("Gratitude Prompts", "", "30"),
            ("Family Budget Snapshot", "", "31"),
            ("Year-End Reflection", "", "32")]
    li = "".join(f'<div class="tr"><span class="tn">{a}</span><span class="td">{b}</span><span class="dl"></span><span class="tp">{c}</span></div>' for a, b, c in secs)
    return page(f'<h2 class="title">What&rsquo;s inside</h2><p class="sub">Page numbers match the printed pages.</p><div class="toc">{li}</div>')


def word_of_year():
    return page(f'''<h2 class="title">Family Reset</h2><p class="sub">Start with where you are, then choose where to go.</p>
    <div class="grid2"><div class="card"><h3>Our family word for 2027</h3><div class="bigline"></div></div>
    <div class="card"><h3>Three words that describe us now</h3>{lines(3, 0.6)}</div></div>
    <div class="card"><h3>Our 2026 wins (big and small)</h3>{lines(6,0.5)}</div>
    <div class="card grow"><h3>What we want to let go of</h3>{fill(0.5)}</div>''')


def values_page():
    return page(f'''<h2 class="title">Our Family Values</h2><p class="sub">Circle five. Then write what each one looks like at home.</p>
    <div class="chips">{"".join(f'<span class="chip">{v}</span>' for v in ["Kindness","Honesty","Curiosity","Respect","Adventure","Gratitude","Faith","Health","Learning","Humour","Teamwork","Rest","Generosity","Courage","Patience","Creativity"])}</div>
    <div class="card grow"><h3>At our house, these values look like…</h3>{fill(0.5)}</div>''')


def goals_page():
    rows = "".join(f'''<div class="goal"><div class="gn">{i}</div><div class="gb"><b>Goal {i}</b>
    <div class="ln" style="height:0.62in"></div><small>Why it matters to us</small><div class="ln" style="height:0.62in"></div>
    <small>Who is in charge of what</small><div class="ln" style="height:0.62in"></div></div></div>''' for i in (1, 2, 3))
    return page(f'<h2 class="title">Our Three Goals for 2027</h2><p class="sub">Three is enough. Write them so a child could explain them.</p><div class="goals">{rows}</div>')


def quarters_page():
    qs = "".join(f'''<div class="card q"><h3>Q{i} · {m}</h3><small>One small step per goal</small>
    <div class="chk"><span class="box"></span>Goal 1</div><div class="chk"><span class="box"></span>Goal 2</div><div class="chk"><span class="box"></span>Goal 3</div><small>Notes</small>{fill(0.45)}</div>'''
                  for i, m in enumerate(["Jan – Mar", "Apr – Jun", "Jul – Sep", "Oct – Dec"], 1))
    return page(f'<h2 class="title">Quarterly Steps</h2><p class="sub">Check in at the start of each quarter.</p><div class="grid2 grow quarters">{qs}</div>')


def mini_month(m):
    cal = calendar.Calendar(firstweekday=6)
    head = "".join(f"<span class='dh'>{d}</span>" for d in "SMTWTFS")
    days = "".join(f"<span>{d if d else ''}</span>" for d in cal.itermonthdays(2027, m))
    return f'<div class="mini"><b>{calendar.month_name[m]}</b><div class="mg">{head}{days}</div></div>'


def year_glance():
    return page(f'<h2 class="title">2027 at a Glance</h2><div class="yg grow">{"".join(mini_month(m) for m in range(1,13))}</div>'
                f'<div class="note">Mark birthdays, holidays, school breaks and trips first. Everything else fits around them.</div>')


def month_page(m):
    cal = calendar.Calendar(firstweekday=6)
    weeks = cal.monthdayscalendar(2027, m)
    head = "".join(f"<div class='dh'>{d}</div>" for d in ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"])
    cells = "".join(f"<div class='dc'><span>{d if d else ''}</span></div>" for w in weeks for d in w)
    rows = len(weeks)
    return page(f'''<h2 class="title mon">{calendar.month_name[m]} 2027</h2>
    <div class="cal grow" style="grid-template-rows:auto repeat({rows},1fr)">{head}{cells}</div>
    <div class="grid3"><div class="card sm"><h3>Top 3 goals this month</h3>{lines(3,0.4)}</div>
    <div class="card sm"><h3>Family focus</h3>{lines(3,0.4)}</div>
    <div class="card sm"><h3>Notes &amp; reminders</h3>{lines(3,0.4)}</div></div>''', "month")


def weekly_page(n):
    days = "".join(f'<div class="wd"><b>{d}</b>{fill(0.36)}</div>' for d in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    return page(f'''<h2 class="title">Weekly Family Planner</h2><p class="sub">Week of ____ / ____ / ______</p>
    <div class="grid2"><div class="wcol">{days[:len(days)//2+60]}</div><div class="wcol"></div></div>''') if False else page(f'''<h2 class="title">Weekly Family Planner</h2><p class="sub">Week of ____ / ____ / ______</p>
    <div class="wk grow">{days}<div class="wd focus"><b>This week&rsquo;s focus</b>{fill(0.36)}</div></div>''')


def chores_page():
    chores = ["Make bed", "Tidy room", "Set table", "Clear table", "Load dishwasher", "Take out bin", "Feed pets", "Water plants", "Laundry help", "Homework done"]
    head = "".join(f"<div class='dh'>{d}</div>" for d in ["Chore", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    body = "".join(f"<div class='cn'>{c}</div>" + "<div class='cb'></div>" * 7 for c in chores + ["", "", ""])
    return page(f'<h2 class="title">Chore &amp; Responsibility Chart</h2><p class="sub">Name: ____________________ · Tick each day it is done.</p><div class="ch grow">{head}{body}</div>'
                f'<div class="note">Write your own chores in the empty rows if you need more.</div>')


def meal_page():
    head = "".join(f"<div class='dh'>{d}</div>" for d in ["", "Breakfast", "Lunch", "Dinner"])
    rows = "".join(f"<div class='md'>{d}</div><div></div><div></div><div></div>" for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    return page(f'''<h2 class="title">Weekly Meals &amp; Groceries</h2><p class="sub">Week of ____ / ____ / ______</p>
    <div class="mealwrap grow"><div class="meals">{head}{rows}</div>
    <div class="card groc"><h3>Grocery list</h3>{checks([""]*14)}</div></div>''', "meal")


def habit_page():
    head = "".join(f"<span class='hh'>{d}</span>" for d in range(1, 31))
    rows = "".join(f"<div class='hr'><div class='hn'>habit {i}</div>{''.join('<i></i>' for _ in range(30))}</div>" for i in range(1, 11))
    return page(f'<h2 class="title">30-Day Habit Tracker</h2><p class="sub">Month: ____________ · Colour in a box each day you do it.</p>'
                f'<div class="ht grow"><div class="hr hdr"><div class="hn"></div>{head}</div>{rows}</div>'
                f'<div class="note">Ideas: read together, 20 minutes outside, no phones at dinner, lights out on time, drink water, tidy-up song.</div>')


def kids_page():
    return page(f'''<h2 class="title">Kids&rsquo; Goals</h2><p class="sub">Let each child choose. Keep it small and fun.</p>
    <div class="grid2"><div class="card"><h3>My name</h3><div class="bigline"></div><h3>One thing I want to learn</h3><div class="bigline"></div><h3>One thing I want to get better at</h3><div class="bigline"></div></div>
    <div class="card"><h3>My little steps</h3>{checks(["", "", "", "", ""])}<h3>When I finish, I get…</h3><div class="bigline"></div></div></div>
    <div class="card grow"><h3>Draw your goal</h3></div>
    <div class="card"><h3>Reward ideas</h3><p class="small">Pick a family movie night · choose dinner · stay up 20 minutes later · a trip to the park · bake something together · one-on-one time with a parent.</p></div>''')


def bucket_page():
    return page(f'<h2 class="title">Family Bucket List 2027</h2><p class="sub">Dream big, plan small. Tick it off when you&rsquo;ve done it.</p><div class="bucket grow">{checks([""]*16)}</div>')


def gratitude_page():
    prompts = ["Someone in our family who made us smile this week…", "A small thing that went well…", "Something we are grateful for that we usually forget…",
               "A kind thing someone did for us…", "A place that makes us feel calm…", "Something we learned from a mistake…"]
    return page(f'<h2 class="title">Gratitude Prompts</h2><p class="sub">Use one at dinner each week.</p>' +
                '<div class="stack grow">' + "".join(f'<div class="card sm"><h3>{p}</h3>{fill(0.36)}</div>' for p in prompts) + '</div>')


def budget_page():
    rows = "".join(f'<div class="br"><div class="bn">{c}</div><div class="bc"></div><div class="bc"></div><div class="bc"></div></div>' for c in
                   ["Housing", "Food", "Transport", "School &amp; kids", "Savings", "Fun &amp; family time", "Other"])
    return page(f'''<h2 class="title">Family Budget Snapshot</h2><p class="sub">Month: ____________</p>
    <div class="bud"><div class="br bh"><div class="bn"></div><div>Planned</div><div>Actual</div><div>Difference</div></div>{rows}
    <div class="br bt"><div class="bn">Total</div><div class="bc"></div><div class="bc"></div><div class="bc"></div></div></div>
    <div class="card grow"><h3>One money goal for our family this year</h3>{fill(0.42)}</div>''')


def reflection_page():
    qs = ["What are we proudest of this year?", "What was harder than we expected?", "What will we keep doing in 2028?", "What will we stop?", "One thing we want to say to each other…"]
    return page('<h2 class="title">Year-End Reflection</h2><p class="sub">Read last year&rsquo;s goals first, then answer together.</p><div class="stack grow">' + "".join(f'<div class="card sm"><h3>{q}</h3>{fill(0.42)}</div>' for q in qs) + '</div>')


def thanks():
    return page(f'''<div class="center"><h2 class="title">Thank you for printing with {BRAND}</h2>
    <p class="lead">Print as many copies as you like for your own household.</p>
    <p class="small">Please do not resell, share or redistribute the file. Questions or a problem with the file? Message us and we will sort it out.</p></div>''')


CSS = f"""
@page {{ size: SIZE; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: 'DejaVu Sans', sans-serif; color: {INK}; }}
.page {{ width: 100%; height: 100vh; padding: 0.5in 0.6in 0.5in; -webkit-print-color-adjust: exact; print-color-adjust: exact; position: relative; page-break-after: always; background: #fff; overflow: hidden; border-top: 12px solid {TEAL}; }}
footer {{ position: absolute; bottom: 0.2in; left: 0; right: 0; text-align: center; font-size: 7.5pt; color: #8b93a0; }}
h1,h2,h3 {{ margin: 0; }}
.title {{ font-family: 'DejaVu Serif', serif; font-size: 22pt; color: {TEAL}; text-align: center; margin-bottom: 4px; }}
.sub {{ text-align: center; color: #5b6573; font-size: 10.5pt; margin: 2px 0 12px; }}
.center {{ text-align: center; padding-top: 2.2in; }}
.lead {{ font-size: 13pt; }} .small {{ font-size: 10pt; color: #5b6573; }}
.cover {{ background: {SAND}; border-top: 0; display: flex; align-items: center; justify-content: center; }}
.cvin {{ text-align: center; max-width: 5.6in; }}
.cover h1 {{ font-family: 'DejaVu Serif', serif; font-size: 96pt; color: {CORAL}; line-height: 1; }}
.cover h2 {{ font-family: 'DejaVu Serif', serif; font-size: 25pt; color: {TEAL}; margin: 8px 0 18px; }}
.badge {{ display: inline-block; font-size: 9pt; letter-spacing: 2px; border: 1.5px solid {TEAL}; color: {TEAL}; padding: 5px 12px; border-radius: 20px; margin-bottom: 22px; }}
.dots i {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; margin: 18px 5px; background: {TEAL}; }}
.dots i:nth-child(2) {{ background: {CORAL}; }} .dots i:nth-child(3) {{ background: #f2b134; }} .dots i:nth-child(4) {{ background: #6c8ebf; }}
.pb {{ height: 100%; display: flex; flex-direction: column; min-height: 0; }}
.pb > * {{ flex: none; }} .pb > .grow, .grow {{ flex: 1 1 0; min-height: 0; }}
.cover .pb {{ display: contents; }}
.fill {{ flex: 1 1 0; min-height: var(--h); background-image: repeating-linear-gradient(to bottom, transparent 0, transparent calc(var(--h) - 1.2px), {LINE} calc(var(--h) - 1.2px), {LINE} var(--h)); }}
.card.grow, .wd, .q {{ display: flex; flex-direction: column; }}
.how {{ display: flex; flex-direction: column; gap: 10px; margin: 6px 0 14px; }}
.step {{ display: flex; gap: 14px; align-items: center; border: 1.5px solid {LINE}; border-radius: 10px; padding: 10px 14px; }}
.step p {{ margin: 0; font-size: 12pt; }}
.sn {{ flex: none; width: 0.42in; height: 0.42in; border-radius: 50%; background: {TEAL}; color: #fff; font: bold 14pt 'DejaVu Serif', serif; display: flex; align-items: center; justify-content: center; }}
.pn {{ display: flex; justify-content: space-between; font-size: 10.5pt; margin: 8px 0 12px; }}
.toc {{ flex: 1 1 0; display: flex; flex-direction: column; justify-content: space-between; padding: 8px 0 6px; }}
.tr {{ display: flex; align-items: baseline; gap: 8px; font-size: 12.5pt; }}
.tn {{ font-weight: bold; color: {INK}; }} .td {{ color: #6b7480; font-size: 10pt; }}
.dl {{ flex: 1; border-bottom: 1.5px dotted #aab2bc; }} .tp {{ color: {CORAL}; font-weight: bold; min-width: 0.5in; text-align: right; }}
.goals {{ flex: 1 1 0; display: flex; flex-direction: column; }} .goals .goal {{ flex: 1; }}
.goal .gb {{ display: flex; flex-direction: column; justify-content: space-between; }}
.quarters {{ grid-template-rows: 1fr 1fr; }} .quarters .q {{ margin: 0; }}
.yg {{ align-content: space-evenly; }}
.wk {{ grid-template-rows: repeat(4, 1fr); }} .wd {{ margin: 0; }}
.mealwrap {{ display: grid; grid-template-columns: 1.7fr 1fr; gap: 14px; }}
.meals {{ display: grid; grid-template-columns: 0.55in 1fr 1fr 1fr; grid-template-rows: 0.36in repeat(7, 1fr); border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; }}
.meals > div {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; }}
.meals .dh {{ background: {TEAL}; color: #fff; font-size: 9.5pt; font-weight: bold; display: flex; align-items: center; justify-content: center; }}
.meals .md {{ font-weight: bold; font-size: 10pt; display: flex; align-items: center; justify-content: center; background: {SOFT}; color: {TEAL}; }}
.groc {{ display: flex; flex-direction: column; justify-content: space-between; margin: 0; }} .groc .chk {{ min-height: 0; margin: 0; padding-top: 6px; }}
.bucket {{ display: flex; flex-direction: column; justify-content: space-between; }} .bucket .chk {{ margin: 0; }}
.stack {{ display: flex; flex-direction: column; gap: 8px; }} .stack .card {{ flex: 1; margin: 0; display: flex; flex-direction: column; }}
.toc {{ font-size: 12.5pt; line-height: 2; max-width: 6.2in; margin: 0.1in auto; }}
.note {{ background: {SOFT}; border-left: 4px solid {TEAL}; padding: 10px 14px; font-size: 10pt; margin-top: 14px; border-radius: 4px; }}
.card {{ border: 1.5px solid {LINE}; border-radius: 10px; padding: 10px 14px; margin-bottom: 12px; background: #fff; }}
.card h3 {{ font-size: 10.5pt; color: {TEAL}; margin-bottom: 4px; }}
.card small, .goal small {{ color: #6b7480; font-size: 8.5pt; }}
.card.sm {{ padding: 6px 12px; margin-bottom: 8px; }}
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
.grid3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-top: 12px; }} .grid3 .card {{ margin: 0; }}
.ln {{ border-bottom: 1.2px solid {LINE}; height: 0.42in; }}
.bigline {{ border-bottom: 1.5px solid {INK}; height: 0.8in; margin-bottom: 8px; }}
.chk {{ display: flex; align-items: flex-end; gap: 10px; margin: 8px 0; border-bottom: 1.2px solid {LINE}; padding-bottom: 4px; min-height: 0.55in; font-size: 10pt; }}
.chk .ln {{ flex: 1; border: 0; }} .box {{ width: 17px; height: 17px; border: 2px solid {INK}; border-radius: 3px; flex: none; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin-bottom: 14px; }}
.chip {{ border: 2px solid {TEAL}; color: {TEAL}; border-radius: 22px; padding: 6px 14px; font-size: 11pt; }}
.goal {{ display: flex; gap: 14px; margin-bottom: 14px; border: 1.5px solid {LINE}; border-radius: 12px; padding: 12px; }}
.gn {{ background: {CORAL}; color: #fff; width: 0.55in; height: 0.55in; border-radius: 50%; font: bold 20pt 'DejaVu Serif', serif; display: flex; align-items: center; justify-content: center; flex: none; }}
.gb {{ flex: 1; }}
.q .chk {{ font-size: 9pt; }}
.yg {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px 22px; }}
.mini b {{ font-size: 12pt; color: {CORAL}; }}
.mg {{ display: grid; grid-template-columns: repeat(7, 1fr); font-size: 9.5pt; text-align: center; gap: 5px 2px; margin-top: 3px; }}
.mg .dh {{ color: {TEAL}; font-weight: bold; }}
.mon {{ font-size: 26pt; color: {CORAL}; }}
.cal {{ display: grid; grid-template-columns: repeat(7, 1fr); border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; margin-top: 10px; }}
.cal .dh {{ background: {TEAL}; color: #fff; font-size: 9pt; text-align: center; padding: 4px 0; border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; }}
.dc {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; padding: 3px 5px; font-size: 9pt; font-weight: bold; }}
.wk {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px 14px; }}
.wd {{ border: 1.5px solid {LINE}; border-radius: 8px; padding: 6px 10px; }} .wd b {{ font-size: 10pt; color: {TEAL}; }}
.wd.focus {{ background: {SOFT}; }}
.ch {{ display: grid; grid-template-columns: 1.7fr repeat(7, 0.6fr); border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; }}
.ch {{ grid-auto-rows: 1fr; grid-template-rows: 0.38in; }} .ch > div {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; font-size: 10pt; display: flex; align-items: center; padding: 0 6px; }}
.ch .dh {{ background: {TEAL}; color: #fff; justify-content: center; }} .ch .cn {{ font-weight: bold; }}
.mealwrap {{ display: grid; grid-template-columns: 1.65fr 1fr; gap: 14px; }}
.meals {{ display: grid; }} .mh {{ display: grid; grid-template-columns: 0.5fr 1fr 1fr 1fr; font-size: 8.5pt; color: {TEAL}; font-weight: bold; }}
.ml {{ display: grid; grid-template-columns: 0.5fr 1fr 1fr 1fr; gap: 4px; border-bottom: 1.2px solid {LINE}; padding: 4px 0; font-size: 9pt; align-items: end; }}
.groc h3 {{ color: {CORAL}; font-size: 11pt; }}
.ht {{ font-size: 7pt; display: flex; flex-direction: column; justify-content: space-between; padding: 4px 0; }} .hr {{ display: grid; grid-template-columns: 1.1in repeat(30, 1fr); gap: 2.5px; align-items: center; }}
.hr i {{ display: block; aspect-ratio: 1; border: 1.2px solid {LINE}; border-radius: 3px; }} .hh {{ text-align: center; color: {TEAL}; font-weight: bold; font-size: 6pt; }}
.hn {{ border-bottom: 1.2px solid {INK}; height: 0.3in; margin-right: 6px; }} .hr i {{ border-color: #9aa3ad !important; }} .hh {{ font-size: 7pt !important; }}
.bud .br {{ display: grid; grid-template-columns: 1.4fr 1fr 1fr 1fr; gap: 6px; margin-bottom: 6px; font-size: 10pt; align-items: center; }}
.bc {{ border-bottom: 1.5px solid {INK}; height: 0.6in; }} .bh {{ color: {TEAL}; font-weight: bold; font-size: 9.5pt; text-align: center; }} .bt .bn {{ font-weight: bold; }}
"""


def build(size, out):
    pages = [cover(), howto(), contents(), word_of_year(), values_page(), goals_page(), quarters_page(), year_glance(),
             *[month_page(m) for m in range(1, 13)], *[weekly_page(i) for i in range(4)], chores_page(), meal_page(), habit_page(),
             kids_page(), bucket_page(), gratitude_page(), budget_page(), reflection_page(), thanks()]
    html = f"<html><head><meta charset='utf-8'><style>{CSS.replace('SIZE', size)}</style></head><body>{''.join(pages)}</body></html>"
    hp = os.path.join(HERE, f"_{size.split()[0]}.html")
    open(hp, "w").write(html)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", f"file://{hp}"], check=True, capture_output=True)
    print("wrote", out, "-", len(pages), "pages")


if __name__ == "__main__":
    build("letter", os.path.join(HERE, "family_reset_2027_letter.pdf"))
    build("A4", os.path.join(HERE, "family_reset_2027_a4.pdf"))
