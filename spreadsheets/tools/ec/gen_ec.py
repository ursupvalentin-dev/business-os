"""Sheetsmith spec generator: 100 Envelope Challenge (10 tabs)."""
import copy, json, os, random, sys
from datetime import date, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

INKC, BERRY, TEAL, GOLD, BERRY_L, TEAL_L, GOLD_L, WHITE = "3B2140", "C2417C", "1D8A99", "E2A52B", "FBE4EE", "DEF1F3", "FDF2D9", "FFFFFF"
C.configure(INK=INKC, DARK=(INKC, BERRY, TEAL), MAIN=INKC, SUBC=BERRY_L, BORDER="E3D6E4", CALC="FAF7FB")
from common import cell, bold, note, bad_input, bad_date, date_of, kpi, card_border, title, sub, bar10, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC = C.WARN, C.GOOD, C.BORDER, C.CALC
START, DASH_T, SET_T, EN_T, BO_T, PK_T, GO_T, MI_T, MO_T, CA_T = ("Start Here", "Dashboard", "Setup", "Envelopes", "Board", "Pick One", "My Goals", "Milestones", "Monthly", "Cash Count")
q = lambda t: f"'{t}'"
SET, EN, PK, GO, MI, MO, CA = (q(t) for t in (SET_T, EN_T, PK_T, GO_T, MI_T, MO_T, CA_T))
TD, BEG, FIRST, STEP, EVERY, PER, NAME, TOTAL, DUE, PLANEND = (f"{SET}!$R${r}" for r in range(4, 14))
N, NG, NMO, NP, NR = 100, 8, 24, 6, 8
F0 = 6
Z = F0 + N - 1
en = lambda c: f"{EN}!${c}${F0}:${c}${Z}"
OKD = lambda x: f"AND(ISNUMBER({x}),N({x})>=1)"
FREQ = ["Every day", "Twice a week", "Once a week", "Every 2 weeks"]


def default_data():
    r = random.Random(100)
    nums = list(range(1, 101))
    r.shuffle(nums)
    env = {}
    d = date(2027, 1, 1)
    for i, n in enumerate(nums[:52]):
        x = d + timedelta(days=int(i * 3.2) + r.randint(0, 1))
        env[n] = ("✓", (x.year, x.month, x.day), 30 if n == 27 else None, "Bank" if i % 5 == 4 else "Cash", {0: "First one!", 20: "Birthday money", 40: "Sold old clothes"}.get(i))
    return {"name": "Riley", "today": (2027, 6, 15), "beg": (2027, 1, 1), "first": 1, "step": 1, "freq": "Twice a week", "per": 1, "env": env, "spare": 175,
            "goals": [("Emergency cushion", 1000), ("Summer trip", 1500), ("New laptop", 900), ("Holiday gifts", 600), ("Debt payment", 1000)] + [(None, None)] * 3,
            "rew": ["Happy dance", "Fancy coffee", "Movie night", "Dinner out", "New book", "Something special!"], "cash": [7, 9, 36, 22, 20, 0, 48, 0]}


DATA = default_data()


def head(r, size=9):
    return {"range": r, "wrap": True, "bold": True, "size": size, "color": WHITE, "align": "center"}


def put(f, r, cols, vals):
    for c, v in zip(cols, vals):
        if v is not None:
            f.append(cell(f"{c}{r}", date_of(v)))


def start_tab(data):
    steps = ["1. Setup: your start date, how often you'll fill an envelope, and the amounts. The classic is $1 to $100, which saves $5,050.", "2. Pick One: let the sheet draw an envelope, or type what you can spare and see which ones fit.",
             "3. Envelopes: tick the one you filled and add the date.", "4. Board: watch all 100 light up.", "5. My Goals: decide what the money is for. Your savings fill the goals from the top down.",
             "6. Milestones, Monthly and Cash Count: celebrate, check your pace, and count your cash."]
    tips = [("Smaller budget?", "Set the step to 0.50 and the first envelope to 0.50. That saves $2,525."), ("Any order", "You don't have to go 1, 2, 3. Do big ones in good weeks and small ones in tight weeks."), ("Different amount?", "Type what you really put in under Actual. The totals use it."),
            ("Bank or cash", "No envelopes at home? Move the money to savings and pick Bank."), ("Keep cash safe", "Large amounts are safer in a bank. Many people deposit their cash once a month."), ("Start fresh", "Clear the white cells on Envelopes, then clear Today on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these calculate for you."), (GOOD, "Green: filled, or ahead of plan."), (GOLD_L, "Gold: next up, or a little behind."), (WARN, "Red: something to check.")]
    return C.start_tab(START, "100 ENVELOPE CHALLENGE", "One envelope at a time, all the way to $5,050.", steps, tips, colors, "Thank you for your purchase! Future you is cheering.", INKC, BERRY, BERRY_L, BERRY)


