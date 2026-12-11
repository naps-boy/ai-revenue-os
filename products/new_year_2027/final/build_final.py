"""Hollyhop Village - 2027 Family Reset & Goals Planner (final edition).

Builds:
  planner  : colour + low-ink, US Letter + A4 (printable)
  digital  : clickable iPad/tablet version (GoodNotes, Notability, Xodo)
  guide    : Family Reset Guide (bonus), US Letter + A4
Run: python3 build_final.py
"""
import base64, calendar, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

INK, MUTED, TEAL, CORAL, SAND, SOFT, LINE = "#1f2a37", "#4b5563", "#127c77", "#e4572e", "#fbf7f1", "#e6f3f1", "#c3ccd5"
BRAND = "Hollyhop Village"
TITLE = "2027 Family Reset &amp; Goals Planner"
MIRA = "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(HERE, "assets", "mira.jpg"), "rb").read()).decode()
MONTHS = [calendar.month_name[m] for m in range(1, 13)]

# ---------------------------------------------------------------- helpers
DIGITAL = False  # set per build; adds the clickable tab bar


def nav():
    if not DIGITAL:
        return ""
    mo = "".join(f'<a href="#m{m}">{calendar.month_abbr[m]}</a>' for m in range(1, 13))
    return (f'<nav><a href="#contents">Home</a><a href="#goals">Goals</a><a href="#year">2027</a>{mo}'
            f'<a href="#weekly">Week</a><a href="#trackers">Trackers</a></nav>')


def page(inner, cls="", pid=""):
    ida = f' id="{pid}"' if pid else ""
    return (f'<section class="page {cls}"{ida}>{nav()}<div class="pb">{inner}</div>'
            f'<footer>{BRAND} · {TITLE} · personal use only, please do not resell or share the file</footer></section>')


def fill(h=0.42):
    """Ruled area that stretches to the space left; extra lines are clipped."""
    return f'<div class="fill">' + f'<div class="ln" style="height:{h}in"></div>' * 30 + '</div>'


def checks(items, cls=""):
    return "".join(f'<div class="chk {cls}"><span class="box"></span><span>{i}</span></div>' for i in items)


def title(t, sub=""):
    s = f'<p class="sub">{sub}</p>' if sub else ""
    return f'<h2 class="title">{t}</h2>{s}'


def link(target, text):
    return f'<a class="lk" href="#{target}">{text}</a>' if DIGITAL else text


# ---------------------------------------------------------------- planner pages
def cover(kind):
    extra = {"color": "Colour edition", "lowink": "Low-ink edition", "digital": "Digital edition · tap the tabs to jump"}[kind]
    return f'''<section class="page cover" id="cover"><div class="cvin">
    <div class="badge">PRINTABLE FAMILY PLANNER · {extra.upper()}</div>
    <h1>2027</h1><h2>Family Reset &amp; Goals Planner</h2>
    <p class="lead">One calm plan for the whole household: goals, habits, routines and a full year of monthly pages.</p>
    <div class="dots"><i></i><i></i><i></i><i></i></div>
    <div class="from"><img src="{MIRA}" alt=""><div><b>Made with love in {BRAND}</b><span>39 pages · bonus Family Reset Guide included</span></div></div>
    </div></section>'''


def howto():
    steps = ["Print the pages you want: the whole book, or just the months you need.",
             "Read the Family Reset Guide (10 minutes). It shows filled-in examples.",
             "Hold one family planning night, about 45 minutes, with the Family Reset pages.",
             "Pick three family goals for 2027. No more. Fewer goals get done.",
             "Break each goal into one small step per quarter.",
             "Each month: fill the monthly page. Each Sunday: fill the weekly page.",
             "End the year with the reflection page and celebrate what worked."]
    li = "".join(f'<div class="step"><span class="sn">{i}</span><p>{s}</p></div>' for i, s in enumerate(steps, 1))
    return page(title("How to use this planner", "Seven steps. One evening to start.") + f'<div class="how">{li}</div>'
                f'<div class="card grow"><h3>Our planning night</h3><div class="pn"><span>Date: ______________</span><span>Time: ________</span><span>Snack: ______________</span></div>'
                f'<small>Who will be there</small>{fill(0.42)}</div>'
                f'<div class="note">Tip: punch holes and keep it in a binder, or clip this month&rsquo;s pages to a clipboard on the fridge.</div>')


SECTIONS = [  # (anchor, name, note, page)
    ("reset", "Family Reset", "word of the year, 2026 wins, what to let go", "4"),
    ("values", "Our Family Values", "", "5"),
    ("goals", "Our Three Goals for 2027", "", "6"),
    ("quarters", "Quarterly Steps", "one small step per goal, per quarter", "7"),
    ("year", "2027 at a Glance", "the whole year on one page", "8"),
    ("dates", "Birthdays &amp; Important Dates", "", "9"),
    ("m1", "Monthly pages", "January to December 2027", "10–21"),
    ("weekly", "Weekly Family Planner", "print as many as you need", "22–25"),
    ("meeting", "Family Meeting Notes", "", "26"),
    ("agreement", "Our Family Agreement", "house rules everyone signs", "27"),
    ("trackers", "Chore &amp; Responsibility Chart", "", "28"),
    ("meals", "Weekly Meals &amp; Groceries", "", "29"),
    ("habits", "30-Day Habit Tracker", "", "30"),
    ("kids", "Kids&rsquo; Goals", "with reward ideas", "31"),
    ("savings", "Savings Goal Tracker", "", "32"),
    ("log", "Books, Films &amp; Family Fun Log", "", "33"),
    ("bucket", "Family Bucket List 2027", "", "34"),
    ("gratitude", "Gratitude Prompts", "", "35"),
    ("budget", "Family Budget Snapshot", "", "36"),
    ("checkin", "Monthly Check-in", "15 minutes, once a month", "37"),
    ("reflection", "Year-End Reflection", "", "38"),
]


def contents():
    li = "".join(f'<div class="tr"><span class="tn">{link(a, n)}</span><span class="td">{d}</span><span class="dl"></span><span class="tp">{p}</span></div>'
                 for a, n, d, p in SECTIONS)
    return page(title("What&rsquo;s inside", "Page numbers match the printed pages." + (" Tap any line to jump there." if DIGITAL else "")) + f'<div class="toc">{li}</div>', pid="contents")


