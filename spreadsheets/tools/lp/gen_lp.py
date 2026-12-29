"""Sheetsmith spec generator: All-in-One Life Planner (10 tabs)."""
import copy, datetime as dt, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

MOCHA, CLAY, SAGE, SAND, CLAY_L, SAGE_L, WHITE = "4A3A33", "B05A43", "B4C5A5", "F4EBE1", "F8E4DC", "EAF0E4", "FFFFFF"
C.configure(INK="40322C", DARK=(MOCHA, CLAY), MAIN=MOCHA, SUBC=SAND, BORDER="E5DBD1", CALC="FCF9F5")
from common import cell, bold, note, bad_input, date_of, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, CA_T, EV_T, TA_T, LG_T, ME_T, MO_T, GO_T = ("Start Here", "Dashboard", "Setup", "Calendar", "Events", "Tasks", "Daily Log", "Meals", "Money", "Goals")
q = lambda t: f"'{t}'"
SET, CA, EV, TA, LG, ME, MO, GO = (q(t) for t in (SET_T, CA_T, EV_T, TA_T, LG_T, ME_T, MO_T, GO_T))
NAMES = ["TD", "NAME", "WORD", "MON", "WATER", "SLEEP", "LOG0", "ROT", "MS", "WS", "TI", "CYC", "YR", "NHAB"]
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(NAMES)}
F0, NE, NT, NL, NX, NC, NG, NP, NA, NH, NB = 6, 150, 150, 366, 400, 16, 10, 60, 8, 8, 40
EZ, TZ, LZ, XZ = F0 + NE - 1, F0 + NT - 1, F0 + NL - 1, F0 + NX - 1
CZ = F0 + NC - 1                  # Money: last category row
P0 = F0 + NG + 4                  # Goals: first step row
A0, H0 = 16, 27                   # Setup: first area row, first habit row
M, BIG = "$#,##0", "9000000000"
TICK, TIME = "✓", "h:mm AM/PM"
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
ev = lambda c: f"{EV}!${c}${F0}:${c}${EZ}"
ta = lambda c: f"{TA}!${c}${F0}:${c}${TZ}"
lg = lambda c: f"{LG}!${c}${F0}:${c}${LZ}"
mx = lambda c: f"{MO}!${c}${F0}:${c}${XZ}"
ticked = lambda x: f'AND({x}<>"",{x}<>FALSE)'
AREAS = f"{SET}!$B${A0}:$B${A0 + NA - 1}"