def set_tab(data):
    rows = [(5, "Your name", data["name"], None, "Shown on the Dashboard."), (6, "Today", date_of(data["today"]) if data["today"] else None, DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."),
            (7, "Start date", date_of(data["beg"]) if data["beg"] else None, DATE_FMT, "The day of your first envelope."), (8, "Envelope 1 amount", data["first"], MONEY, "Classic: $1."), (9, "Each next envelope adds", data["step"], MONEY, "Classic: $1. Try $0.50 for an easier version, or $2 for a bigger one."),
            (10, "How often", data["freq"], None, "Every day takes about 3 months. Twice a week takes about a year."), (11, "Envelopes each time", data["per"], "0", "Usually 1 or 2.")]
    f = [cell("B4", "Setting"), cell("C4", "Yours"), cell("D4", "Note")]
    for r, lab, v, _, nt in rows:
        f += [cell(f"B{r}", lab), cell(f"D{r}", nt)] + ([cell(f"C{r}", v)] if v is not None else [])
    fq = 'LOWER(TRIM(C10&""))'
    f += [cell("R4", f"=IF({OKD('C6')},INT(C6),TODAY())", DATE_FMT), cell("R5", f"=IF({OKD('C7')},INT(C7),R4)", DATE_FMT), cell("R6", "=IF(N(C8)>0,N(C8),1)"), cell("R7", "=IF(ISNUMBER(C9),MAX(0,C9),1)"),
          cell("R8", f'=IF({fq}="every day",1,IF({fq}="once a week",7,IF({fq}="every 2 weeks",14,3.5)))'), cell("R9", "=IF(N(C11)>=1,INT(C11),1)"), cell("R10", '=TRIM(C5&"")'), cell("R11", f"=ROUND({N}*R6+R7*{N * (N - 1) // 2},2)"),
          cell("R12", f"=IF(R4<R5,0,MIN({N},(INT((R4-R5)/R8)+1)*R9))"), cell("R13", f"=R5+ROUNDUP((ROUNDUP({N}/R9,0)-1)*R8,0)", DATE_FMT),
          cell("B13", "You'll save"), cell("C13", "=R11", MONEY), cell("B14", "Planned finish"), cell("C14", "=R13", DATE_FMT), cell("B15", "Average envelope"), cell("C15", f"=ROUND(R11/{N},2)", MONEY)]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": INKC, "grid_rows": 17, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 28, "C": 20, "D": 62, "E": 2.5, "R": 10}, "hidden_columns": ["R"],
            "section_bars": [title("B2:D2", "SETUP")], "formulas": f, "conditional_formats": [bad_date("C6:C7"), bad_input("C8:C9"), bad_input("C11")], "fills": [{"range": "B4:D4", "color": BERRY_L}, {"range": "B13:C15", "color": TEAL_L}],
            "borders": [{"range": "B4:D11", "color": BORDER}, {"range": "B13:C15", "color": BORDER}], "validations": [{"range": "C10", "type": "list", "values": FREQ, "strict": False}],
            "text_styles": [bold("B4:D4", 10, INKC, "center"), bold("B5:B11", 10), note("D5:D11", 9), bold("C5:C11", 11, BERRY, "center"), bold("B13:B15", 10), bold("C13:C15", 12, TEAL, "center")], "number_formats": [{"range": f"C{r}", "format": x} for r, _, _, x, _ in rows if x]}


