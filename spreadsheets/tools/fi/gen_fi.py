"""Sheetsmith spec generator: FIRE Calculator (9 tabs). All math is in today's dollars (returns after inflation)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

COAL, EMBER, AMBER, TEAL, EMBER_L, AMBER_L, TEAL_L, WHITE = "25303E", "C9502A", "F2A93B", "2A7F86", "FBE6DD", "FDF0D8", "DFF0F1", "FFFFFF"
C.configure(INK="25303E", DARK=(COAL, EMBER, TEAL), MAIN=COAL, SUBC=EMBER_L, BORDER="E3DDD6", CALC="FAF8F5")
from common import cell, bold, note, bad_input, date_of, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, AC_T, SP_T, TY_T, WI_T, YR_T, CK_T = ("Start Here", "Dashboard", "Setup", "Accounts", "Spending", "FIRE Types", "What If", "Year by Year", "Check-Ins")
q = lambda t: f"'{t}'"
SET, AC, SP, TY, WI, YR, CK = (q(t) for t in (SET_T, AC_T, SP_T, TY_T, WI_T, YR_T, CK_T))
NAMES = ["TD", "NAME", "AGE", "RET", "INF", "WR", "GR", "RR", "STOP", "END", "PEN", "PAGE", "REAL", "REALR", "INV", "SAVE", "NOW", "AFTER", "FIRE", "YRS", "WORK"]
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(NAMES)}
L = {n: f"R{4 + i}" for i, n in enumerate(NAMES)}
NA, NS, NT, NW, NQ, NY, NC = 14, 20, 5, 5, 8, 70, 30
F0 = 6
NP = 24
YZ = F0 + NY
M = "$#,##0"
yr = lambda c: f"{YR}!${c}${F0}:${c}${YZ}"
ACC = "L"                                   # Year by Year: hidden "keep saving" path
wc = lambda k: col(13 + k)                  # Year by Year: hidden what-if path k (M..T)
YRS = lambda c, t: f"SUMPRODUCT(MIN(({yr(c)}<{t})*1000+{yr('U')}))"


def default_data():
    return {"name": "Avery", "today": (2027, 6, 15), "age": 34, "ret": .07, "inf": .03, "wr": .04, "gr": .01, "rr": .05, "stop": None, "end": 95, "pen": 24000, "page": 67,
            "acc": [("401(k)", "Retirement", 96000, 14000, "Yes"), ("Employer match", "Retirement", 21000, 4200, "Yes"), ("Roth IRA", "Retirement", 38500, 7000, "Yes"), ("Brokerage", "Investing", 27400, 6000, "Yes"), ("HSA", "Health", 9200, 3000, "Yes"), ("Emergency fund", "Cash", 18000, 0, "No"), ("Home equity", "Home", 64000, 0, "No")] + [(None,) * 5] * 7,
            "sp": [("Housing", 1450, 700), ("Property tax and insurance", 380, None), ("Utilities", 240, None), ("Groceries", 620, None), ("Eating out", 260, 300), ("Transport", 390, 250), ("Health insurance", 180, 650), ("Medical", 90, 150), ("Phone and internet", 130, None), ("Kids", 300, 0), ("Travel", 250, 500),
                   ("Fun and hobbies", 180, 250), ("Clothing", 80, 60), ("Gifts and giving", 110, None), ("Subscriptions", 45, None), ("Home repairs", 150, None)] + [(None,) * 3] * 4,
            "ty": [("Lean FIRE", .7, None), ("FIRE", 1, None), ("Chubby FIRE", 1.3, None), ("Fat FIRE", 1.75, None), ("Barista FIRE", 1, 18000)], "wr2": [.03, .035, .04, .045, .05],
            "wi": [("Save $250 more a month", 250, None, None, None, None), ("Save $500 more a month", 500, None, None, None, None), ("Spend $300 less a month in FIRE", None, 300, None, None, None), ("Do both: save $500, spend $300 less", 500, 300, None, None, None), ("Invest a $10,000 bonus", None, None, 10000, None, None),
                   ("Returns are 1% lower", None, None, None, -.01, None), ("Returns are 1% higher", None, None, None, .01, None), ("Play it safe with 3.5%", None, None, None, None, .035)],
            "ck": [((2026, 1, 1), 124500, "Started tracking"), ((2026, 4, 1), 131800, None), ((2026, 7, 1), 141200, "Raised 401(k) by 2%"), ((2026, 10, 1), 149900, None), ((2027, 1, 1), 168400, "Bonus invested"), ((2027, 4, 1), 183700, None), ((2027, 6, 15), 192100, None)] + [(None,) * 3] * 23}


DATA = default_data()


def start_tab(data):
    steps = ["1. Accounts: list what you have invested and what you add each year.", "2. Spending: type what you spend a month now, and what you expect to spend after FIRE.", "3. Setup: your age, expected returns and withdrawal rate. The example numbers are a common starting point.",
             "4. Dashboard: see your FIRE number, your FIRE age and how far you are.", "5. FIRE Types and What If: compare Lean, Fat and Barista FIRE, and test small changes.", "6. Check-Ins: type your invested total every few months and watch it climb."]
    tips = [("What's FIRE?", "Financial Independence, Retire Early: having enough invested that work becomes a choice."), ("FIRE number", "Your yearly spending after FIRE divided by your withdrawal rate. At 4%, that's 25 times your spending."), ("Today's dollars", "Every amount is in today's dollars. Inflation is already taken out of the returns."),
            ("About the 4% rule", "It comes from studies of 30-year retirements. For a longer one, many people plan with 3% to 3.5%."), ("What it leaves out", "Taxes, fees and market swings. Real returns go up and down, so treat dates as estimates."), ("Not advice", "This is a planning tool, not financial advice. Talk to a professional before big decisions."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these calculate for you."), (GOOD, "Green: reached, or sooner than your plan."), (AMBER_L, "Amber: later than your plan."), (WARN, "Red: money runs out, or something to check.")]
    return C.start_tab(START, "FIRE CALCULATOR", "Find your number, your date, and the fastest way there.", steps, tips, colors, "Thank you for your purchase! Your future self says hi.", COAL, EMBER, EMBER_L, EMBER)


def set_tab(data):
    P = "0.0%"
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."), ("Your age", "age", "0", "Your age now."), None,
            ("Yearly return while saving", "ret", P, "Before inflation. Blank = 7%."), ("Inflation", "inf", P, "Blank = 3%."), ("Your savings grow by", "gr", P, "Yearly raise in what you save, on top of inflation. Blank = 0%."), None,
            ("Withdrawal rate", "wr", P, "The share of your investments you spend each year. Blank = 4%."), ("Yearly return after FIRE", "rr", P, "Often lower, with safer investments. Blank = 5%."), ("I want to stop working at", "stop", "0", "Optional. Blank = as soon as you reach your FIRE number."), ("Plan until age", "end", "0", "Blank = 95."), None,
            ("Social Security or pension", "pen", M, "Yearly amount in today's dollars. Used on Year by Year, not in your FIRE number."), ("It starts at age", "page", "0", "Blank = 67.")]
    f, fm, bd, at = [cell("B4", "Setting"), cell("C4", "Yours"), cell("D4", "Note")], [], [], {}
    r = 5
    for x in rows:
        if x:
            put(f, r, "BCD", [x[0], data[x[1]], x[3]])
            at[x[1]] = f"C{r}"
            if x[2]:
                fm.append({"range": f"C{r}", "format": x[2]})
        r += 1
    p = lambda k, d: f"=IF(ISNUMBER({at[k]}),{C.pct_in(at[k])},{d})"
    vals = dict(TD=f"=IF({okd(at['today'])},INT({at['today']}),TODAY())", NAME=f'=TRIM({at["name"]}&"")', AGE=f"=MIN(100,MAX(0,INT(N({at['age']}))))", RET=p("ret", .07), INF=p("inf", .03), WR=f"=IF(N({at['wr']})>0,{C.pct_in(at['wr'])},0.04)", GR=p("gr", 0), RR=p("rr", .05),
                STOP=f'=IF(N({at["stop"]})>0,MAX(R6,INT({at["stop"]})),"")', END=f"=MIN(R6+{NY},MAX(R6+1,IF(N({at['end']})>0,INT({at['end']}),95)))", PEN=f"=MAX(0,N({at['pen']}))", PAGE=f"=IF(N({at['page']})>0,INT({at['page']}),67)", REAL="=(1+R7)/(1+R8)-1", REALR="=(1+R11)/(1+R8)-1",
                INV=f"={AC}!D{F0 + NA}", SAVE=f"={AC}!E{F0 + NA}", NOW=f"={SP}!E{F0 + NS}", AFTER=f"={SP}!F{F0 + NS}", FIRE="=ROUND(R21/R9,2)", YRS=f"=IF(R22=0,1000,{YRS(ACC, 'R22')})", WORK='=IF(R12<>"",R12-R6,IF(R23>=1000,1000,R23))')
    f += [cell(L[n], v, DATE_FMT if n == "TD" else None) for n, v in vals.items()]
    z = 4 + len(rows)
    f += [cell(f"B{z + 2}", "Return after inflation, while saving"), cell(f"C{z + 2}", "=R16", "0.0%"), cell(f"B{z + 3}", "Return after inflation, after FIRE"), cell(f"C{z + 3}", "=R17", "0.0%")]
    parts = [(5, 7), (9, 11), (13, 16), (18, 19)]
    num = [at[k] for k in ("age", "ret", "inf", "gr", "wr", "rr", "stop", "end", "pen", "page")]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": COAL, "grid_rows": max(z + 4, 26), "grid_cols": 19, "column_widths": {"A": 2.5, "B": 36, "C": 20, "D": 72, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date(at["today"])] + [bad_input(c) for c in num] + [cf(at["age"], f'{at["age"]}=""', AMBER_L)], "fills": [{"range": "B4:D4", "color": EMBER_L}, {"range": f"B{z + 2}:C{z + 3}", "color": TEAL_L}], "borders": [{"range": "B4:D4", "color": BORDER}] + [{"range": f"B{a}:D{b}", "color": BORDER} for a, b in parts] + [{"range": f"B{z + 2}:C{z + 3}", "color": BORDER}],
            "number_formats": fm, "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B5:B{z + 3}", 10), bold(f"C5:C{z}", 11, EMBER, "center"), note(f"D5:D{z}", 9), bold(f"C{z + 2}:C{z + 3}", 11, TEAL, "center")]}


def ac_tab(data):
    f = [cell("B3", "What you've invested so far, and what you add each year.")]
    put(f, 5, "BCDEFG", ["Account", "Type", "Balance now", "You add each year", "Count toward FIRE?", "Share"])
    z = F0 + NA - 1
    for k in range(NA):
        r = F0 + k
        put(f, r, "BCDEF", data["acc"][k])
        f += [cell(f"S{r}", f'=IF({key(f"F{r}")}="no",0,1)'), cell(f"G{r}", f'=IF(OR(S{r}=0,N(D{r})<=0,$D${z + 1}=0),"",D{r}/$D${z + 1})', "0%")]
    t = z + 1
    f += [cell(f"B{t}", "Counts toward FIRE")] + [cell(f"{c}{t}", f'=ROUND(SUMIFS({c}{F0}:{c}{z},S{F0}:S{z},1,{c}{F0}:{c}{z},">0"),2)', M) for c in "DE"]
    f += [cell(f"B{t + 1}", "Everything listed"), cell(f"D{t + 1}", f'=ROUND(SUMIFS(D{F0}:D{z},D{F0}:D{z},">0"),2)', M), cell(f"E{t + 1}", f'=ROUND(SUMIFS(E{F0}:E{z},E{F0}:E{z},">0"),2)', M)]
    return {"name": AC_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": t + 21, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 28, "C": 16, "D": 17, "E": 18, "F": 19, "G": 10, "H": 2.5, "S": 3}, "hidden_columns": ["S"],
            "section_bars": [title("B2:G2", "ACCOUNTS"), sub(f"B{t + 3}:G{t + 3}", "WHERE IT IS", "left", TEAL_L)], "formulas": f, "conditional_formats": [bad_input(f"D{F0}:E{z}"), cf(f"B{F0}:G{z}", f'AND($S{F0}=0,$B{F0}<>"")', "ECECEC")],
            "fills": [{"range": "B5:G5", "color": COAL}, {"range": f"G{F0}:G{z}", "color": CALC}, {"range": f"B{t}:G{t}", "color": TEAL_L}, {"range": f"B{t + 1}:G{t + 1}", "color": CALC}], "borders": [{"range": f"B5:G{t + 1}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{z}", "type": "list", "values": ["Retirement", "Investing", "Health", "Cash", "Home", "Other"], "strict": False}, {"range": f"F{F0}:F{z}", "type": "list", "values": ["Yes", "No"], "strict": False}], "number_formats": [{"range": f"D{F0}:E{z}", "format": M}],
            "text_styles": [note("B3", 10), head("B5:G5"), bold(f"B{F0}:B{t + 1}", 10), {"range": f"C{F0}:G{t + 1}", "align": "center"}, bold(f"D{F0}:D{t}", 11, EMBER, "center"), bold(f"E{F0}:E{t}", 11, TEAL, "center")],
            "charts": [{"type": "bar", "anchor": f"B{t + 4}", "data": f"{AC_T}!D5:D{z}", "categories": f"{AC_T}!B{F0}:B{z}", "width": 21.5, "height": 7.5, "colors": [TEAL], "legend": False}]}


def sp_tab(data):
    f = [cell("B3", "Leave After FIRE blank if it stays the same.")]
    put(f, 5, "BCDEFG", ["Category", "A month now", "A month after FIRE", "A year now", "A year after FIRE", "Change a year"])
    z = F0 + NS - 1
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCD", data["sp"][k])
        any_ = f'AND(TRIM(B{r}&"")="",N(C{r})=0,N(D{r})=0)'
        f += [cell(f"S{r}", f"=ROUND(12*MAX(0,N(C{r})),2)"), cell(f"T{r}", f"=IF(ISNUMBER(D{r}),ROUND(12*MAX(0,D{r}),2),S{r})"), cell(f"E{r}", f'=IF({any_},"",S{r})', M), cell(f"F{r}", f'=IF({any_},"",T{r})', M), cell(f"G{r}", f'=IF({any_},"",ROUND(T{r}-S{r},2))', "+$#,##0;-$#,##0;$0")]
    t = z + 1
    f += [cell(f"B{t}", "Total"), cell(f"C{t}", f"=ROUND(E{t}/12,2)", M), cell(f"D{t}", f"=ROUND(F{t}/12,2)", M), cell(f"E{t}", f"=ROUND(SUM(S{F0}:S{z}),2)", M), cell(f"F{t}", f"=ROUND(SUM(T{F0}:T{z}),2)", M), cell(f"G{t}", f"=ROUND(F{t}-E{t},2)", "+$#,##0;-$#,##0;$0")]
    return {"name": SP_T, "columns": [], "hide_gridlines": True, "tab_color": AMBER, "grid_rows": t + 20, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 30, "C": 15, "D": 19, "E": 15, "F": 18, "G": 15, "H": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"],
            "section_bars": [title("B2:G2", "SPENDING"), sub(f"B{t + 2}:G{t + 2}", "NOW AND AFTER FIRE", "left", AMBER_L)], "formulas": f, "conditional_formats": [bad_input(f"C{F0}:D{z}"), cf(f"G{F0}:G{z}", f"N($G{F0})<0", GOOD), cf(f"G{F0}:G{z}", f"N($G{F0})>0", AMBER_L)],
            "fills": [{"range": "B5:G5", "color": COAL}, {"range": f"E{F0}:G{z}", "color": CALC}, {"range": f"B{t}:G{t}", "color": EMBER_L}], "borders": [{"range": f"B5:G{t}", "color": BORDER}], "number_formats": [{"range": f"C{F0}:D{z}", "format": M}],
            "text_styles": [note("B3", 10), head("B5:G5"), bold(f"B{F0}:B{t}", 10), {"range": f"C{F0}:G{z}", "align": "center"}, bold(f"C{t}:G{t}", 11, EMBER, "center")],
            "charts": [{"type": "bar", "anchor": f"B{t + 3}", "data": f"{SP_T}!E5:F{z}", "categories": f"{SP_T}!B{F0}:B{z}", "width": 21, "height": 8, "colors": [COAL, EMBER]}]}


def results(f, r, num, cols, path=ACC, yrs=None, h="S"):
    """years / age / calendar year columns for a target amount"""
    y, a, c = cols
    f += [cell(f"{h}{r}", yrs or f"=IF({num}=0,0,{YRS(path, num)})"), cell(f"{y}{r}", f'=IF({num}="","",IF({h}{r}>=1000,"70+",{h}{r}))', "0"), cell(f"{a}{r}", f'=IF({num}="","",IF({h}{r}>=1000,"-",{V["AGE"]}+{h}{r}))', "0"), cell(f"{c}{r}", f'=IF({num}="","",IF({h}{r}>=1000,"-",YEAR({V["TD"]})+{h}{r}))', "0")]


def ty_tab(data):
    f = [cell("B3", "Same savings, different lifestyles. Change the names, shares and income to fit you.")]
    put(f, 5, "BCDEFGHIJ", ["Type", "Share of my spending", "Part-time income a year", "Needed a year", "FIRE number", "I have", "Years to go", "Age", "Year"])
    z = F0 + NT - 1
    for k in range(NT):
        r = F0 + k
        put(f, r, "BCD", data["ty"][k])
        ok = f'OR(TRIM(B{r}&"")="",{V["AFTER"]}=0)'
        sh = f"IF(ISNUMBER(C{r}),IF(C{r}>=10,C{r}/100,MAX(0,C{r})),1)"
        f += [cell(f"E{r}", f'=IF({ok},"",ROUND(MAX(0,{V["AFTER"]}*{sh}-MAX(0,N(D{r}))),2))', M), cell(f"F{r}", f'=IF(E{r}="","",ROUND(E{r}/{V["WR"]},2))', M), cell(f"G{r}", f'=IF(F{r}="","",IF(F{r}=0,1,MIN(1,{V["INV"]}/F{r})))', "0%")]
        results(f, r, f"F{r}", "HIJ", yrs=f'=IF(F{r}="",0,IF(F{r}=0,0,{YRS(ACC, f"F{r}")}))')
    f.append(cell(f"T{F0}", f"={V['WR']}"))
    a = z + 4
    put(f, a, "BCDEF", ["Withdrawal rate", "FIRE number", "Years to go", "Age", "Year"])
    f.append(cell(f"G{a}", "Income a month from what I have"))
    for k in range(NW):
        r = a + 1 + k
        put(f, r, "B", [data["wr2"][k]])
        f += [cell(f"T{r}", f"=IF(N(B{r})>0,{C.pct_in(f'B{r}')},0)"), cell(f"C{r}", f'=IF(OR(T{r}=0,{V["AFTER"]}=0),"",ROUND({V["AFTER"]}/T{r},2))', M), cell(f"G{r}", f'=IF(T{r}=0,"",ROUND({V["INV"]}*T{r}/12,2))', M)]
        results(f, r, f"C{r}", "DEF", yrs=f'=IF(C{r}="",0,{YRS(ACC, f"C{r}")})')
    e = a + NW
    f.append(cell(f"B{e + 1}", "A lower rate is safer for a long retirement, but takes longer to reach."))
    return {"name": TY_T, "columns": [], "hide_gridlines": True, "tab_color": EMBER, "grid_rows": e + 21, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 22, "C": 18, "D": 20, "E": 16, "F": 17, "G": 18, "H": 13, "I": 9, "J": 10, "K": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"],
            "section_bars": [title("B2:J2", "FIRE TYPES"), sub(f"B{a - 1}:J{a - 1}", "WHICH WITHDRAWAL RATE?", "left", TEAL_L), sub(f"B{e + 3}:J{e + 3}", "FIRE NUMBER BY TYPE")], "formulas": f, "conditional_formats": [bad_input(f"C{F0}:D{z}"), bad_input(f"B{a + 1}:B{e}"), cf(f"G{F0}:G{z}", f"AND(ISNUMBER($G{F0}),N($G{F0})>=1)", GOOD), cf(f"B{a + 1}:G{e}", f"AND($T{a + 1}>0,$T{a + 1}=$T${F0})", AMBER_L)],
            "fills": [{"range": "B5:J5", "color": COAL}, {"range": f"E{F0}:J{z}", "color": CALC}, {"range": f"B{a}:G{a}", "color": TEAL}, {"range": f"C{a + 1}:G{e}", "color": CALC}], "borders": [{"range": f"B5:J{z}", "color": BORDER}, {"range": f"B{a}:G{e}", "color": BORDER}],
            "number_formats": [{"range": f"C{F0}:C{z}", "format": "0%"}, {"range": f"D{F0}:D{z}", "format": M}, {"range": f"B{a + 1}:B{e}", "format": "0.0%"}], "row_heights": {"5": 28, str(a): 28},
            "text_styles": [note("B3", 10), head("B5:J5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:J{z}", "align": "center"}, bold(f"F{F0}:F{z}", 11, EMBER, "center"), bold(f"H{F0}:H{z}", 11, TEAL, "center"), head(f"B{a}:G{a}"), bold(f"B{a + 1}:B{e}", 11, None, "center"), {"range": f"C{a + 1}:G{e}", "align": "center"}, bold(f"C{a + 1}:C{e}", 11, EMBER, "center"), bold(f"D{a + 1}:D{e}", 11, TEAL, "center"), note(f"B{e + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"B{e + 4}", "data": f"{TY_T}!F5:F{z}", "categories": f"{TY_T}!B{F0}:B{z}", "width": 27, "height": 7.5, "colors": [EMBER], "legend": False}]}


def wi_tab(data):
    f = [cell("B3", "Test an idea. Fill in only what changes; blank means same as now.")]
    put(f, 5, "BCDEFGHIJKL", ["What if I...", "Save more a month", "Spend less a month in FIRE", "One-time deposit", "Return change", "Withdrawal rate", "FIRE number", "Years to go", "Age", "Year", "Compared with now"])
    f += [cell("B6", "My plan now"), cell("H6", f'=IF({V["FIRE"]}=0,"",{V["FIRE"]})', M)]
    results(f, 6, "H6", "IJK", yrs=f"={V['YRS']}")
    f.append(cell("L6", "-"))
    a, z = 7, 6 + NQ
    for k in range(NQ):
        r = a + k
        put(f, r, "BCDEFG", data["wi"][k])
        any_ = f'AND(TRIM(B{r}&"")="",COUNT(C{r}:G{r})=0)'
        f += [cell(f"T{r}", f"=IF({any_},0,1)"), cell(f"U{r}", f"=IF(N(G{r})>0,{C.pct_in(f'G{r}')},{V['WR']})"), cell(f"V{r}", f"=(1+{V['RET']}+IF(ABS(N(F{r}))>=1,N(F{r})/100,N(F{r})))/(1+{V['INF']})-1"), cell(f"W{r}", f"=MAX(0,{V['SAVE']}+12*N(C{r}))"), cell(f"X{r}", f"=MAX(0,{V['INV']}+N(E{r}))"),
              cell(f"H{r}", f'=IF(OR(T{r}=0,{V["AFTER"]}=0),"",ROUND(MAX(0,{V["AFTER"]}-12*N(D{r}))/U{r},2))', M)]
        results(f, r, f"H{r}", "IJK", path=wc(k), yrs=f'=IF(H{r}="",0,IF(H{r}=0,0,{YRS(wc(k), f"H{r}")}))')
        d = f"($S$6-S{r})"
        f.append(cell(f"L{r}", f'=IF(H{r}="","",IF(AND($S$6>=1000,S{r}>=1000),"Still 70+ years",IF($S$6>=1000,"Now within reach",IF(S{r}>=1000,"Out of reach",IF({d}=0,"Same year",IF({d}>0,{d}&IF({d}=1," year"," years")&" sooner",-{d}&IF({d}=-1," year"," years")&" later"))))))'))
    s = f"L{a}:L{z}"
    return {"name": WI_T, "columns": [], "hide_gridlines": True, "tab_color": AMBER, "grid_rows": z + 22, "grid_cols": 24, "column_widths": dict({"A": 2.5, "B": 36, "C": 14, "D": 17, "E": 14, "F": 12, "G": 13, "H": 15, "I": 11, "J": 8, "K": 9, "L": 20, "M": 2.5}, **{c: 3 for c in "STUVWX"}), "hidden_columns": list("STUVWX"),
            "section_bars": [title("B2:L2", "WHAT IF"), sub(f"B{z + 3}:L{z + 3}", "YEARS TO FIRE", "left", AMBER_L)], "formulas": f, "conditional_formats": [bad_input(f"D{a}:D{z}"), bad_input(f"G{a}:G{z}"), cf(s, f'OR(RIGHT($L{a},6)="sooner",$L{a}="Now within reach")', GOOD), cf(s, f'OR(RIGHT($L{a},5)="later",$L{a}="Out of reach")', AMBER_L)],
            "fills": [{"range": "B5:L5", "color": COAL}, {"range": "B6:L6", "color": EMBER_L}, {"range": f"H{a}:L{z}", "color": CALC}], "borders": [{"range": f"B5:L{z}", "color": BORDER}], "number_formats": [{"range": f"C{a}:E{z}", "format": M}, {"range": f"F{a}:G{z}", "format": "0.0%"}], "row_heights": {"5": 40},
            "text_styles": [note("B3", 10), head("B5:L5"), bold(f"B6:B{z}", 10), {"range": f"C6:L{z}", "align": "center"}, bold(f"H6:H{z}", 11, EMBER, "center"), bold(f"I6:I{z}", 11, TEAL, "center"), bold(f"L6:L{z}", 10, None, "center")],
            "charts": [{"type": "barh", "anchor": f"B{z + 4}", "data": f"{WI_T}!I5:I{z}", "categories": f"{WI_T}!B6:B{z}", "width": 30, "height": 8.5, "colors": [AMBER], "legend": False}]}


def yr_tab(data):
    f = [cell("B3", "In today's dollars. Save until FIRE, then live on your investments.")]
    put(f, 5, "BCDEFGHI", ["Year", "Age", "You add", "Growth", "You take out", "Balance", "FIRE number", "Phase"])
    hid = ["K", ACC] + [wc(k) for k in range(NQ)] + ["U", "V"]
    for n in range(NY + 1):
        r, p = F0 + n, F0 + n - 1
        ok = f"K{r}=1"
        f += [cell(f"U{r}", n), cell(f"K{r}", f"=IF({V['AGE']}+{n}<={V['END']},1,0)"), cell(f"B{r}", f'=IF({ok},YEAR({V["TD"]})+{n},"")', "0"), cell(f"C{r}", f'=IF({ok},{V["AGE"]}+{n},"")', "0"), cell(f"H{r}", f'=IF(AND({ok},{V["FIRE"]}>0),{V["FIRE"]},"")', M)]
        if n == 0:
            f += [cell(f"{ACC}{r}", f"={V['INV']}"), cell(f"G{r}", f"={V['INV']}", M), cell(f"I{r}", "Today"), cell(f"V{r}", 0)] + [cell(f"{c}{r}", 0, M) for c in "DEF"] + [cell(f"{wc(k)}{r}", f"={WI}!X{7 + k}") for k in range(NQ)]
            continue
        g = f"(1+{V['GR']})^{n - 1}"
        w = f"{n}<={V['WORK']}"
        need = f"MAX(0,{V['AFTER']}-IF({V['AGE']}+{n - 1}>={V['PAGE']},{V['PEN']},0))"
        f += [cell(f"{ACC}{r}", f"=ROUND({ACC}{p}*(1+{V['REAL']})+{V['SAVE']}*{g},2)")] + [cell(f"{wc(k)}{r}", f"=ROUND({wc(k)}{p}*(1+{WI}!$V${7 + k})+{WI}!$W${7 + k}*{g},2)") for k in range(NQ)]
        f += [cell(f"D{r}", f'=IF({ok},IF({w},ROUND({V["SAVE"]}*{g},2),0),"")', M), cell(f"F{r}", f'=IF({ok},IF({w},0,ROUND(MIN(G{p},{need}),2)),"")', M), cell(f"E{r}", f'=IF({ok},ROUND((G{p}-F{r})*IF({w},{V["REAL"]},{V["REALR"]}),2),"")', M),
              cell(f"G{r}", f'=IF({ok},ROUND(G{p}+D{r}+E{r}-F{r},2),"")', M), cell(f"V{r}", f"=IF({ok},IF({w},0,IF(G{p}+0.005<{need},1,0)),0)"), cell(f"I{r}", f'=IF({ok},IF({w},"Saving",IF(V{r}=1,"Money ran out","FIRE")),"")')]
    s = f"I{F0}:I{YZ}"
    return {"name": YR_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": YZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 10, "C": 8, "D": 14, "E": 14, "F": 15, "G": 18, "H": 16, "I": 17, "J": 2.5}, **{c: 3 for c in hid}), "hidden_columns": sorted(hid),
            "section_bars": [title("B2:I2", "YEAR BY YEAR")], "formulas": f, "conditional_formats": [cf(f"B{F0}:I{YZ}", f'$I{F0}="Money ran out"', WARN), cf(s, f'$I{F0}="FIRE"', GOOD), cf(s, f'$I{F0}="Saving"', TEAL_L), cf(f"G{F0}:G{YZ}", f"AND(ISNUMBER($G{F0}),ISNUMBER($H{F0}),N($G{F0})>=N($H{F0}))", GOOD)],
            "fills": [{"range": "B5:I5", "color": COAL}, {"range": f"B{F0}:I{YZ}", "color": CALC}], "borders": [{"range": f"B5:I{YZ}", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:I5"), {"range": f"B{F0}:I{YZ}", "align": "center"}, bold(f"B{F0}:C{YZ}", 10, None, "center"), bold(f"G{F0}:G{YZ}", 11, EMBER, "center")]}


def ck_tab(data):
    f = [cell("B3", "Every few months, add up your invested accounts and type the total here.")]
    put(f, 5, "BCDEFG", ["Date", "Invested total", "Note", "Change since last", "Toward FIRE", "Progress"])
    z = F0 + NC - 1
    for k in range(NC):
        r = F0 + k
        put(f, r, "BCD", data["ck"][k])
        f += [cell(f"S{r}", f'=IF(AND({okd(f"B{r}")},ISNUMBER(C{r})),MAX(0,C{r}),"")')]
        prev = '""' if k == 0 else f'IF(COUNT(S${F0}:S{r - 1})=0,"",ROUND(S{r}-INDEX(S${F0}:S{r - 1},SUMPRODUCT(MAX(ISNUMBER(S${F0}:S{r - 1})*(ROW(S${F0}:S{r - 1})-{F0 - 1})))),2))'
        pc = f"S{r}/{V['FIRE']}"
        f += [cell(f"E{r}", f'=IF(S{r}="","",{prev})', "+$#,##0;-$#,##0;$0"), cell(f"F{r}", f'=IF(OR(S{r}="",{V["FIRE"]}=0),"",{pc})', "0.0%"), cell(f"G{r}", f'=IF(OR(S{r}="",{V["FIRE"]}=0),"",{bar10(pc)})')]
    return {"name": CK_T, "columns": [], "hide_gridlines": True, "tab_color": COAL, "grid_rows": z + 21, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 16, "C": 17, "D": 32, "E": 19, "F": 14, "G": 18, "H": 2.5, "S": 3}, "hidden_columns": ["S"],
            "section_bars": [title("B2:G2", "CHECK-INS"), sub(f"B{z + 2}:G{z + 2}", "MY PROGRESS", "left", TEAL_L)], "formulas": f, "conditional_formats": [bad_date(f"B{F0}:B{z}"), bad_input(f"C{F0}:C{z}"), cf(f"E{F0}:E{z}", f"N($E{F0})>0", GOOD), cf(f"E{F0}:E{z}", f"N($E{F0})<0", AMBER_L)],
            "fills": [{"range": "B5:G5", "color": COAL}, {"range": f"E{F0}:G{z}", "color": CALC}], "borders": [{"range": f"B5:G{z}", "color": BORDER}], "number_formats": [{"range": f"B{F0}:B{z}", "format": DATE_FMT}, {"range": f"C{F0}:C{z}", "format": M}],
            "text_styles": [note("B3", 10), head("B5:G5"), {"range": f"B{F0}:C{z}", "align": "center"}, bold(f"C{F0}:C{z}", 11, EMBER, "center"), {"range": f"E{F0}:F{z}", "align": "center"}, bold(f"G{F0}:G{z}", 10, TEAL)],
            "charts": [{"type": "line", "anchor": f"B{z + 3}", "data": f"{CK_T}!C5:C{z}", "categories": f"{CK_T}!B{F0}:B{z}", "width": 23, "height": 7.5, "colors": [EMBER], "legend": False}]}


MIL = [("First $100,000", None), ("A quarter there", .25), ("Halfway", .5), ("Three quarters", .75), ("FIRE", 1)]


def dash_tab(data):
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&"  |  ")&TEXT({V["TD"]},"mmmm d, yyyy")'), cell("R4", f"=IF({V['FIRE']}=0,0,MIN(1,{V['INV']}/{V['FIRE']}))"), cell("R5", f"={V['YRS']}"), cell("R6", f"=IF({V['SAVE']}+{V['NOW']}=0,0,{V['SAVE']}/({V['SAVE']}+{V['NOW']}))"),
         cell("R7", f"=SUM({yr('V')})"), cell("R8", f"=IF(R7=0,{V['END']},{V['AGE']}+MATCH(1,{yr('V')},0)-2)")]
    nf = f"{V['FIRE']}=0"
    ks = [kpi("B5", "MY FIRE NUMBER", f"={V['FIRE']}", M, EMBER), kpi("D5", "INVESTED NOW", f"={V['INV']}", M, COAL), kpi("F5", "HOW FAR", "=R4", "0.0%", TEAL), kpi("H5", "YEARS TO GO", f'=IF({nf},"-",IF(R5>=1000,"70+",R5))', "0", AMBER),
          kpi("B9", "MY FIRE AGE", f'=IF(OR({nf},R5>=1000),"-",{V["AGE"]}+R5&" (in "&(YEAR({V["TD"]})+R5)&")")', None, COAL), kpi("D9", "SAVED EACH YEAR", f"={V['SAVE']}", M, TEAL), kpi("F9", "SAVINGS RATE", "=R6", "0%", AMBER), kpi("H9", "MONEY LASTS TO", f'=IF({V["AFTER"]}=0,"-","Age "&R8&IF(R7=0,"+",""))', None, EMBER)]
    f.append(cell("B13", f'={bar10("R4")}&"  "&TEXT({V["INV"]},"$#,##0")&" of "&TEXT({V["FIRE"]},"$#,##0")'))
    f.append(cell("B14", f'=IF({V["AGE"]}=0,"Start on Setup: type your age.",IF({V["AFTER"]}=0,"Next, fill in Spending to get your FIRE number.",IF(R5=0,"You\'ve reached your FIRE number. Congratulations!",IF(R5>=1000,"You\'re more than 70 years away on this plan. Try saving more or spending less on What If.",IF(R7>0,"Careful: this plan runs out of money at age "&R8&". Try a later stop age, or a lower withdrawal rate.",IF({V["STOP"]}="","Keep going! You could reach FIRE at age "&({V["AGE"]}+R5)&".",IF({V["WORK"]}<R5,"You plan to stop at "&{V["STOP"]}&", "&(R5-{V["WORK"]})&IF(R5-{V["WORK"]}=1," year"," years")&" before you reach your FIRE number.","Your stop age of "&{V["STOP"]}&" gives you time to reach your FIRE number.")))))))'))
    put(f, 17, "BCDE", ["Milestone", "Amount", "Age", "Year"])
    for k, (lab, p) in enumerate(MIL):
        r = 18 + k
        f += [cell(f"B{r}", lab), cell(f"C{r}", 100000 if p is None else f'=IF({nf},"",ROUND({V["FIRE"]}*{p},2))', M), cell(f"S{r}", f'=IF(C{r}="",0,{YRS(ACC, f"C{r}")})'), cell(f"D{r}", f'=IF(C{r}="","",IF(S{r}=0,"Reached",IF(S{r}>=1000,"-",{V["AGE"]}+S{r})))', "0"), cell(f"E{r}", f'=IF(C{r}="","",IF(S{r}=0,"✓",IF(S{r}>=1000,"-",YEAR({V["TD"]})+S{r})))', "0")]
    put(f, 17, "GHI", ["Type", "FIRE number", "Age"])
    for k in range(NT):
        r, s = 18 + k, F0 + k
        f += [cell(f"G{r}", f'=TRIM({TY}!B{s}&"")'), cell(f"H{r}", f"={TY}!F{s}", M), cell(f"I{r}", f"={TY}!I{s}", "0")]
    put(f, 26, "BCDE", ["What if", "", "Years to go", "Compared with now"])
    for k in range(4):
        r = 27 + k
        f += [cell(f"B{r}", f'=TRIM({WI}!B{7 + k}&"")'), cell(f"D{r}", f"={WI}!I{7 + k}", "0"), cell(f"E{r}", f"={WI}!L{7 + k}")]
    put(f, 26, "GHI", ["Each year", "Amount", "A month"])
    for k, (lab, n) in enumerate([("I spend now", "NOW"), ("I'll spend after FIRE", "AFTER"), ("I save", "SAVE"), ("Social Security or pension", "PEN")]):
        r = 27 + k
        f += [cell(f"G{r}", lab), cell(f"H{r}", f"={V[n]}", M), cell(f"I{r}", f"=ROUND({V[n]}/12,2)", M)]
    y = 32
    put(f, 17, "TUV", ["Age", "Balance", "FIRE number"])
    for i in range(NP + 1):                 # evenly spaced points from now to the last planned age, for the chart
        r = 18 + i
        f += [cell(f"S{40 + i}", f"=ROUND(({V['END']}-{V['AGE']})*{i}/{NP},0)"), cell(f"T{r}", f"={V['AGE']}+S{40 + i}", "0"), cell(f"U{r}", f"=N(INDEX({yr('G')},S{40 + i}+1))", M), cell(f"V{r}", f"={V['FIRE']}", M)]
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": EMBER, "grid_rows": 40 + NP + 1, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 22, "C": 17, "D": 17, "E": 20, "F": 16, "G": 26, "H": 17, "I": 15, "J": 2.5, "R": 10, "S": 3, "T": 5, "U": 5, "V": 5}, "hidden_columns": list("RSTUV"),
            "section_bars": [title("B2:I2", "MY ROAD TO FIRE"), sub("B16:E16", "MILESTONES"), sub("G16:I16", "FIRE TYPES", "left", AMBER_L), sub("B25:E25", "QUICK WINS", "left", TEAL_L), sub("G25:I25", "MY NUMBERS"), sub(f"B{y}:I{y}", "MY INVESTMENTS OVER TIME", "left", AMBER_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B14:I14", 'LEFT($B$14,7)="Careful"', WARN), cf("B14:I14", 'OR(LEFT($B$14,4)="Keep",LEFT($B$14,6)="You\'ve",LEFT($B$14,4)="Your")', GOOD), cf("B14:I14", '$B$14<>""', AMBER_L), eq("D18:D22", "Reached", GOOD), cf("E27:E30", 'RIGHT($E27,6)="sooner"', GOOD), cf("E27:E30", 'RIGHT($E27,5)="later"', AMBER_L)],
            "fills": [{"range": "B17:E17", "color": COAL}, {"range": "G17:I17", "color": EMBER}, {"range": "B26:E26", "color": TEAL}, {"range": "G26:I26", "color": COAL}] + [{"range": x, "color": CALC} for x in ("B18:E22", "G18:I22", "B27:E30", "G27:I30")],
            "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("B17:E22", "G17:I22", "G26:I30")] + [{"range": "B26:E30", "color": BORDER, "inner_vertical": False}],
            "text_styles": [note("B3", 11), bold("B13", 12, EMBER), bold("B14", 11)] + [head(x) for x in ("B17:E17", "G17:I17", "B26:E26", "G26:I26")] + [bold(x, 10) for x in ("B18:B22", "G18:G22", "B27:B30", "G27:G30")] + [{"range": x, "align": "center"} for x in ("C18:E22", "H18:I22", "D27:E30", "H27:I30")] + [bold("C18:C22", 10, EMBER, "center"), bold("H18:H22", 10, EMBER, "center")],
            "charts": [{"type": "line", "anchor": f"B{y + 1}", "data": f"{DASH_T}!U17:V{18 + NP}", "categories": f"{DASH_T}!T18:T{18 + NP}", "plot_hidden": True, "width": 28.5, "height": 8.5, "colors": [EMBER, AMBER]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, ac_tab, sp_tab, ty_tab, wi_tab, yr_tab, ck_tab)]
    return {"filename": "FIRE Calculator", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": EMBER, "section_colors": [COAL, EMBER_L, TEAL_L], "chart_palette": [EMBER, AMBER, TEAL, COAL]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