def default_data():
    ev_ = [((2027, 1, 6), .75, "Trash and recycling out", "Home", "Weekly", None), ((2027, 1, 1), None, "Rent due", "Money", "Monthly", None), ((2027, 1, 20), None, "Credit card due", "Money", "Monthly", None), ((2027, 1, 28), None, "Phone and internet due", "Money", "Monthly", None),
           ((1990, 6, 21), None, "Casey's birthday", "Family", "Yearly", "Likes books and coffee"), ((1961, 6, 30), None, "Dad's birthday", "Family", "Yearly", None), ((2016, 7, 9), None, "Our anniversary", "Family", "Yearly", None), ((1992, 11, 3), None, "Sam's birthday", "Friends", "Yearly", None), ((1964, 3, 12), None, "Mom's birthday", "Family", "Yearly", None),
           ((2027, 6, 1), .75, "Yoga class", "Health", "Weekly", "Bring mat"), ((2027, 6, 3), 9.5 / 24, "Team meeting", "Work", "Weekly", None), ((2027, 6, 5), 10 / 24, "Farmers market", "Home", "Weekly", None), ((2027, 6, 8), 14 / 24, "Dentist", "Health", None, None), ((2027, 6, 11), 19 / 24, "Movie night with Sam", "Friends", None, None),
           ((2027, 6, 15), 12.5 / 24, "Lunch with Priya", "Friends", None, None), ((2027, 6, 17), 15 / 24, "Project review", "Work", None, None), ((2027, 6, 18), 18.5 / 24, "Date night", "Family", None, "Table for two at 6:30"), ((2027, 6, 21), 17.5 / 24, "Birthday dinner for Casey", "Family", None, None), ((2027, 6, 24), 8.25 / 24, "Car service", "Home", None, None),
           ((2027, 6, 26), 11 / 24, "Kids' swim meet", "Family", None, None), ((2027, 7, 4), None, "Cookout at Mom and Dad's", "Family", None, None), ((2027, 7, 12), 9 / 24, "Yearly checkup", "Health", None, None), ((2027, 7, 23), None, "Beach week starts", "Family", None, None)]
    ta_ = [("Book beach house deposit", "Family", (2027, 6, 14), "High", None), ("Finish slides for project review", "Work", (2027, 6, 16), "High", None), ("Order Casey's gift", "Family", (2027, 6, 17), "High", None), ("Call about the leaky tap", "Home", (2027, 6, 15), "Medium", None), ("Pay swim club fees", "Money", (2027, 6, 18), "Medium", None),
           ("Refill allergy medicine", "Health", (2027, 6, 19), "Medium", None), ("Clean out the garage", "Home", (2027, 6, 27), "Low", None), ("Back up photos", "Me", None, "Low", None), ("Update resume", "Work", (2027, 7, 10), "Low", None), ("Buy sunscreen and hats", "Family", (2027, 7, 16), "Medium", None), ("Pick paint for the hallway", "Home", None, "Medium", None),
           ("Renew library card", "Me", (2027, 6, 10), "Low", TICK), ("Send birthday card to Dad", "Family", (2027, 6, 24), "Medium", None), ("Submit expense report", "Work", (2027, 6, 11), "High", TICK), ("Book dentist", "Health", (2027, 6, 4), "Medium", TICK), ("Change air filter", "Home", (2027, 6, 5), "Low", TICK), ("Return online order", "Money", (2027, 6, 9), "Medium", TICK)]
    log = []
    rate = [88, 74, 69, 82, 61, 54, 77, 90]
    d0 = dt.date(2027, 1, 1)
    notes = {165: "Slow morning, good coffee", 164: "Finished my book", 163: "Long walk with Sam", 161: "Movie night was so fun", 160: "Rainy day, cozy soup"}
    for i in range(NL):
        d = d0 + dt.timedelta(i)
        if d > dt.date(2027, 6, 15):
            log.append((None,) * 12)
            continue
        z = [(i * 37 + k * 53 + (i * i) % 17 * 5 + (k * i) % 11 * 7) % 100 for k in range(8)]
        t = [TICK if z[k] < rate[k] + i // 20 or (i > 156 and k in (0, 3, 7)) else None for k in range(8)]
        if d == dt.date(2027, 6, 15):
            t = [TICK, TICK, None, TICK, None, None, TICK, None]
        a = (i * 29 + (i * i) % 13 * 3) % 100
        log.append((*t, 5 + a % 4 if d != dt.date(2027, 6, 15) else 4, 6 + (a % 5) * .5, 3 + (a % 7 > 1) + (a % 7 > 4), notes.get(i)))
    x = []
    for m in range(1, 7):
        g = lambda *a: x.append((dt.date(2027, m, a[0]), *a[1:]))
        w = (m * 17) % 23
        g(1, "Paycheck", "Paycheck", 2450), g(1, "Rent", "Rent", 1450), g(2, "Move to savings", "Savings", 300), g(4, "Grocery store", "Groceries", 128.4 + w), g(5, "Gas", "Gas and car", 46.2), g(6, "Farmers market", "Groceries", 34.5), g(8, "Dentist copay" if m == 6 else "Pharmacy", "Health", 40 if m == 6 else 18.75), g(9, "Lunch out", "Eating out", 27.8 + w / 2), g(11, "Grocery store", "Groceries", 141.15 - w), g(11, "Movie tickets" if m == 6 else "Bowling", "Fun", 32), g(13, "Streaming", "Subscriptions", 16.99), g(14, "Swim club" if m > 4 else "School supplies", "Kids", 45)
        if m < 6:
            g(15, "Paycheck", "Paycheck", 2450), g(16, "Electric and water", "Utilities", 164.2 + w), g(18, "Grocery store", "Groceries", 136.9), g(19, "Gas", "Gas and car", 44.1), g(20, "Dinner out", "Eating out", 68.4), g(22, "Clothes", "Shopping", 58 + w), g(25, "Grocery store", "Groceries", 119.75), g(28, "Phone and internet", "Phone and internet", 125), g(28, "Etsy shop sales", "Side income", 180 + 5 * w)
    x = [((d.year, d.month, d.day), a, b, round(c, 2), None) for d, a, b, c in sorted(x, key=lambda z: z[0])]
    cats = [("Paycheck", "Income", 4900), ("Side income", "Income", 200), ("Rent", "Spending", 1450), ("Utilities", "Spending", 180), ("Phone and internet", "Spending", 125), ("Groceries", "Spending", 560), ("Eating out", "Spending", 120), ("Gas and car", "Spending", 140), ("Health", "Spending", 60), ("Kids", "Spending", 100), ("Fun", "Spending", 80), ("Shopping", "Spending", 100), ("Subscriptions", "Spending", 20), ("Savings", "Savings", 300)]
    goals = [("Run a 5K", "Health", (2027, 9, 18), "New running shoes"), ("Save $3,600 for a trip", "Money", (2027, 12, 31), "Beach week 2028"), ("Read 24 books", "Me", (2027, 12, 31), "A new reading lamp"), ("Refresh the hallway", "Home", (2027, 8, 15), "Framed family photos"), ("Get a promotion", "Work", (2027, 11, 30), "A weekend away")]
    steps = [("Run a 5K", "Buy running shoes", (2027, 5, 1), TICK), ("Run a 5K", "Run 1 mile without stopping", (2027, 5, 31), TICK), ("Run a 5K", "Run 2 miles", (2027, 7, 10), None), ("Run a 5K", "Sign up for the race", (2027, 7, 31), None), ("Save $3,600 for a trip", "Set up a monthly transfer", (2027, 1, 5), TICK), ("Save $3,600 for a trip", "Reach $900", (2027, 3, 31), TICK), ("Save $3,600 for a trip", "Reach $1,800", (2027, 6, 30), TICK), ("Save $3,600 for a trip", "Reach $3,600", (2027, 12, 31), None),
             ("Read 24 books", "First 6 books", (2027, 3, 31), TICK), ("Read 24 books", "12 books", (2027, 6, 30), None), ("Read 24 books", "24 books", (2027, 12, 31), None), ("Refresh the hallway", "Pick a paint color", (2027, 6, 20), None), ("Refresh the hallway", "Paint the walls", (2027, 7, 18), None), ("Refresh the hallway", "Hang the photos", (2027, 8, 15), None),
             ("Get a promotion", "Ask my manager what it takes", (2027, 2, 15), TICK), ("Get a promotion", "Lead one project", (2027, 6, 30), TICK), ("Get a promotion", "Write down my wins", (2027, 9, 30), None), ("Get a promotion", "Have the talk", (2027, 11, 15), None)]
    B = ["Oatmeal and berries", "Eggs and toast", "Yogurt and granola", "Smoothie", "Oatmeal and banana", "Pancakes", "Bagels and fruit"]
    Lu = ["Leftovers", "Turkey wraps", "Big salad", "Soup and bread", "Leftovers", "Grilled cheese", "Sandwiches"]
    Di = [["Taco bowls", "Baked salmon", "Pasta and salad", "Stir-fry", "Pizza night", "Burgers", "Roast chicken"], ["Chili", "Sheet-pan sausage", "Chicken fajitas", "Veggie curry", "Takeout", "Grilled shrimp", "Pot roast"], ["Lemon chicken", "Bean burritos", "Spaghetti", "Fried rice", "Pizza night", "Kebabs", "Lasagna"], ["Tomato soup", "Turkey meatballs", "Fish tacos", "Pad Thai", "Takeout", "BBQ ribs", "Baked ziti"]]
    me = [[B[(k + w) % 7] for k in range(7)] if j == 0 else [Lu[(k + w) % 7] for k in range(7)] if j == 1 else Di[w] for w in range(4) for j in range(3)]
    return {"name": "Alex", "today": (2027, 6, 15), "word": "Simplify", "mon": "Sunday", "water": 8, "sleep": 8, "log0": (2027, 1, 1), "rot": 4, "show": None, "areas": ["Home", "Family", "Work", "Health", "Money", "Friends", "Me", None],
            "habits": ["Make the bed", "Move for 30 minutes", "Read 10 pages", "Take vitamins", "No phone in bed", "Write in journal", "Tidy for 10 minutes", "Drink water first"], "ev": ev_ + [(None,) * 6] * (NE - len(ev_)), "ta": ta_ + [(None,) * 5] * (NT - len(ta_)), "log": log, "x": x + [(None,) * 5] * (NX - len(x)), "cats": cats + [(None,) * 3] * (NC - len(cats)),
            "goals": goals + [(None,) * 4] * (NG - len(goals)), "steps": steps + [(None,) * 4] * (NP - len(steps)), "me": me,
            "shop": [("Ground beef", "1 lb", TICK), ("Tortillas", "2 packs", TICK), ("Salmon", "4 pieces", None), ("Pasta", "1 box", None), ("Salad greens", "2 bags", None), ("Bell peppers", "4", None), ("Berries", "2 boxes", None), ("Eggs", "1 dozen", TICK), ("Milk", "1 gallon", None), ("Pizza dough", "2", None), ("Coffee", "1 bag", None)] + [(None,) * 3] * (NB - 11)}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your name, your habits and the areas of your life.", "2. Events: birthdays, bills and appointments. Pick a repeat once and it fills your calendar.", "3. Tasks: everything you need to do, with a due date and priority.", "4. Daily Log: tick your habits, and note your water, sleep and mood.", "5. Money and Meals: your budget, and dinners that rotate by themselves.", "6. Goals: break each goal into small steps and tick them off.", "7. Dashboard: open it each morning to see your day. Calendar shows your month and week."]
    tips = [("Start small", "Use one or two tabs in the first week. Add more when it feels easy."), ("Repeating events", "Yearly, Monthly and Weekly events show up on Calendar on their own."), ("Ticks", "Pick the tick from the list, or type an x."), ("Meals", "Plan up to 4 weeks once. They rotate through the year."), ("Streaks", "Today doesn't break a streak until the day is over."), ("Your data", "It stays in your own Google Drive. Think twice before sharing the file."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: done or on track."), (CLAY_L, "Blush: today, or coming up soon."), (WARN, "Red: late, over budget, or something to check.")]
    return C.start_tab(START, "ALL-IN-ONE LIFE PLANNER", "Your calendar, tasks, habits, meals, money and goals in one calm place.", steps, tips, colors, "Thank you for your purchase! One day at a time.", MOCHA, CLAY, CLAY_L, CLAY)


def set_tab(data):
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."), ("My word for the year", "word", None, "A little reminder for your Dashboard."), ("My week starts on", "mon", None, "Sunday or Monday."), ("Water goal (glasses)", "water", "0", "Your log turns green when you reach it. Blank = 8."), ("Sleep goal (hours)", "sleep", "0", "Blank = 8."),
            ("Daily Log starts on", "log0", DATE_FMT, "Blank = January 1 this year. It covers 366 days."), ("Weeks in my meal plan", "rot", "0", "1 to 4. Blank = 4.")]
    f, fm, at = [cell("B4", "Setting"), cell("C4", "Yours"), cell("D4", "Note")], [], {}
    for k, (lab, kk, fmt, n) in enumerate(rows):
        r = 5 + k
        put(f, r, "BCD", [lab, data[kk], n])
        at[kk] = f"C{r}"
        if fmt:
            fm.append({"range": f"C{r}", "format": fmt})
    put(f, A0 - 1, "BC", ["Areas of my life", "Open tasks"])
    f.append(cell(f"D{A0 - 1}", "Used in Events, Tasks and Goals"))
    for k in range(NA):
        r = A0 + k
        put(f, r, "B", [data["areas"][k]])
        f.append(cell(f"C{r}", f'=IF({key(f"B{r}")}="","",SUMPRODUCT(({ta("U")}=1)*({ta("T")}={key(f"B{r}")})))', "0"))
    put(f, H0 - 1, "BC", ["My habits", "Best streak"])
    f.append(cell(f"D{H0 - 1}", "Up to 8. They become the columns of your Daily Log"))
    for k in range(NH):
        r = H0 + k
        put(f, r, "B", [data["habits"][k]])
        f.append(cell(f"C{r}", f'=IF(TRIM(B{r}&"")="","",MAX({lg(col(24 + k))})&IF(MAX({lg(col(24 + k))})=1," day"," days"))'))
    vals = dict(TD=f"=IF({okd(at['today'])},INT({at['today']}),TODAY())", NAME=f'=TRIM({at["name"]}&"")', WORD=f'=TRIM({at["word"]}&"")', MON=f'=IF(LEFT({key(at["mon"])},1)="m",1,0)', WATER=f"=IF(N({at['water']})>0,{at['water']},8)", SLEEP=f"=IF(N({at['sleep']})>0,{at['sleep']},8)", LOG0=f"=IF({okd(at['log0'])},INT({at['log0']}),DATE(YEAR(R4),1,1))",
                ROT=f"=IF(N({at['rot']})>=1,MIN(4,INT({at['rot']})),4)", MS="=DATE(YEAR(R4),MONTH(R4),1)", WS="=R4-IF(R7=1,WEEKDAY(R4,2),WEEKDAY(R4))+1", TI=f"=IF(AND(R4>=R10,R4<R10+{NL}),R4-R10+1,0)", CYC="=R10-IF(R7=1,WEEKDAY(R10,2),WEEKDAY(R10))+1", YR="=YEAR(R4)", NHAB=f'=SUMPRODUCT((TRIM(B{H0}:B{H0 + NH - 1}&"")<>"")*1)')
    f += [cell(f"R{4 + i}", vals[n], DATE_FMT if n in ("TD", "LOG0", "MS", "WS", "CYC") else None) for i, n in enumerate(NAMES)]
    a, b, c, d = A0 - 1, A0 + NA - 1, H0 - 1, H0 + NH - 1
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": MOCHA, "grid_rows": d + 2, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 34, "C": 20, "D": 58, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date(at["today"]), bad_date(at["log0"])] + [bad_input(at[k]) for k in ("water", "sleep", "rot")], "validations": [{"range": at["mon"], "type": "list", "values": ["Sunday", "Monday"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": SAND}, {"range": f"B{a}:D{a}", "color": MOCHA}, {"range": f"B{c}:D{c}", "color": CLAY}, {"range": f"C{A0}:C{b}", "color": CALC}, {"range": f"C{H0}:C{d}", "color": CALC}], "borders": [{"range": "B4:D12", "color": BORDER}, {"range": f"B{a}:C{b}", "color": BORDER}, {"range": f"B{c}:C{d}", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B12", 10), bold("C5:C12", 11, CLAY, "center"), note("D5:D12", 9), head(f"B{a}:C{a}"), head(f"B{c}:C{c}"), bold(f"D{a}", 9, WHITE, "left"), bold(f"D{c}", 9, WHITE, "left"), bold(f"B{A0}:B{b}", 10), bold(f"B{H0}:B{d}", 10), {"range": f"C{A0}:C{b}", "align": "center"}, {"range": f"C{H0}:C{d}", "align": "center"}]}


def occ(D):
    """array: does each event fall on day D? (31sts and Feb 29 move to the last day of a short month)"""
    dm = f"(({ev('V')}=DAY({D}))+({ev('V')}>DAY({D}))*(DAY({D})=DAY(EOMONTH({D},0))))"
    return f"(({ev('S')}>0)*({ev('S')}<={D})*(({ev('S')}={D})+({ev('S')}<{D})*(({ev('T')}=1)*({ev('W')}=MONTH({D}))*{dm}+({ev('T')}=2)*{dm}+({ev('T')}=3)*(MOD({D}-{ev('S')},7)=0))))"


def nth(mask, keyr, k):
    return f"SUMPRODUCT(SMALL({BIG}-{mask}*({BIG}-{keyr}),{k}))"


GR0, WK0 = 7, 41                  # Calendar: first grid row; first row of the week strip


def ca_tab(data):
    f = [cell("B3", "Month to show"), cell("D3", "Type any date in a month. Blank = this month."), cell("R3", f'=IF({okd("C3")},DATE(YEAR(C3),MONTH(C3),1),{V["MS"]})', DATE_FMT), cell("R4", f"=R3-IF({V['MON']}=1,WEEKDAY(R3,2),WEEKDAY(R3))+1", DATE_FMT), cell("B5", '=UPPER(TEXT(R3,"mmmm yyyy"))'), cell("R5", f"={V['TD']}")]
    put(f, 3, "C", [data["show"]])
    dc = "BCDEFGH"
    f += [cell(f"{c}6", f'=TEXT($R$4+{i},"dddd")') for i, c in enumerate(dc)]
    fills, cfs, brd, ts = [{"range": "B6:H6", "color": CLAY}], [], [], [head("B6:H6")]
    show = lambda x: f'IF({x}>={BIG},"",IF(INDEX({ev("U")},MOD({x},1000))>0,TEXT(INDEX({ev("U")},MOD({x},1000))/1440,"h:mm AM/PM")&" ","")&INDEX({ev("D")},MOD({x},1000)))'
    for w in range(6):
        r = GR0 + 5 * w
        for i, c in enumerate(dc):
            n = 7 * w + i
            D = f"{c}{r}"
            h = col(20 + i)                # T..Z hold the sort keys
            f.append(cell(D, f"=$R$4+{n}", "d"))
            for k in range(3):
                f += [cell(f"{h}{r + 1 + k}", "=" + nth(occ(f"{c}${r}"), ev("Y"), k + 1)), cell(f"{c}{r + 1 + k}", "=" + show(f"{h}{r + 1 + k}"))]
            f += [cell(f"{h}{r + 4}", f"=SUMPRODUCT({occ(D)})"), cell(f"{c}{r + 4}", f'=IF({h}{r + 4}>3,"+ "&({h}{r + 4}-3)&" more","")')]
        rg = f"B{r}:H{r + 4}"
        brd.append({"range": rg, "color": BORDER, "inner_horizontal": False})
        cfs += [cf(rg, f"B${r}=$R$5", CLAY_L), cf(rg, f"MONTH(B${r})<>MONTH($R$3)", "EFEAE4")]
        fills += [{"range": f"B{r}:H{r}", "color": SAND}, {"range": f"B{r + 1}:H{r + 4}", "color": WHITE}]
        ts += [bold(f"B{r}:H{r}", 11, None, "left"), {"range": f"B{r + 1}:H{r + 3}", "size": 9}, note(f"B{r + 4}:H{r + 4}", 8)]
    a = WK0
    f += [cell(f"R{a}", f"={V['WS']}", DATE_FMT)]
    f += [cell(f"{c}{a}", f"=$R${a}+{i}", "ddd, mmm d") for i, c in enumerate(dc)]
    for i, c in enumerate(dc):
        h, D = col(20 + i), f"{c}${a}"
        for k in range(4):
            f += [cell(f"{h}{a + 1 + k}", "=" + nth(occ(D), ev("Y"), k + 1)), cell(f"{c}{a + 1 + k}", "=" + show(f"{h}{a + 1 + k}"))]
        for k in range(3):
            x = f"{h}{a + 5 + k}"
            f += [cell(x, "=" + nth(f"({ta('U')}=1)*({ta('S')}={D})", ta("W"), k + 1)), cell(f"{c}{a + 5 + k}", f'=IF({x}>={BIG},"",{chr(34)}▢ {chr(34)}&INDEX({ta("B")},MOD({x},1000)))')]
        for k in range(3):
            v = f"INDEX({ME}!$C$6:$I$17,MOD(INT(($R${a}-{V['CYC']})/7),{V['ROT']})*3+{k + 1},WEEKDAY({D},2))"
            f.append(cell(f"{c}{a + 8 + k}", f'=IF(TRIM({v}&"")="","",{v}&"")'))
    z = a + 10
    fills += [{"range": f"B{a}:H{a}", "color": MOCHA}, {"range": f"B{a + 5}:H{a + 7}", "color": SAGE_L}, {"range": f"B{a + 8}:H{z}", "color": CLAY_L}]
    ts += [head(f"B{a}:H{a}"), {"range": f"B{a + 1}:H{a + 7}", "size": 9}, {"range": f"B{a + 8}:H{z}", "size": 9}, bold("B3", 10), bold("C3", 11, CLAY, "center"), note("D3", 9), bold("B5", 14, CLAY)]
    f.append(cell(f"B{z + 1}", "Top: events. Green: tasks due that day. Blush: breakfast, lunch and dinner."))
    ts.append(note(f"B{z + 1}", 9))
    hid = ["R"] + [col(20 + i) for i in range(7)]
    return {"name": CA_T, "columns": [], "hide_gridlines": True, "tab_color": CLAY, "grid_rows": z + 2, "grid_cols": 26, "column_widths": dict({"A": 2.5, "I": 2.5}, **{c: 24 for c in dc}, **{c: 4 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:H2", "CALENDAR"), sub(f"B{a - 2}:H{a - 2}", "THIS WEEK", "left", SAGE_L)], "formulas": f,
            "conditional_formats": [bad_date("C3")] + cfs + [cf(f"B{a}:H{a}", f"B${a}=$R$5", CLAY)], "fills": fills, "borders": brd + [{"range": f"B{a}:H{a + 4}", "color": BORDER, "inner_horizontal": False}, {"range": f"B{a + 5}:H{a + 7}", "color": BORDER, "inner_horizontal": False}, {"range": f"B{a + 8}:H{z}", "color": BORDER, "inner_horizontal": False}, {"range": "C3", "color": BORDER}], "number_formats": [{"range": "C3", "format": DATE_FMT}], "text_styles": ts}


def ev_tab(data):
    f = [cell("B3", "For anything that repeats, type the first date and pick how often. For birthdays, use the birth date or any past year.")]
    put(f, 5, "BCDEFGHI", ["Date", "Time", "Event", "Area", "Repeats", "Note", "Next date", "When"])
    for k in range(NE):
        r = F0 + k
        d, t, n, a, rep, nt = data["ev"][k]
        put(f, r, "BCDEFG", [d, t, n, a, rep, nt])
        z = f"LEFT({key(f'F{r}')},1)"
        nx = lambda step, n0: f"EDATE(S{r},{step}*({n0}))"
        yk, mk = f"MAX(0,YEAR({V['TD']})-YEAR(S{r}))", f"MAX(0,12*(YEAR({V['TD']})-YEAR(S{r}))+MONTH({V['TD']})-MONTH(S{r}))"
        f += [cell(f"S{r}", f'=IF(AND({okd(f"B{r}")},TRIM(D{r}&"")<>""),INT(B{r}),0)'), cell(f"T{r}", f'=IF({z}="y",1,IF({z}="m",2,IF({z}="w",3,0)))'), cell(f"U{r}", f"=IF(ISNUMBER(C{r}),IF(AND(C{r}>0,C{r}<1),ROUND(C{r}*1440,0),0),0)"), cell(f"V{r}", f"=IF(S{r}=0,0,DAY(S{r}))"), cell(f"W{r}", f"=IF(S{r}=0,0,MONTH(S{r}))"), cell(f"Y{r}", f"=U{r}*1000+{k + 1}"),
              cell(f"X{r}", f'=IF(S{r}=0,"",IF(S{r}>={V["TD"]},S{r},IF(T{r}=1,IF({nx(12, yk)}>={V["TD"]},{nx(12, yk)},{nx(12, yk + "+1")}),IF(T{r}=2,IF({nx(1, mk)}>={V["TD"]},{nx(1, mk)},{nx(1, mk + "+1")}),IF(T{r}=3,{V["TD"]}+MOD(S{r}-{V["TD"]},7),"")))))'),
              cell(f"Z{r}", f'=IF(X{r}="","",X{r}*10000000+Y{r})', "0"), cell(f"H{r}", f"=X{r}", DATE_FMT), cell(f"I{r}", f'=IF(S{r}=0,"",IF(X{r}="","Past",IF(X{r}={V["TD"]},"Today",IF(X{r}={V["TD"]}+1,"Tomorrow","In "&(X{r}-{V["TD"]})&" days"))))')]
    s = f"I{F0}:I{EZ}"
    hid = list("STUVWXYZ")
    return {"name": EV_T, "columns": [], "hide_gridlines": True, "tab_color": SAGE, "grid_rows": EZ + 1, "grid_cols": 26, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 16, "C": 12, "D": 32, "E": 14, "F": 13, "G": 32, "H": 15, "I": 14, "J": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:I2", "EVENTS")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{EZ}"), eq(s, "Today", CLAY_L), eq(s, "Tomorrow", CLAY_L), cf(f"B{F0}:I{EZ}", f'$I{F0}="Past"', "EFEAE4"), cf(f"B{F0}:B{EZ}", f'AND($B{F0}="",$D{F0}<>"")', WARN)], "fills": [{"range": "B5:I5", "color": MOCHA}, {"range": f"H{F0}:I{EZ}", "color": CALC}], "borders": [{"range": f"B5:I{EZ}", "color": BORDER}],
            "validations": [{"range": f"E{F0}:E{EZ}", "type": "list_range", "source": AREAS, "strict": False}, {"range": f"F{F0}:F{EZ}", "type": "list", "values": ["Weekly", "Monthly", "Yearly"], "strict": False}], "number_formats": [{"range": f"B{F0}:B{EZ}", "format": DATE_FMT}, {"range": f"C{F0}:C{EZ}", "format": TIME}],
            "text_styles": [note("B3", 10), head("B5:I5"), {"range": f"B{F0}:C{EZ}", "align": "center"}, bold(f"D{F0}:D{EZ}", 10), {"range": f"E{F0}:F{EZ}", "align": "center"}, {"range": f"H{F0}:I{EZ}", "align": "center"}, bold(f"I{F0}:I{EZ}", 10, None, "center")]}


def ta_tab(data):
    f = [cell("B3", "Write it down, then forget about it. The Dashboard reminds you.")]
    put(f, 5, "BCDEFGH", ["Task", "Area", "Due", "Priority", "Done", "When", "Next up"])
    for k in range(NT):
        r = F0 + k
        put(f, r, "BCDEF", data["ta"][k])
        z = f"LEFT({key(f'E{r}')},1)"
        f += [cell(f"S{r}", f"=IF({okd(f'D{r}')},INT(D{r}),0)"), cell(f"T{r}", f"={key(f'C{r}')}"), cell(f"U{r}", f'=IF(TRIM(B{r}&"")="",0,IF({ticked(f"F{r}")},2,1))'), cell(f"V{r}", f'=IF({z}="h",1,IF({z}="l",3,2))'), cell(f"W{r}", f"=V{r}*1000+{k + 1}"), cell(f"X{r}", f'=IF(U{r}=1,IF(S{r}=0,99999,S{r})*100000+W{r},"")'),
              cell(f"G{r}", f'=IF(U{r}=0,"",IF(U{r}=2,"Done",IF(S{r}=0,"Any time",IF(S{r}<{V["TD"]},"Late",IF(S{r}={V["TD"]},"Today",IF(S{r}={V["TD"]}+1,"Tomorrow","In "&(S{r}-{V["TD"]})&" days"))))))'), cell(f"H{r}", f'=IF(U{r}<>1,"",COUNTIF($X${F0}:$X${TZ},"<"&X{r})+1)', "0")]
    s = f"G{F0}:G{TZ}"
    hid = list("STUVWX")
    return {"name": TA_T, "columns": [], "hide_gridlines": True, "tab_color": CLAY, "grid_rows": TZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 44, "C": 14, "D": 16, "E": 13, "F": 10, "G": 15, "H": 11, "I": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:H2", "TASKS")], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:H{TZ}", f"$U{F0}=2", GOOD), bad_date(f"D{F0}:D{TZ}"), eq(s, "Late", WARN), eq(s, "Today", CLAY_L), eq(s, "Tomorrow", CLAY_L), eq(f"E{F0}:E{TZ}", "High", CLAY_L)], "fills": [{"range": "B5:H5", "color": MOCHA}, {"range": f"G{F0}:H{TZ}", "color": CALC}], "borders": [{"range": f"B5:H{TZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{TZ}", "type": "list_range", "source": AREAS, "strict": False}, {"range": f"E{F0}:E{TZ}", "type": "list", "values": ["High", "Medium", "Low"], "strict": False}, {"range": f"F{F0}:F{TZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"D{F0}:D{TZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:H5"), bold(f"B{F0}:B{TZ}", 10), {"range": f"C{F0}:E{TZ}", "align": "center"}, bold(f"F{F0}:F{TZ}", 12, CLAY, "center"), bold(f"G{F0}:G{TZ}", 10, None, "center"), {"range": f"H{F0}:H{TZ}", "align": "center"}]}


def lg_tab(data):
    f = [cell("B3", "One line a day. Tick your habits, then add water, sleep and mood (1 = rough, 5 = great).")]
    put(f, 5, "BC", ["Date", "Day"])
    hc = [col(4 + k) for k in range(NH)]
    sc = [col(24 + k) for k in range(NH)]            # X..AE streaks, AF ticks a day
    f += [cell(f"{c}5", f'=TRIM({SET}!B{H0 + k}&"")') for k, c in enumerate(hc)]
    put(f, 5, "LMNO", ["Water", "Sleep", "Mood", "One good thing today"])
    for n in range(NL):
        r = F0 + n
        put(f, r, "DEFGHIJKLMNO", data["log"][n])
        f += [cell(f"B{r}", f"={V['LOG0']}+{n}", DATE_FMT), cell(f"C{r}", f'=TEXT(B{r},"ddd")')]
        f += [cell(f"{s}{r}", f'=IF(AND({c}$5<>"",{c}{r}<>"",{c}{r}<>FALSE),{"1" if n == 0 else f"{s}{r - 1}+1"},0)') for c, s in zip(hc, sc)]
        f.append(cell(f"AF{r}", f"=COUNTIF(X{r}:AE{r},\">0\")"))
    f += [cell("V4", f"={V['TD']}", DATE_FMT), cell("W4", f"={V['WATER']}"), cell("X4", f"={V['SLEEP']}")]
    put(f, 5, "QRSTU", ["Month", "Habits", "Sleep", "Water", "Mood"])
    B, Z = f"$B${F0}:$B${LZ}", V["TD"]
    for k in range(12):
        r = 6 + k
        f += [cell(f"V{r}", f"=EDATE(DATE(YEAR({V['LOG0']}),MONTH({V['LOG0']}),1),{k})"), cell(f"W{r}", f"=MIN(EDATE(V{r},1)-1,{Z},{V['LOG0']}+{NL - 1})"), cell(f"Q{r}", f'=TEXT(V{r},"mmm yyyy")')]
        days = f"(W{r}-MAX(V{r},{V['LOG0']})+1)"
        f.append(cell(f"R{r}", f'=IF(OR({days}<=0,{V["NHAB"]}=0),"",SUMIFS($AF${F0}:$AF${LZ},{B},">="&V{r},{B},"<="&W{r})/({days}*{V["NHAB"]}))', "0%"))
        f += [cell(f"{c}{r}", f'=IF({days}<=0,"",IFERROR(AVERAGEIFS(${s}${F0}:${s}${LZ},{B},">="&V{r},{B},"<="&W{r},${s}${F0}:${s}${LZ},">0"),""))', "0.0") for c, s in (("S", "M"), ("T", "L"), ("U", "N"))]
    hid = ["V", "W"] + sc + ["AF"]
    g = f"D{F0}:K{LZ}"
    return {"name": LG_T, "columns": [], "hide_gridlines": True, "tab_color": SAGE, "grid_rows": LZ + 1, "grid_cols": 32, "freeze": f"D{F0}", "column_widths": dict({"A": 2.5, "B": 14, "C": 7, "L": 9, "M": 9, "N": 9, "O": 36, "P": 3, "Q": 12, "R": 10, "S": 9, "T": 9, "U": 9}, **{c: 12 for c in hc}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:O2", "DAILY LOG"), sub("Q2:U2", "MONTH BY MONTH", "center", SAND)], "formulas": f,
            "conditional_formats": [cf(g, f'AND(D{F0}<>"",D{F0}<>FALSE)', SAGE), cf(f"B{F0}:C{LZ}", f"$B{F0}=$V$4", CLAY), bad_input(f"L{F0}:N{LZ}"), cf(f"N{F0}:N{LZ}", f"N($N{F0})>5", WARN), cf(f"N{F0}:N{LZ}", f"N($N{F0})>=4", GOOD), cf(f"L{F0}:L{LZ}", f"N($L{F0})>=$W$4", GOOD), cf(f"M{F0}:M{LZ}", f"N($M{F0})>=$X$4", GOOD)],
            "fills": [{"range": "B5:O5", "color": MOCHA}, {"range": f"B{F0}:C{LZ}", "color": CALC}, {"range": "Q5:U5", "color": CLAY}, {"range": "Q6:U17", "color": CALC}], "borders": [{"range": f"B5:O{LZ}", "color": BORDER}, {"range": "Q5:U17", "color": BORDER}], "row_heights": {"5": 34},
            "validations": [{"range": g, "type": "list", "values": [TICK], "strict": False}, {"range": f"N{F0}:N{LZ}", "type": "list", "values": list("12345"), "strict": False}], "number_formats": [{"range": f"L{F0}:L{LZ}", "format": "0"}, {"range": f"M{F0}:M{LZ}", "format": "0.0"}, {"range": f"N{F0}:N{LZ}", "format": "0"}],
            "text_styles": [note("B3", 10), head("B5:O5"), head("Q5:U5"), bold(f"B{F0}:C{LZ}", 10, None, "center"), bold(g, 11, MOCHA, "center"), {"range": f"L{F0}:N{LZ}", "align": "center"}, bold("Q6:Q17", 10, None, "center"), {"range": "R6:U17", "align": "center"}, bold("R6:R17", 10, CLAY, "center")]}


def me_tab(data):
    f = [cell("B3", f'="This is week "&(MOD(INT(({V["WS"]}-{V["CYC"]})/7),{V["ROT"]})+1)&" of your meal plan."'), cell("R4", f"=MOD(INT(({V['WS']}-{V['CYC']})/7),{V['ROT']})+1")]
    put(f, 5, "BCDEFGHI", ["Meal", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    for k in range(12):
        r = 6 + k
        f += [cell(f"B{r}", f"Week {k // 3 + 1}: {('Breakfast', 'Lunch', 'Dinner')[k % 3]}"), cell(f"R{r}", k // 3 + 1)]
        put(f, r, "CDEFGHI", data["me"][k])
    a = 22
    put(f, a - 1, "BCD", ["Item", "How much", "Got it"])
    put(f, a - 1, "FGH", ["Item", "How much", "Got it"])
    half = NB // 2
    for k in range(NB):
        put(f, a + k % half, "BCD" if k < half else "FGH", data["shop"][k])
    z = a + half - 1
    cnt = lambda i, g: f'SUMPRODUCT((TRIM({i}{a}:{i}{z}&"")<>"")*1)' if not g else f'SUMPRODUCT((TRIM({i}{a}:{i}{z}&"")<>"")*({g}{a}:{g}{z}<>"")*({g}{a}:{g}{z}<>FALSE))'
    f.append(cell("B19", f'=IF({cnt("B", None)}+{cnt("F", None)}=0,"Your shopping list is empty.",({cnt("B", None)}+{cnt("F", None)}-{cnt("B", "D")}-{cnt("F", "H")})&" left to buy of "&({cnt("B", None)}+{cnt("F", None)}))'))
    cfs = [cf("B6:I17", "$R6=$R$4", CLAY_L), cf(f"B{a}:D{z}", f'AND($B{a}<>"",$D{a}<>"",$D{a}<>FALSE)', GOOD), cf(f"F{a}:H{z}", f'AND($F{a}<>"",$H{a}<>"",$H{a}<>FALSE)', GOOD)]
    return {"name": ME_T, "columns": [], "hide_gridlines": True, "tab_color": CLAY, "grid_rows": z + 1, "grid_cols": 18, "column_widths": dict({"A": 2.5, "B": 24, "J": 2.5, "R": 3}, **{c: 21 for c in "CDEFGHI"}), "hidden_columns": ["R"], "section_bars": [title("B2:I2", "MEALS"), sub("B20:H20", "SHOPPING LIST", "left", SAGE_L)], "formulas": f, "conditional_formats": cfs,
            "fills": [{"range": "B5:I5", "color": MOCHA}, {"range": "B6:B17", "color": SAND}, {"range": f"B{a - 1}:D{a - 1}", "color": CLAY}, {"range": f"F{a - 1}:H{a - 1}", "color": CLAY}], "borders": [{"range": "B5:I17", "color": BORDER}, {"range": f"B{a - 1}:D{z}", "color": BORDER}, {"range": f"F{a - 1}:H{z}", "color": BORDER}],
            "validations": [{"range": f"{c}{a}:{c}{z}", "type": "list", "values": [TICK], "strict": False} for c in "DH"], "text_styles": [bold("B3", 11, CLAY), head("B5:I5"), bold("B6:B17", 10), {"range": "C6:I17", "size": 9, "align": "center", "wrap": True}, note("B19", 10)] + [head(f"{x}{a - 1}:{y}{a - 1}") for x, y in ("BD", "FH")] + [bold(f"{c}{a}:{c}{z}", 10) for c in "BF"] + [{"range": f"{c}{a}:{c}{z}", "align": "center"} for c in "CG"] + [bold(f"{c}{a}:{c}{z}", 12, CLAY, "center") for c in "DH"]}


KINDS = ["Income", "Spending", "Savings"]


def mo_tab(data):
    f = [cell("B3", f'="Budget for "&TEXT({V["TD"]},"mmmm yyyy")&". Log each amount on the left."')]
    put(f, 5, "BCDEF", ["Date", "What", "Category", "Amount", "Note"])
    for k in range(NX):
        r = F0 + k
        put(f, r, "BCDEF", data["x"][k])
        f += [cell(f"T{r}", f"=IF(AND({okd(f'B{r}')},N(E{r})<>0),YEAR(B{r})*100+MONTH(B{r}),0)"), cell(f"U{r}", f"={key(f'D{r}')}"), cell(f"V{r}", f'=IF(U{r}="",0,IFERROR(INDEX($S${F0}:$S${CZ},MATCH({esc(f"U{r}")},$R${F0}:$R${CZ},0)),0))')]
    put(f, 5, "HIJKLM", ["Category", "Type", "Budget", "So far", "Left", "Progress"])
    cur = f"({V['YR']}*100+MONTH({V['TD']}))"
    for k in range(NC):
        r = F0 + k
        put(f, r, "HIJ", data["cats"][k])
        z = f"LEFT({key(f'I{r}')},2)"
        f += [cell(f"R{r}", f"={key(f'H{r}')}"), cell(f"S{r}", f'=IF(R{r}="",0,IF({z}="in",1,IF({z}="sa",3,2)))'), cell(f"K{r}", f'=IF(R{r}="","",ROUND(SUMIFS($E${F0}:$E${XZ},$T${F0}:$T${XZ},{cur},$U${F0}:$U${XZ},{esc(f"R{r}")}),2))', M), cell(f"L{r}", f'=IF(R{r}="","",ROUND(MAX(0,N(J{r}))-K{r},2))', "$#,##0;-$#,##0"), cell(f"M{r}", f'=IF(OR(R{r}="",N(J{r})<=0),"",{bar10(f"K{r}/J{r}")})')]
    a = CZ + 2
    put(f, a, "HIJKL", ["This month", None, "Budget", "So far", "Left"])
    for i, n in enumerate(KINDS):
        r = a + 1 + i
        f += [cell(f"H{r}", n), cell(f"J{r}", f'=ROUND(SUMIFS(J{F0}:J{CZ},S{F0}:S{CZ},{i + 1},J{F0}:J{CZ},">0"),2)', M), cell(f"K{r}", f"=ROUND(SUMIFS($E${F0}:$E${XZ},$T${F0}:$T${XZ},{cur},$V${F0}:$V${XZ},{i + 1}),2)", M), cell(f"L{r}", f"=ROUND(J{r}-K{r},2)", "$#,##0;-$#,##0")]
    f += [cell(f"H{a + 4}", "No category match"), cell(f"K{a + 4}", f"=ROUND(SUMIFS($E${F0}:$E${XZ},$T${F0}:$T${XZ},{cur},$V${F0}:$V${XZ},0),2)", M)]
    b = a + 7
    put(f, b, "HIJKL", ["Month", None, "Income", "Spending", "Savings"])
    for m in range(12):
        r = b + 1 + m
        f.append(cell(f"H{r}", MON[m]))
        f += [cell(f"{c}{r}", f"=ROUND(SUMIFS($E${F0}:$E${XZ},$T${F0}:$T${XZ},{V['YR']}*100+{m + 1},$V${F0}:$V${XZ},{i + 1}),2)", M) for i, c in enumerate("JKL")]
    z = b + 13
    f += [cell(f"H{z}", "Year")] + [cell(f"{c}{z}", f"=ROUND(SUM({c}{b + 1}:{c}{z - 1}),2)", M) for c in "JKL"]
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": SAGE, "grid_rows": XZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 15, "C": 26, "D": 20, "E": 13, "F": 20, "G": 3, "H": 22, "I": 12, "J": 12, "K": 12, "L": 12, "M": 17, "N": 2.5, "R": 3, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": list("RSTUV"),
            "section_bars": [title("B2:M2", "MONEY"), sub(f"H{b - 1}:M{b - 1}", f"MONTH BY MONTH", "left", SAND), sub(f"H{z + 2}:M{z + 2}", "BUDGET AND SO FAR", "left", CLAY_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{XZ}"), cf(f"D{F0}:D{XZ}", f"AND($T{F0}>0,$V{F0}=0)", WARN), bad_input(f"J{F0}:J{CZ}"), cf(f"L{F0}:L{CZ}", f"AND($S{F0}=2,N($L{F0})<0)", WARN), cf(f"L{F0}:L{CZ}", f"AND(OR($S{F0}=1,$S{F0}=3),ISNUMBER($L{F0}),N($L{F0})<=0)", GOOD), cf(f"L{a + 2}", f"N($L${a + 2})<0", WARN), cf(f"K{a + 4}", f"N($K${a + 4})<>0", WARN)],
            "fills": [{"range": "B5:F5", "color": MOCHA}, {"range": "H5:M5", "color": CLAY}, {"range": f"K{F0}:M{CZ}", "color": CALC}, {"range": f"H{a}:L{a}", "color": MOCHA}, {"range": f"H{a + 1}:L{a + 4}", "color": SAGE_L}, {"range": f"H{b}:L{b}", "color": CLAY}, {"range": f"H{b + 1}:L{z - 1}", "color": CALC}, {"range": f"H{z}:L{z}", "color": SAND}],
            "borders": [{"range": f"B5:F{XZ}", "color": BORDER}, {"range": f"H5:M{CZ}", "color": BORDER}, {"range": f"H{a}:L{a + 4}", "color": BORDER, "inner_vertical": False}, {"range": f"H{b}:L{z}", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": f"D{F0}:D{XZ}", "type": "list_range", "source": f"{MO}!$H${F0}:$H${CZ}", "strict": False}, {"range": f"I{F0}:I{CZ}", "type": "list", "values": KINDS, "strict": False}], "number_formats": [{"range": f"B{F0}:B{XZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{XZ}", "format": "$#,##0.00"}, {"range": f"J{F0}:J{CZ}", "format": M}],
            "text_styles": [note("B3", 10), head("B5:F5"), head("H5:M5"), {"range": f"B{F0}:B{XZ}", "align": "center"}, {"range": f"D{F0}:D{XZ}", "align": "center"}, bold(f"E{F0}:E{XZ}", 10, CLAY, "center"), bold(f"H{F0}:H{CZ}", 10), {"range": f"I{F0}:L{CZ}", "align": "center"}, bold(f"M{F0}:M{CZ}", 9, CLAY), head(f"H{a}:L{a}"), bold(f"H{a + 1}:H{a + 4}", 10), bold(f"J{a + 1}:L{a + 4}", 10, None, "center"), head(f"H{b}:L{b}"), bold(f"H{b + 1}:H{z}", 10), {"range": f"J{b + 1}:L{z - 1}", "align": "center"}, bold(f"J{z}:L{z}", 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"H{z + 3}", "data": f"{MO_T}!J5:K{CZ}", "categories": f"{MO_T}!H{F0}:H{CZ}", "width": 17, "height": 8, "colors": [SAGE, CLAY]}]}


def go_tab(data):
    f = [cell("B3", "Name your goals up here, then break each one into small steps below.")]
    put(f, 5, "BCDEFGHI", ["Goal", "Area", "By", "My reward", "Steps", "Done", "Progress", "Status"])
    a, z = P0, P0 + NP - 1
    for k in range(NG):
        r = F0 + k
        put(f, r, "BCDE", data["goals"][k])
        x = key(f"B{r}")
        f += [cell(f"F{r}", f'=IF({x}="","",SUMPRODUCT(($S${a}:$S${z}={x})*($T${a}:$T${z}>0)))', "0"), cell(f"G{r}", f'=IF({x}="","",SUMPRODUCT(($S${a}:$S${z}={x})*($T${a}:$T${z}=2)))', "0"), cell(f"R{r}", f"=IF(N(F{r})=0,0,G{r}/F{r})"), cell(f"H{r}", f'=IF({x}="","",{bar10(f"R{r}")}&"  "&TEXT(R{r},"0%"))'),
              cell(f"I{r}", f'=IF({x}="","",IF(F{r}=0,"Add steps",IF(G{r}=F{r},"Done",IF({okd(f"D{r}")},IF(D{r}<{V["TD"]},"Late",IF(D{r}-{V["TD"]}<31,"Almost time","On the way")),"On the way"))))')]
    put(f, a - 1, "BCDEF", ["Goal", "Step", "By", "Done", "Status"])
    for k in range(NP):
        r = a + k
        g, s_, by, dn = data["steps"][k]
        put(f, r, "BCDE", [g, s_, by, dn])
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"T{r}", f'=IF(TRIM(C{r}&"")="",0,IF({ticked(f"E{r}")},2,1))'), cell(f"F{r}", f'=IF(T{r}=0,"",IF(T{r}=2,"Done",IF({okd(f"D{r}")},IF(D{r}<{V["TD"]},"Late",IF(D{r}-{V["TD"]}<8,"This week","Later")),"Any time")))')]
    i = f"I{F0}:I{F0 + NG - 1}"
    s = f"F{a}:F{z}"
    return {"name": GO_T, "columns": [], "hide_gridlines": True, "tab_color": CLAY, "grid_rows": z + 1, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 30, "C": 34, "D": 15, "E": 24, "F": 12, "G": 9, "H": 24, "I": 15, "J": 2.5, "R": 3, "S": 3, "T": 3}, "hidden_columns": ["R", "S", "T"], "section_bars": [title("B2:I2", "GOALS"), sub(f"B{a - 2}:I{a - 2}", "SMALL STEPS", "left", SAGE_L)], "formulas": f,
            "conditional_formats": [bad_date(f"D{F0}:D{F0 + NG - 1}"), bad_date(f"D{a}:D{z}"), eq(i, "Done", GOOD), eq(i, "Late", WARN), eq(i, "Almost time", CLAY_L), eq(i, "Add steps", CLAY_L), cf(f"B{a}:F{z}", f"$T{a}=2", GOOD), eq(s, "Late", WARN), eq(s, "This week", CLAY_L), cf(f"B{a}:B{z}", f"AND($T{a}>0,SUMPRODUCT((LOWER(TRIM($B${F0}:$B${F0 + NG - 1}&\"\"))=$S{a})*1)=0)", WARN)],
            "fills": [{"range": "B5:I5", "color": MOCHA}, {"range": f"F{F0}:I{F0 + NG - 1}", "color": CALC}, {"range": f"B{a - 1}:F{a - 1}", "color": CLAY}, {"range": s, "color": CALC}], "borders": [{"range": f"B5:I{F0 + NG - 1}", "color": BORDER}, {"range": f"B{a - 1}:F{z}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{F0 + NG - 1}", "type": "list_range", "source": AREAS, "strict": False}, {"range": f"B{a}:B{z}", "type": "list_range", "source": f"{GO}!$B${F0}:$B${F0 + NG - 1}", "strict": False}, {"range": f"E{a}:E{z}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"D{F0}:D{F0 + NG - 1}", "format": DATE_FMT}, {"range": f"D{a}:D{z}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:I5"), bold(f"B{F0}:B{F0 + NG - 1}", 10), {"range": f"C{F0}:D{F0 + NG - 1}", "align": "center"}, {"range": f"E{F0}:G{F0 + NG - 1}", "align": "center"}, bold(f"H{F0}:H{F0 + NG - 1}", 10, CLAY), bold(i, 10, None, "center"), head(f"B{a - 1}:F{a - 1}"), bold(f"B{a}:B{z}", 10), {"range": f"D{a}:D{z}", "align": "center"}, bold(f"E{a}:E{z}", 12, CLAY, "center"), {"range": s, "align": "center"}]}


def dash_tab(data):
    f = [cell("B3", f'=IF({V["NAME"]}="","Hello! ","Hello, "&{V["NAME"]}&"! ")&TEXT({V["TD"]},"dddd, mmmm d, yyyy")&IF({V["WORD"]}="","","  |  My word: "&{V["WORD"]})'),
         cell("R4", f'=SUMPRODUCT(({ta("U")}=1)*({ta("S")}>0)*({ta("S")}<{V["TD"]}))'), cell("R5", f'=SUMPRODUCT(({ta("U")}=1)*({ta("S")}={V["TD"]}))'), cell("R6", f'=COUNTIF({ev("X")},{V["TD"]})'), cell("R7", f"=IF({V['TI']}=0,0,INDEX({lg('AF')},{V['TI']}))"), cell("R8", f"={V['TD']}-MAX({V['MS']},{V['LOG0']})+1")]
    a = CZ + 2
    av = lambda c: f'=IFERROR(AVERAGEIFS({lg(c)},{lg("B")},">"&({V["TD"]}-7),{lg("B")},"<="&{V["TD"]},{lg(c)},">0"),"-")'
    ks = [kpi("B5", "TASKS FOR TODAY", "=R4+R5", "0", CLAY), kpi("D5", "EVENTS TODAY", "=R6", "0", MOCHA), kpi("F5", "HABITS TODAY", f'=R7&" of "&{V["NHAB"]}', None, SAGE), kpi("H5", "LEFT TO SPEND", f"={MO}!L{a + 2}", "$#,##0;-$#,##0", CLAY),
          kpi("B9", "GOAL STEPS DONE", f'=COUNTIF({GO}!T{P0}:T{P0 + NP - 1},2)&" of "&COUNTIF({GO}!T{P0}:T{P0 + NP - 1},">0")', None, MOCHA), kpi("D9", "SLEEP THIS WEEK", av("M"), "0.0", SAGE), kpi("F9", "MOOD THIS WEEK", av("N"), "0.0", CLAY), kpi("H9", "LONGEST STREAK NOW", '=MAX(E27:E34)&IF(MAX(E27:E34)=1," day"," days")', None, MOCHA)]
    pl = lambda x, w: f'{x}&IF({x}=1," {w}"," {w}s")'
    f.append(cell("B13", f'=IF(R4>0,{pl("R4", "late task")}&" to catch up on. Start with the smallest one.",IF(R5>0,{pl("R5", "task")}&" for today. You can do this.",IF({MO}!L{a + 2}<0,"You\'re over budget this month. Have a look at Money.",IF(AND({V["NHAB"]}>0,R7<{V["NHAB"]}),"No tasks due today. "&({V["NHAB"]}-R7)&IF({V["NHAB"]}-R7=1," habit"," habits")&" left to tick.","All clear! Enjoy your day."))))'))
    put(f, 16, "BCDE", ["What", "", "Date", "When"])
    for k in range(7):
        r = 17 + k
        f += [cell(f"S{r}", f'=IF(COUNT({ev("Z")})<{k + 1},0,MOD(SMALL({ev("Z")},{k + 1}),1000))'), cell(f"B{r}", f'=IF(S{r}=0,"",INDEX({ev("D")},S{r}))'), cell(f"D{r}", f'=IF(S{r}=0,"",INDEX({ev("X")},S{r}))', "ddd, mmm d"), cell(f"E{r}", f'=IF(S{r}=0,"",INDEX({ev("I")},S{r}))')]
    put(f, 16, "GHI", ["Task", "Priority", "When"])
    for k in range(7):
        r = 17 + k
        f += [cell(f"T{r}", f'=IF(COUNT({ta("X")})<{k + 1},0,MOD(SMALL({ta("X")},{k + 1}),1000))'), cell(f"G{r}", f'=IF(T{r}=0,"",INDEX({ta("B")},T{r}))'), cell(f"H{r}", f'=IF(T{r}=0,"",CHOOSE(INDEX({ta("V")},T{r}),"High","Medium","Low"))'), cell(f"I{r}", f'=IF(T{r}=0,"",INDEX({ta("G")},T{r}))')]
    put(f, 26, "BCDE", ["Habit", "Today", "This month", "Streak now"])
    for k in range(NH):
        r = 27 + k
        c, s = lg(col(4 + k)), lg(col(24 + k))
        n = f"{SET}!B{H0 + k}"
        ti = V["TI"]
        td = f"IF({ti}=0,0,INDEX({s},MAX(1,{ti})))"
        f += [cell(f"B{r}", f'=TRIM({n}&"")'), cell(f"C{r}", f'=IF(B{r}="","",IF({td}>0,"{TICK}",""))'), cell(f"D{r}", f'=IF(OR(B{r}="",R$8<=0),"",SUMPRODUCT(({s}>0)*({lg("B")}>={V["MS"]})*({lg("B")}<={V["TD"]}))/R$8)', "0%"), cell(f"E{r}", f'=IF(B{r}="","",IF({td}>0,{td},IF({ti}<=1,0,INDEX({s},MAX(1,{ti}-1)))))', "0")]
    put(f, 26, "GHI", ["Goal", "Progress", "Status"])
    for k in range(4):
        r, x = 27 + k, F0 + k
        f += [cell(f"G{r}", f'=TRIM({GO}!B{x}&"")'), cell(f"H{r}", f'=IF(G{r}="","",{GO}!R{x})', "0%"), cell(f"I{r}", f"={GO}!I{x}")]
    put(f, 31, "GHI", ["Today's meals", "", ""])
    for k, m in enumerate(("Breakfast", "Lunch", "Dinner")):
        v = f"INDEX({ME}!$C$6:$I$17,MOD(INT(({V['WS']}-{V['CYC']})/7),{V['ROT']})*3+{k + 1},WEEKDAY({V['TD']},2))"
        f += [cell(f"G{32 + k}", m), cell(f"H{32 + k}", f'={v}&""')]
    y = 36
    e1, e2 = "E17:E23", "I17:I23"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": MOCHA, "grid_rows": y + 20, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 26, "C": 12, "D": 16, "E": 16, "F": 13, "G": 36, "H": 16, "I": 17, "J": 2.5, "R": 8, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY DAY"), sub("B15:E15", "COMING UP"), sub("G15:I15", "DO THESE FIRST", "left", CLAY_L), sub("B25:E25", "HABITS", "left", SAGE_L), sub("G25:I25", "GOALS AND MEALS"), sub(f"B{y}:E{y}", "HABITS THIS MONTH", "left", SAGE_L), sub(f"G{y}:I{y}", "BUDGET THIS MONTH", "left", CLAY_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "$R$4>0", WARN), cf("B13:I13", 'OR(LEFT($B$13,3)="All",LEFT($B$13,2)="No")', GOOD), cf("B13:I13", '$B$13<>""', CLAY_L), eq(e1, "Today", CLAY_L), eq(e1, "Tomorrow", CLAY_L), eq(e2, "Late", WARN), eq(e2, "Today", CLAY_L), eq(e2, "Tomorrow", CLAY_L), eq("H17:H23", "High", CLAY_L), cf("C27:C34", '$C27<>""', SAGE), eq("I27:I30", "Done", GOOD), eq("I27:I30", "Late", WARN)],
            "fills": [{"range": "B16:E16", "color": MOCHA}, {"range": "G16:I16", "color": CLAY}, {"range": "B26:E26", "color": CLAY}, {"range": "G26:I26", "color": MOCHA}, {"range": "G31:I31", "color": CLAY}] + [{"range": x, "color": CALC} for x in ("B17:E23", "G17:I23", "B27:E34", "G27:I30", "G32:I34")],
            "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("G16:I23", "B26:E34", "G26:I30")] + [{"range": x, "color": BORDER, "inner_vertical": False} for x in ("B16:E23", "G31:I34")],
            "text_styles": [note("B3", 12), bold("B13", 12)] + [head(x) for x in ("B16:E16", "G16:I16", "B26:E26", "G26:I26")] + [bold("G31", 9, WHITE, "left")] + [bold(x, 10) for x in ("B17:B23", "G17:G23", "B27:B34", "G27:G30", "G32:G34")] + [{"range": x, "align": "center"} for x in ("D17:E23", "H17:I23", "C27:E34", "H27:I30")] + [bold("C27:C34", 12, MOCHA, "center"), {"range": "H32:H34", "align": "left"}],
            "charts": [{"type": "barh", "anchor": f"B{y + 1}", "data": f"{DASH_T}!D26:D34", "categories": f"{DASH_T}!B27:B34", "width": 13.5, "height": 8, "colors": [SAGE], "legend": False}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{MO_T}!J{a}:K{a + 3}", "categories": f"{MO_T}!H{a + 1}:H{a + 3}", "width": 13, "height": 8, "colors": [SAGE, CLAY]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, ca_tab, ev_tab, ta_tab, lg_tab, me_tab, mo_tab, go_tab)]
    return {"filename": "All-in-One Life Planner", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": CLAY, "section_colors": [MOCHA, SAND, SAGE_L], "chart_palette": [CLAY, SAGE, MOCHA]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