def en_tab(data):
    f = [cell("B3", '="Filled: "&R4&" of 100   |   Saved: "&TEXT(R5,"$#,##0.00")')]
    put(f, 5, "BCDEFGHI", ["Envelope", "Amount", "Filled", "Date", "Actual (if different)", "Kept in", "Note", "Saved"])
    for k in range(N):
        r, n = F0 + k, k + 1
        f += [cell(f"B{r}", n), cell(f"C{r}", f"=ROUND({FIRST}+{k}*{STEP},2)", MONEY)]
        if n in data["env"]:
            put(f, r, "DEFGH", data["env"][n])
        dn = f"OR(AND(D{r}<>\"\",D{r}<>FALSE),{OKD(f'E{r}')})"
        f += [cell(f"S{r}", f"=IF({dn},1,0)"), cell(f"I{r}", f'=IF(S{r}=0,"",IF(ISNUMBER(F{r}),MAX(0,F{r}),C{r}))', MONEY), cell(f"T{r}", f"=IF(AND(S{r}=1,{OKD(f'E{r}')}),INT(E{r})+{n}/1000,\"\")"), cell(f"U{r}", f"=IF(S{r}=0,{n},\"\")"),
              cell(f"V{r}", f'=IF(S{r}=0,0,IF(LOWER(TRIM(G{r}&""))="bank",2,1))')]
    f += [cell("R4", f"=SUM(S{F0}:S{Z})"), cell("R5", f"=ROUND(SUM(I{F0}:I{Z}),2)")]
    hid = list("RSTUV")
    return {"name": EN_T, "columns": [], "hide_gridlines": True, "tab_color": BERRY, "grid_rows": Z + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 11, "C": 12, "D": 9, "E": 14, "F": 14, "G": 11, "H": 34, "I": 13, "J": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:I2", "MY ENVELOPES")], "formulas": f, "conditional_formats": [{"range": f"B{F0}:I{Z}", "type": "formula", "formula": [f"$S{F0}=1"], "fill": GOOD}, bad_date(f"E{F0}:E{Z}"), bad_input(f"F{F0}:F{Z}")],
            "fills": [{"range": "B5:I5", "color": INKC}, {"range": f"B{F0}:C{Z}", "color": CALC}, {"range": f"I{F0}:I{Z}", "color": CALC}], "borders": [{"range": f"B5:I{Z}", "color": BORDER}],
            "text_styles": [bold("B3", 12, BERRY), head("B5:I5"), bold(f"B{F0}:C{Z}", 11, INKC, "center"), bold(f"D{F0}:D{Z}", 12, TEAL, "center"), {"range": f"E{F0}:G{Z}", "align": "center"}, bold(f"I{F0}:I{Z}", 11, BERRY, "center")],
            "validations": [{"range": f"D{F0}:D{Z}", "type": "list", "values": ["✓"], "strict": False}, {"range": f"G{F0}:G{Z}", "type": "list", "values": ["Cash", "Bank"], "strict": False}], "number_formats": [{"range": f"E{F0}:E{Z}", "format": "mmm d, yyyy"}, {"range": f"F{F0}:F{Z}", "format": MONEY}], "row_heights": {"5": 28}}


def bo_tab(data):
    f = [cell("B3", f'={EN}!R4&" down, "&({N}-{EN}!R4)&" to go. Tick them on the Envelopes tab."')]
    cfs, bords, ts = [], [], [bold("B3", 12, BERRY)]
    for i in range(10):
        a = 5 + 2 * i
        for j in range(10):
            c, n = C.col(2 + j), 10 * i + j + 1
            f += [cell(f"{c}{a}", f'=TEXT({EN}!C{F0 + n - 1},IF({EN}!C{F0 + n - 1}=INT({EN}!C{F0 + n - 1}),"$#,##0","$#,##0.00"))'), cell(f"{c}{a + 1}", f'=IF({EN}!S{F0 + n - 1}=1,"✓","")')]
            bords.append({"range": f"{c}{a}:{c}{a + 1}", "color": WHITE, "style": "medium", "inner_horizontal": False})
        for k in (0, 1):
            cfs += [{"range": f"B{a + k}:K{a + k}", "type": "formula", "formula": [f'AND(B${a + 1}="✓",MOD(COLUMN()+{i},3)=0)'], "fill": "F294BD"}, {"range": f"B{a + k}:K{a + k}", "type": "formula", "formula": [f'AND(B${a + 1}="✓",MOD(COLUMN()+{i},3)=1)'], "fill": "7CCFD8"},
                    {"range": f"B{a + k}:K{a + k}", "type": "formula", "formula": [f'B${a + 1}="✓"'], "fill": "F5CB6B"}]
        ts += [bold(f"B{a}:K{a}", 12, INKC, "center"), bold(f"B{a + 1}:K{a + 1}", 13, INKC, "center")]
    return {"name": BO_T, "columns": [], "hide_gridlines": True, "tab_color": GOLD, "grid_rows": 26, "grid_cols": 12, "column_widths": dict({"A": 2.5, "L": 2.5}, **{C.col(2 + j): 10 for j in range(10)}), "section_bars": [title("B2:K2", "MY ENVELOPE BOARD")], "formulas": f, "conditional_formats": cfs,
            "fills": [{"range": "B5:K24", "color": "F3EDF5"}], "borders": bords, "text_styles": ts, "row_heights": {str(5 + k): 22 for k in range(20)}}


