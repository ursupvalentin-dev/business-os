"""Sheetsmith spec generator: Retirement Planner (10 tabs), for one person or a couple. Today's dollars, one row a year."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

PINE, WINE, GOLD, SAGE_L, WINE_L, GOLD_L, WHITE = "2C4A3E", "8E3B52", "DDAE55", "E3EDE4", "F6E6EA", "FBF1DA", "FFFFFF"
C.configure(INK="23382F", DARK=(PINE, WINE), MAIN=PINE, SUBC=SAGE_L, BORDER="DCE2DA", CALC="F8FAF6")
from common import cell, bold, note, bad_input, date_of, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, SV_T, SP_T, IN_T, SS_T, TL_T, WI_T, KD_T = ("Start Here", "Dashboard", "Setup", "Savings", "Spending", "Income", "Social Security", "Timeline", "What If", "Key Dates")
q = lambda t: f"'{t}'"
SET, SV, SP, IN, SS, TL, WI, KD = (q(t) for t in (SET_T, SV_T, SP_T, IN_T, SS_T, TL_T, WI_T, KD_T))
NAMES = ["TD", "NAME", "PNAME", "HASP", "AM", "AP", "RM", "RP", "EM", "EP", "EN", "RN", "RET", "RRET", "INF", "GR", "TAX", "SLOW", "SLSH", "REAL", "REALR", "BAL", "CM", "CP", "CB", "FM", "FP", "SSM", "SSP", "KM", "KP", "HAVE", "NEED", "NSH", "LAST", "LEFT"]
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(NAMES)}
L = {n: f"R{4 + i}" for i, n in enumerate(NAMES)}
F0, NY = 6, 75                    # Timeline: rows for n = 0..74 years from now
YZ = F0 + NY - 1
NA, NS, NE, NI, NW, NK, NP = 14, 20, 10, 8, 6, 20, 24
E0 = F0 + NS + 5                  # Spending: first big-event row
M, MD = "$#,##0", '$#,##0;-$#,##0;"-"'
tl = lambda c: f"{TL}!${c}${F0}:${c}${YZ}"
at = lambda c, n: f"INDEX({tl(c)},{n}+1)"
rng = lambda s, c, a, n: f"{s}!${c}${a}:${c}${a + n - 1}"


def factor(age, fra):
    """Social Security share of the full benefit when claiming at a whole age; fra is in months"""
    m = f"(12*{age}-{fra})"
    return f"IF({m}<0,1-MIN(-{m},36)*5/900-MAX(0,-{m}-36)*5/1200,1+{m}*2/300)"


def default_data():
    return {"today": (2027, 6, 15), "me": ("Robin", (1972, 3, 14), 65, 92), "pa": ("Jamie", (1974, 9, 2), 63, 95), "ret": .07, "rret": .05, "inf": .03, "gr": .01, "tax": .12, "slow": 80, "slsh": .6,
            "acc": [("Robin 401(k)", "Me", "Pre-tax", 148000, 700, 200), ("Robin Roth IRA", "Me", "Roth", 22000, 200, None), ("Jamie 403(b)", "Partner", "Pre-tax", 81000, 350, 100), ("Jamie Roth IRA", "Partner", "Roth", 15000, 150, None), ("Brokerage", "Both", "Taxable", 21000, 50, None), ("HSA", "Me", "Pre-tax", 6500, 50, 25), ("Cash savings", "Both", "Cash", 15000, None, None)] + [(None,) * 6] * 7,
            "sp": [("Mortgage", "Must-have", 1480, None, 68), ("Property tax and insurance", "Must-have", 520, None, None), ("Utilities", "Must-have", 290, None, None), ("Groceries", "Must-have", 780, None, None), ("Car and gas", "Must-have", 430, None, None), ("Health insurance for Jamie", "Must-have", 820, None, 67), ("Medicare and supplements", "Must-have", 640, 65, None),
                   ("Doctor, dentist and medicine", "Must-have", 280, None, None), ("Phone and internet", "Must-have", 150, None, None), ("Home upkeep", "Must-have", 300, None, None), ("Travel", "Nice-to-have", 900, None, None), ("Eating out", "Nice-to-have", 380, None, None), ("Hobbies and clubs", "Nice-to-have", 260, None, None), ("Gifts and grandkids", "Nice-to-have", 250, None, None),
                   ("Giving", "Nice-to-have", 150, None, None), ("Everything else", "Must-have", 240, None, None)] + [(None,) * 5] * 4,
            "ev": [("Kitchen remodel", "Cost", 58, 28000, None, None), ("New car", "Cost", 63, 32000, 9, 84), ("Big trip to celebrate", "Cost", 65, 15000, None, None), ("New roof", "Cost", 69, 18000, None, None), ("Move to a smaller home", "Money in", 74, 40000, None, None)] + [(None,) * 6] * 5,
            "inc": [("Jamie pension", "Partner", 1150, 63, None, "No"), ("Part-time consulting", "Me", 1200, 65, 69, "Yes"), ("Rent from the garage flat", "Both", 650, 60, 80, "Yes")] + [(None,) * 6] * 5,
            "ss": [(2250, 67), (1380, 66)],
            "wi": [("Retire 2 years later", 2, None, None, None, None), ("Retire 2 years sooner", -2, None, None, None, None), ("Save $500 more a month", None, 500, None, None, None), ("Spend $500 less a month", None, None, 500, None, None), ("Both claim Social Security at 70", None, None, None, 70, None), ("Returns are 1% lower", None, None, None, None, -.01)],
            "ck": [("✓", "5+ years before", "Get your Social Security estimate at ssa.gov"), ("✓", "5+ years before", "Raise 401(k) savings, with catch-up from age 50"), ("✓", "5+ years before", "List every account, pension and old 401(k)"), (None, "5+ years before", "Make a plan to pay off debt"), (None, "5+ years before", "Look into long-term care insurance"),
                   (None, "2 to 4 years before", "Try living on your retirement budget for 3 months"), (None, "2 to 4 years before", "Build 1 to 2 years of spending in cash"), (None, "2 to 4 years before", "Decide where you want to live"), (None, "2 to 4 years before", "Plan health insurance until Medicare"), ("✓", "2 to 4 years before", "Update your will and beneficiaries"),
                   (None, "Last year", "Choose when to claim Social Security"), (None, "Last year", "Ask HR about your last day, benefits and pension"), (None, "Last year", "Decide which account to spend from first"), (None, "Last year", "Sign up for Medicare around your 65th birthday"), (None, "Last year", "Pick a tax withholding for your new income"),
                   (None, "After you retire", "Set up your monthly paycheck from savings"), (None, "After you retire", "Check this plan once a year"), (None, "After you retire", "Plan the first big trip")] + [(None,) * 3] * 2}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: birthdays, when you want to stop working, and expected returns. Leave Partner blank if you plan alone.", "2. Savings: list your accounts and what goes in each month.", "3. Spending: your monthly budget in retirement, plus big events like a new roof or a move.", "4. Social Security and Income: your benefit from ssa.gov, pensions, rent and part-time work.",
             "5. Dashboard: see if you're on track and how long your money lasts.", "6. What If: test retiring sooner, saving more or claiming later.", "7. Key Dates: your Medicare and Social Security dates, and a checklist."]
    tips = [("Today's dollars", "Every amount is in today's dollars. Inflation is already taken out of the returns."), ("How it works", "Once you've both retired, income pays the bills and savings cover the rest. Extra income counts as spent."), ("From and until ages", "\"Until 68\" means the cost or income stops when you turn 68."), ("Taxes", "One average tax rate covers all retirement income. Real taxes depend on your accounts and state."),
            ("What it leaves out", "Market swings, survivor benefits, spousal Social Security and fees. Treat results as estimates."), ("Not advice", "This is a planning tool, not financial advice. Talk to a professional before big decisions."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these calculate for you."), (GOOD, "Green: on track or better."), (GOLD_L, "Gold: worth a look."), (WARN, "Red: money runs out, or something to check.")]
    return C.start_tab(START, "RETIREMENT PLANNER", "When can you retire, and will the money last? See your whole plan in one place.", steps, tips, colors, "Thank you for your purchase! Here's to your next chapter.", PINE, WINE, WINE_L, GOLD)


def set_tab(data):
    P = "0.0%"
    f, fm = [cell("B4", "About you"), cell("C4", "Me"), cell("D4", "Partner"), cell("E4", "Note")], []
    for k, (lab, n) in enumerate([("Name", "Leave the Partner column blank if you plan alone."), ("Birthday", "Used for ages, Social Security and key dates."), ("I want to retire at", "Age. Blank = 65."), ("Plan until age", "Plan long, so the money outlives you. Blank = 95.")]):
        put(f, 5 + k, "BCDE", [lab, data["me"][k], data["pa"][k], n])
    f += [cell("B9", "Age now"), cell("C9", f'=IF({okd("C6")},{L["AM"]},"")', "0"), cell("D9", f'=IF({L["HASP"]}=1,{L["AP"]},"")', "0")]
    put(f, 11, "BCE", ["My plan", "Yours", "Note"])
    rows = [("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."), ("Yearly return while saving", "ret", P, "Before inflation. Blank = 7%."), ("Yearly return once retired", "rret", P, "Often lower, with safer investments. Blank = 5%."), ("Inflation", "inf", P, "Blank = 3%."), ("Savings grow by", "gr", P, "Yearly raise in what you save, on top of inflation. Blank = 0%."),
            ("Average tax rate in retirement", "tax", P, "Rough share of your income that goes to taxes. Blank = 10%."), ("Slow down at age", "slow", "0", "Optional. Many people travel and spend less later on."), ("Fun spending after that", "slsh", "0%", "Share of your nice-to-have spending you keep. Blank = 100%.")]
    a = {}
    for k, (lab, kk, fmt, n) in enumerate(rows):
        r = 12 + k
        put(f, r, "BCE", [lab, data[kk], n])
        a[kk] = f"C{r}"
        fm.append({"range": f"C{r}", "format": fmt})
    p = lambda k, d: f"=IF(ISNUMBER({a[k]}),{C.pct_in(a[k])},{d})"
    TD = L["TD"]
    age = lambda c: f"IF({okd(c)},MIN(100,MAX(0,YEAR({TD})-YEAR({c})-IF({TD}<EDATE({c},12*(YEAR({TD})-YEAR({c}))),1,0))),0)"
    par = lambda x, other: f"=IF({L['HASP']}=1,{x},{L[other]})"
    ret = lambda c, A: f"MAX(0,IF(N({c}7)>0,INT({c}7),65)-{L[A]})"
    end = lambda c, A: f"MAX(1,IF(N({c}8)>0,INT({c}8),95)-{L[A]})"
    fra = lambda c: f"IF({okd(c)},IF(YEAR({c})>=1960,804,IF(YEAR({c})<=1954,792,792+2*(YEAR({c})-1954))),804)"
    who = lambda k: f"=ROUND(12*{SV}!{col(18 + k)}{F0 + NA},2)"
    vals = dict(TD=f"=IF({okd(a['today'])},INT({a['today']}),TODAY())", NAME='=IF(TRIM(C5&"")="","Me",TRIM(C5&""))', PNAME=f'=IF({L["HASP"]}=0,"",IF(TRIM(D5&"")="","Partner",TRIM(D5&"")))', HASP=f"=IF({okd('D6')},1,0)", AM="=" + age("C6"), AP=par(age("D6"), "AM"), RM="=" + ret("C", "AM"), RP=par(ret("D", "AP"), "RM"), EM="=" + end("C", "AM"), EP=par(end("D", "AP"), "EM"),
                EN=f"=MIN({NY - 1},MAX({L['EM']},{L['EP']}))", RN=f"=MIN({L['EN']},MAX({L['RM']},{L['RP']}))", RET=p("ret", .07), RRET=p("rret", .05), INF=p("inf", .03), GR=p("gr", 0), TAX=f"=IF(ISNUMBER({a['tax']}),MIN(0.9,MAX(0,{C.pct_in(a['tax'])})),0.1)", SLOW=f"=IF(N({a['slow']})>0,INT({a['slow']})-{L['AM']},999)", SLSH=f"=IF(ISNUMBER({a['slsh']}),MAX(0,IF({a['slsh']}>=2,{a['slsh']}/100,{a['slsh']})),1)",
                REAL=f"=(1+{L['RET']})/(1+{L['INF']})-1", REALR=f"=(1+{L['RRET']})/(1+{L['INF']})-1", BAL=f"={SV}!E{F0 + NA}", CM=who(1), CP=who(2), CB=who(3), FM="=" + fra("C6"), FP=par(fra("D6"), "FM"), SSM=f"={SS}!C9", SSP=f"={SS}!D9", KM=f"=MAX(0,{SS}!R7-{L['AM']})", KP=f"=MAX(0,{SS}!S7-{L['AP']})",
                HAVE=f"={at('F', L['RN'])}", NEED=f"={at('X', L['RN'])}", NSH=f"=SUM({tl('Y')})", LAST=f"={L['AM']}+IF({L['NSH']}=0,{L['EN']},MATCH(1,{tl('Y')},0)-1)", LEFT=f"={at('M', L['EN'])}")
    f += [cell(L[n], vals[n], DATE_FMT if n == "TD" else None) for n in NAMES]
    f += [cell("B21", "Return after inflation, while saving"), cell("C21", f"={L['REAL']}", "0.0%"), cell("B22", "Return after inflation, once retired"), cell("C22", f"={L['REALR']}", "0.0%")]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": PINE, "grid_rows": 4 + len(NAMES), "grid_cols": 18, "column_widths": {"A": 2.5, "B": 36, "C": 19, "D": 19, "E": 64, "F": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:E2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6:D6"), bad_date(a["today"]), bad_input("C7:D8")] + [bad_input(a[k]) for k in ("ret", "rret", "inf", "gr", "tax", "slow", "slsh")] + [cf("C6", 'C6=""', GOLD_L)],
            "fills": [{"range": "B4:E4", "color": GOLD_L}, {"range": "B11:E11", "color": GOLD_L}, {"range": "C9:D9", "color": CALC}, {"range": "B21:C22", "color": SAGE_L}], "borders": [{"range": "B4:E9", "color": BORDER}, {"range": "B11:E19", "color": BORDER, "inner_vertical": False}, {"range": "B21:C22", "color": BORDER}],
            "number_formats": fm + [{"range": "C6:D6", "format": DATE_FMT}, {"range": "C7:D8", "format": "0"}], "text_styles": [bold("B4:E4", 10, None, "center"), bold("B11:E11", 10, None, "center"), bold("B5:B22", 10), bold("C5:D9", 11, WINE, "center"), bold("C12:C19", 11, WINE, "center"), note("E5:E19", 9), bold("C21:C22", 11, PINE, "center")]}


TYPES = [("Pre-tax", "You pay tax when you take it out: 401(k), 403(b), traditional IRA."), ("Roth", "Tax-free later if you follow the rules."), ("Taxable", "Brokerage accounts. You pay tax on gains."), ("Cash", "Savings and CDs. Handy for the first years.")]


def sv_tab(data):
    f = [cell("B3", "Everything you've saved for retirement, and what goes in each month.")]
    put(f, 5, "BCDEFGH", ["Account", "Whose?", "Type", "Balance now", "I add a month", "Employer adds a month", "Share"])
    z = F0 + NA - 1
    t = z + 1
    pos = lambda c, r: f"MAX(0,N({c}{r}))"
    for k in range(NA):
        r = F0 + k
        put(f, r, "BCDEFG", data["acc"][k])
        w = key(f"C{r}")
        f += [cell(f"H{r}", f'=IF(OR({pos("E", r)}=0,$E${t}=0),"",E{r}/$E${t})', "0%"), cell(f"S{r}", f'=IF({w}="me",{pos("F", r)}+{pos("G", r)},0)'), cell(f"T{r}", f'=IF({w}="partner",{pos("F", r)}+{pos("G", r)},0)'), cell(f"U{r}", f"={pos('F', r)}+{pos('G', r)}-S{r}-T{r}"), cell(f"V{r}", f"={key(f'D{r}')}")]
    f += [cell(f"B{t}", "Total")] + [cell(f"{c}{t}", f'=ROUND(SUMIF({c}{F0}:{c}{z},">0"),2)', M) for c in "EFG"] + [cell(f"{c}{t}", f"=SUM({c}{F0}:{c}{z})") for c in "STU"]
    a = t + 3
    put(f, a, "BCDE", ["Type", "Share", "", "Balance"])
    f.append(cell(f"F{a}", "What it means"))
    for k, (n, d) in enumerate(TYPES + [("Not set", "Pick a type above.")]):
        r = a + 1 + k
        x = f'ROUND(SUMIFS($E${F0}:$E${z},$V${F0}:$V${z},{key(f"B{r}")},$E${F0}:$E${z},">0"),2)' if k < 4 else f"ROUND($E${t}-SUM(E{a + 1}:E{a + 4}),2)"
        f += [cell(f"B{r}", n), cell(f"E{r}", f"={x}", M), cell(f"C{r}", f'=IF($E${t}=0,"",E{r}/$E${t})', "0%"), cell(f"F{r}", d)]
    e = a + 5
    return {"name": SV_T, "columns": [], "hide_gridlines": True, "tab_color": WINE, "grid_rows": e + 20, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 27, "C": 13, "D": 13, "E": 16, "F": 16, "G": 24, "H": 26, "I": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": list("STUV"),
            "section_bars": [title("B2:H2", "SAVINGS"), sub(f"B{a - 1}:H{a - 1}", "HOW IT'S TAXED", "left", GOLD_L), sub(f"B{e + 2}:H{e + 2}", "BALANCE BY TYPE")], "formulas": f, "conditional_formats": [bad_input(f"E{F0}:G{z}")],
            "fills": [{"range": "B5:H5", "color": PINE}, {"range": f"H{F0}:H{z}", "color": CALC}, {"range": f"B{t}:H{t}", "color": SAGE_L}, {"range": f"B{a}:H{a}", "color": WINE}, {"range": f"B{a + 1}:H{e}", "color": CALC}], "borders": [{"range": f"B5:H{t}", "color": BORDER}, {"range": f"B{a}:H{e}", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": f"C{F0}:C{z}", "type": "list", "values": ["Me", "Partner", "Both"], "strict": False}, {"range": f"D{F0}:D{z}", "type": "list", "values": [x for x, _ in TYPES], "strict": False}], "number_formats": [{"range": f"E{F0}:G{z}", "format": M}],
            "text_styles": [note("B3", 10), head("B5:H5"), bold(f"B{F0}:B{e}", 10), {"range": f"C{F0}:H{t}", "align": "center"}, bold(f"E{F0}:E{t}", 11, WINE, "center"), bold(f"F{t}:G{t}", 11, PINE, "center"), head(f"B{a}:H{a}"), {"range": f"C{a + 1}:C{e}", "align": "center"}, bold(f"E{a + 1}:E{e}", 11, WINE, "center"), bold(f"F{a}", 9, WHITE, "left"), note(f"F{a + 1}:F{e}", 9)],
            "charts": [{"type": "bar", "anchor": f"B{e + 3}", "data": f"{SV_T}!E{a}:E{e - 1}", "categories": f"{SV_T}!B{a + 1}:B{e - 1}", "width": 25, "height": 7.5, "colors": [PINE], "legend": False}]}


def sp_tab(data):
    f = [cell("B3", "What a month in retirement costs, before taxes. Ages are your own (the Me column on Setup).")]
    put(f, 5, "BCDEFGH", ["Category", "Type", "A month", "From my age", "Until my age", "A year", "First year retired"])
    z = F0 + NS - 1
    t = z + 1
    AM = V["AM"]
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEF", data["sp"][k])
        f += [cell(f"S{r}", f"=ROUND(12*MAX(0,N(D{r})),2)"), cell(f"T{r}", f"=IF(N(E{r})>0,E{r}-{AM},0)"), cell(f"U{r}", f"=IF(N(F{r})>0,F{r}-{AM},999)"), cell(f"V{r}", f'=IF(LEFT({key(f"C{r}")},4)="nice",1,0)'), cell(f"G{r}", f'=IF(N(D{r})<=0,"",S{r})', M), cell(f"H{r}", f'=IF(N(D{r})<=0,"",IF(AND({V["RN"]}>=T{r},{V["RN"]}<U{r}),S{r},0))', M)]
    f += [cell(f"B{t}", "Total"), cell(f"G{t}", f"=SUM(S{F0}:S{z})", M), cell(f"H{t}", f"=SUM(H{F0}:H{z})", M), cell(f"D{t}", f"=ROUND(G{t}/12,2)", M)]
    put(f, E0 - 1, "BCDEFG", ["Event", "Cost or money in?", "Amount", "At my age", "Repeat every (years)", "Repeat until my age"])
    y = E0 + NE - 1
    for k in range(NE):
        r = E0 + k
        n, kind, age, amt, rep, until = data["ev"][k]
        put(f, r, "BCDEFG", [n, kind, amt, age, rep, until])
        on, inn = f"AND(N(D{r})>0,N(E{r})>0)", f'LEFT({key(f"C{r}")},5)="money"'
        f += [cell(f"S{r}", f"=IF(AND({on},NOT({inn})),D{r},0)"), cell(f"T{r}", f"=IF(AND({on},{inn}),D{r},0)"), cell(f"U{r}", f"=INT(N(E{r}))-{AM}"), cell(f"V{r}", f"=IF(N(F{r})>=1,INT(F{r}),999)"), cell(f"W{r}", f"=IF(V{r}=999,U{r},IF(N(G{r})>0,INT(G{r})-{AM}-1,998))")]
    return {"name": SP_T, "columns": [], "hide_gridlines": True, "tab_color": GOLD, "grid_rows": y + 21, "grid_cols": 23, "column_widths": dict({"A": 2.5, "B": 32, "C": 19, "D": 15, "E": 15, "F": 20, "G": 20, "H": 18, "I": 2.5}, **{c: 3 for c in "STUVW"}), "hidden_columns": list("STUVW"),
            "section_bars": [title("B2:H2", "SPENDING"), sub(f"B{E0 - 2}:H{E0 - 2}", "BIG EVENTS", "left", GOLD_L), sub(f"B{y + 2}:H{y + 2}", "FIRST YEAR RETIRED")], "formulas": f, "conditional_formats": [bad_input(f"D{F0}:F{z}"), bad_input(f"D{E0}:G{y}"), cf(f"B{E0}:G{y}", f'LEFT(LOWER(TRIM($C{E0}&"")),5)="money"', GOOD), cf(f"E{E0}:E{y}", f'AND(N($D{E0})>0,$E{E0}="")', GOLD_L)],
            "fills": [{"range": "B5:H5", "color": PINE}, {"range": f"G{F0}:H{z}", "color": CALC}, {"range": f"B{t}:H{t}", "color": SAGE_L}, {"range": f"B{E0 - 1}:G{E0 - 1}", "color": WINE}], "borders": [{"range": f"B5:H{t}", "color": BORDER}, {"range": f"B{E0 - 1}:G{y}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{z}", "type": "list", "values": ["Must-have", "Nice-to-have"], "strict": False}, {"range": f"C{E0}:C{y}", "type": "list", "values": ["Cost", "Money in"], "strict": False}], "number_formats": [{"range": f"D{F0}:D{z}", "format": M}, {"range": f"E{F0}:F{z}", "format": "0"}, {"range": f"D{E0}:D{y}", "format": M}, {"range": f"E{E0}:G{y}", "format": "0"}],
            "text_styles": [note("B3", 10), head("B5:H5"), bold(f"B{F0}:B{y}", 10), {"range": f"C{F0}:H{t}", "align": "center"}, bold(f"D{F0}:D{t}", 11, WINE, "center"), bold(f"G{t}:H{t}", 11, PINE, "center"), head(f"B{E0 - 1}:G{E0 - 1}"), {"range": f"C{E0}:G{y}", "align": "center"}, bold(f"D{E0}:D{y}", 11, WINE, "center")],
            "charts": [{"type": "bar", "anchor": f"B{y + 3}", "data": f"{SP_T}!H5:H{z}", "categories": f"{SP_T}!B{F0}:B{z}", "width": 26, "height": 8, "colors": [WINE], "legend": False}]}


def in_tab(data):
    f = [cell("B3", "Money coming in once you're retired, besides Social Security. Amounts before taxes.")]
    put(f, 5, "BCDEFGH", ["Source", "Whose?", "A month", "Starts at age", "Ends at age", "Rises with inflation?", "A year"])
    z = F0 + NI - 1
    for k in range(NI):
        r = F0 + k
        put(f, r, "BCDEFG", data["inc"][k])
        pa = f'{key(f"C{r}")}="partner"'
        A = f"IF({pa},{V['AP']},{V['AM']})"
        f += [cell(f"H{r}", f'=IF(N(D{r})<=0,"",S{r})', M), cell(f"S{r}", f"=ROUND(12*MAX(0,N(D{r})),2)"), cell(f"T{r}", f"=IF(N(E{r})>0,MAX(0,INT(E{r})-{A}),0)"), cell(f"U{r}", f'=MIN(IF(N(F{r})>0,INT(F{r})-1-{A},999),IF({pa},{V["EP"]},IF({key(f"C{r}")}="me",{V["EM"]},{V["EN"]})))'), cell(f"V{r}", f'=IF({key(f"G{r}")}="no",1,0)')]
    a = z + 4
    put(f, a, "BCDEFGH", ["When", "My age", "Social Security", "Other income", "From savings", "Total a month", "Of that, taxes"])
    for k in range(6):
        r = a + 1 + k
        n = f"S{r}"
        f += [cell(n, f"={V['RN']}+{5 * k}"), cell(f"T{r}", f"=IF({n}<={V['EN']},1,0)"), cell(f"B{r}", "First year" if k == 0 else f"{5 * k} years in")]
        g = lambda x, fmt=M: f'=IF(T{r}=0,"",{x})'
        f += [cell(f"C{r}", g(f"{V['AM']}+{n}"), "0"), cell(f"D{r}", g(f"ROUND({at('U', n)}/12,2)"), M), cell(f"E{r}", g(f"ROUND({at('V', n)}/12,2)"), M), cell(f"F{r}", g(f"ROUND(MAX(0,{at('T', n)}-{at('U', n)}-{at('V', n)})/12,2)"), M), cell(f"G{r}", g(f"D{r}+E{r}+F{r}"), M), cell(f"H{r}", g(f"ROUND({at('T', n)}*{V['TAX']}/12,2)"), M)]
    e = a + 6
    f.append(cell(f"B{e + 1}", "Big events aren't in this table. They come out of savings on Timeline."))
    return {"name": IN_T, "columns": [], "hide_gridlines": True, "tab_color": PINE, "grid_rows": e + 21, "grid_cols": 22, "column_widths": dict({"A": 2.5, "B": 30, "C": 14, "D": 17, "E": 16, "F": 16, "G": 21, "H": 17, "I": 2.5}, **{c: 3 for c in "STUV"}), "hidden_columns": list("STUV"),
            "section_bars": [title("B2:H2", "INCOME"), sub(f"B{a - 1}:H{a - 1}", "MY RETIREMENT PAYCHECK", "left", GOLD_L), sub(f"B{e + 3}:H{e + 3}", "WHERE EACH PAYCHECK COMES FROM")], "formulas": f, "conditional_formats": [bad_input(f"D{F0}:F{z}")],
            "fills": [{"range": "B5:H5", "color": PINE}, {"range": f"H{F0}:H{z}", "color": CALC}, {"range": f"B{a}:H{a}", "color": WINE}, {"range": f"B{a + 1}:H{e}", "color": CALC}], "borders": [{"range": f"B5:H{z}", "color": BORDER}, {"range": f"B{a}:H{e}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{z}", "type": "list", "values": ["Me", "Partner", "Both"], "strict": False}, {"range": f"G{F0}:G{z}", "type": "list", "values": ["Yes", "No"], "strict": False}], "number_formats": [{"range": f"D{F0}:D{z}", "format": M}, {"range": f"E{F0}:F{z}", "format": "0"}],
            "text_styles": [note("B3", 10), head("B5:H5"), bold(f"B{F0}:B{e}", 10), {"range": f"C{F0}:H{z}", "align": "center"}, bold(f"D{F0}:D{z}", 11, WINE, "center"), head(f"B{a}:H{a}"), {"range": f"C{a + 1}:H{e}", "align": "center"}, bold(f"G{a + 1}:G{e}", 11, WINE, "center"), note(f"B{e + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"B{e + 4}", "data": f"{IN_T}!D{a}:F{e}", "categories": f"{IN_T}!B{a + 1}:B{e}", "width": 25, "height": 8, "colors": [PINE, GOLD, WINE]}]}


def ss_tab(data):
    (b1, c1), (b2, c2) = data["ss"]
    f = [cell("B3", "Type the monthly benefit at full retirement age from your statement at ssa.gov.")]
    put(f, 5, "BCDE", ["My benefits", f"={V['NAME']}", f'=IF({V["HASP"]}=1,{V["PNAME"]},"Partner")', "Note"])
    put(f, 6, "BCDE", ["A month at full retirement age", b1, b2, "In today's dollars, before taxes."])
    put(f, 7, "BCDE", ["I plan to claim at age", c1, c2, "From 62 to 70. Blank = 67."])
    put(f, 8, "BE", ["Full retirement age", "Set by your birth year."])
    put(f, 9, "BE", ["My benefit a month", "What the plan uses."])
    fra = lambda x: f'=INT({x}/12)&IF(MOD({x},12)=0,""," and "&MOD({x},12)&" months")'
    f += [cell("C8", fra(V["FM"])), cell("D8", f'=IF({V["HASP"]}=0,"",{fra(V["FP"])[1:]})')]
    for c, h, F in (("C", "R", "FM"), ("D", "S", "FP")):
        f.append(cell(f"{h}7", f"=IF(N({c}7)>0,MIN(70,MAX(62,INT({c}7))),67)"))
    f += [cell("C9", f"=ROUND(MAX(0,N(C6))*{factor('R7', V['FM'])},2)", M), cell("D9", f"=IF({V['HASP']}=0,0,ROUND(MAX(0,N(D6))*{factor('S7', V['FP'])},2))", M), cell("R8", f"={V['AM']}"), cell("S8", f"=IF({V['HASP']}=0,0,{V['AP']})")]
    a = 13
    put(f, a, "BCDEFGH", ["Claim at age", "A month", "Total by plan age", "Ahead of 62 from age", "A month", "Total by plan age", "Ahead of 62 from age"])
    f += [cell(f"C{a - 1}", "=C5"), cell(f"F{a - 1}", "=D5")]
    for k in range(9):
        r = a + 1 + k
        f.append(cell(f"B{r}", 62 + k, "0"))
        for (m, tot, be), b, F, A, E, hp in ((("C", "D", "E"), "C6", "FM", "AM", "EM", "1"), (("F", "G", "H"), "D6", "FP", "AP", "EP", V["HASP"])):
            no = f"OR({hp}=0,N({b})<=0)" if hp != "1" else f"N({b})<=0"
            f += [cell(f"{m}{r}", f'=IF({no},"",ROUND({b}*{factor(f"B{r}", V[F])},2))', M), cell(f"{tot}{r}", f'=IF({m}{r}="","",ROUND({m}{r}*12*MAX(0,{V[A]}+{V[E]}-B{r}+1),2))', M), cell(f"{be}{r}", '="-"' if k == 0 else f'=IF({m}{r}="","",ROUNDUP(ROUND(({m}{r}*B{r}-{m}${a + 1}*62)/({m}{r}-{m}${a + 1}),6),0))', "0")]
    e = a + 9
    f.append(cell(f"B{e + 1}", "Gold = your choice. Green = the highest total if you live to your plan age. Waiting pays more a month, for life."))
    s = lambda c: f"{c}{a + 1}:{c}{e}"
    best = lambda c: cf(s(c), f"AND(ISNUMBER({c}{a + 1}),{c}{a + 1}=MAX({c}${a + 1}:{c}${e}))", GOOD)
    return {"name": SS_T, "columns": [], "hide_gridlines": True, "tab_color": WINE, "grid_rows": e + 21, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 31, "C": 17, "D": 20, "E": 24, "F": 17, "G": 20, "H": 24, "I": 2.5, "R": 5, "S": 5}, "hidden_columns": ["R", "S"],
            "section_bars": [title("B2:H2", "SOCIAL SECURITY"), sub("B11:H11", "WHEN SHOULD I CLAIM?", "left", GOLD_L), sub(f"B{e + 3}:H{e + 3}", "MONTHLY BENEFIT BY CLAIMING AGE")], "formulas": f,
            "conditional_formats": [bad_input("C6:D7"), best("D"), best("G"), cf(s("C"), f"AND(ISNUMBER($C{a + 1}),$B{a + 1}=$R$7)", GOLD_L), cf(f"F{a + 1}:F{e}", f"AND(ISNUMBER($F{a + 1}),$B{a + 1}=$S$7)", GOLD_L)],
            "fills": [{"range": "B5:H5", "color": PINE}, {"range": "C8:D8", "color": CALC}, {"range": "B9:D9", "color": SAGE_L}, {"range": "C12:E12", "color": PINE}, {"range": "F12:H12", "color": WINE}, {"range": f"B{a}:E{a}", "color": SAGE_L}, {"range": f"F{a}:H{a}", "color": WINE_L}, {"range": f"B{a + 1}:H{e}", "color": CALC}],
            "borders": [{"range": "B5:D9", "color": BORDER}, {"range": f"B{a}:H{e}", "color": BORDER}], "number_formats": [{"range": "C6:D6", "format": M}, {"range": "C7:D7", "format": "0"}],
            "text_styles": [note("B3", 10), head("B5:H5"), bold("B6:B9", 10), bold("C6:D9", 11, WINE, "center"), note("E6:E9", 9), head("C12:H12"), bold(f"B{a}:H{a}", 9, None, "center"), bold(f"B{a + 1}:B{e}", 11, None, "center"), {"range": f"C{a + 1}:H{e}", "align": "center"}, bold(s("C"), 11, PINE, "center"), bold(s("F"), 11, WINE, "center"), note(f"B{e + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"B{e + 4}", "data": f"{SS_T}!C{a}:C{e}", "categories": f"{SS_T}!B{a + 1}:B{e}", "width": 27, "height": 7.5, "colors": [PINE], "legend": False}]}


def ssn(n, sm, sp, km, kp):
    return f"12*({sm}*({n}>={km})*({n}<={V['EM']})+{sp}*{V['HASP']}*({n}>={kp})*({n}<={V['EP']}))"


def tl_tab(data):
    f = [cell("B3", "One row a year, in today's dollars.")]
    put(f, 5, "BCDEFGHIJKLM", ["Year", "My age", "Partner's age", "Phase", "Start of year", "Savings added", "Income", "Spending and taxes", "Big events", "From savings", "Growth", "End of year"])
    S1 = lambda c: rng(SP, c, F0, NS)
    E1 = lambda c: rng(SP, c, E0, NE)
    I1 = lambda c: rng(IN, c, F0, NI)
    for n in range(NY):
        r = F0 + n
        ok, ret = f"S{r}=1", f"{n}>={V['RN']}"
        f += [cell(f"R{r}", n), cell(f"S{r}", f"=IF({n}<={V['EN']},1,0)"),
              cell(f"T{r}", f"=ROUND(SUMPRODUCT({S1('S')}*({n}>={S1('T')})*({n}<{S1('U')})*(1-{S1('V')}*IF({n}>={V['SLOW']},1-{V['SLSH']},0)))/(1-{V['TAX']}),2)"), cell(f"U{r}", f"=ROUND({ssn(n, V['SSM'], V['SSP'], V['KM'], V['KP'])},2)"),
              cell(f"V{r}", f"=ROUND(SUMPRODUCT({I1('S')}*({n}>={I1('T')})*({n}<={I1('U')})*(1+{V['INF']})^(-{I1('V')}*({n}-{I1('T')}))),2)")]
        f += [cell(f"{c}{r}", f"=SUMPRODUCT({E1(x)}*({n}>={E1('U')})*({n}<={E1('W')})*(MOD({n}-{E1('U')},{E1('V')})=0))") for c, x in (("W", "S"), ("Z", "T"))]
        nx = "0" if n == NY - 1 else f"X{r + 1}"
        f += [cell(f"X{r}", f"=IF({ok},MAX(0,ROUND({nx}/(1+{V['REALR']})+MAX(0,T{r}-U{r}-V{r})+W{r}-Z{r},2)),0)"), cell(f"Y{r}", f"=IF({ok},IF(IF({ret},MAX(0,T{r}-U{r}-V{r}),0)+W{r}>F{r}+G{r}+Z{r}+0.5,1,0),0)")]
        g = lambda x: f'=IF({ok},{x},"")'
        f += [cell(f"B{r}", g(f"YEAR({V['TD']})+{n}"), "0"), cell(f"C{r}", g(f"{V['AM']}+{n}"), "0"), cell(f"D{r}", f'=IF(AND({ok},{V["HASP"]}=1),{V["AP"]}+{n},"")', "0"), cell(f"E{r}", g(f'IF(Y{r}=1,"Money ran out",IF({ret},"Retired","Saving"))')),
              cell(f"F{r}", f"={V['BAL']}" if n == 0 else g(f"M{r - 1}"), MD), cell(f"G{r}", g(f"IF({ret},0,ROUND(({V['CM']}*({n}<{V['RM']})+{V['CP']}*({n}<{V['RP']})+{V['CB']})*(1+{V['GR']})^{n},2))"), MD),
              cell(f"H{r}", g(f"IF({ret},U{r}+V{r},0)"), MD), cell(f"I{r}", g(f"IF({ret},T{r},0)"), MD), cell(f"J{r}", g(f"Z{r}-W{r}"), "+$#,##0;-$#,##0;\"-\""), cell(f"K{r}", g(f"MIN(F{r}+G{r}+Z{r},IF({ret},MAX(0,I{r}-H{r}),0)+W{r})"), MD),
              cell(f"L{r}", g(f"ROUND(MAX(0,F{r}+Z{r}-K{r})*IF({ret},{V['REALR']},{V['REAL']}),2)"), MD), cell(f"M{r}", g(f"ROUND(F{r}+G{r}+Z{r}-K{r}+L{r},2)"), MD)]
    hid = list("RSTUVWXYZ")
    s = f"E{F0}:E{YZ}"
    return {"name": TL_T, "columns": [], "hide_gridlines": True, "tab_color": GOLD, "grid_rows": YZ + 1, "grid_cols": 26, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 9, "C": 9, "D": 14, "E": 16, "F": 15, "G": 15, "H": 14, "I": 19, "J": 13, "K": 15, "L": 13, "M": 16, "N": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:M2", "TIMELINE")], "formulas": f, "conditional_formats": [cf(f"B{F0}:M{YZ}", f'$E{F0}="Money ran out"', WARN), cf(s, f'$E{F0}="Retired"', GOOD), cf(s, f'$E{F0}="Saving"', GOLD_L), cf(f"J{F0}:J{YZ}", f"N($J{F0})>0", GOOD), cf(f"J{F0}:J{YZ}", f"N($J{F0})<0", GOLD_L)],
            "fills": [{"range": "B5:M5", "color": PINE}, {"range": f"B{F0}:M{YZ}", "color": CALC}], "borders": [{"range": f"B5:M{YZ}", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:M5"), {"range": f"B{F0}:M{YZ}", "align": "center"}, bold(f"B{F0}:C{YZ}", 10, None, "center"), bold(f"M{F0}:M{YZ}", 11, WINE, "center")]}


W0, H0 = 7, 8                     # What If: first idea row; hidden yearly rows start at H0 (column pairs from Z on)
wb = lambda k: col(27 + 2 * k)
wf = lambda k: col(28 + 2 * k)


def wi_tab(data):
    f = [cell("B3", "Test an idea. Fill in only what changes; blank means same as now.")]
    put(f, 5, "BCDEFGHIJKL", ["What if I...", "Retire later (years)", "Save more a month", "Spend less a month", "Claim Social Security at", "Return change", "Retired at (my age)", "Money lasts to age", "Left at the end", "Compared with now", "Verdict"])
    ver = lambda r: f'IF(I{r}="","",IF(U{r}=0,"Money lasts","Runs out"))'
    f += [cell("B6", "My plan now"), cell("T6", 1), cell("H6", f"={V['AM']}+{V['RN']}", "0"), cell("U6", f"={V['NSH']}"), cell("I6", f'={V["LAST"]}&IF(U6=0,"+","")'), cell("J6", f"={V['LEFT']}", M), cell("K6", "-"), cell("L6", "=" + ver(6))]
    z = W0 + NW - 1
    hz = H0 + NY - 1
    for k in range(NW):
        r = W0 + k
        put(f, r, "BCDEFG", data["wi"][k])
        b, s = wb(k), wf(k)
        any_ = f'AND(TRIM(B{r}&"")="",COUNT(C{r}:G{r})=0)'
        d = f"INT(N($C${r}))"
        cl = f"MIN(70,MAX(62,INT(F{r})))"
        f += [cell(f"T{r}", f"=IF({any_},0,1)"), cell(f"M{r}", f"=MAX(0,MIN({V['EN']},{V['RN']}+INT(N(C{r}))))"), cell(f"N{r}", f"=IF(ABS(N(G{r}))>=1,N(G{r})/100,N(G{r}))"), cell(f"O{r}", f"=(1+{V['RET']}+N{r})/(1+{V['INF']})-1"), cell(f"P{r}", f"=(1+{V['RRET']}+N{r})/(1+{V['INF']})-1")]
        for c, kk, ss_, src, F, A, i in (("Q", "KM", "SSM", "C6", "FM", "AM", "V"), ("R", "KP", "SSP", "D6", "FP", "AP", "W")):
            f += [cell(f"{c}{r}", f"=IF(N(F{r})>0,MAX(0,{cl}-{V[A]}),{V[kk]})"), cell(f"{i}{r}", f"=IF(N(F{r})>0,ROUND(MAX(0,N({SS}!{src}))*{factor(cl, V[F])},2),{V[ss_]})")]
        f += [cell(f"U{r}", f"=SUM({s}{H0}:{s}{hz})"), cell(f"S{r}", f"=IF(U{r}=0,{V['EN']},MATCH(1,{s}{H0}:{s}{hz},0)-1)"),
              cell(f"H{r}", f'=IF(T{r}=0,"",{V["AM"]}+M{r})', "0"), cell(f"I{r}", f'=IF(T{r}=0,"",({V["AM"]}+S{r})&IF(U{r}=0,"+",""))'), cell(f"J{r}", f'=IF(T{r}=0,"",INDEX({b}{H0}:{b}{hz},{V["EN"]}+1))', M), cell(f"K{r}", f'=IF(T{r}=0,"",ROUND(J{r}-$J$6,2))', "+$#,##0;-$#,##0;$0"), cell(f"L{r}", "=" + ver(r))]
        for n in range(NY):
            y, t = H0 + n, F0 + n
            pv = V["BAL"] if n == 0 else f"{b}{y - 1}"
            ret = f"{n}>=$M${r}"
            T = lambda c: f"{TL}!${c}${t}"
            add = f"IF({ret},0,({V['CM']}*({n}<{V['RM']}+{d})+{V['CP']}*({n}<{V['RP']}+{d})+{V['CB']})*(1+{V['GR']})^{n}+12*N($D${r}))"
            need = f"(IF({ret},MAX(0,{T('T')}-12*N($E${r})/(1-{V['TAX']})-{ssn(n, f'$V${r}', f'$W${r}', f'$Q${r}', f'$R${r}')}-{T('V')}),0)+{T('W')})"
            av = f"({pv}+{add}+{T('Z')})"
            f += [cell(f"{b}{y}", f"=IF({n}>{V['EN']},0,ROUND(MAX(0,{av}-{need})+MAX(0,{pv}+{T('Z')}-MIN({av},{need}))*IF({ret},$P${r},$O${r}),2))"), cell(f"{s}{y}", f"=IF({n}>{V['EN']},0,IF({need}>{av}+0.5,1,0))")]
    hid = list("MNOPQRSTUVW") + [x for k in range(NW) for x in (wb(k), wf(k))]
    sK, sL = f"K{W0}:K{z}", f"L6:L{z}"
    return {"name": WI_T, "columns": [], "hide_gridlines": True, "tab_color": WINE, "grid_rows": hz + 1, "grid_cols": colnum_(wf(NW - 1)), "column_widths": dict({"A": 2.5, "B": 34, "C": 13, "D": 13, "E": 13, "F": 16, "G": 11, "H": 12, "I": 14, "J": 16, "K": 18, "L": 15}, **{c: 3 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:L2", "WHAT IF"), sub(f"B{z + 3}:L{z + 3}", "LEFT AT THE END OF THE PLAN", "left", GOLD_L)], "formulas": f, "conditional_formats": [bad_input(f"D{W0}:F{z}"), cf(sK, f"N($K{W0})>0", GOOD), cf(sK, f"N($K{W0})<0", GOLD_L), eq(sL, "Money lasts", GOOD), eq(sL, "Runs out", WARN)],
            "fills": [{"range": "B5:L5", "color": PINE}, {"range": "B6:L6", "color": SAGE_L}, {"range": f"H{W0}:L{z}", "color": CALC}], "borders": [{"range": f"B5:L{z}", "color": BORDER}], "number_formats": [{"range": f"C{W0}:C{z}", "format": "0"}, {"range": f"D{W0}:E{z}", "format": M}, {"range": f"F{W0}:F{z}", "format": "0"}, {"range": f"G{W0}:G{z}", "format": "0.0%"}], "row_heights": {"5": 40},
            "text_styles": [note("B3", 10), head("B5:L5"), bold(f"B6:B{z}", 10), {"range": f"C6:L{z}", "align": "center"}, bold(f"H6:I{z}", 11, PINE, "center"), bold(f"J6:J{z}", 11, WINE, "center"), bold(f"L6:L{z}", 10, None, "center")],
            "charts": [{"type": "barh", "anchor": f"B{z + 4}", "data": f"{WI_T}!J5:J{z}", "categories": f"{WI_T}!B6:B{z}", "width": 30, "height": 8, "colors": [WINE], "legend": False}]}


colnum_ = C.colnum
KEYD = [("I retire", None, "The month you reach your retirement age."), ("Catch-up savings", 600, "From the year you turn 50, you can add extra to a 401(k) or IRA."), ("Bigger catch-up", 720, "In the years you turn 60 to 63, many 401(k) plans allow even more."), ("Penalty-free withdrawals", 714, "At 59 and a half, the 10% early withdrawal penalty usually ends."), ("Earliest Social Security", 744, "You can claim, but the monthly amount is lower for life."),
        ("Medicare", 780, "Sign-up opens 3 months before the month you turn 65."), ("Full retirement age", "FRA", "You get your full Social Security benefit."), ("Largest Social Security", 840, "Waiting past 70 adds nothing more."), ("Required withdrawals start", "RMD", "You must start taking money from most pre-tax accounts.")]
KEYD = [KEYD[0], KEYD[1], KEYD[3], KEYD[2]] + KEYD[4:]
KC = F0 + len(KEYD) + 4           # Key Dates: first checklist row


def kd_tab(data):
    f = [cell("B3", "Worked out from your birthdays. Rules can change, so check them before you act.")]
    put(f, 5, "BCDEFG", ["Milestone", f"={V['NAME']}", "When", f'=IF({V["HASP"]}=1,{V["PNAME"]},"Partner")', "When", "Good to know"])
    st = lambda d: f'IF({d}="","",IF({d}<={V["TD"]},"Passed",IF({d}-{V["TD"]}<61,"In "&({d}-{V["TD"]})&IF({d}-{V["TD"]}=1," day"," days"),IF({d}-{V["TD"]}<730,"In "&ROUND(({d}-{V["TD"]})/30.4375,0)&" months","In "&INT(({d}-{V["TD"]})/365.25)&" years"))))'
    for k, (n, m, d) in enumerate(KEYD):
        r = F0 + k
        f += [cell(f"B{r}", n), cell(f"G{r}", d)]
        for a, b, c, F, h in (("C", "C6", "C", "FM", "D"), ("E", "D6", "D", "FP", "F")):
            B = f"{SET}!{b}"
            mm = f"12*IF(N({SET}!{c}7)>0,INT({SET}!{c}7),65)" if m is None else V[F] if m == "FRA" else f"IF(YEAR({B})>=1960,900,876)" if m == "RMD" else str(m)
            f += [cell(f"{a}{r}", f'=IF({okd(B)},EDATE({B},{mm}),"")', DATE_FMT), cell(f"{h}{r}", f"={st(f'{a}{r}')}")]
    z = F0 + len(KEYD) - 1
    a, e = KC, KC + NK - 1
    put(f, a - 1, "BCE", ["When", "Done", "To do"])
    for k in range(NK):
        d, w, t = data["ck"][k]
        put(f, a + k, "BCE", [w, d, t])
    f += [cell("S5", f'=SUMPRODUCT((TRIM(E{a}:E{e}&"")<>"")*1)'), cell("S6", f'=SUMPRODUCT((TRIM(E{a}:E{e}&"")<>"")*(TRIM(C{a}:C{e}&"")<>"")*(C{a}:C{e}<>FALSE))')]
    return {"name": KD_T, "columns": [], "hide_gridlines": True, "tab_color": GOLD, "grid_rows": e + 1, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 28, "C": 16, "D": 15, "E": 16, "F": 15, "G": 66, "H": 2.5, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:G2", "KEY DATES"), sub(f"B{a - 2}:G{a - 2}", "MY CHECKLIST", "left", GOLD_L)], "formulas": f,
            "conditional_formats": [cf(f"{c}{F0}:{c}{z}", f'{c}{F0}="Passed"', "ECECEC") for c in "DF"] + [cf(f"{c}{F0}:{c}{z}", f'OR(RIGHT({c}{F0},4)="days",RIGHT({c}{F0},3)="day",RIGHT({c}{F0},6)="months")', GOLD_L) for c in "DF"] + [cf(f"B{a}:G{e}", f'AND($C{a}<>"",$C{a}<>FALSE,$E{a}<>"")', GOOD)],
            "fills": [{"range": "B5:G5", "color": PINE}, {"range": f"B{F0}:G{z}", "color": CALC}, {"range": f"B{a - 1}:G{a - 1}", "color": WINE}], "borders": [{"range": f"B5:G{z}", "color": BORDER}, {"range": f"B{a - 1}:G{e}", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": f"B{a}:B{e}", "type": "list", "values": ["5+ years before", "2 to 4 years before", "Last year", "After you retire"], "strict": False}, {"range": f"C{a}:C{e}", "type": "list", "values": ["✓"], "strict": False}],
            "text_styles": [note("B3", 10), head("B5:G5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:F{z}", "align": "center"}, bold(f"C{F0}:C{z}", 10, PINE, "center"), bold(f"E{F0}:E{z}", 10, WINE, "center"), note(f"G{F0}:G{z}", 9), head(f"B{a - 1}:G{a - 1}"), bold(f"E{a - 1}", 9, WHITE, "left"), {"range": f"B{a}:B{e}", "size": 10}, bold(f"C{a}:C{e}", 12, PINE, "center"), bold(f"E{a}:E{e}", 10)]}


def dash_tab(data):
    f = [cell("B3", f'={V["NAME"]}&IF({V["HASP"]}=1," and "&{V["PNAME"]},"")&"  |  "&TEXT({V["TD"]},"mmmm d, yyyy")'), cell("R4", f"=IF({V['NEED']}<=0,1,MIN(1,{V['HAVE']}/{V['NEED']}))"), cell("R5", f"=MAX(0,ROUND({V['NEED']}-{V['HAVE']},2))"),
         cell("R6", f"=IF(OR(R5=0,{V['RN']}=0),0,ROUND(R5/IF(ABS({V['REAL']})<0.0000001,{V['RN']},((1+{V['REAL']})^{V['RN']}-1)/{V['REAL']})/12,2))"), cell("R7", f"=IF(OR({SET}!C9=\"\",{SP}!G{F0 + NS}=0),0,1)")]
    ks = [kpi("B5", "RETIRED IN", f'=IF({V["RN"]}=0,"Now",{V["RN"]}&IF({V["RN"]}=1," year"," years")&" ("&(YEAR({V["TD"]})+{V["RN"]})&")")', None, PINE), kpi("D5", "SAVED NOW", f"={V['BAL']}", M, WINE), kpi("F5", "SAVED BY THEN", f"={V['HAVE']}", M, GOLD), kpi("H5", "NEEDED BY THEN", f'=IF(R7=0,"-",{V["NEED"]})', M, PINE),
          kpi("B9", "ON TRACK", '=IF(R7=0,"-",R4)', "0%", GOLD), kpi("D9", "MONEY LASTS TO MY AGE", f'=IF(R7=0,"-",{V["LAST"]}&IF({V["NSH"]}=0,"+",""))', None, PINE), kpi("F9", "MONTHLY PAYCHECK", f"={IN}!G{F0 + NI + 4}", M, WINE), kpi("H9", "LEFT AT THE END", f'=IF(R7=0,"-",{V["LEFT"]})', M, GOLD)]
    f.append(cell("B13", f'={bar10("R4")}&"  "&TEXT(R4,"0%")&" of what you need"'))
    f.append(cell("B14", f'=IF({SET}!C9="","Start on Setup: add your birthday.",IF(R7=0,"Next, fill in Spending so the plan knows what you need.",IF({V["NSH"]}=0,"On track! Your money lasts through your plan.",IF(R6>0,"Not there yet. Saving about "&TEXT(R6,"$#,##0")&" more a month until you retire would close the gap.",IF(R5=0,"Careful: a big event costs more than you have saved at that point. Check Timeline.","Careful: your money runs out at age "&{V["LAST"]}&". Try spending less or adding income on What If.")))))'))
    put(f, 17, "BCDEF", ["A month", "My age", "Social Security", "Other income", "From savings"])
    s0 = F0 + NI + 4
    for k in range(5):
        r = 18 + k
        f += [cell(f"B{r}", f"={IN}!B{s0 + k}")] + [cell(f"{c}{r}", f"={IN}!{c}{s0 + k}", "0" if c == "C" else M) for c in "CDEF"]
    put(f, 17, "HI", ["Key date for me", "When"])
    for k, i in enumerate((0, 4, 5, 6, 8)):
        f += [cell(f"H{18 + k}", KEYD[i][0]), cell(f"I{18 + k}", f"={KD}!C{F0 + i}", DATE_FMT)]
    put(f, 26, "BCDEF", ["What if", "", "Money lasts to", "Left at the end", "Compared"])
    for k in range(5):
        r, s = 27 + k, W0 + k
        f += [cell(f"B{r}", f'=TRIM({WI}!B{s}&"")'), cell(f"D{r}", f"={WI}!I{s}"), cell(f"E{r}", f"={WI}!J{s}", M), cell(f"F{r}", f"={WI}!K{s}", "+$#,##0;-$#,##0;$0")]
    put(f, 26, "HI", ["My plan", "Amount"])
    for k, (lab, x, fmt) in enumerate([("We save a month", f"={SV}!F{F0 + NA}+{SV}!G{F0 + NA}", M), (f"Social Security, me", f"={V['SSM']}", M), ("Social Security, partner", f"={V['SSP']}", M), ("Pre-tax share of savings", f"={SV}!C{F0 + NA + 4}", "0%"), ("Checklist done", f'={KD}!S6&" of "&{KD}!S5', None)]):
        f += [cell(f"H{27 + k}", lab), cell(f"I{27 + k}", x, fmt)]
    y = 33
    put(f, 17, "TU", ["My age", "Our savings"])
    for i in range(NP + 1):
        r = 18 + i
        f += [cell(f"S{r}", f"=ROUND({V['EN']}*{i}/{NP},0)"), cell(f"T{r}", f"={V['AM']}+S{r}", "0"), cell(f"U{r}", f"=N({at('F', f'S{r}')})", M)]
    sF = "F27:F31"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": PINE, "grid_rows": y + 20, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 18, "C": 18, "D": 18, "E": 18, "F": 17, "G": 10, "H": 28, "I": 19, "J": 2.5, "R": 10, "S": 5, "T": 5, "U": 5}, "hidden_columns": list("RSTU"),
            "section_bars": [title("B2:I2", "MY RETIREMENT PLAN"), sub("B16:F16", "MY RETIREMENT PAYCHECK"), sub("H16:I16", "KEY DATES", "left", GOLD_L), sub("B25:F25", "WHAT IF", "left", WINE_L), sub("H25:I25", "AT A GLANCE"), sub(f"B{y}:I{y}", "OUR SAVINGS OVER TIME", "left", GOLD_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B14:I14", 'LEFT($B$14,7)="Careful"', WARN), cf("B14:I14", 'LEFT($B$14,8)="On track"', GOOD), cf("B14:I14", '$B$14<>""', GOLD_L), cf(sF, "N($F27)>0", GOOD), cf(sF, "N($F27)<0", GOLD_L)],
            "fills": [{"range": "B17:F17", "color": PINE}, {"range": "H17:I17", "color": WINE}, {"range": "B26:F26", "color": WINE}, {"range": "H26:I26", "color": PINE}] + [{"range": x, "color": CALC} for x in ("B18:F22", "H18:I22", "B27:F31", "H27:I31")],
            "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("B17:F22", "H17:I22", "H26:I31")] + [{"range": "B26:F31", "color": BORDER, "inner_vertical": False}],
            "text_styles": [note("B3", 11), bold("B13", 12, WINE), bold("B14", 11)] + [head(x) for x in ("B17:F17", "H17:I17", "B26:F26", "H26:I26")] + [bold(x, 10) for x in ("B18:B22", "H18:H22", "B27:B31", "H27:H31")] + [{"range": x, "align": "center"} for x in ("C18:F22", "I18:I22", "D27:F31", "I27:I31")] + [bold("E27:E31", 10, WINE, "center")],
            "charts": [{"type": "line", "anchor": f"B{y + 1}", "data": f"{DASH_T}!U17:U{18 + NP}", "categories": f"{DASH_T}!T18:T{18 + NP}", "plot_hidden": True, "width": 28.5, "height": 8.5, "colors": [WINE], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, sv_tab, sp_tab, in_tab, ss_tab, tl_tab, wi_tab, kd_tab)]
    return {"filename": "Retirement Planner", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": WINE, "section_colors": [PINE, SAGE_L, GOLD_L], "chart_palette": [PINE, WINE, GOLD]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
