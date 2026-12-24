"""Sheetsmith spec generator: Coast FIRE Calculator (10 tabs). All math is in today's dollars (returns after inflation).
Accounts, Spending and Check-Ins follow the FIRE Calculator (../fi)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

COAL, EMBER, AMBER, TEAL, EMBER_L, AMBER_L, TEAL_L, WHITE = "12395B", "CF5A41", "F0C26B", "1B8593", "FBE5DF", "FCF3DD", "DDF1F3", "FFFFFF"
C.configure(INK="17324A", DARK=(COAL, EMBER, TEAL), MAIN=COAL, SUBC=TEAL_L, BORDER="D6E0E6", CALC="F7FAFB")
from common import cell, bold, note, bad_input, date_of, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, AC_T, SP_T, TY_T, WI_T, YR_T, DN_T, CK_T = ("Start Here", "Dashboard", "Setup", "Accounts", "Spending", "Coast Ages", "What If", "Year by Year", "Downshift", "Check-Ins")
q = lambda t: f"'{t}'"
SET, AC, SP, TY, WI, YR, DN = (q(t) for t in (SET_T, AC_T, SP_T, TY_T, WI_T, YR_T, DN_T))
NAMES = ["TD", "NAME", "AGE", "RET", "INF", "WR", "GR", "RAGE", "PEN", "REAL", "INV", "SAVE", "NOW", "AFTER", "FIRE", "COAST", "CN", "STOPBAL"]
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(NAMES)}
L = {n: f"R{4 + i}" for i, n in enumerate(NAMES)}
NA, NS, NT, NW, NQ, NY, NC, NJ = 14, 20, 8, 6, 8, 70, 30, 8
F0 = 6
NP = 24
YZ = F0 + NY
M = "$#,##0"
yr = lambda c: f"{YR}!${c}${F0}:${c}${YZ}"
ACC = "L"                                   # Year by Year: hidden "keep saving" path
wc = lambda k: col(13 + k)                  # Year by Year: hidden what-if path k (M..T)


def coastn(path, fire, real, rage):
    """first year the path covers the coast number for that year; 1000 when that is after retirement"""
    x = f"SUMPRODUCT(MIN(({yr(path)}<ROUND({fire}/(1+{real})^({rage}-{V['AGE']}-{yr('U')}),2))*1000+{yr('U')}))"
    return f"IF({x}>{rage}-{V['AGE']},1000,{x})"


def default_data():
    return {"name": "Quinn", "today": (2027, 6, 15), "age": 32, "ret": .07, "inf": .03, "wr": .04, "gr": .01, "rage": 62, "pen": 12000,
            "acc": [("401(k)", "Retirement", 118000, 12000, "Yes"), ("Employer match", "Retirement", 29000, 3900, "Yes"), ("Roth IRA", "Retirement", 41500, 7000, "Yes"), ("Brokerage", "Investing", 18600, 3600, "Yes"), ("Emergency fund", "Cash", 15000, 0, "No"), ("Home equity", "Home", 52000, 0, "No")] + [(None,) * 5] * 8,
            "sp": [("Housing", 1500, 800), ("Property tax and insurance", 340, None), ("Utilities", 230, None), ("Groceries", 580, None), ("Eating out", 240, 280), ("Transport", 360, 260), ("Health insurance", 170, 620), ("Medical", 80, 160), ("Phone and internet", 125, None), ("Kids", 420, 0), ("Travel", 220, 550),
                   ("Fun and hobbies", 170, 260), ("Clothing", 85, 60), ("Gifts and giving", 100, None), ("Subscriptions", 40, None), ("Home repairs", 140, None)] + [(None,) * 3] * 4,
            "ages": [50, 55, 57, 60, 62, 65, 67, 70], "within": [1, 3, 5, 8, 10, 15],
            "wi": [("Save $250 more a month", 250, None, None, None, None), ("Save $500 more a month", 500, None, None, None, None), ("Work until 65", None, None, None, 65, None), ("Spend $400 less a month retired", None, 400, None, None, None), ("Invest a $15,000 bonus", None, None, 15000, None, None), ("Retire at 57", None, None, None, 57, None),
                   ("Returns are 1% lower", None, None, None, None, -.01), ("Returns are 1% higher", None, None, None, None, .01)],
            "tax": .18, "weeks": 48, "jobs": [("Same job, 4 days a week", 32, 42), ("Same job, 3 days a week", 24, 42), ("Freelance work", 25, 62), ("Teach or tutor", 30, 34), ("Garden center", 36, 22), ("Coffee shop", 30, 19)] + [(None,) * 3] * 2,
            "ck": [((2026, 1, 1), 138400, "Started tracking"), ((2026, 4, 1), 146900, None), ((2026, 7, 1), 157300, "Raised 401(k) by 2%"), ((2026, 10, 1), 166800, None), ((2027, 1, 1), 184200, "Bonus invested"), ((2027, 4, 1), 198500, None), ((2027, 6, 15), 207100, None)] + [(None,) * 3] * 23}


DATA = default_data()


def start_tab(data):
    steps = ["1. Accounts: list what you've invested and what you add each year.", "2. Spending: type what you spend a month now, and what you expect to spend once you're retired.", "3. Setup: your age, the age you want to retire, and expected returns.", "4. Dashboard: see your Coast number and the age you can start coasting.",
             "5. Coast Ages and What If: compare retirement ages and test small changes.", "6. Downshift: see if a lighter job would cover your bills once you coast.", "7. Check-Ins: type your invested total every few months and watch the gap close."]
    tips = [("What's Coast FIRE?", "Having enough invested that growth alone gets you to retirement. You only need to earn what you spend."), ("Coast number", "What you'd need today to stop saving and still reach your FIRE number by your retirement age."), ("FIRE number", "Your yearly spending in retirement divided by your withdrawal rate. At 4%, that's 25 times your spending."),
            ("Today's dollars", "Every amount is in today's dollars. Inflation is already taken out of the returns."), ("What it leaves out", "Taxes on withdrawals, fees and market swings. Coasting relies on growth, so leave some room for bad years."), ("Not advice", "This is a planning tool, not financial advice. Talk to a professional before big decisions."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these calculate for you."), (GOOD, "Green: coasting, covered, or sooner than your plan."), (AMBER_L, "Sand: not yet, or later than your plan."), (WARN, "Red: something to check.")]
    return C.start_tab(START, "COAST FIRE CALCULATOR", "Save hard now, ease off later. Find the day you can coast.", steps, tips, colors, "Thank you for your purchase! Enjoy the ride.", COAL, EMBER, EMBER_L, TEAL)


def set_tab(data):
    P = "0.0%"
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."), ("Your age", "age", "0", "Your age now."), ("I want to retire at", "rage", "0", "Blank = 65."), None,
            ("Yearly return", "ret", P, "Before inflation. Blank = 7%."), ("Inflation", "inf", P, "Blank = 3%."), ("Your savings grow by", "gr", P, "Yearly raise in what you save, on top of inflation. Blank = 0%."), None,
            ("Withdrawal rate", "wr", P, "The share of your investments you spend each year in retirement. Blank = 4%."), ("Other income once retired", "pen", M, "Yearly, in today's dollars: pension, rent or Social Security. Only count it if it starts by your retirement age.")]
    f, fm, at = [cell("B4", "Setting"), cell("C4", "Yours"), cell("D4", "Note")], [], {}
    r = 5
    for x in rows:
        if x:
            put(f, r, "BCD", [x[0], data[x[1]], x[3]])
            at[x[1]] = f"C{r}"
            if x[2]:
                fm.append({"range": f"C{r}", "format": x[2]})
        r += 1
    p = lambda k, d: f"=IF(ISNUMBER({at[k]}),{C.pct_in(at[k])},{d})"
    vals = dict(TD=f"=IF({okd(at['today'])},INT({at['today']}),TODAY())", NAME=f'=TRIM({at["name"]}&"")', AGE=f"=MIN(100,MAX(0,INT(N({at['age']}))))", RET=p("ret", .07), INF=p("inf", .03), WR=f"=IF(N({at['wr']})>0,{C.pct_in(at['wr'])},0.04)", GR=p("gr", 0),
                RAGE=f"=MIN({L['AGE']}+{NY},MAX({L['AGE']}+1,IF(N({at['rage']})>0,INT({at['rage']}),65)))", PEN=f"=MAX(0,N({at['pen']}))", REAL=f"=(1+{L['RET']})/(1+{L['INF']})-1", INV=f"={AC}!D{F0 + NA}", SAVE=f"={AC}!E{F0 + NA}", NOW=f"={SP}!E{F0 + NS}", AFTER=f"={SP}!F{F0 + NS}",
                FIRE=f"=ROUND(MAX(0,{L['AFTER']}-{L['PEN']})/{L['WR']},2)", COAST=f"=ROUND({L['FIRE']}/(1+{L['REAL']})^({L['RAGE']}-{L['AGE']}),2)", CN=f"=IF({L['FIRE']}=0,1000,{coastn(ACC, V['FIRE'], V['REAL'], V['RAGE'])})", STOPBAL=f"=ROUND({L['INV']}*(1+{L['REAL']})^({L['RAGE']}-{L['AGE']}),2)")
    f += [cell(L[n], v, DATE_FMT if n == "TD" else None) for n, v in vals.items()]
    f += [cell("B17", "Return after inflation"), cell("C17", f"={L['REAL']}", "0.0%"), cell("B18", "Years to grow"), cell("C18", f"={L['RAGE']}-{L['AGE']}", "0")]
    num = [at[k] for k in ("age", "ret", "inf", "gr", "wr", "rage", "pen")]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": COAL, "grid_rows": 23, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 20, "D": 86, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date(at["today"])] + [bad_input(c) for c in num] + [cf(at["age"], f'{at["age"]}=""', AMBER_L)], "fills": [{"range": "B4:D4", "color": AMBER_L}, {"range": "B17:C18", "color": TEAL_L}], "borders": [{"range": x, "color": BORDER} for x in ("B4:D8", "B10:D12", "B14:D15", "B17:C18")],
            "number_formats": fm, "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B18", 10), bold("C5:C15", 11, EMBER, "center"), note("D5:D15", 9), bold("C17:C18", 11, TEAL, "center")]}


def ac_tab(data):
    f = [cell("B3", "What you've invested so far, and what you add each year.")]
    put(f, 5, "BCDEFG", ["Account", "Type", "Balance now", "You add each year", "Count it?", "Share"])
    z = F0 + NA - 1
    for k in range(NA):
        r = F0 + k
        put(f, r, "BCDEF", data["acc"][k])
        f += [cell(f"S{r}", f'=IF({key(f"F{r}")}="no",0,1)'), cell(f"G{r}", f'=IF(OR(S{r}=0,N(D{r})<=0,$D${z + 1}=0),"",D{r}/$D${z + 1})', "0%")]
    t = z + 1
    f += [cell(f"B{t}", "Counts toward Coast")] + [cell(f"{c}{t}", f'=ROUND(SUMIFS({c}{F0}:{c}{z},S{F0}:S{z},1,{c}{F0}:{c}{z},">0"),2)', M) for c in "DE"]
    f += [cell(f"B{t + 1}", "Everything listed"), cell(f"D{t + 1}", f'=ROUND(SUMIFS(D{F0}:D{z},D{F0}:D{z},">0"),2)', M), cell(f"E{t + 1}", f'=ROUND(SUMIFS(E{F0}:E{z},E{F0}:E{z},">0"),2)', M)]
    return {"name": AC_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": t + 21, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 28, "C": 16, "D": 17, "E": 18, "F": 19, "G": 10, "H": 2.5, "S": 3}, "hidden_columns": ["S"],
            "section_bars": [title("B2:G2", "ACCOUNTS"), sub(f"B{t + 3}:G{t + 3}", "WHERE IT IS", "left", TEAL_L)], "formulas": f, "conditional_formats": [bad_input(f"D{F0}:E{z}"), cf(f"B{F0}:G{z}", f'AND($S{F0}=0,$B{F0}<>"")', "ECECEC")],
            "fills": [{"range": "B5:G5", "color": COAL}, {"range": f"G{F0}:G{z}", "color": CALC}, {"range": f"B{t}:G{t}", "color": TEAL_L}, {"range": f"B{t + 1}:G{t + 1}", "color": CALC}], "borders": [{"range": f"B5:G{t + 1}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{z}", "type": "list", "values": ["Retirement", "Investing", "Health", "Cash", "Home", "Other"], "strict": False}, {"range": f"F{F0}:F{z}", "type": "list", "values": ["Yes", "No"], "strict": False}], "number_formats": [{"range": f"D{F0}:E{z}", "format": M}],
            "text_styles": [note("B3", 10), head("B5:G5"), bold(f"B{F0}:B{t + 1}", 10), {"range": f"C{F0}:G{t + 1}", "align": "center"}, bold(f"D{F0}:D{t}", 11, EMBER, "center"), bold(f"E{F0}:E{t}", 11, TEAL, "center")],
            "charts": [{"type": "bar", "anchor": f"B{t + 4}", "data": f"{AC_T}!D5:D{z}", "categories": f"{AC_T}!B{F0}:B{z}", "width": 21.5, "height": 7.5, "colors": [TEAL], "legend": False}]}


def sp_tab(data):
    f = [cell("B3", "Leave Retired blank if it stays the same.")]
    put(f, 5, "BCDEFG", ["Category", "A month now", "A month retired", "A year now", "A year retired", "Change a year"])
    z = F0 + NS - 1
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCD", data["sp"][k])
        any_ = f'AND(TRIM(B{r}&"")="",N(C{r})=0,N(D{r})=0)'
        f += [cell(f"S{r}", f"=ROUND(12*MAX(0,N(C{r})),2)"), cell(f"T{r}", f"=IF(ISNUMBER(D{r}),ROUND(12*MAX(0,D{r}),2),S{r})"), cell(f"E{r}", f'=IF({any_},"",S{r})', M), cell(f"F{r}", f'=IF({any_},"",T{r})', M), cell(f"G{r}", f'=IF({any_},"",ROUND(T{r}-S{r},2))', "+$#,##0;-$#,##0;$0")]
    t = z + 1
    f += [cell(f"B{t}", "Total"), cell(f"C{t}", f"=ROUND(E{t}/12,2)", M), cell(f"D{t}", f"=ROUND(F{t}/12,2)", M), cell(f"E{t}", f"=ROUND(SUM(S{F0}:S{z}),2)", M), cell(f"F{t}", f"=ROUND(SUM(T{F0}:T{z}),2)", M), cell(f"G{t}", f"=ROUND(F{t}-E{t},2)", "+$#,##0;-$#,##0;$0")]
    return {"name": SP_T, "columns": [], "hide_gridlines": True, "tab_color": AMBER, "grid_rows": t + 20, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 30, "C": 15, "D": 19, "E": 15, "F": 18, "G": 15, "H": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"],
            "section_bars": [title("B2:G2", "SPENDING"), sub(f"B{t + 2}:G{t + 2}", "NOW AND RETIRED", "left", AMBER_L)], "formulas": f, "conditional_formats": [bad_input(f"C{F0}:D{z}"), cf(f"G{F0}:G{z}", f"N($G{F0})<0", GOOD), cf(f"G{F0}:G{z}", f"N($G{F0})>0", AMBER_L)],
            "fills": [{"range": "B5:G5", "color": COAL}, {"range": f"E{F0}:G{z}", "color": CALC}, {"range": f"B{t}:G{t}", "color": EMBER_L}], "borders": [{"range": f"B5:G{t}", "color": BORDER}], "number_formats": [{"range": f"C{F0}:D{z}", "format": M}],
            "text_styles": [note("B3", 10), head("B5:G5"), bold(f"B{F0}:B{t}", 10), {"range": f"C{F0}:G{z}", "align": "center"}, bold(f"C{t}:G{t}", 11, EMBER, "center")],
            "charts": [{"type": "bar", "anchor": f"B{t + 3}", "data": f"{SP_T}!E5:F{z}", "categories": f"{SP_T}!B{F0}:B{z}", "width": 21, "height": 8, "colors": [COAL, EMBER]}]}


def res(f, r, n, cols, ok, h="S"):
    """years / age / year columns from the hidden years-to-coast cell"""
    y, a, c = cols
    f += [cell(f"{h}{r}", n), cell(f"{y}{r}", f'=IF({ok}=0,"",IF({h}{r}>=1000,"-",{h}{r}))', "0"), cell(f"{a}{r}", f'=IF({ok}=0,"",IF({h}{r}>=1000,"-",{V["AGE"]}+{h}{r}))', "0"), cell(f"{c}{r}", f'=IF({ok}=0,"",IF({h}{r}>=1000,"-",YEAR({V["TD"]})+{h}{r}))', "0")]


def ty_tab(data):
    f = [cell("B3", "The later you retire, the less you need today. Change the ages to compare.")]
    put(f, 5, "BCDEFGHIJ", ["Retire at", "Years to grow", "Coast number today", "I have", "Still to save", "Years until I coast", "Coast age", "Coast year", "If I stopped saving today"])
    z = F0 + NT - 1
    for k in range(NT):
        r = F0 + k
        put(f, r, "B", [data["ages"][k]])
        f += [cell(f"T{r}", f"=IF(AND(N(B{r})>{V['AGE']},N(B{r})<={V['AGE']}+{NY},{V['FIRE']}>0),1,0)"), cell(f"U{r}", f"=IF(T{r}=1,INT(B{r}),0)"), cell(f"C{r}", f'=IF(T{r}=0,"",U{r}-{V["AGE"]})', "0"), cell(f"D{r}", f'=IF(T{r}=0,"",ROUND({V["FIRE"]}/(1+{V["REAL"]})^C{r},2))', M),
              cell(f"E{r}", f'=IF(T{r}=0,"",MIN(1,{V["INV"]}/D{r}))', "0%"), cell(f"F{r}", f'=IF(T{r}=0,"",MAX(0,ROUND(D{r}-{V["INV"]},2)))', M), cell(f"J{r}", f'=IF(T{r}=0,"",ROUND({V["INV"]}*(1+{V["REAL"]})^C{r},2))', M)]
        res(f, r, f"=IF(T{r}=0,0,{coastn(ACC, V['FIRE'], V['REAL'], f'U{r}')})", "GHI", f"T{r}")
    f += [cell(f"V{F0}", f"={V['RAGE']}")]
    a = z + 4
    put(f, a, "BCDEF", ["Coast within (years)", "Coast number then", "Save a month", "You save now", "Status"])
    e = a + NW
    for k in range(NW):
        r = a + 1 + k
        put(f, r, "B", [data["within"][k]])
        g = f"(1+{V['REAL']})^U{r}"
        f += [cell(f"U{r}", f"=IF(AND(N(B{r})>=1,N(B{r})<={V['RAGE']}-{V['AGE']},{V['FIRE']}>0),INT(B{r}),0)"), cell(f"C{r}", f'=IF(U{r}=0,"",ROUND({V["FIRE"]}/(1+{V["REAL"]})^({V["RAGE"]}-{V["AGE"]}-U{r}),2))', M),
              cell(f"D{r}", f'=IF(U{r}=0,"",ROUND(MAX(0,C{r}-{V["INV"]}*{g})/IF(ABS({V["REAL"]})<0.0000001,U{r},({g}-1)/{V["REAL"]})/12,2))', M), cell(f"E{r}", f'=IF(U{r}=0,"",ROUND({V["SAVE"]}/12,2))', M),
              cell(f"F{r}", f'=IF(U{r}=0,"",IF(D{r}=0,"Already there",IF(E{r}>=D{r},"You save enough","Add "&TEXT(D{r}-E{r},"$#,##0")&" a month")))')]
    f.append(cell(f"B{e + 1}", "Save a month is a steady amount in today's dollars, starting now."))
    s = f"F{a + 1}:F{e}"
    return {"name": TY_T, "columns": [], "hide_gridlines": True, "tab_color": EMBER, "grid_rows": e + 21, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 20, "C": 18, "D": 19, "E": 15, "F": 22, "G": 17, "H": 12, "I": 12, "J": 22, "K": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": list("STUV"),
            "section_bars": [title("B2:J2", "COAST AGES"), sub(f"B{a - 1}:J{a - 1}", "HOW FAST DO I WANT TO COAST?", "left", AMBER_L), sub(f"B{e + 3}:J{e + 3}", "COAST NUMBER BY RETIREMENT AGE")], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:B{z}", f'AND(B{F0}<>"",$T{F0}=0,$V${F0}>0)', WARN), cf(f"B{a + 1}:B{e}", f'AND(B{a + 1}<>"",$U{a + 1}=0)', WARN), cf(f"B{F0}:J{z}", f"AND($T{F0}=1,$U{F0}=$V${F0})", AMBER_L), cf(f"E{F0}:E{z}", f"AND(ISNUMBER($E{F0}),N($E{F0})>=1)", GOOD), cf(s, f'OR($F{a + 1}="Already there",$F{a + 1}="You save enough")', GOOD), cf(s, f'LEFT($F{a + 1},3)="Add"', AMBER_L)],
            "fills": [{"range": "B5:J5", "color": COAL}, {"range": f"C{F0}:J{z}", "color": CALC}, {"range": f"B{a}:F{a}", "color": TEAL}, {"range": f"C{a + 1}:F{e}", "color": CALC}], "borders": [{"range": f"B5:J{z}", "color": BORDER}, {"range": f"B{a}:F{e}", "color": BORDER}],
            "row_heights": {"5": 28}, "text_styles": [note("B3", 10), head("B5:J5"), {"range": f"C{F0}:J{z}", "align": "center"}, bold(f"B{F0}:B{z}", 11, None, "center"), bold(f"D{F0}:D{z}", 11, EMBER, "center"), bold(f"H{F0}:H{z}", 11, TEAL, "center"), head(f"B{a}:F{a}"), {"range": f"C{a + 1}:F{e}", "align": "center"}, bold(f"B{a + 1}:B{e}", 11, None, "center"), bold(f"D{a + 1}:D{e}", 11, EMBER, "center"), note(f"B{e + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"B{e + 4}", "data": f"{TY_T}!D5:D{z}", "categories": f"{TY_T}!B{F0}:B{z}", "width": 28.5, "height": 7.5, "colors": [TEAL], "legend": False}]}


def wi_tab(data):
    f = [cell("B3", "Test an idea. Fill in only what changes; blank means same as now.")]
    put(f, 5, "BCDEFGHIJKL", ["What if I...", "Save more a month", "Spend less a month retired", "One-time deposit", "Retire at", "Return change", "Coast number today", "Years until I coast", "Coast age", "Coast year", "Compared with now"])
    f += [cell("B6", "My plan now"), cell("T6", f"=IF({V['FIRE']}>0,1,0)"), cell("F6", f"={V['RAGE']}", "0"), cell("H6", f'=IF(T6=0,"",{V["COAST"]})', M), cell("L6", "-")]
    res(f, 6, f"={V['CN']}", "IJK", "T6")
    a, z = 7, 6 + NQ
    for k in range(NQ):
        r = a + k
        put(f, r, "BCDEFG", data["wi"][k])
        any_ = f'AND(TRIM(B{r}&"")="",COUNT(C{r}:G{r})=0)'
        f += [cell(f"V{r}", f"=(1+{V['RET']}+IF(ABS(N(G{r}))>=1,N(G{r})/100,N(G{r})))/(1+{V['INF']})-1"), cell(f"W{r}", f"=MAX(0,{V['SAVE']}+12*N(C{r}))"), cell(f"X{r}", f"=MAX(0,{V['INV']}+N(E{r}))"), cell(f"Y{r}", f"=IF(N(F{r})>0,MIN({V['AGE']}+{NY},MAX({V['AGE']}+1,INT(F{r}))),{V['RAGE']})"),
              cell(f"Z{r}", f"=ROUND(MAX(0,{V['AFTER']}-12*N(D{r})-{V['PEN']})/{V['WR']},2)"), cell(f"T{r}", f"=IF(OR({any_},{V['FIRE']}=0),0,1)"), cell(f"H{r}", f'=IF(T{r}=0,"",ROUND(Z{r}/(1+V{r})^(Y{r}-{V["AGE"]}),2))', M)]
        res(f, r, f"=IF(T{r}=0,0,{coastn(wc(k), f'Z{r}', f'V{r}', f'Y{r}')})", "IJK", f"T{r}")
        d = f"($S$6-S{r})"
        f.append(cell(f"L{r}", f'=IF(T{r}=0,"",IF(AND($S$6>=1000,S{r}>=1000),"Still out of reach",IF($S$6>=1000,"Now within reach",IF(S{r}>=1000,"Out of reach",IF({d}=0,"Same year",IF({d}>0,{d}&IF({d}=1," year"," years")&" sooner",-{d}&IF({d}=-1," year"," years")&" later"))))))'))
    s = f"L{a}:L{z}"
    hid = list("STUVWXYZ")
    return {"name": WI_T, "columns": [], "hide_gridlines": True, "tab_color": AMBER, "grid_rows": z + 22, "grid_cols": 26, "column_widths": dict({"A": 2.5, "B": 34, "C": 14, "D": 17, "E": 14, "F": 11, "G": 12, "H": 16, "I": 14, "J": 10, "K": 10, "L": 20, "M": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:L2", "WHAT IF"), sub(f"B{z + 3}:L{z + 3}", "YEARS UNTIL I COAST", "left", AMBER_L)], "formulas": f, "conditional_formats": [bad_input(f"D{a}:D{z}"), bad_input(f"F{a}:F{z}"), cf(s, f'OR(RIGHT($L{a},6)="sooner",$L{a}="Now within reach")', GOOD), cf(s, f'OR(RIGHT($L{a},5)="later",$L{a}="Out of reach")', AMBER_L)],
            "fills": [{"range": "B5:L5", "color": COAL}, {"range": "B6:L6", "color": TEAL_L}, {"range": f"H{a}:L{z}", "color": CALC}], "borders": [{"range": f"B5:L{z}", "color": BORDER}], "number_formats": [{"range": f"C{a}:E{z}", "format": M}, {"range": f"F{a}:F{z}", "format": "0"}, {"range": f"G{a}:G{z}", "format": "0.0%"}], "row_heights": {"5": 40},
            "text_styles": [note("B3", 10), head("B5:L5"), bold(f"B6:B{z}", 10), {"range": f"C6:L{z}", "align": "center"}, bold(f"H6:H{z}", 11, EMBER, "center"), bold(f"I6:J{z}", 11, TEAL, "center"), bold(f"L6:L{z}", 10, None, "center")],
            "charts": [{"type": "barh", "anchor": f"B{z + 4}", "data": f"{WI_T}!I5:I{z}", "categories": f"{WI_T}!B6:B{z}", "width": 30, "height": 8.5, "colors": [TEAL], "legend": False}]}


def yr_tab(data):
    f = [cell("B3", "From today to retirement, in today's dollars.")]
    put(f, 5, "BCDEFGHI", ["Year", "Age", "If I keep saving", "Coast number", "Still to save", "If I save, then coast", "If I stopped today", "Status"])
    hid = ["K", ACC] + [wc(k) for k in range(NQ)] + ["U"]
    for n in range(NY + 1):
        r, p = F0 + n, F0 + n - 1
        ok = f"K{r}=1"
        f += [cell(f"U{r}", n), cell(f"K{r}", f"=IF({V['AGE']}+{n}<={V['RAGE']},1,0)"), cell(f"B{r}", f'=IF({ok},YEAR({V["TD"]})+{n},"")', "0"), cell(f"C{r}", f'=IF({ok},{V["AGE"]}+{n},"")', "0"), cell(f"D{r}", f'=IF({ok},{ACC}{r},"")', M),
              cell(f"E{r}", f'=IF(AND({ok},{V["FIRE"]}>0),ROUND({V["FIRE"]}/(1+{V["REAL"]})^({V["RAGE"]}-{V["AGE"]}-{n}),2),"")', M), cell(f"F{r}", f'=IF(E{r}="","",MAX(0,ROUND(E{r}-D{r},2)))', M), cell(f"H{r}", f'=IF({ok},ROUND({V["INV"]}*(1+{V["REAL"]})^{n},2),"")', M),
              cell(f"I{r}", f'=IF(E{r}="","",IF({V["CN"]}>{n},"Saving",IF({V["CN"]}={n},"Coast starts",IF({V["AGE"]}+{n}={V["RAGE"]},"Retire","Coasting"))))')]
        if n == 0:
            f += [cell(f"{ACC}{r}", f"={V['INV']}"), cell(f"G{r}", f"={V['INV']}", M)] + [cell(f"{wc(k)}{r}", f"={WI}!X{7 + k}") for k in range(NQ)]
            continue
        g = f"(1+{V['GR']})^{n - 1}"
        f += [cell(f"{ACC}{r}", f"=ROUND({ACC}{p}*(1+{V['REAL']})+{V['SAVE']}*{g},2)"), cell(f"G{r}", f'=IF({ok},ROUND(G{p}*(1+{V["REAL"]})+IF({V["CN"]}>={n},{V["SAVE"]}*{g},0),2),"")', M)] + [cell(f"{wc(k)}{r}", f"=ROUND({wc(k)}{p}*(1+{WI}!$V${7 + k})+{WI}!$W${7 + k}*{g},2)") for k in range(NQ)]
    s = f"I{F0}:I{YZ}"
    return {"name": YR_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": YZ + 1, "grid_cols": 21, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 10, "C": 8, "D": 18, "E": 16, "F": 15, "G": 22, "H": 20, "I": 16, "J": 2.5}, **{c: 3 for c in hid}), "hidden_columns": sorted(hid),
            "section_bars": [title("B2:I2", "YEAR BY YEAR")], "formulas": f, "conditional_formats": [cf(f"B{F0}:I{YZ}", f'$I{F0}="Coast starts"', AMBER_L), cf(s, f'OR($I{F0}="Coasting",$I{F0}="Retire")', GOOD), cf(s, f'$I{F0}="Saving"', TEAL_L), cf(f"F{F0}:F{YZ}", f"AND(ISNUMBER($F{F0}),N($F{F0})=0)", GOOD)],
            "fills": [{"range": "B5:I5", "color": COAL}, {"range": f"B{F0}:I{YZ}", "color": CALC}], "borders": [{"range": f"B5:I{YZ}", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:I5"), {"range": f"B{F0}:I{YZ}", "align": "center"}, bold(f"B{F0}:C{YZ}", 10, None, "center"), bold(f"E{F0}:E{YZ}", 11, EMBER, "center"), bold(f"G{F0}:G{YZ}", 11, TEAL, "center")]}


def dn_tab(data):
    f = [cell("B3", "Once you coast, you only need to earn what you spend. Which jobs would cover it?")]
    f += [cell("B5", "I spend a month now"), cell("C5", f"=ROUND({V['NOW']}/12,2)", M), cell("B6", "Taxes and deductions"), cell("D6", "Share of pay you don't take home. Blank = 20%."), cell("B7", "Weeks worked a year"), cell("D7", "Blank = 50."), cell("B8", "Pay I need a year"), cell("C8", f"=ROUND({V['NOW']}/(1-R4),2)", M), cell("D8", "Before taxes, to cover your spending."),
          cell("R4", f"=IF(ISNUMBER(C6),MIN(0.9,{C.pct_in('C6')}),0.2)"), cell("R5", "=IF(N(C7)>0,MIN(53,C7),50)")]
    put(f, 6, "C", [data["tax"]])
    put(f, 7, "C", [data["weeks"]])
    put(f, 10, "BCDEFGHI", ["Job idea", "Hours a week", "Pay an hour", "Pay a year", "Take home a month", "Covers", "Left over a month", "Verdict"])
    a, z = 11, 10 + NJ
    for k in range(NJ):
        r = a + k
        put(f, r, "BCD", data["jobs"][k])
        ok = f"OR(N(C{r})<=0,N(D{r})<=0)"
        f += [cell(f"E{r}", f'=IF({ok},"",ROUND(C{r}*D{r}*$R$5,2))', M), cell(f"F{r}", f'=IF(E{r}="","",ROUND(E{r}*(1-$R$4)/12,2))', M), cell(f"G{r}", f'=IF(OR(E{r}="",$C$5=0),"",F{r}/$C$5)', "0%"), cell(f"H{r}", f'=IF(E{r}="","",ROUND(F{r}-$C$5,2))', "$#,##0;-$#,##0"),
              cell(f"I{r}", f'=IF(E{r}="","",IF(H{r}>=0,"Covers it",IF(F{r}>=0.8*$C$5,"Almost","Not enough")))')]
    s = f"I{a}:I{z}"
    return {"name": DN_T, "columns": [], "hide_gridlines": True, "tab_color": AMBER, "grid_rows": z + 20, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 30, "C": 16, "D": 16, "E": 15, "F": 20, "G": 12, "H": 19, "I": 16, "J": 2.5, "R": 10}, "hidden_columns": ["R"],
            "section_bars": [title("B2:I2", "DOWNSHIFT"), sub(f"B{z + 2}:I{z + 2}", "TAKE HOME A MONTH", "left", AMBER_L)], "formulas": f, "conditional_formats": [bad_input("C6:C7"), bad_input(f"C{a}:D{z}"), eq(s, "Covers it", GOOD), eq(s, "Almost", AMBER_L), eq(s, "Not enough", WARN)],
            "fills": [{"range": "C5", "color": CALC}, {"range": "B8:C8", "color": TEAL_L}, {"range": "B10:I10", "color": COAL}, {"range": f"E{a}:I{z}", "color": CALC}], "borders": [{"range": "B5:C8", "color": BORDER}, {"range": f"B10:I{z}", "color": BORDER}],
            "number_formats": [{"range": "C6", "format": "0%"}, {"range": "C7", "format": "0"}, {"range": f"C{a}:C{z}", "format": "0"}, {"range": f"D{a}:D{z}", "format": MONEY}],
            "text_styles": [note("B3", 10), bold("B5:B8", 10), bold("C5:C8", 11, EMBER, "center"), note("D6:D8", 9), head("B10:I10"), bold(f"B{a}:B{z}", 10), {"range": f"C{a}:I{z}", "align": "center"}, bold(f"F{a}:F{z}", 11, TEAL, "center")],
            "charts": [{"type": "bar", "anchor": f"B{z + 3}", "data": f"{DN_T}!F10:F{z}", "categories": f"{DN_T}!B{a}:B{z}", "width": 27, "height": 7.5, "colors": [TEAL], "legend": False}]}


def dash_tab(data):
    cn, no = V["CN"], f"{V['FIRE']}=0"
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&"  |  ")&TEXT({V["TD"]},"mmmm d, yyyy")'), cell("R4", f"=IF({V['COAST']}=0,0,MIN(1,{V['INV']}/{V['COAST']}))"), cell("R5", f"=IF({V['FIRE']}=0,0,MAX(0,ROUND({V['COAST']}-{V['INV']},2)))")]
    ks = [kpi("B5", "MY COAST NUMBER", f"={V['COAST']}", M, TEAL), kpi("D5", "INVESTED NOW", f"={V['INV']}", M, COAL), kpi("F5", "HOW FAR", "=R4", "0%", EMBER), kpi("H5", "COAST AGE", f'=IF(OR({no},{cn}>=1000),"-",{V["AGE"]}+{cn}&" (in "&(YEAR({V["TD"]})+{cn})&")")', None, AMBER),
          kpi("B9", "STILL TO SAVE", "=R5", M, EMBER), kpi("D9", "FIRE NUMBER", f"={V['FIRE']}", M, AMBER), kpi("F9", "I RETIRE AT", f"={V['RAGE']}", "0", TEAL), kpi("H9", "IF I STOPPED TODAY", f"={V['STOPBAL']}", M, COAL)]
    f.append(cell("B13", f'={bar10("R4")}&"  "&TEXT({V["INV"]},"$#,##0")&" of "&TEXT({V["COAST"]},"$#,##0")'))
    f.append(cell("B14", f'=IF({V["AGE"]}=0,"Start on Setup: type your age.",IF({V["AFTER"]}=0,"Next, fill in Spending to get your numbers.",IF({no},"Your other income covers your retirement spending. You don\'t need a Coast number.",IF({cn}=0,"You\'re coasting! Growth alone could get you to retirement at "&{V["RAGE"]}&".",IF({cn}>=1000,"On this plan you won\'t reach your number by "&{V["RAGE"]}&". Try saving more or retiring later on What If.",IF({cn}={V["RAGE"]}-{V["AGE"]},"You get there right at retirement. Save a little more to coast sooner.","Keep saving until "&({V["AGE"]}+{cn})&", then you could coast to retirement at "&{V["RAGE"]}&"."))))))'))
    put(f, 17, "BCDE", ["Retire at", "Coast number", "I have", "Coast age"])
    for k in range(6):
        r, s = 18 + k, F0 + k
        f += [cell(f"B{r}", f'=IF({TY}!T{s}=0,"",{TY}!U{s})', "0"), cell(f"C{r}", f"={TY}!D{s}", M), cell(f"D{r}", f"={TY}!E{s}", "0%"), cell(f"E{r}", f"={TY}!H{s}", "0")]
    put(f, 17, "GHI", ["What if", "Coast age", "Compared"])
    for k in range(6):
        r, s = 18 + k, 7 + k
        f += [cell(f"G{r}", f'=TRIM({WI}!B{s}&"")'), cell(f"H{r}", f"={WI}!J{s}", "0"), cell(f"I{r}", f"={WI}!L{s}")]
    put(f, 27, "BCDE", ["Each year", "", "Amount", "A month"])
    for k, (lab, x) in enumerate([("I spend now", V["NOW"]), ("I'll spend retired", V["AFTER"]), ("I save now", V["SAVE"]), ("Pay I need once I coast", f"{DN}!C8")]):
        r = 28 + k
        f += [cell(f"B{r}", lab), cell(f"D{r}", f"={x}", M), cell(f"E{r}", f"=ROUND({x}/12,2)", M)]
    put(f, 27, "GHI", ["Job idea", "Covers", "Verdict"])
    for k in range(4):
        r, s = 28 + k, 11 + k
        f += [cell(f"G{r}", f'=TRIM({DN}!B{s}&"")'), cell(f"H{r}", f"={DN}!G{s}", "0%"), cell(f"I{r}", f"={DN}!I{s}")]
    y = 33
    put(f, 17, "TUVW", ["Age", "Save, then coast", "Stop today", "FIRE number"])
    for i in range(NP + 1):                 # evenly spaced points from now to retirement, for the chart
        r = 18 + i
        f += [cell(f"S{r}", f"=ROUND(({V['RAGE']}-{V['AGE']})*{i}/{NP},0)"), cell(f"T{r}", f"={V['AGE']}+S{r}", "0"), cell(f"U{r}", f"=N(INDEX({yr('G')},S{r}+1))", M), cell(f"V{r}", f"=N(INDEX({yr('H')},S{r}+1))", M), cell(f"W{r}", f"={V['FIRE']}", M)]
    boxes = ("B17:E23", "G17:I23", "G27:I31")
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": y + 20, "grid_cols": 23, "column_widths": {"A": 2.5, "B": 18, "C": 17, "D": 17, "E": 16, "F": 13, "G": 30, "H": 14, "I": 18, "J": 2.5, "R": 10, "S": 5, "T": 5, "U": 5, "V": 5, "W": 5}, "hidden_columns": list("RSTUVW"),
            "section_bars": [title("B2:I2", "MY ROAD TO COAST"), sub("B16:E16", "BY RETIREMENT AGE"), sub("G16:I16", "WHAT IF", "left", AMBER_L), sub("B26:E26", "MY NUMBERS", "left", EMBER_L), sub("G26:I26", "DOWNSHIFT IDEAS"), sub(f"B{y}:I{y}", "MY INVESTMENTS UNTIL RETIREMENT", "left", AMBER_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B14:I14", 'OR(LEFT($B$14,4)="Keep",LEFT($B$14,6)="You\'re",LEFT($B$14,10)="Your other")', GOOD), cf("B14:I14", '$B$14<>""', AMBER_L), cf("D18:D23", "AND(ISNUMBER($D18),N($D18)>=1)", GOOD), cf("I18:I23", 'RIGHT($I18,6)="sooner"', GOOD), cf("I18:I23", 'RIGHT($I18,5)="later"', AMBER_L), eq("I28:I31", "Covers it", GOOD), eq("I28:I31", "Almost", AMBER_L), eq("I28:I31", "Not enough", WARN)],
            "fills": [{"range": "B17:E17", "color": COAL}, {"range": "G17:I17", "color": EMBER}, {"range": "B27:E27", "color": TEAL}, {"range": "G27:I27", "color": COAL}] + [{"range": x, "color": CALC} for x in ("B18:E23", "G18:I23", "B28:E31", "G28:I31")],
            "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in boxes] + [{"range": "B27:E31", "color": BORDER, "inner_vertical": False}],
            "text_styles": [note("B3", 11), bold("B13", 12, TEAL), bold("B14", 11)] + [head(x) for x in ("B17:E17", "G17:I17", "B27:E27", "G27:I27")] + [bold(x, 10) for x in ("G18:G23", "B28:B31", "G28:G31")] + [{"range": x, "align": "center"} for x in ("D18:E23", "H18:I23", "D28:E31", "H28:I31")] + [bold("B18:B23", 10, None, "center"), bold("C18:C23", 10, EMBER, "center")],
            "charts": [{"type": "line", "anchor": f"B{y + 1}", "data": f"{DASH_T}!U17:W{18 + NP}", "categories": f"{DASH_T}!T18:T{18 + NP}", "plot_hidden": True, "width": 28, "height": 8.5, "colors": [TEAL, EMBER, AMBER]}]}


def ck_tab(data):
    f = [cell("B3", "Every few months, add up your invested accounts and type the total here.")]
    put(f, 5, "BCDEFG", ["Date", "Invested total", "Note", "Change since last", "Toward Coast", "Progress"])
    z = F0 + NC - 1
    for k in range(NC):
        r = F0 + k
        put(f, r, "BCD", data["ck"][k])
        f += [cell(f"S{r}", f'=IF(AND({okd(f"B{r}")},ISNUMBER(C{r})),MAX(0,C{r}),"")')]
        prev = '""' if k == 0 else f'IF(COUNT(S${F0}:S{r - 1})=0,"",ROUND(S{r}-INDEX(S${F0}:S{r - 1},SUMPRODUCT(MAX(ISNUMBER(S${F0}:S{r - 1})*(ROW(S${F0}:S{r - 1})-{F0 - 1})))),2))'
        pc = f"S{r}/{V['COAST']}"
        f += [cell(f"E{r}", f'=IF(S{r}="","",{prev})', "+$#,##0;-$#,##0;$0"), cell(f"F{r}", f'=IF(OR(S{r}="",{V["COAST"]}=0),"",{pc})', "0.0%"), cell(f"G{r}", f'=IF(OR(S{r}="",{V["COAST"]}=0),"",{bar10(pc)})')]
    return {"name": CK_T, "columns": [], "hide_gridlines": True, "tab_color": COAL, "grid_rows": z + 21, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 16, "C": 17, "D": 32, "E": 19, "F": 14, "G": 18, "H": 2.5, "S": 3}, "hidden_columns": ["S"],
            "section_bars": [title("B2:G2", "CHECK-INS"), sub(f"B{z + 2}:G{z + 2}", "MY PROGRESS", "left", TEAL_L)], "formulas": f, "conditional_formats": [bad_date(f"B{F0}:B{z}"), bad_input(f"C{F0}:C{z}"), cf(f"E{F0}:E{z}", f"N($E{F0})>0", GOOD), cf(f"E{F0}:E{z}", f"N($E{F0})<0", AMBER_L)],
            "fills": [{"range": "B5:G5", "color": COAL}, {"range": f"E{F0}:G{z}", "color": CALC}], "borders": [{"range": f"B5:G{z}", "color": BORDER}], "number_formats": [{"range": f"B{F0}:B{z}", "format": DATE_FMT}, {"range": f"C{F0}:C{z}", "format": M}],
            "text_styles": [note("B3", 10), head("B5:G5"), {"range": f"B{F0}:C{z}", "align": "center"}, bold(f"C{F0}:C{z}", 11, EMBER, "center"), {"range": f"E{F0}:F{z}", "align": "center"}, bold(f"G{F0}:G{z}", 10, TEAL)],
            "charts": [{"type": "line", "anchor": f"B{z + 3}", "data": f"{CK_T}!C5:C{z}", "categories": f"{CK_T}!B{F0}:B{z}", "width": 23, "height": 7.5, "colors": [EMBER], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, ac_tab, sp_tab, ty_tab, wi_tab, yr_tab, dn_tab, ck_tab)]
    return {"filename": "Coast FIRE Calculator", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": TEAL, "section_colors": [COAL, TEAL_L, AMBER_L], "chart_palette": [TEAL, EMBER, AMBER, COAL]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