def pk_tab(data):
    u, a_ = en("U"), en("C")
    f = [cell("B3", "Not sure which one to fill? Let the sheet choose."), cell("R4", f"=COUNT({u})"), cell("R5", f"=IF(R4=0,0,SMALL({u},MOD({TD}*37+R4*11,R4)+1))"), cell("R6", "=MAX(0,N(C9))"),
         cell("B5", "Today's draw"), cell("C5", '=IF(R4=0,"All done!","Envelope "&R5)'), cell("D5", f'=IF(R4=0,"",INDEX({a_},R5))', MONEY), cell("E5", "Changes each day, and each time you fill one."),
         cell("B9", "I can spare"), cell("D9", "◄ Type an amount to see which envelopes it fills."), cell("B12", "Envelope"), cell("C12", "Amount"), cell("D12", "Left after")]
    if data["spare"] is not None:
        f.append(cell("C9", data["spare"]))
    for k in range(NP):
        r = 13 + k
        lim, rem = ("101", "$R$6") if k == 0 else (f"S{r - 1}", f"T{r - 1}")
        f += [cell(f"S{r}", f"=IF({lim}=0,0,SUMPRODUCT(MAX(({EN}!$S${F0}:$S${Z}=0)*({EN}!$B${F0}:$B${Z}<{lim})*({a_}<=ROUND({rem},2))*{EN}!$B${F0}:$B${Z})))"), cell(f"T{r}", f"=IF(S{r}=0,{rem},ROUND({rem}-INDEX({a_},S{r}),2))"),
              cell(f"B{r}", f'=IF(S{r}=0,"","Envelope "&S{r})'), cell(f"C{r}", f'=IF(S{r}=0,"",INDEX({a_},S{r}))', MONEY), cell(f"D{r}", f'=IF(S{r}=0,"",T{r})', MONEY)]
    z = 12 + NP
    f += [cell(f"B{z + 1}", f'=IF(R4=0,"You filled every envelope. Congratulations!",IF(R6=0,"Type an amount above.",IF(S13=0,"The smallest one left is "&TEXT(INDEX({a_},SMALL({u},1)),"$#,##0.00")&". Save a little more, then come back.",TEXT(R6-T{z},"$#,##0.00")&" fills "&COUNTIF(S13:S{z},">0")&IF(COUNTIF(S13:S{z},">0")=1," envelope."," envelopes."))))'),
          cell("B22", "Smallest left"), cell("C22", f'=IF(R4=0,"-",INDEX({a_},SMALL({u},1)))', MONEY), cell("B23", "Biggest left"), cell("C23", f'=IF(R4=0,"-",INDEX({a_},LARGE({u},1)))', MONEY), cell("B24", "Envelopes left"), cell("C24", "=R4", "0"), cell("B25", "Average of what's left"), cell("C25", f'=IF(R4=0,"-",ROUND(SUMIFS({a_},{en("S")},0)/R4,2))', MONEY)]
    return {"name": PK_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": 27, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 28, "C": 22, "D": 18, "E": 44, "F": 2.5, "R": 3, "S": 3, "T": 3}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:E2", "PICK AN ENVELOPE"), sub("B4:E4", "SURPRISE ME", "left"), sub("B8:E8", "WHAT FITS MY BUDGET TODAY?", "left", TEAL_L), sub("B21:E21", "STILL TO GO", "left", GOLD_L)], "formulas": f, "conditional_formats": [bad_input("C9")],
            "fills": [{"range": "B5:D5", "color": BERRY}, {"range": "B12:D12", "color": INKC}, {"range": f"B13:D{z}", "color": CALC}, {"range": "C22:C25", "color": CALC}], "borders": [{"range": "C9", "color": INKC}, {"range": f"B12:D{z}", "color": BORDER}, {"range": "B22:C25", "color": BORDER}],
            "text_styles": [note("B3", 10), bold("B5:D5", 14, WHITE, "center"), note("E5", 9), bold("B9", 11), bold("C9", 14, BERRY, "center"), note("D9", 9), head("B12:D12"), bold(f"B13:D{z}", 11, INKC, "center"), bold(f"B{z + 1}", 11, TEAL), bold("B22:B25", 10), bold("C22:C25", 11, TEAL, "center")],
            "number_formats": [{"range": "C9", "format": MONEY}], "row_heights": {"5": 30}}