def word_of_year():
    return page(title("Family Reset", "Start with where you are, then choose where to go.") + f'''
    <div class="grid2"><div class="card"><h3>Our family word for 2027</h3><div class="bigline"></div><small>Examples: calm, together, brave, grow, home</small></div>
    <div class="card"><h3>Three words that describe us now</h3>{"".join('<div class="ln" style="height:0.42in"></div>' for _ in range(3))}</div></div>
    <div class="card grow"><h3>Our 2026 wins (big and small)</h3>{fill(0.42)}</div>
    <div class="card grow"><h3>What we want to let go of</h3>{fill(0.42)}</div>''', pid="reset")


def values_page():
    vals = ["Kindness", "Honesty", "Curiosity", "Respect", "Adventure", "Gratitude", "Faith", "Health", "Learning", "Humour",
            "Teamwork", "Rest", "Generosity", "Courage", "Patience", "Creativity", "Family time", "Hard work"]
    return page(title("Our Family Values", "Circle five. Then write what each one looks like at home.") +
                f'<div class="chips">{"".join(f"<span class=chip>{v}</span>" for v in vals)}</div>'
                f'<div class="vals grow">{"".join(f"<div class=vrow><span class=vn>{i}</span><div class=vb><small>Value</small><div class=ln style=height:0.34in></div><small>At our house this looks like…</small>{fill(0.36)}</div></div>" for i in range(1, 6))}</div>',
                pid="values")


def goals_page():
    rows = "".join(f'''<div class="goal"><div class="gn">{i}</div><div class="gb"><b>Goal {i}</b>
    <div class="ln" style="height:0.5in"></div><small>Why it matters to us</small><div class="ln" style="height:0.5in"></div>
    <small>Who is in charge of what</small><div class="ln" style="height:0.5in"></div>
    <div class="gm"><span>We&rsquo;ll know it&rsquo;s done when: ___________________________</span><span>By: ___________</span></div></div></div>''' for i in (1, 2, 3))
    return page(title("Our Three Goals for 2027", "Three is enough. Write them so a child could explain them.") + f'<div class="goals">{rows}</div>', pid="goals")


def quarters_page():
    qs = "".join(f'''<div class="card q"><h3>Q{i} · {m}</h3><small>One small step per goal</small>
    {checks(["Goal 1:", "Goal 2:", "Goal 3:"], "qk")}<small>Notes</small>{fill(0.42)}</div>'''
                 for i, m in enumerate(["January – March", "April – June", "July – September", "October – December"], 1))
    return page(title("Quarterly Steps", "Check in at the start of each quarter.") + f'<div class="grid2 grow quarters">{qs}</div>', pid="quarters")


def mini_month(m):
    cal = calendar.Calendar(firstweekday=6)
    head = "".join(f"<span class='dh'>{d}</span>" for d in "SMTWTFS")
    days = "".join(f"<span>{d if d else ''}</span>" for d in cal.itermonthdays(2027, m))
    return f'<div class="mini"><b>{link(f"m{m}", calendar.month_name[m])}</b><div class="mg">{head}{days}</div></div>'


def year_glance():
    return page(title("2027 at a Glance") + f'<div class="yg grow">{"".join(mini_month(m) for m in range(1, 13))}</div>'
                f'<div class="note">Mark birthdays, holidays, school breaks and trips first. Everything else fits around them.</div>', pid="year")


def dates_page():
    boxes = "".join(f'<div class="card dm"><h3>{calendar.month_name[m]}</h3>{fill(0.3)}</div>' for m in range(1, 13))
    return page(title("Birthdays &amp; Important Dates", "Birthdays, anniversaries, school dates, bills and trips.") + f'<div class="dgrid grow">{boxes}</div>', pid="dates")