def go_tab(data):
    f = [cell("B3", "What is this money for? Your savings fill the first goal, then the next.")]
    put(f, 5, "BCDEFG", ["Goal", "Amount", "Saved for it", "Still to go", "Progress", "Status"])
    for k in range(NG):
        r = F0 + k
        put(f, r, "BC", data["goals"][k])
        ok = f'AND(TRIM(B{r}&"")<>"",N(C{r})>0)'
        pv = "0" if k == 0 else f"SUM(S${F0}:S{r - 1})"
        f += [cell(f"S{r}", f"=IF({ok},C{r},0)"), cell(f"D{r}", f'=IF(S{r}=0,"",ROUND(MAX(0,MIN(C{r},{EN}!$R$5-{pv})),2))', MONEY), cell(f"E{r}", f'=IF(S{r}=0,"",ROUND(C{r}-D{r},2))', MONEY), cell(f"F{r}", f'=IF(S{r}=0,"",{bar10(f"D{r}/C{r}")}&" "&TEXT(D{r}/C{r},"0%"))'),
              cell(f"G{r}", f'=IF(S{r}=0,"",IF(E{r}=0,"Funded",IF(D{r}>0,"Filling up","Next in line")))')]
    t = F0 + NG
    f += [cell(f"B{t}", "All goals"), cell(f"C{t}", f"=ROUND(SUM(S{F0}:S{t - 1}),2)", MONEY), cell(f"D{t}", f"=ROUND(SUM(D{F0}:D{t - 1}),2)", MONEY), cell(f"E{t}", f"=ROUND(SUM(E{F0}:E{t - 1}),2)", MONEY),
          cell(f"B{t + 1}", f'=IF(C{t}=0,"Add your first goal above.",IF(C{t}>{TOTAL},"Your goals add up to "&TEXT(C{t}-{TOTAL},"$#,##0")&" more than the challenge saves.",IF(C{t}={TOTAL},"Your goals use every dollar of the challenge.","You still have "&TEXT({TOTAL}-C{t},"$#,##0")&" of the challenge to give a goal.")))')]
    return {"name": GO_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": t + 21, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 30, "C": 14, "D": 14, "E": 14, "F": 22, "G": 16, "H": 2.5, "S": 3}, "hidden_columns": ["S"],
            "section_bars": [title("B2:G2", "MY GOALS"), sub(f"B{t + 3}:G{t + 3}", "SAVED FOR EACH GOAL", "left", TEAL_L)], "formulas": f, "conditional_formats": [bad_input(f"C{F0}:C{t - 1}"), C.eq(f"G{F0}:G{t - 1}", "Funded", GOOD), C.eq(f"G{F0}:G{t - 1}", "Filling up", GOLD_L)],
            "fills": [{"range": "B5:G5", "color": INKC}, {"range": f"D{F0}:G{t - 1}", "color": CALC}, {"range": f"B{t}:G{t}", "color": TEAL_L}], "borders": [{"range": f"B5:G{t}", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:G5"), bold(f"B{F0}:B{t}", 10), {"range": f"C{F0}:G{t}", "align": "center"}, bold(f"F{F0}:F{t - 1}", 10, TEAL), bold(f"B{t + 1}", 10, BERRY)], "number_formats": [{"range": f"C{F0}:C{t - 1}", "format": MONEY}],
            "charts": [{"type": "bar", "anchor": f"B{t + 4}", "data": f"{GO_T}!D5:D{t - 1}", "categories": f"{GO_T}!B{F0}:B{t - 1}", "width": 21, "height": 7.5, "colors": [TEAL], "legend": False}]}


MS = [("First envelope", 1), ("10 envelopes", 10), ("25 envelopes", 25), ("Halfway: 50 envelopes", 50), ("75 envelopes", 75), ("All 100 envelopes!", 100)]
PCT = [.1, .25, .5, .75, 1]


def mi_tab(data):
    f = [cell("B3", "Small wins count. Choose a reward for each one.")]
    put(f, 5, "BCDEF", ["Milestone", "Reward", "Progress", "Status", "Reached on"])
    dt = en("T")
    for k, (lab, n) in enumerate(MS):
        r = F0 + k
        f.append(cell(f"B{r}", lab))
        if data["rew"][k]:
            f.append(cell(f"C{r}", data["rew"][k]))
        f += [cell(f"D{r}", f'={bar10(f"{EN}!$R$4/{n}")}&" "&MIN({n},{EN}!$R$4)&" of {n}"'), cell(f"E{r}", f'=IF({EN}!$R$4>={n},"Reached",({n}-{EN}!$R$4)&" to go")'), cell(f"F{r}", f'=IF(OR({EN}!$R$4<{n},COUNT({dt})<{n}),"",INT(SMALL({dt},{n})))', DATE_FMT)]
    a = 15
    put(f, a - 1, "BCDE", ["Money saved", "", "Progress", "Status"])
    for k, p in enumerate(PCT):
        r = a + k
        g = f"ROUND({TOTAL}*{p},2)"
        f += [cell(f"B{r}", f'=TEXT({g},"$#,##0.00")'), cell(f"D{r}", f'={bar10(f"{EN}!$R$5/{g}")}&" "&TEXT(MIN(1,{EN}!$R$5/{g}),"0%")'), cell(f"E{r}", f'=IF({EN}!$R$5>={g},"Reached",TEXT({g}-{EN}!$R$5,"$#,##0.00")&" to go")')]
    z = a + len(PCT) - 1
    b = F0 + len(MS) - 1
    return {"name": MI_T, "columns": [], "hide_gridlines": True, "tab_color": GOLD, "grid_rows": z + 2, "grid_cols": 7, "column_widths": {"A": 2.5, "B": 28, "C": 28, "D": 26, "E": 20, "F": 18, "G": 2.5}, "section_bars": [title("B2:F2", "MILESTONES"), sub("B13:F13", "DOLLAR MILESTONES", "left", GOLD_L)], "formulas": f,
            "conditional_formats": [C.eq(f"E{F0}:E{b}", "Reached", GOOD), C.eq(f"E{a}:E{z}", "Reached", GOOD)], "fills": [{"range": "B5:F5", "color": INKC}, {"range": f"D{F0}:F{b}", "color": CALC}, {"range": f"B{a - 1}:F{a - 1}", "color": INKC}, {"range": f"B{a}:F{z}", "color": CALC}],
            "borders": [{"range": f"B5:F{b}", "color": BORDER}, {"range": f"B{a - 1}:F{z}", "color": BORDER, "inner_vertical": False}],
            "text_styles": [note("B3", 10), head("B5:F5"), head(f"B{a - 1}:F{a - 1}"), bold(f"B{F0}:B{b}", 11), bold(f"B{a}:B{z}", 11), bold(f"D{F0}:D{b}", 10, BERRY), bold(f"D{a}:D{z}", 10, BERRY), {"range": f"C{F0}:C{b}", "align": "center"}, {"range": f"E{F0}:F{b}", "align": "center"}, {"range": f"E{a}:E{z}", "align": "center"}]}


def mo_tab(data):
    f = [cell("B3", "Envelopes with a date, month by month. The plan uses how often you chose on Setup.")]
    put(f, 5, "BCDEFG", ["Month", "Envelopes", "Saved", "Total so far", "Envelopes planned by then", "Ahead or behind"])
    dt = en("T")
    f.append(cell("S4", f"=DATE(YEAR({BEG}),MONTH({BEG}),1)", DATE_FMT))
    for k in range(NMO):
        r = F0 + k
        lo, hi = f"B{r}", f"EDATE(B{r},1)"
        f += [cell(f"B{r}", f"=EDATE($S$4,{k})", "mmm yyyy"), cell(f"C{r}", f'=COUNTIFS({dt},">="&{lo},{dt},"<"&{hi})', "0"), cell(f"D{r}", f'=ROUND(SUMIFS({en("I")},{dt},">="&{lo},{dt},"<"&{hi}),2)', MONEY), cell(f"E{r}", f"=ROUND(SUM(D${F0}:D{r}),2)", MONEY),
              cell(f"T{r}", f"=MIN({hi}-1,{TD})"), cell(f"F{r}", f'=IF({lo}>{TD},"",IF(T{r}<{BEG},0,MIN({N},(INT((T{r}-{BEG})/{EVERY})+1)*{PER})))', "0"),
              cell(f"G{r}", f'=IF(F{r}="","",IF(SUM(C${F0}:C{r})=F{r},"On plan",IF(SUM(C${F0}:C{r})>F{r},(SUM(C${F0}:C{r})-F{r})&" ahead",(F{r}-SUM(C${F0}:C{r}))&" behind")))')]
    z = F0 + NMO - 1
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": INKC, "grid_rows": z + 19, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 14, "C": 13, "D": 15, "E": 15, "F": 20, "G": 18, "H": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"],
            "section_bars": [title("B2:G2", "MONTHLY"), sub(f"B{z + 2}:G{z + 2}", "SAVED EACH MONTH", "left")], "formulas": f,
            "conditional_formats": [{"range": f"G{F0}:G{z}", "type": "formula", "formula": [f'OR(RIGHT($G{F0},5)="ahead",$G{F0}="On plan")'], "fill": GOOD}, {"range": f"G{F0}:G{z}", "type": "formula", "formula": [f'RIGHT($G{F0},6)="behind"'], "fill": GOLD_L}, {"range": f"B{F0}:B{z}", "type": "formula", "formula": [f"AND($T{F0}<EDATE($B{F0},1)-1,$T{F0}>=$B{F0})"], "fill": GOLD_L}],
            "fills": [{"range": "B5:G5", "color": INKC}, {"range": f"C{F0}:G{z}", "color": CALC}], "borders": [{"range": f"B5:G{z}", "color": BORDER}], "text_styles": [note("B3", 10), head("B5:G5"), bold(f"B{F0}:B{z}", 10, INKC, "center"), {"range": f"C{F0}:G{z}", "align": "center"}, bold(f"D{F0}:D{z}", 10, BERRY, "center")], "row_heights": {"5": 28},
            "charts": [{"type": "bar", "anchor": f"B{z + 3}", "data": f"{MO_T}!D5:D{F0 + 11}", "categories": f"{MO_T}!B{F0}:B{F0 + 11}", "width": 18.5, "height": 7.5, "colors": [BERRY], "legend": False}]}


BILLS = [100, 50, 20, 10, 5, 2, 1]


def ca_tab(data):
    f = [cell("B3", "Count what's in your envelopes at home and check it matches.")]
    put(f, 5, "BCD", ["Bill", "How many", "Adds up to"])
    for k, b in enumerate(BILLS):
        r = F0 + k
        f += [cell(f"B{r}", b, "$0"), cell(f"D{r}", f"=B{r}*MAX(0,N(C{r}))", MONEY)]
        if data["cash"][k] is not None:
            f.append(cell(f"C{r}", data["cash"][k]))
    r = F0 + len(BILLS)
    f += [cell(f"B{r}", "Coins (total)"), cell(f"D{r}", f"=MAX(0,N(C{r}))", MONEY)]
    if data["cash"][-1] is not None:
        f.append(cell(f"C{r}", data["cash"][-1]))
    t = r + 2
    f += [cell(f"B{t}", "Cash you counted"), cell(f"D{t}", f"=ROUND(SUM(D{F0}:D{r}),2)", MONEY), cell(f"B{t + 1}", "Cash the sheet expects"), cell(f"D{t + 1}", f"=ROUND(SUMIFS({en('I')},{en('V')},1),2)", MONEY), cell(f"B{t + 2}", "Moved to the bank"), cell(f"D{t + 2}", f"=ROUND(SUMIFS({en('I')},{en('V')},2),2)", MONEY),
          cell(f"B{t + 4}", f'=IF(D{t}=0,"Type how many of each bill you have.",IF(D{t}=D{t + 1},"It matches. Perfect!",IF(D{t}>D{t + 1},"You have "&TEXT(D{t}-D{t + 1},"$#,##0.00")&" extra. Did you forget to tick an envelope?","You\'re "&TEXT(D{t + 1}-D{t},"$#,##0.00")&" short. Count again, or check your ticks.")))')]
    return {"name": CA_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": t + 6, "grid_cols": 6, "column_widths": {"A": 2.5, "B": 28, "C": 16, "D": 18, "E": 2.5}, "section_bars": [title("B2:D2", "CASH COUNT")], "formulas": f,
            "conditional_formats": [bad_input(f"C{F0}:C{r}"), {"range": f"B{t + 4}:D{t + 4}", "type": "formula", "formula": [f'LEFT($B${t + 4},2)="It"'], "fill": GOOD}, {"range": f"B{t + 4}:D{t + 4}", "type": "formula", "formula": [f'LEFT($B${t + 4},3)="You"'], "fill": GOLD_L}],
            "fills": [{"range": "B5:D5", "color": INKC}, {"range": f"D{F0}:D{r}", "color": CALC}, {"range": f"B{t}:D{t + 2}", "color": TEAL_L}], "borders": [{"range": f"B5:D{r}", "color": BORDER}, {"range": f"B{t}:D{t + 2}", "color": BORDER, "inner_vertical": False}],
            "text_styles": [note("B3", 10), head("B5:D5"), bold(f"B{F0}:B{r}", 11, INKC, "center"), bold(f"C{F0}:C{r}", 11, BERRY, "center"), {"range": f"D{F0}:D{r}", "align": "center"}, bold(f"B{t}:B{t + 2}", 10), bold(f"D{t}:D{t + 2}", 11, TEAL, "center"), bold(f"B{t + 4}", 11, INKC)]}