def month_page(m):
    cal = calendar.Calendar(firstweekday=6)
    weeks = cal.monthdayscalendar(2027, m)
    head = "".join(f"<div class='dh'>{d}</div>" for d in ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"])
    cells = "".join(f"<div class='dc'><span>{d if d else ''}</span></div>" for w in weeks for d in w)
    return page(f'''<h2 class="title mon">{calendar.month_name[m]} 2027</h2>
    <div class="cal grow" style="grid-template-rows:auto repeat({len(weeks)},1fr)">{head}{cells}</div>
    <div class="grid3"><div class="card sm"><h3>Top 3 goals this month</h3>{checks(["", "", ""], "mini")}</div>
    <div class="card sm"><h3>Family focus</h3>{"".join('<div class="ln" style="height:0.3in"></div>' for _ in range(3))}</div>
    <div class="card sm"><h3>Notes &amp; reminders</h3>{"".join('<div class="ln" style="height:0.3in"></div>' for _ in range(3))}</div></div>''', "month", pid=f"m{m}")


def weekly_page(n):
    days = "".join(f'<div class="wd"><b>{d}</b>{fill(0.34)}</div>' for d in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    return page(title("Weekly Family Planner", "Week of ____ / ____ / ______") +
                f'<div class="wk grow">{days}<div class="wd focus"><b>This week&rsquo;s focus</b>{checks(["", "", ""], "mini")}<b class="b2">Dinner idea / family fun</b>{fill(0.34)}</div></div>',
                pid="weekly" if n == 0 else "")


def meeting_page():
    return page(title("Family Meeting Notes", "Date: ____________ · 20 minutes · everyone gets a turn to speak") + f'''
    <div class="grid2"><div class="card"><h3>What went well this week</h3>{fill(0.38)}</div><div class="card"><h3>What was hard</h3>{fill(0.38)}</div></div>
    <div class="card grow"><h3>Things to decide together</h3>{fill(0.4)}</div>
    <div class="grid2 grow"><div class="card"><h3>Who will do what</h3>{fill(0.38)}</div><div class="card"><h3>Something fun to plan</h3>{fill(0.38)}</div></div>''', pid="meeting")


def agreement_page():
    return page(title("Our Family Agreement", "Our house rules, written together. Keep them short and kind.") + f'''
    <div class="card grow"><h3>In our home we…</h3>{"".join(f'<div class="rule"><span class="rn">{i}</span><div class="ln" style="height:0.44in"></div></div>' for i in range(1, 9))}</div>
    <div class="card"><h3>Screens &amp; devices</h3>{"".join('<div class="ln" style="height:0.4in"></div>' for _ in range(2))}</div>
    <div class="card"><h3>Signed by all of us</h3><div class="sigs">{"".join('<div class="sig"></div>' for _ in range(6))}</div></div>''', pid="agreement")


def chores_page():
    chores = ["Make bed", "Tidy room", "Set table", "Clear table", "Load dishwasher", "Take out bin", "Feed pets", "Water plants", "Laundry help", "Homework done"]
    head = "".join(f"<div class='dh'>{d}</div>" for d in ["Chore", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    body = "".join(f"<div class='cn'>{c}</div>" + "<div class='cb'></div>" * 7 for c in chores + ["", "", ""])
    return page(title("Chore &amp; Responsibility Chart", "Name: ____________________ · Tick each day it is done.") + f'<div class="ch grow">{head}{body}</div>'
                f'<div class="note">Write your own chores in the three empty rows. Print one chart per child.</div>', pid="trackers")


def meal_page():
    head = "".join(f"<div class='dh'>{d}</div>" for d in ["", "Breakfast", "Lunch", "Dinner"])
    rows = "".join(f"<div class='md'>{d}</div><div></div><div></div><div></div>" for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    return page(title("Weekly Meals &amp; Groceries", "Week of ____ / ____ / ______") +
                f'<div class="mealwrap grow"><div class="meals">{head}{rows}</div><div class="card groc"><h3>Grocery list</h3>{checks([""] * 15)}</div></div>', "meal", pid="meals")


def habit_page():
    head = "".join(f"<span class='hh'>{d}</span>" for d in range(1, 32))
    rows = "".join(f"<div class='hr'><div class='hn'></div>{''.join('<i></i>' for _ in range(31))}</div>" for _ in range(12))
    return page(title("Habit Tracker", "Month: ____________ · Write a habit on each line, colour in a box each day you do it.") +
                f'<div class="ht grow"><div class="hr hdr"><div class="hn none">Habit</div>{head}</div>{rows}</div>'
                f'<div class="note">Ideas: read together · 20 minutes outside · no phones at dinner · lights out on time · drink water · tidy-up song · say one kind thing.</div>', pid="habits")


def kids_page():
    return page(title("Kids&rsquo; Goals", "Let each child choose. Keep it small and fun.") + f'''
    <div class="grid2"><div class="card"><h3>My name</h3><div class="bigline sm"></div><h3>One thing I want to learn</h3><div class="bigline sm"></div><h3>One thing I want to get better at</h3><div class="bigline sm"></div></div>
    <div class="card"><h3>My little steps</h3>{checks(["", "", "", "", ""])}<h3>When I finish, I get…</h3><div class="bigline sm"></div></div></div>
    <div class="card grow"><h3>Draw your goal</h3></div>
    <div class="card"><h3>Reward ideas</h3><p class="small">Family movie night · choose dinner · stay up 20 minutes later · a trip to the park · bake something together · one-on-one time with a parent · pick the weekend game.</p></div>''', pid="kids")


def savings_page():
    cells = "".join(f'<div class="sv"><span>{i * 5}%</span></div>' for i in range(1, 21))
    return page(title("Savings Goal Tracker", "Colour a box each time you get 5% closer.") + f'''
    <div class="grid2"><div class="card"><h3>We are saving for</h3><div class="bigline sm"></div></div><div class="card"><h3>Goal amount · by when</h3><div class="bigline sm"></div></div></div>
    <div class="svgrid grow">{cells}</div>
    <div class="card"><h3>Ways we can save or earn a little extra</h3>{"".join('<div class="ln" style="height:0.38in"></div>' for _ in range(3))}</div>''', pid="savings")


def log_page():
    head = "".join(f"<div class='dh'>{d}</div>" for d in ["Date", "Book, film or outing", "Who came", "Stars"])
    rows = "".join("<div></div><div></div><div></div><div class='st'>☆☆☆☆☆</div>" for _ in range(16))
    return page(title("Books, Films &amp; Family Fun Log", "Remember the good stuff. Rate it together.") + f'<div class="lg grow">{head}{rows}</div>', pid="log")


def bucket_page():
    return page(title("Family Bucket List 2027", "Dream big, plan small. Tick it off when you&rsquo;ve done it.") + f'<div class="bucket grow">{checks([""] * 18)}</div>', pid="bucket")


def gratitude_page():
    prompts = ["Someone in our family who made us smile this week…", "A small thing that went well…", "Something we are grateful for that we usually forget…",
               "A kind thing someone did for us…", "A place that makes us feel calm…", "Something we learned from a mistake…"]
    return page(title("Gratitude Prompts", "Use one at dinner each week.") + '<div class="stack grow">' +
                "".join(f'<div class="card sm"><h3>{p}</h3>{fill(0.34)}</div>' for p in prompts) + '</div>', pid="gratitude")


def budget_page():
    cats = ["Housing", "Food &amp; groceries", "Transport", "School &amp; kids", "Bills &amp; phone", "Savings", "Giving", "Fun &amp; family time", "Other"]
    rows = "".join(f'<div class="bn">{c}</div><div></div><div></div><div></div>' for c in cats)
    return page(title("Family Budget Snapshot", "Month: ____________") + f'''
    <div class="bud"><div class="dh">Category</div><div class="dh">Planned</div><div class="dh">Actual</div><div class="dh">Difference</div>{rows}
    <div class="bn tot">Total</div><div></div><div></div><div></div></div>
    <div class="card grow"><h3>One money goal for our family this year</h3>{fill(0.4)}</div>''', pid="budget")


def checkin_page():
    qs = ["How are we doing on our three goals?", "What worked this month?", "What got in the way?", "One thing to change next month", "Something to celebrate"]
    return page(title("Monthly Check-in", "Month: ____________ · 15 minutes · print one for each month") + '<div class="stack grow">' +
                "".join(f'<div class="card sm"><h3>{q}</h3>{fill(0.36)}</div>' for q in qs) +
                '</div><div class="rate">Our month, out of 5: <span>☆ ☆ ☆ ☆ ☆</span></div>', pid="checkin")


def reflection_page():
    qs = ["What are we proudest of this year?", "What was harder than we expected?", "What will we keep doing in 2028?", "What will we stop?", "One thing we want to say to each other…"]
    return page(title("Year-End Reflection", "Read last year&rsquo;s goals first, then answer together.") + '<div class="stack grow">' +
                "".join(f'<div class="card sm"><h3>{q}</h3>{fill(0.4)}</div>' for q in qs) + '</div>', pid="reflection")


def thanks():
    return page(f'''<div class="center"><img class="thx" src="{MIRA}" alt="">
    <h2 class="title">Thank you from {BRAND}</h2>
    <p class="lead">Print as many copies as you like for your own household.</p>
    <p class="small">Please do not resell, share or redistribute the file.<br>A problem with the file? Message us on Whop and we will sort it out.</p>
    <p class="small">Mira says: one small step a week is still a lot of steps by December.</p></div>''')


def planner_pages(kind):
    return [cover(kind), howto(), contents(), word_of_year(), values_page(), goals_page(), quarters_page(), year_glance(), dates_page(),
            *[month_page(m) for m in range(1, 13)], *[weekly_page(i) for i in range(4)], meeting_page(), agreement_page(),
            chores_page(), meal_page(), habit_page(), kids_page(), savings_page(), log_page(), bucket_page(), gratitude_page(),
            budget_page(), checkin_page(), reflection_page(), thanks()]


# ---------------------------------------------------------------- guide pages
def gpage(inner, cls=""):
    return (f'<section class="page {cls}"><div class="pb">{inner}</div>'
            f'<footer>{BRAND} · The Family Reset Guide · free with the 2027 planner · personal use only</footer></section>')


def hand(t):
    return f'<span class="hand">{t}</span>'


def guide_pages():
    p = []
    p.append(f'''<section class="page cover"><div class="cvin"><div class="badge">BONUS · FREE WITH YOUR PLANNER</div>
    <h1 class="g">The Family<br>Reset Guide</h1><p class="lead">How to plan 2027 together in one evening, with examples, scripts for kids and 52 goal ideas.</p>
    <div class="dots"><i></i><i></i><i></i><i></i></div>
    <div class="from"><img src="{MIRA}" alt=""><div><b>From {BRAND}</b><span>11 pages · read it in 10 minutes</span></div></div></div></section>''')
    p.append(gpage(title("Welcome", "Why a family reset works") + '''
    <div class="prose"><p>Most New Year plans fail for one reason: one person makes them alone, and everyone else hears about them later.</p>
    <p>A <b>family reset</b> is different. You sit down together once, agree on a few things that matter, and give everyone a small job. Children who help choose a goal care about it far more than children who are given one.</p>
    <p>This guide walks you through it:</p></div>
    <div class="how">''' + "".join(f'<div class="step"><span class="sn">{i}</span><p><b>{a}</b> {b}</p></div>' for i, (a, b) in enumerate([
        ("Plan the evening.", "A simple 45-minute agenda (page 3)."),
        ("Bring the kids in.", "What to say at each age (page 4)."),
        ("Choose goals that stick.", "Clear vs vague, with 52 ideas (pages 5–7)."),
        ("See it filled in.", "Real examples of the planner pages (pages 8–9)."),
        ("Keep it going.", "A 15-minute monthly routine, and what to do when it slips (page 10).")], 1)) +
        '</div><div class="card grow need"><h3>What you&rsquo;ll need</h3><ul class="tick">'
        '<li>Your printed planner pages (or the iPad version)</li><li>A pen for everyone, coloured pencils for the kids</li>'
        '<li>45 minutes on a calm evening, phones away</li><li>A treat to make it feel special</li><li>An open mind: there are no wrong answers</li></ul></div>'
        '<div class="note">You don&rsquo;t need to do everything. Three goals and one check-in a month is a great year.</div>'))
    agenda = [("0–5 min", "Snacks and settle", "Phones away. Say why you&rsquo;re here: &ldquo;We want 2027 to feel good for all of us.&rdquo;"),
              ("5–15 min", "Look back", "Fill &ldquo;Our 2026 wins&rdquo; together. Everyone names at least one. Laugh about the funny ones."),
              ("15–20 min", "Choose a family word", "Each person suggests one word. Vote. Write it big."),
              ("20–25 min", "Values", "Read the list aloud. Everyone circles their top three, then agree on five together."),
              ("25–40 min", "Three goals", "Brainstorm freely, then pick three. Write who is in charge of each one."),
              ("40–45 min", "Celebrate", "Everyone signs the Family Agreement. Pick a date for the first monthly check-in.")]
    p.append(gpage(title("Your first family planning night", "About 45 minutes. Pick a calm evening, not a school night if you can.") +
                   '<div class="agenda grow">' + "".join(f'<div class="ag"><span class="at">{t}</span><div><b>{h}</b><p>{d}</p></div></div>' for t, h, d in agenda) + '</div>'
                   '<div class="note">Bring: the printed pages, a pen for each person, coloured pencils for the kids, and a treat.</div>'))
    ages = [("Ages 3–6", ["&ldquo;What&rsquo;s something fun you want to do this year?&rdquo;", "&ldquo;What do you want to get better at, like riding a bike or tying shoes?&rdquo;", "Let them draw their goal on the Kids&rsquo; Goals page.", "Give one tiny job: &ldquo;You&rsquo;re in charge of reminding us about water.&rdquo;"]),
            ("Ages 7–11", ["&ldquo;If this year was a really good year, what would have happened?&rdquo;", "Let them pick one family goal for everyone, not just for themselves.", "Make them the &lsquo;tracker&rsquo;: they colour the habit boxes.", "Agree on a reward together, before you start."]),
            ("Ages 12+", ["Ask for their opinion first, before you share yours.", "&ldquo;What&rsquo;s one thing at home you&rsquo;d change if you could?&rdquo;", "Let them own a goal fully, including the plan and dates.", "Keep it short. Teenagers will join a 20-minute meeting, not a 2-hour one."])]
    p.append(gpage(title("Getting kids involved", "What to say at each age") + '<div class="stack grow">' +
                   "".join(f'<div class="card age"><h3>{a}</h3><ul>{"".join(f"<li>{x}</li>" for x in xs)}</ul></div>' for a, xs in ages) + '</div>'
                   '<div class="note">If a child says &ldquo;I don&rsquo;t know&rdquo;, offer two choices: &ldquo;Would you rather learn to cook pancakes or learn to swim further?&rdquo;</div>'))
    pairs = [("Be healthier", "Walk together for 20 minutes after dinner on Mondays, Wednesdays and Fridays."),
             ("Spend more time together", "Family game night every Friday, phones in the basket."),
             ("Save money", "Put aside 50 a week for a family trip in August."),
             ("Read more", "Read for 15 minutes before bed, five nights a week."),
             ("Be more organised", "A 10-minute tidy-up with music every evening at 7.")]
    p.append(gpage(title("How to write a goal that sticks", "Vague goals are wishes. Clear goals are plans.") +
                   '<div class="vs grow"><div class="dh">Vague</div><div class="dh">Clear</div>' + "".join(f'<div class="vg">{a}</div><div class="cl">{b}</div>' for a, b in pairs) + '</div>'
                   '<div class="card"><h3>The quick test</h3><ul class="tick"><li><b>What</b> exactly will we do?</li><li><b>When</b> and how often?</li><li><b>Who</b> is in charge of reminding everyone?</li><li>Could a 7-year-old <b>tell</b> whether we did it this week?</li></ul>'
                   '<p class="small">If you can answer all four, it&rsquo;s a good goal. Write it on page 6 of your planner.</p></div>'))
    ideas = {"Together time": ["Family game night every week", "One day trip every month", "Cook Sunday breakfast together", "A screen-free evening each week", "Visit grandparents once a month", "Learn a family song or dance"],
             "Health": ["Walk after dinner three times a week", "Lights out by 9 on school nights", "Drink water with every meal", "Try one new vegetable a month", "Family bike ride on Saturdays", "Fruit as the after-school snack"],
             "Home": ["10-minute tidy-up every evening", "Clear one cupboard a month", "Plan meals every Sunday", "Everyone makes their own bed", "Plant and look after a small garden", "Fix one broken thing a month"],
             "Money": ["Save for one big family trip", "No-spend weekend once a month", "Kids get a savings jar", "Cook at home five nights a week", "Sell or give away things we don&rsquo;t use", "Track spending with the budget page"],
             "Learning": ["Read together 15 minutes a day", "Library visit every two weeks", "Learn 50 words of a new language", "Each person learns one new skill", "A family museum day each season", "Kids teach parents something"],
             "Kindness": ["Help a neighbour once a month", "Say one kind thing at dinner", "Write thank-you notes", "Give away one toy for every new one", "Volunteer together twice this year", "Call a relative every Sunday"]}
    p.append(gpage(title("36 family goal ideas", "Borrow, change or combine them. Pick three.") +
                   '<div class="ideas grow">' + "".join(f'<div class="card"><h3>{k}</h3><ul>{"".join(f"<li>{x}</li>" for x in v)}</ul></div>' for k, v in ideas.items()) + '</div>'))
    kid = ["Learn to ride a bike", "Read 20 books this year", "Tie my own shoes", "Swim one length", "Make my own breakfast", "Learn 10 times tables",
           "Keep my room tidy for a week", "Learn to whistle", "Help cook dinner once a week", "Save my pocket money for a toy", "Draw something every day for a month", "Learn a magic trick",
           "Be brave and try a new food", "Water the plants every Saturday", "Learn to ride a scooter", "Write a letter to a grandparent"]
    p.append(gpage(title("16 kid-sized goals", "Small, fun and easy to see when they&rsquo;re done.") +
                   '<div class="kg grow">' + "".join(f'<div class="kgi"><span class="box"></span>{k}</div>' for k in kid) + '</div>'
                   '<div class="card"><h3>Make it feel like a game</h3><p class="small">Use stickers on the Kids&rsquo; Goals page, colour one box per step on the habit tracker, and agree on the reward before you start. Celebrate halfway, not only at the end.</p></div>'))
    p.append(gpage(title("Example: our three goals", "This is how a filled-in page can look.") + '<div class="goals ex">' +
                   "".join(f'''<div class="goal"><div class="gn">{i}</div><div class="gb"><b>Goal {i}</b><div class="exl">{hand(g)}</div><small>Why it matters to us</small><div class="exl">{hand(w)}</div>
                   <small>Who is in charge of what</small><div class="exl">{hand(c)}</div></div></div>''' for i, (g, w, c) in enumerate([
                       ("Family game night every Friday, phones in the basket", "We miss talking to each other. Fridays feel rushed.", "Dad: phone basket. Ama: picks the game. Leo: snacks."),
                       ("Walk together after dinner, Mon, Wed and Fri", "Mum wants more energy. The kids sleep better after.", "Mum: reminds us at 6:30. Leo: colours the habit tracker."),
                       ("Save for a beach trip in August", "We haven&rsquo;t had a holiday together in two years.", "Ama: savings tracker. Dad: books the trip by May.")], 1)) + '</div>'))
    p.append(gpage(title("Example: a monthly page", "Keep it short. Big events first, then the small reminders.") + f'''
    <div class="exmonth"><div class="card"><h3>Top 3 goals this month</h3><div class="exl">{hand("✓ 4 Friday game nights")}</div><div class="exl">{hand("✓ Walks Mon/Wed/Fri (missed one week, fine!)")}</div><div class="exl">{hand("Put 200 in the trip jar")}</div></div>
    <div class="card"><h3>Family focus</h3><div class="exl">{hand("Less shouting in the morning")}</div><div class="exl">{hand("Pack school bags the night before")}</div></div>
    <div class="card"><h3>Notes &amp; reminders</h3><div class="exl">{hand("12th: Leo&rsquo;s birthday party")}</div><div class="exl">{hand("20th: school photos")}</div><div class="exl">{hand("Pay water bill by 25th")}</div></div>
    <div class="card"><h3>Monthly check-in: what got in the way?</h3><div class="exl">{hand("Late dinners on Wednesdays. Moving the walk to before dinner.")}</div><div class="exl">{hand("Our month: ★★★★☆")}</div></div></div>
    <div class="card grow"><h3>Tips for your monthly pages</h3><ul class="tick spread"><li>Write birthdays, school dates and bills in the calendar first.</li>
    <li>Copy your three goals into &ldquo;Top 3 goals&rdquo;, using this month&rsquo;s small step.</li><li>Use one colour per person, so everyone can find their plans.</li>
    <li>Tick things off. Seeing progress is what keeps families going.</li><li>Missed something? Cross it out and move on. It&rsquo;s a plan, not a test.</li></ul></div>'''))
    p.append(gpage(title("Keeping it going", "The two small routines that make the year work.") + '''
    <div class="grid2"><div class="card"><h3>Sunday reset · 10 minutes</h3><ol><li>Fill this week&rsquo;s Weekly Family Planner.</li><li>Choose dinners and write the grocery list.</li><li>Check the chore chart and habit tracker.</li><li>Pick one thing to look forward to.</li></ol></div>
    <div class="card"><h3>Monthly check-in · 15 minutes</h3><ol><li>Read your three goals out loud.</li><li>Answer the five check-in questions.</li><li>Colour the savings tracker.</li><li>Plan next month&rsquo;s big dates.</li></ol></div></div>
    <div class="card grow"><h3>When things slip (they will)</h3><ul class="tick spread"><li><b>Missed a week?</b> Don&rsquo;t restart. Just do this week.</li><li><b>Goal too big?</b> Make it smaller. Twice a week is better than never.</li><li><b>Kids lost interest?</b> Change the reward, or let them pick a new goal.</li><li><b>Whole month gone?</b> Use the next Monthly Check-in page as your fresh start.</li><li><b>Still not working by April?</b> Swap the goal. A good plan changes.</li></ul></div>'''))
    p.append(gpage(f'''<div class="center"><img class="thx" src="{MIRA}" alt=""><h2 class="title">You&rsquo;re ready</h2>
    <p class="lead">Print your planner, pick an evening, and start your Family Reset.</p>
    <p class="small">Thank you for supporting {BRAND}, a small family-run studio.<br>If the planner helps your family, a short review on Whop means a lot to us.</p></div>'''))
    return p


# ---------------------------------------------------------------- CSS
CSS = f"""
@page {{ size: SIZE; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; font-family: 'DM Sans', 'Inter', sans-serif; color: {INK}; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.page {{ width: 100%; height: 100vh; padding: 0.5in 0.6in 0.5in; position: relative; page-break-after: always; background: #fff; overflow: hidden; border-top: 12px solid {TEAL}; }}
.pb {{ height: 100%; display: flex; flex-direction: column; min-height: 0; }}
.pb > * {{ flex: none; }} .grow, .pb > .grow {{ flex: 1 1 0; min-height: 0; }}
footer {{ position: absolute; bottom: 0.2in; left: 0; right: 0; text-align: center; font-size: 8pt; color: {MUTED}; }}
h1,h2,h3 {{ margin: 0; }}
.title {{ font-family: 'Lora', serif; font-weight: 700; font-size: 23pt; color: {TEAL}; text-align: center; margin-bottom: 2px; }}
.sub {{ text-align: center; color: {MUTED}; font-size: 10.5pt; margin: 2px 0 12px; }}
.center {{ text-align: center; margin: auto 0; }}
.lead {{ font-size: 13pt; line-height: 1.45; }} .small {{ font-size: 10pt; color: {MUTED}; line-height: 1.5; }}
small {{ color: {MUTED}; font-size: 9pt; }}
.fill {{ flex: 1 1 0; min-height: 0.3in; overflow: hidden; }} .fill .ln {{ flex: none; }}
.ln {{ border-bottom: 1.3px solid {LINE}; }}
.bigline {{ border-bottom: 1.5px solid {INK}; height: 0.75in; margin-bottom: 6px; }} .bigline.sm {{ height: 0.5in; margin-bottom: 10px; }}
.card {{ border: 1.5px solid {LINE}; border-radius: 10px; padding: 9px 13px; margin-bottom: 10px; background: #fff; display: flex; flex-direction: column; }}
.card h3 {{ font-size: 10.5pt; color: {TEAL}; margin-bottom: 3px; font-weight: 700; }}
.card.sm {{ padding: 6px 11px; }}
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }} .grid2 > .card {{ margin-bottom: 0; }} .grid2 {{ margin-bottom: 10px; }}
.grid3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-top: 10px; }} .grid3 .card {{ margin: 0; }}
.note {{ background: {SOFT}; border-left: 4px solid {TEAL}; padding: 9px 13px; font-size: 10pt; margin-top: 10px; border-radius: 4px; line-height: 1.45; }}
.chk {{ display: flex; align-items: flex-end; gap: 10px; border-bottom: 1.3px solid {LINE}; padding: 0 0 4px; min-height: 0.46in; font-size: 10pt; }}
.chk.mini {{ min-height: 0.3in; }} .chk.qk {{ min-height: 0.5in; font-size: 9.5pt; color: {MUTED}; }}
.box {{ width: 15px; height: 15px; border: 1.8px solid {INK}; border-radius: 3px; flex: none; }}
/* cover */
.cover {{ background: {SAND}; border-top: 0; display: flex; align-items: center; justify-content: center; }}
.cvin {{ text-align: center; max-width: 6in; }}
.cover h1 {{ font-family: 'Lora', serif; font-size: 104pt; color: {CORAL}; line-height: 1; font-weight: 700; }}
.cover h1.g {{ font-size: 46pt; line-height: 1.1; color: {TEAL}; margin-bottom: 16px; }}
.cover h2 {{ font-family: 'Lora', serif; font-size: 27pt; color: {TEAL}; margin: 8px 0 16px; }}
.badge {{ display: inline-block; font-size: 8.5pt; letter-spacing: 1.8px; border: 1.5px solid {TEAL}; color: {TEAL}; padding: 5px 13px; border-radius: 20px; margin-bottom: 24px; font-weight: 700; }}
.dots i {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; margin: 16px 5px; background: {TEAL}; }}
.dots i:nth-child(2) {{ background: {CORAL}; }} .dots i:nth-child(3) {{ background: #f2b134; }} .dots i:nth-child(4) {{ background: #6c8ebf; }}
.from {{ display: inline-flex; align-items: center; gap: 14px; margin-top: 26px; text-align: left; background: #fff; border-radius: 60px; padding: 8px 22px 8px 8px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }}
.from img {{ width: 0.95in; height: 0.95in; border-radius: 50%; object-fit: cover; border: 3px solid {TEAL}; }}
.from b {{ display: block; font-size: 11.5pt; color: {TEAL}; }} .from span {{ font-size: 9.5pt; color: {MUTED}; }}
.thx {{ width: 1.6in; height: 1.6in; border-radius: 50%; object-fit: cover; border: 4px solid {TEAL}; margin-bottom: 18px; }}
/* how-to & toc */
.how {{ display: flex; flex-direction: column; gap: 7px; margin: 4px 0 10px; }}
.step {{ display: flex; gap: 13px; align-items: center; border: 1.5px solid {LINE}; border-radius: 10px; padding: 7px 13px; }}
.step p {{ margin: 0; font-size: 11pt; line-height: 1.35; }}
.sn {{ flex: none; width: 0.38in; height: 0.38in; border-radius: 50%; background: {TEAL}; color: #fff; font: 700 13pt 'Lora', serif; display: flex; align-items: center; justify-content: center; }}
.pn {{ display: flex; justify-content: space-between; font-size: 10.5pt; margin: 6px 0 10px; }}
.toc {{ flex: 1 1 0; display: flex; flex-direction: column; justify-content: space-between; padding: 4px 0; }}
.tr {{ display: flex; align-items: baseline; gap: 8px; font-size: 11.5pt; }}
.tn {{ font-weight: 700; }} .td {{ color: {MUTED}; font-size: 9.5pt; }}
.dl {{ flex: 1; border-bottom: 1.5px dotted #9aa3ad; }} .tp {{ color: {CORAL}; font-weight: 700; min-width: 0.5in; text-align: right; }}
a.lk, .mini a {{ color: inherit; text-decoration: none; }}
/* values / goals */
.chips {{ display: flex; flex-wrap: wrap; gap: 7px; justify-content: center; margin-bottom: 12px; }}
.chip {{ border: 1.8px solid {TEAL}; color: {TEAL}; border-radius: 22px; padding: 4px 13px; font-size: 10.5pt; }}
.vals {{ display: flex; flex-direction: column; gap: 8px; }}
.vrow {{ flex: 1; display: flex; gap: 12px; border: 1.5px solid {LINE}; border-radius: 10px; padding: 8px 12px; }}
.vn {{ flex: none; width: 0.34in; height: 0.34in; border-radius: 50%; border: 2px solid {CORAL}; color: {CORAL}; font: 700 11pt 'Lora', serif; display: flex; align-items: center; justify-content: center; }}
.vb {{ flex: 1; display: flex; flex-direction: column; }}
.goals {{ flex: 1 1 0; display: flex; flex-direction: column; gap: 10px; }}
.goal {{ flex: 1; display: flex; gap: 14px; border: 1.5px solid {LINE}; border-radius: 12px; padding: 11px 13px; }}
.gn {{ background: {CORAL}; color: #fff; width: 0.52in; height: 0.52in; border-radius: 50%; font: 700 19pt 'Lora', serif; display: flex; align-items: center; justify-content: center; flex: none; }}
.gb {{ flex: 1; display: flex; flex-direction: column; justify-content: space-between; }}
.gm {{ display: flex; justify-content: space-between; font-size: 9.5pt; color: {MUTED}; margin-top: 6px; }}
.quarters {{ grid-template-rows: 1fr 1fr; margin: 0; }}
/* calendars */
.yg {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px 26px; align-content: space-evenly; }}
.mini b {{ font-size: 12pt; color: {CORAL}; font-family: 'Lora', serif; }}
.mg {{ display: grid; grid-template-columns: repeat(7, 1fr); font-size: 9.5pt; text-align: center; gap: 5px 2px; margin-top: 4px; }}
.mg .dh {{ color: {TEAL}; font-weight: 700; }}
.dgrid {{ display: grid; grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(4, 1fr); gap: 9px; }} .dgrid .card {{ margin: 0; }}
.mon {{ font-size: 27pt; color: {CORAL}; }}
.cal {{ display: grid; grid-template-columns: repeat(7, 1fr); border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; margin-top: 8px; }}
.cal .dh {{ background: {TEAL}; color: #fff; font-size: 9pt; font-weight: 700; text-align: center; padding: 4px 0; border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; }}
.dc {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; padding: 3px 6px; font-size: 9.5pt; font-weight: 700; }}
/* weekly */
.wk {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: repeat(4, 1fr); gap: 8px 12px; }}
.wd {{ border: 1.5px solid {LINE}; border-radius: 8px; padding: 6px 10px; display: flex; flex-direction: column; }} .wd b {{ font-size: 10pt; color: {TEAL}; }}
.wd.focus {{ background: {SOFT}; }} .wd .b2 {{ margin-top: 6px; }}
/* meeting / agreement */
.rule {{ display: flex; align-items: flex-end; gap: 10px; flex: 1; }} .rule .ln {{ flex: 1; }}
.rn {{ color: {CORAL}; font: 700 12pt 'Lora', serif; width: 0.25in; }}
.sigs {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px 16px; }} .sig {{ border-bottom: 1.5px solid {INK}; height: 0.45in; }}
/* tables */
.ch {{ display: grid; grid-template-columns: 1.7fr repeat(7, 0.6fr); grid-template-rows: 0.38in; grid-auto-rows: 1fr; border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; }}
.ch > div {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; font-size: 10pt; display: flex; align-items: center; padding: 0 7px; }}
.ch .dh, .lg .dh, .bud .dh, .meals .dh, .vs .dh {{ background: {TEAL}; color: #fff; font-weight: 700; font-size: 9.5pt; justify-content: center; }}
.ch .cn {{ font-weight: 700; }}
.mealwrap {{ display: grid; grid-template-columns: 1.7fr 1fr; gap: 12px; }}
.meals {{ display: grid; grid-template-columns: 0.55in 1fr 1fr 1fr; grid-template-rows: 0.36in repeat(7, 1fr); border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; }}
.meals > div {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; display: flex; align-items: center; }}
.meals .md {{ font-weight: 700; font-size: 10pt; justify-content: center; background: {SOFT}; color: {TEAL}; }}
.groc {{ justify-content: space-between; margin: 0; }} .groc h3 {{ color: {CORAL}; font-size: 11pt; }} .groc .chk {{ min-height: 0; padding-top: 6px; }}
.ht {{ display: flex; flex-direction: column; justify-content: space-between; padding: 2px 0; }}
.hr {{ display: grid; grid-template-columns: 1.25in repeat(31, 1fr); gap: 2.5px; align-items: end; }}
.hr i {{ display: block; aspect-ratio: 1; border: 1.3px solid #8f99a4; border-radius: 3px; }}
.hh {{ text-align: center; color: {TEAL}; font-weight: 700; font-size: 7pt; }}
.hn {{ border-bottom: 1.3px solid {INK}; height: 0.3in; margin-right: 6px; }} .hn.none {{ border: 0; height: auto; font-size: 8.5pt; color: {TEAL}; font-weight: 700; }}
.svgrid {{ display: grid; grid-template-columns: repeat(5, 1fr); grid-template-rows: repeat(4, 1fr); gap: 8px; margin-bottom: 10px; }}
.sv {{ border: 2px solid {TEAL}; border-radius: 10px; display: flex; align-items: flex-end; justify-content: flex-end; padding: 5px 8px; }} .sv span {{ font-size: 9pt; color: {TEAL}; font-weight: 700; }}
.lg {{ display: grid; grid-template-columns: 0.9in 2.6fr 1.3fr 1.1in; grid-template-rows: 0.36in; grid-auto-rows: 1fr; border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; }}
.lg > div {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; display: flex; align-items: center; }}
.lg .st {{ justify-content: center; color: #9aa3ad; font-size: 13pt; letter-spacing: 1px; }}
.bucket {{ display: flex; flex-direction: column; justify-content: space-between; }}
.stack {{ display: flex; flex-direction: column; gap: 8px; }} .stack > .card {{ flex: 1; margin: 0; }}
.bud {{ display: grid; grid-template-columns: 1.5fr 1fr 1fr 1fr; grid-template-rows: 0.36in; grid-auto-rows: 0.46in; border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; margin-bottom: 10px; }}
.bud > div {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; display: flex; align-items: center; padding: 0 8px; font-size: 10pt; }}
.bud .tot {{ font-weight: 700; }}
.rate {{ text-align: center; font-size: 11pt; margin-top: 10px; font-weight: 700; color: {TEAL}; }} .rate span {{ font-size: 16pt; color: {CORAL}; letter-spacing: 4px; }}
/* guide */
.prose p {{ font-size: 11.5pt; line-height: 1.6; margin: 0 0 10px; }}
.agenda {{ display: flex; flex-direction: column; justify-content: space-between; gap: 6px; }}
.ag {{ display: flex; gap: 16px; border: 1.5px solid {LINE}; border-radius: 10px; padding: 9px 14px; align-items: center; flex: 1; }}
.at {{ flex: none; width: 1in; font: 700 12pt 'Lora', serif; color: {CORAL}; }}
.ag b {{ font-size: 11.5pt; color: {TEAL}; }} .ag p {{ margin: 3px 0 0; font-size: 10.5pt; line-height: 1.4; }}
.age ul {{ margin: 4px 0 0; padding-left: 18px; font-size: 11.5pt; line-height: 1.75; }} .ideas ul {{ margin: 6px 0 0; padding-left: 18px; font-size: 11pt; line-height: 1.95; }} .age h3 {{ font-size: 12pt; }}
.age {{ justify-content: center; }}
.vs {{ display: grid; grid-template-columns: 1fr 2.2fr; border-top: 1.5px solid {INK}; border-left: 1.5px solid {INK}; margin-bottom: 12px; }}
.vs {{ grid-template-rows: 0.36in; grid-auto-rows: 1fr; }} .vs > div {{ border-right: 1.5px solid {INK}; border-bottom: 1.5px solid {INK}; padding: 9px 13px; font-size: 12pt; display: flex; align-items: center; line-height: 1.4; }}
.vs .dh {{ padding: 5px; }} .vs .vg {{ color: {MUTED}; text-decoration: line-through; }} .vs .cl {{ font-weight: 500; }}
ul.tick {{ list-style: none; padding: 0; margin: 6px 0; font-size: 11.5pt; line-height: 1.9; }} ul.tick.spread {{ flex: 1; display: flex; flex-direction: column; justify-content: space-evenly; margin: 0; }} .need ul {{ flex: 1; display: flex; flex-direction: column; justify-content: space-evenly; margin: 0; }} ul.tick li::before {{ content: '✓  '; color: {TEAL}; font-weight: 700; }}
ol {{ margin: 4px 0 0; padding-left: 20px; font-size: 10.5pt; line-height: 1.7; }}
.ideas {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: repeat(3, 1fr); gap: 10px; }} .ideas .card {{ margin: 0; }}
.kg {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0 22px; align-content: space-evenly; margin-bottom: 10px; }}
.kgi {{ display: flex; gap: 11px; align-items: center; font-size: 11pt; border-bottom: 1.3px solid {LINE}; padding: 10px 0 7px; }}
.hand {{ font-family: 'Comic Relief', cursive; color: #1d4ed8; font-size: 12pt; }}
.exl {{ border-bottom: 1.3px solid {LINE}; padding: 6px 0 3px; min-height: 0.34in; }}
.exmonth {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }} .exmonth .card {{ margin: 0; }}
/* digital nav */
nav {{ position: absolute; top: 0; left: 0; right: 0; display: flex; justify-content: center; gap: 3px; padding: 3px 0.3in 0; }}
nav a {{ font-size: 7.5pt; font-weight: 700; color: #fff; background: {TEAL}; text-decoration: none; padding: 3px 6px 4px; border-radius: 0 0 6px 6px; }}
.digital .page {{ padding-top: 0.62in; }}
/* low-ink overrides */
.lowink .cover {{ background: #fff; }}
.lowink .page {{ border-top: 3px solid {INK}; }}
.lowink .cal .dh, .lowink .ch .dh, .lowink .lg .dh, .lowink .bud .dh, .lowink .meals .dh, .lowink .vs .dh {{ background: #fff; color: {INK}; }}
.lowink .note, .lowink .wd.focus, .lowink .meals .md {{ background: #fff; }}
.lowink .sn, .lowink .gn {{ background: #fff; color: {INK}; border: 2px solid {INK}; }}
.lowink .title, .lowink .card h3, .lowink .wd b, .lowink .mini b, .lowink .mon, .lowink .cover h1, .lowink .cover h2 {{ color: {INK}; }}
.lowink .dots, .lowink .from img, .lowink .thx {{ display: none; }}
.lowink .from {{ box-shadow: none; border: 1.5px solid {LINE}; padding: 8px 22px; }}
"""


def render(pages, size, out, body_cls=""):
    html = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS.replace('SIZE', size)}</style></head><body class='{body_cls}'>{''.join(pages)}</body></html>"
    hp = os.path.join(OUT, "_tmp.html")
    open(hp, "w").write(html)
    raw = out.replace(".pdf", "_raw.pdf")
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={raw}", f"file://{hp}"], check=True, capture_output=True)
    subprocess.run(["gs", "-q", "-sDEVICE=pdfwrite", "-dPDFSETTINGS=/printer", "-dNOPAUSE", "-dBATCH", f"-sOutputFile={out}", raw], check=True)
    os.remove(raw)
    print("wrote", os.path.basename(out), len(pages), "pages")


if __name__ == "__main__":
    for size, tag in (("letter", "Letter"), ("A4", "A4")):
        DIGITAL = False
        render(planner_pages("color"), size, os.path.join(OUT, f"2027_Family_Planner_Colour_{tag}.pdf"))
        render(planner_pages("lowink"), size, os.path.join(OUT, f"2027_Family_Planner_LowInk_{tag}.pdf"), "lowink")
        render(guide_pages(), size, os.path.join(OUT, f"Family_Reset_Guide_{tag}.pdf"))
    DIGITAL = True
    render(planner_pages("digital"), "letter", os.path.join(OUT, "2027_Family_Planner_Digital_iPad.pdf"), "digital")