def dash_tab(data):
    f = [cell("B3", f'=IF({NAME}="","",{NAME}&"  |  ")&TEXT({TD},"mmmm d, yyyy")'), cell("R4", f"={EN}!R5", MONEY), cell("R5", f"={EN}!R4"), cell("R6", f"=MAX(0,ROUND(SUMIFS({en('C')},{en('S')},0),2))", MONEY), cell("R7", f"=R5-{DUE}"),
         cell("R8", f'=IF(OR(R5=0,R5={N},{TD}<{BEG}),"",{TD}+ROUNDUP(({N}-R5)/(R5/({TD}-{BEG}+1)),0))', DATE_FMT), cell("R9", f"=IF(R4+R6=0,1,R4/(R4+R6))", "0%"), cell("R10", f"=COUNT({en('T')})")]
    ks = [kpi("B5", "SAVED SO FAR", "=R4", MONEY, BERRY), kpi("D5", "ENVELOPES FILLED", f'=R5&" of {N}"', None, INKC), kpi("F5", "STILL TO SAVE", "=R6", MONEY, TEAL), kpi("H5", "HOW FAR", "=R9", "0%", GOLD),
          kpi("B9", "TODAY'S DRAW", f'=IF({PK}!R4=0,"All done!",TEXT({PK}!D5,"$#,##0.00"))', None, GOLD), kpi("D9", "YOUR PACE", f'=IF(R5={N},"Finished!",IF(R7=0,"On plan",IF(R7>0,R7&" ahead",-R7&" behind")))', None, TEAL), kpi("F9", "FINISH AT THIS PACE", '=IF(R8="","-",TEXT(R8,"mmm d, yyyy"))', None, BERRY, 13),
          kpi("H9", "PLANNED FINISH", f'=TEXT({PLANEND},"mmm d, yyyy")', None, INKC, 13)]
    f += [cell("B13", f'={bar10("R9")}&"  "&TEXT(R4,"$#,##0")&" of "&TEXT(R4+R6,"$#,##0")'),
          cell("B14", f'=IF(R5={N},"You did it! All 100 envelopes are full.",IF(R5=0,"Fill your first envelope today. Try the draw!",IF(R7>=0,"You\'re right where you planned to be, or better. Keep going!","You\'re "&-R7&IF(R7=-1," envelope"," envelopes")&" behind. Fill a small one today to catch up.")))')]
    put(f, 17, "BCDE", ["Latest envelopes", "Amount", "Date", "Kept in"])
    for k in range(NR):
        r = 18 + k
        f += [cell(f"S{r}", f"=IF({k + 1}>$R$10,0,MATCH(LARGE({en('T')},{k + 1}),{en('T')},0))"), cell(f"B{r}", f'=IF(S{r}=0,"","Envelope "&S{r})'), cell(f"C{r}", f'=IF(S{r}=0,"",INDEX({en("I")},S{r}))', MONEY), cell(f"D{r}", f'=IF(S{r}=0,"",INT(INDEX({en("T")},S{r})))', "mmm d"),
              cell(f"E{r}", f'=IF(S{r}=0,"",IF(INDEX({en("V")},S{r})=2,"Bank","Cash"))')]
    put(f, 17, "GH", ["Goal", "Progress"])
    for k in range(NG):
        r, s = 18 + k, F0 + k
        f += [cell(f"G{r}", f'=IF({GO}!S{s}=0,"",TRIM({GO}!B{s}&""))'), cell(f"H{r}", f"={GO}!F{s}")]
    z = 17 + NR
    cfs = [{"range": "B14:I14", "type": "formula", "formula": [f"$R$5={N}"], "fill": GOOD}, {"range": "B14:I14", "type": "formula", "formula": ["AND($R$5>0,$R$7>=0)"], "fill": GOOD}, {"range": "B14:I14", "type": "formula", "formula": ["$R$7<0"], "fill": GOLD_L}]
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": BERRY, "grid_rows": z + 20, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 19, "C": 14, "D": 14, "E": 14, "F": 14, "G": 22, "H": 18, "I": 14, "J": 2.5, "R": 10, "S": 3}, "hidden_columns": ["R", "S"],
            "section_bars": [title("B2:I2", "MY 100 ENVELOPES"), sub("B16:E16", "JUST FILLED", "left"), sub("G16:I16", "WHAT IT'S FOR", "left", TEAL_L), sub(f"B{z + 2}:I{z + 2}", "SAVED EACH MONTH", "left", GOLD_L)], "kpi_cards": ks, "formulas": f, "conditional_formats": cfs,
            "fills": [{"range": "B17:E17", "color": INKC}, {"range": "G17:I17", "color": TEAL}, {"range": f"B18:E{z}", "color": CALC}, {"range": f"G18:I{z}", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": f"B17:E{z}", "color": BORDER}, {"range": f"G17:I{z}", "color": BORDER, "inner_vertical": False}],
            "text_styles": [note("B3", 11), bold("B13", 12, BERRY), bold("B14", 11, INKC), head("B17:E17"), head("G17:H17"), bold(f"B18:B{z}", 10), {"range": f"C18:E{z}", "align": "center"}, bold(f"C18:C{z}", 10, BERRY, "center"), bold(f"G18:G{z}", 10), bold(f"H18:H{z}", 10, TEAL)],
            "charts": [{"type": "bar", "anchor": f"B{z + 3}", "data": f"{MO_T}!D5:D{F0 + 11}", "categories": f"{MO_T}!B{F0}:B{F0 + 11}", "width": 25, "height": 7.5, "colors": [BERRY], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, en_tab, bo_tab, pk_tab, go_tab, mi_tab, mo_tab, ca_tab)]
    return {"filename": "100 Envelope Challenge", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": BERRY, "section_colors": [INKC, BERRY_L, TEAL_L], "chart_palette": [BERRY, TEAL, GOLD, INKC]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
