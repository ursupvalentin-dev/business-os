"""Sheetsmith spec generator: Garden Planner (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

FOR, TOM, SUN, FOR_L, SUN_L, TOM_L, SKY, WHITE = "2F5D3A", "B83A4B", "F2C14E", "E6F0E0", "FDF3D6", "FBE4E4", "CFE3F2", "FFFFFF"
C.configure(INK="26332A", DARK=(FOR, TOM), MAIN=FOR, SUBC=FOR_L, BORDER="D9E0D3", CALC="F9FBF6")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, PL_T, GA_T, CA_T, MP_T, CR_T, HA_T, BU_T = ("Start Here", "Dashboard", "Setup", "Plant List", "My Garden", "Planting Calendar", "Garden Map", "Care", "Harvest", "Budget")
SET, PL, GA, CA, MP, CR, HA, BU = (f"'{t}'" for t in (SET_T, PL_T, GA_T, CA_T, MP_T, CR_T, HA_T, BU_T))
F0, NP, NG, NBD, NJ, NM, NH, NE, NC, MR, MC = 6, 40, 60, 8, 20, 48, 250, 150, 8, 16, 20
PZ, GZ, BDZ, JZ, MZ, HZ, EZ, CZ = (F0 + n - 1 for n in (NP, NG, NBD, NJ, NM, NH, NE, NC))
NAMES = ["TD", "NAME", "LF", "FF", "YR", "UNIT", "GY"]
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(NAMES)}
TICK, M0, MN = "✓", "$#,##0", "$#,##0;-$#,##0"
TYPES = ["Vegetable", "Herb", "Flower", "Fruit"]
TCOL = ["CFE6C3", "A9D9C2", "F7C6D9", "F9D29D", "E3E0D8"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
pl = lambda c: f"{PL}!${c}${F0}:${c}${PZ}"
ga = lambda c: f"{GA}!${c}${F0}:${c}${GZ}"
cr = lambda c: f"{CR}!${c}${F0}:${c}${JZ}"
ha = lambda c: f"{HA}!${c}${F0}:${c}${HZ}"
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
has = lambda x: f'TRIM({x}&"")<>""'
PLANTS = f"{PL}!$B${F0}:$B${PZ}"


def default_data():
    X = TICK
    P = [("Tomato", "Vegetable", 6, 2, 75, 10, 24, 3.5, "Have"), ("Bell pepper", "Vegetable", 8, 2, 75, 10, 18, 3, "Have"), ("Cucumber", "Vegetable", None, 2, 55, 6, 12, 1.8, "Have"), ("Zucchini", "Vegetable", None, 2, 50, 8, 24, 1.9, "Have"), ("Green beans", "Vegetable", None, 1, 55, 4, 4, 2.8, "Have"), ("Peas", "Vegetable", None, -5, 60, 3, 3, 4, "Have"), ("Lettuce", "Vegetable", 4, -3, 50, 3, 8, 3.2, "Have"), ("Spinach", "Vegetable", None, -5, 45, 3, 4, 4.5, "Have"), ("Kale", "Vegetable", 6, -3, 55, 10, 16, 3.5, "Have"), ("Carrots", "Vegetable", None, -3, 70, 4, 3, 1.3, "Have"),
         ("Radish", "Vegetable", None, -4, 28, 2, 2, 2.5, "Have"), ("Beets", "Vegetable", None, -3, 55, 3, 4, 2, "Need"), ("Broccoli", "Vegetable", 6, -2, 60, 3, 18, 2.6, "Need"), ("Onion sets", "Vegetable", None, -4, 100, 3, 4, 1.2, "Have"), ("Potatoes", "Vegetable", None, -3, 90, 3, 12, 1.1, "Have"), ("Sweet corn", "Vegetable", None, 2, 75, 2, 12, 1.5, "Need"), ("Pumpkin", "Vegetable", None, 3, 100, 3, 36, .9, "Have"), ("Basil", "Herb", 5, 2, 50, 12, 12, 12, "Have"), ("Parsley", "Herb", 8, -1, 70, 14, 8, 10, "Have"), ("Cilantro", "Herb", None, -1, 50, 3, 6, 8, "Have"), ("Dill", "Herb", None, 0, 45, 4, 12, 10, "Need"),
         ("Marigold", "Flower", 6, 1, 50, 14, 10, None, "Have"), ("Zinnia", "Flower", None, 1, 60, 12, 10, None, "Have"), ("Sunflower", "Flower", None, 1, 80, 3, 18, None, "Have"), ("Nasturtium", "Flower", None, 1, 55, 12, 12, None, "Need"), ("Melon", "Fruit", 4, 2, 80, 4, 24, 1.2, "Need")]
    d = lambda m, a: (2027, m, a)
    G = [("Peas", "Long bed", 60, d(3, 18), X), ("Spinach", "Long bed", 40, d(3, 18), X), ("Radish", "Herb box", 40, d(3, 25), X), ("Lettuce", "Long bed", 12, d(4, 1), None), ("Kale", "Long bed", 4, d(4, 1), None), ("Carrots", "Herb box", 48, d(4, 3), None), ("Potatoes", "Back bed", 10, d(4, 2), None), ("Onion sets", "Herb box", 40, d(3, 28), None), ("Tomato", "Sunny bed", 4, d(5, 5), None), ("Bell pepper", "Sunny bed", 4, d(5, 7), None), ("Basil", "Sunny bed", 4, d(5, 7), None), ("Marigold", "Sunny bed", 4, d(4, 28), None), ("Cucumber", "Back bed", 6, d(5, 6), None), ("Zucchini", "Back bed", 2, d(5, 6), None), ("Green beans", "Long bed", 30, d(5, 1), None), ("Zinnia", "Flower border", 12, d(5, 1), None), ("Sunflower", "Flower border", 5, d(5, 2), None), ("Pumpkin", "Back bed", 1, None, None), ("Green beans", "Long bed", 30, None, None)]
    B = [("Sunny bed", 8, 4), ("Long bed", 10, 4), ("Back bed", 10, 6), ("Herb box", 4, 3), ("Flower border", 12, 2)]
    J = [("Water the beds", 2, d(6, 14)), ("Water the pots", 1, d(6, 14)), ("Pull weeds", 7, d(6, 9)), ("Feed the tomatoes", 14, d(6, 4)), ("Check for bugs", 4, d(6, 9)), ("Tie up tomatoes", 7, d(6, 10)), ("Turn the compost", 14, d(6, 6)), ("Pick herbs so they branch", 7, d(6, 12)), ("Top up mulch", 45, d(5, 12))]
    M = [("January", "Look back at last year and make a plan", X), ("January", "Order seeds", X), ("February", "Start slow seeds indoors", X), ("February", "Clean pots and sharpen tools", X), ("March", "Test your soil", X), ("March", "Plant peas and spinach", X), ("April", "Add compost to the beds", X), ("April", "Get used to outside: move seedlings out a little each day", X), ("May", "Plant tomatoes and peppers after the last frost", X), ("May", "Put in stakes and cages", X), ("June", "Mulch to keep the soil damp", X), ("June", "Sow a second round of beans", None), ("June", "Thin carrots and beets", None), ("July", "Water deeply in the morning", None), ("July", "Pick often so plants keep going", None), ("August", "Sow fall lettuce, spinach and radish", None), ("August", "Order garlic to plant in fall", None), ("September", "Save seeds from your best plants", None), ("September", "Cover plants on cold nights", None), ("October", "Plant garlic", None), ("October", "Pick everything tender before the first frost", None), ("November", "Clear the beds and add leaves", None), ("November", "Drain and store the hoses", None), ("December", "Write down what worked", None)]
    H = [(d(4, 26), "Radish", 1.2), (d(5, 3), "Spinach", .8), (d(5, 4), "Radish", 1.6), (d(5, 10), "Spinach", 1.1), (d(5, 17), "Peas", 1.4), (d(5, 18), "Spinach", .9), (d(5, 22), "Peas", 2.1), (d(5, 23), "Lettuce", 1), (d(5, 27), "Kale", .9), (d(5, 30), "Peas", 1.8), (d(5, 31), "Lettuce", 1.3), (d(6, 3), "Kale", 1.2), (d(6, 6), "Lettuce", 1.5), (d(6, 8), "Peas", .9), (d(6, 10), "Kale", 1.4), (d(6, 12), "Basil", .3), (d(6, 13), "Carrots", 2.2), (d(6, 14), "Lettuce", .8)]
    E = [(d(1, 23), "Seed order", "Seeds and plants", 46.5), (d(2, 6), "Seed trays and mix", "Soil and compost", 28.9), (d(3, 6), "Soil test", "Soil and compost", 18), (d(4, 3), "Compost, 10 bags", "Soil and compost", 59.9), (d(4, 10), "Hose nozzle", "Tools", 14.5), (d(4, 24), "Tomato cages", "Beds and supports", 36), (d(5, 5), "Pepper and basil plants", "Seeds and plants", 21.75), (d(5, 8), "Straw mulch", "Soil and compost", 16), (d(5, 29), "Tomato food", "Plant food", 12.4), (d(6, 5), "Drip line", "Water", 32)]
    cats = [("Seeds and plants", 90), ("Soil and compost", 130), ("Beds and supports", 60), ("Tools", 40), ("Water", 50), ("Plant food", 25), ("Pest control", 20), ("Other", 25)]
    mp = [[None] * MC for _ in range(MR)]
    def box(r0, c0, h, w, f):
        for i in range(h):
            for j in range(w):
                mp[r0 + i][c0 + j] = f(i, j)
    box(0, 0, 4, 8, lambda i, j: "Marigold" if j in (0, 7) and i in (0, 3) else ("Tomato" if i < 2 else "Bell pepper" if j < 5 else "Basil"))
    box(0, 10, 4, 10, lambda i, j: "Green beans" if j < 4 else "Lettuce" if j < 7 else "Kale")
    box(6, 0, 6, 10, lambda i, j: "Potatoes" if i < 2 else "Cucumber" if i < 4 and j < 6 else "Zucchini" if j < 6 else "Pumpkin")
    box(6, 13, 3, 4, lambda i, j: ["Carrots", "Onion sets", "Radish"][i])
    box(14, 0, 2, 12, lambda i, j: "Sunflower" if i and j % 2 == 0 else "Zinnia")
    for r in (4, 5, 12, 13):
        mp[r] = ["Path"] * MC
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Robin", "today": (2027, 6, 15), "garden": "Backyard garden", "lf": (2027, 4, 20), "ff": (2027, 10, 20), "unit": "lb", "plants": pad(P, NP, 9), "garden_rows": pad(G, NG, 5), "beds": pad(B, NBD, 3), "jobs": pad(J, NJ, 3), "months": pad(M, NM, 3), "map": mp, "harv": pad([(a, b, c, None) for a, b, c in H], NH, 4), "exp": pad(E, NE, 4), "cats": pad(cats, NC, 2)}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your last spring frost and first fall frost. Every date is worked out from these.", "2. Plant List: 26 plants to start with. Check the seed packet and change anything you like.", "3. My Garden: pick what you're growing, which bed it's in and how many.", "4. Planting Calendar: see when to start seeds, plant and pick, all year.", "5. Garden Map: draw your beds. One square is one square foot.", "6. Care: jobs that repeat, plus a job list for every month.", "7. Harvest and Budget: log what you pick and spend, and see what your garden is worth."]
    tips = [("Frost dates", "Look yours up by ZIP code. They're averages, so watch the forecast too."), ("Weeks outside", "On Plant List, 2 means two weeks after the last frost. -3 means three weeks before it."), ("Planted it?", "Type the date on My Garden and the harvest date updates itself."), ("Planting times", "The times in the example are a general guide. Your seed packet and weather come first."), ("Warm areas", "No frost where you live? Use the dates your main growing season starts and ends."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: done, or ready to pick."), (SUN_L, "Yellow: do it today, or soon."), (WARN, "Red: late, too full, or something to check.")]
    return C.start_tab(START, "GARDEN PLANNER", "Know what to plant, when to plant it, and what it's worth.", steps, tips, colors, "Thank you for your purchase! Happy growing.", FOR, TOM, TOM_L, TOM)


def set_tab(data):
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."), ("Garden name", "garden", None, "Shown on the Dashboard."), ("Last spring frost", "lf", DATE_FMT, "This year's date for your area."), ("First fall frost", "ff", DATE_FMT, "This year's date for your area."), ("Weigh harvests in", "unit", None, "lb or kg. Use the same one for store prices.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    put(f, 12, "BCD", ["My season", "", ""])
    vals = [f"=IF({okd('C6')},INT(C6),TODAY())", '=TRIM(C5&"")', f"=IF({okd('C8')},INT(C8),0)", f"=IF({okd('C9')},INT(C9),0)", "=YEAR(R4)", f'=IF(LEFT({key("C10")},1)="k","kg","lb")', "=IF(R6=0,R8,YEAR(R6))"]
    f += [cell(f"R{4 + i}", v, DATE_FMT if i == 0 else "0") for i, v in enumerate(vals)]
    f += [cell("B13", "Frost-free days"), cell("C13", '=IF(OR(R6=0,R7=0,R7<R6),"",R7-R6)', "0"), cell("D13", '=IF(C13="","Add both frost dates.","Plants that need more days than this should start indoors.")'), cell("B14", "Days to the first fall frost"), cell("C14", '=IF(R7=0,"",IF(R7<R4,"Past",R7-R4))', "0")]
    put(f, 14, "D", ["Tender plants need to be picked or covered by then."])
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": 17, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 32, "C": 24, "D": 62, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_date("C8"), bad_date("C9"), cf("C8:C9", 'C8=""', WARN), cf("C9", "AND($R$6>0,$R$7>0,$R$7<$R$6)", WARN)], "validations": [{"range": "C10", "type": "list", "values": ["lb", "kg"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": SUN_L}, {"range": "B12:D12", "color": FOR}, {"range": "C13:C14", "color": CALC}], "borders": [{"range": "B4:D10", "color": BORDER}, {"range": "B12:D14", "color": BORDER, "inner_vertical": False}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B10", 10), bold("C5:C10", 11, TOM, "center"), note("D5:D10", 9), bold("B12", 10, WHITE, "left"), bold("B13:B14", 10), bold("C13:C14", 12, None, "center"), note("D13:D14", 9)]}


def pl_tab(data):
    f = [cell("B3", "Weeks count from your last spring frost. The dates on the right fill in for you.")]
    put(f, 5, "BCDEFGHIJKLMNO", ["Plant", "Type", "Start indoors, weeks before", "Plant outside, weeks after", "Days to harvest", "Pick for, weeks", "Space (inches)", '="Store price per "&' + V["UNIT"], "Seeds", "Start indoors", "Plant outside", "First harvest", "Last day to plant", "Fits my season"])
    LF, FF = V["LF"], V["FF"]
    for k in range(NP):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["plants"][k])
        ok = f'OR(T{r}="",{LF}=0'
        f += [cell(f"T{r}", f"={key(f'B{r}')}"), cell(f"U{r}", f'=IF(T{r}="",0,IFERROR(MATCH({key(f"C{r}")},{{"vegetable","herb","flower","fruit"}},0),5))', "0"),
              cell(f"L{r}", f'=IF({ok},NOT(ISNUMBER(E{r}))),"",{LF}+ROUND(7*E{r},0))', DATE_FMT), cell(f"K{r}", f'=IF({ok},N(D{r})<=0),"",{LF}-ROUND(7*D{r},0))', DATE_FMT), cell(f"M{r}", f'=IF(OR(L{r}="",N(F{r})<=0),"",L{r}+INT(F{r}))', DATE_FMT),
              cell(f"N{r}", f'=IF(OR(T{r}="",{FF}=0,N(F{r})<=0),"",{FF}-INT(F{r}))', DATE_FMT), cell(f"O{r}", f'=IF(OR(L{r}="",N{r}=""),"",IF(L{r}<=N{r}-14,"Yes",IF(L{r}<=N{r},"Just","Too long")))'),
              cell(f"V{r}", f'=IF(T{r}="",0,ROUND(SUMIFS({ha("U")},{ha("T")},{esc(f"T{r}")}),2))', "0"), cell(f"W{r}", f'=IF(T{r}="",0,ROUND(SUMIFS({ha("V")},{ha("T")},{esc(f"T{r}")}),2))', "0"), cell(f"X{r}", f'=IF(V{r}>0,W{r}+V{r}/1000000+(100-{k + 1})/1000000000,"")', "0")]
    s = f"O{F0}:O{PZ}"
    hid = list("TUVWX")
    dup = f'AND($T{F0}<>"",SUMPRODUCT(($T${F0}:$T${PZ}=$T{F0})*1)>1)'
    return {"name": PL_T, "columns": [], "hide_gridlines": True, "tab_color": TOM, "grid_rows": PZ + 1, "grid_cols": 24, "freeze": f"C{F0}", "column_widths": dict({"A": 2.5, "B": 20, "C": 13, "D": 14, "E": 14, "F": 11, "G": 11, "H": 10, "I": 12, "J": 9, "K": 14, "L": 14, "M": 14, "N": 15, "O": 12, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:O2", "PLANT LIST")], "formulas": f, "row_heights": {"5": 44},
            "conditional_formats": [cf(f"B{F0}:B{PZ}", dup, WARN)] + [cf(f"C{F0}:C{PZ}", f"$U{F0}={i + 1}", TCOL[i]) for i in range(5)] + [bad_input(f"D{F0}:D{PZ}"), cf(f"E{F0}:E{PZ}", f'AND($E{F0}<>"",NOT(ISNUMBER($E{F0})))', WARN), bad_input(f"F{F0}:I{PZ}"), eq(f"J{F0}:J{PZ}", "Need", SUN_L), eq(s, "Yes", GOOD), eq(s, "Just", SUN_L), eq(s, "Too long", WARN)],
            "fills": [{"range": "B5:J5", "color": FOR}, {"range": "K5:O5", "color": TOM}, {"range": f"K{F0}:O{PZ}", "color": CALC}], "borders": [{"range": f"B5:O{PZ}", "color": BORDER}], "validations": [{"range": f"C{F0}:C{PZ}", "type": "list", "values": TYPES, "strict": False}, {"range": f"J{F0}:J{PZ}", "type": "list", "values": ["Have", "Need"], "strict": False}], "number_formats": [{"range": f"I{F0}:I{PZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:O5"), bold(f"B{F0}:B{PZ}", 10), {"range": f"C{F0}:N{PZ}", "align": "center"}, bold(s, 10, None, "center")]}


def ga_tab(data):
    f = [cell("B3", "One row for each planting. Type the date once it's in the ground, and tick Done when it's finished.")]
    put(f, 5, "BCDEFGHIJ", ["Plant", "Bed", "How many", "Date planted", "Done", "Plant outside", "First harvest", "Space (sq ft)", "Status"])
    TD = V["TD"]
    wh = lambda a, d: f'"{a} "&IF({d}={TD},"today",IF({d}={TD}+1,"tomorrow","in "&({d}-{TD})&" days"))'
    for k in range(NG):
        r = F0 + k
        put(f, r, "BCDEF", data["garden_rows"][k])
        g = lambda c: f"INDEX({pl(c)},S{r})"
        f += [cell(f"T{r}", f"={key(f'B{r}')}"), cell(f"S{r}", f'=IF(T{r}="",0,IFERROR(MATCH({esc(f"T{r}")},{pl("T")},0),0))', "0"), cell(f"U{r}", f"=IF({okd(f'E{r}')},INT(E{r}),0)", "0"), cell(f"G{r}", f'=IF(S{r}=0,"",{g("L")})', DATE_FMT),
              cell(f"H{r}", f'=IF(S{r}=0,"",IF(U{r}>0,IF(N({g("F")})>0,U{r}+INT({g("F")}),""),{g("M")}))', DATE_FMT), cell(f"I{r}", f'=IF(S{r}=0,"",ROUND(MAX(0,N(D{r}))*(MAX(0,N({g("H")}))/12)^2,1))', "0.0"),
              # V: 0 none, 1 done, 2 ready, 3 growing, 4 plant now, 5 too late, 6 seeds soon, 7 plant soon, 8 needs dates, 9 not on list
              cell(f"V{r}", f'=IF(T{r}="",0,IF({tick(f"F{r}")},1,IF(S{r}=0,9,IF(AND(U{r}>0,U{r}<={TD}),IF(AND(H{r}<>"",N(H{r})<={TD}),2,3),IF(G{r}="",8,IF(AND(N({g("K")})>0,N({g("K")})>={TD}),6,IF(G{r}>{TD},7,IF(AND({g("N")}<>"",N({g("N")})<{TD}),5,4))))))))', "0"),
              cell(f"W{r}", f'=IF(V{r}=2,H{r},IF(V{r}=3,N(H{r}),IF(V{r}=4,{TD},IF(V{r}=6,{g("K")},IF(V{r}=7,G{r},0)))))', "0"), cell(f"X{r}", f'=IF(W{r}=0,"",MAX(W{r},{TD})*1000+{k + 1})', "0"),
              cell(f"J{r}", f'=IF(V{r}=0,"",CHOOSE(V{r},"Done","Ready to pick",IF(H{r}="","Growing",{wh("Pick", f"H{r}")}),"Plant now","Too late this year",{wh("Start seeds", f"W{r}")},{wh("Plant", f"G{r}")},"Add dates","Not on Plant List"))')]
    put(f, 5, "LMNOPQ", ["Bed", "Length (ft)", "Width (ft)", "Square feet", "Used", "How full"])
    for k in range(NBD):
        r = F0 + k
        put(f, r, "LMN", data["beds"][k])
        f += [cell(f"O{r}", f'=IF(OR({key(f"L{r}")}="",N(M{r})<=0,N(N{r})<=0),"",ROUND(M{r}*N{r},1))', "0.0"), cell(f"P{r}", f'=IF({key(f"L{r}")}="","",ROUND(SUMPRODUCT((LOWER(TRIM($C${F0}:$C${GZ}&""))={key(f"L{r}")})*($V${F0}:$V${GZ}>1),$I${F0}:$I${GZ}),1))', "0.0"), cell(f"Q{r}", f'=IF(OR(O{r}="",P{r}=""),"",{bar10(f"P{r}/O{r}")}&" "&TEXT(P{r}/O{r},"0%"))')]
    z = BDZ + 1
    f += [cell(f"L{z}", "All beds"), cell(f"O{z}", f"=ROUND(SUM(O{F0}:O{BDZ}),1)", "0.0"), cell(f"P{z}", f"=ROUND(SUM(P{F0}:P{BDZ}),1)", "0.0"), cell(f"Q{z}", f'=IF(O{z}=0,"",{bar10(f"P{z}/O{z}")}&" "&TEXT(P{z}/O{z},"0%"))')]
    f.append(cell(f"L{z + 1}", "Finished plantings don't take up space."))
    hid = list("STUVWX")
    return {"name": GA_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": GZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 20, "C": 17, "D": 10, "E": 14, "F": 8, "G": 14, "H": 14, "I": 11, "J": 21, "K": 3, "L": 20, "M": 10, "N": 10, "O": 11, "P": 9, "Q": 21, "R": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:J2", "MY GARDEN"), sub("L2:Q2", "MY BEDS", "center", SUN), sub(f"L{z + 3}:Q{z + 3}", "SPACE IN EACH BED", "left", FOR_L)], "formulas": f,
            "conditional_formats": [cf(f"J{F0}:J{GZ}", f"$V{F0}=2", GOOD), cf(f"J{F0}:J{GZ}", f"$V{F0}=4", SUN_L), cf(f"J{F0}:J{GZ}", f"OR($V{F0}=5,$V{F0}>=8)", WARN), cf(f"B{F0}:J{GZ}", f"$V{F0}=1", "ECEFE8"), bad_input(f"D{F0}:D{GZ}"), bad_date(f"E{F0}:E{GZ}"), cf(f"C{F0}:C{GZ}", f'AND($C{F0}<>"",SUMPRODUCT((LOWER(TRIM($L${F0}:$L${BDZ}&""))=LOWER(TRIM($C{F0}&"")))*1)=0)', WARN), bad_input(f"M{F0}:N{BDZ}"), cf(f"P{F0}:P{BDZ}", f'AND($O{F0}<>"",N($P{F0})>N($O{F0}))', WARN)],
            "fills": [{"range": "B5:J5", "color": FOR}, {"range": f"G{F0}:J{GZ}", "color": CALC}, {"range": "L5:Q5", "color": TOM}, {"range": f"O{F0}:Q{BDZ}", "color": CALC}, {"range": f"L{z}:Q{z}", "color": SUN_L}], "borders": [{"range": f"B5:J{GZ}", "color": BORDER}, {"range": f"L5:Q{z}", "color": BORDER}],
            "validations": [{"range": f"B{F0}:B{GZ}", "type": "list_range", "source": PLANTS, "strict": False}, {"range": f"C{F0}:C{GZ}", "type": "list_range", "source": f"{GA}!$L${F0}:$L${BDZ}", "strict": False}, {"range": f"F{F0}:F{GZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"E{F0}:E{GZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:J5"), head("L5:Q5"), bold(f"B{F0}:B{GZ}", 10), {"range": f"C{F0}:E{GZ}", "align": "center"}, bold(f"F{F0}:F{GZ}", 12, FOR, "center"), {"range": f"G{F0}:I{GZ}", "align": "center"}, bold(f"J{F0}:J{GZ}", 10, None, "center"), bold(f"L{F0}:L{z}", 10), {"range": f"M{F0}:P{z}", "align": "center"}, bold(f"Q{F0}:Q{z}", 9, FOR), note(f"L{z + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"L{z + 4}", "data": f"{GA_T}!O5:P{BDZ}", "categories": f"{GA_T}!L{F0}:L{BDZ}", "width": 15, "height": 7.5, "colors": [SUN, FOR]}]}


def ca_tab(data):
    dc = [col(3 + i) for i in range(24)]
    f = [cell("B3", f'="Growing year "&{V["GY"]}&".  S = start seeds indoors, P = plant outside, G = growing, H = harvest"'), cell("B5", "Plant"), cell("AC4", f"={V['TD']}", "0")]
    for i, c in enumerate(dc):
        m, h = i // 2, i % 2
        f += [cell(f"{c}5", MON[m] if not h else ""), cell(f"{c}4", f"=DATE({V['GY']},{m + 1},{16 if h else 1})", "0")]
    f.append(cell("AA4", f"=DATE({V['GY']}+1,1,1)", "0"))
    for k in range(NP):
        r = F0 + k
        g = lambda c: f"{PL}!{c}{r}"
        f += [cell(f"B{r}", f'=TRIM({PL}!B{r}&"")'), cell(f"AC{r}", f"=N({g('K')})", "0"), cell(f"AD{r}", f"=N({g('L')})", "0"), cell(f"AE{r}", f"=N({g('M')})", "0"), cell(f"AF{r}", f"=IF(AE{r}=0,0,AE{r}+MAX(1,ROUND(7*N({g('G')}),0))-1)", "0")]
        for i, c in enumerate(dc):
            n = col(4 + i) if i < 23 else "AA"
            a, b = f"{c}$4", f"{n}$4"
            f.append(cell(f"{c}{r}", f'=IF($AD{r}=0,"",IF(AND($AD{r}>={a},$AD{r}<{b}),"P",IF(AND($AE{r}>0,$AE{r}<{b},$AF{r}>={a}),"H",IF(AND($AD{r}<{a},$AE{r}>={b}),"G",IF(AND($AC{r}>0,$AC{r}<{b},$AD{r}>={b}),"S","")))))'))
    g = f"C{F0}:Z{PZ}"
    hid = ["AA", "AC", "AD", "AE", "AF"]
    return {"name": CA_T, "columns": [], "hide_gridlines": True, "tab_color": SUN, "grid_rows": PZ + 1, "grid_cols": 32, "freeze": f"C{F0}", "column_widths": dict({"A": 2.5, "B": 20, "AB": 2.5}, **{c: 5 for c in dc}, **{c: 3 for c in hid}), "hidden_columns": hid, "hidden_rows": [4], "section_bars": [title("B2:Z2", "PLANTING CALENDAR")], "formulas": f,
            "conditional_formats": [cf("C5:Z5", "AND($AC$4>=C$4,$AC$4<D$4)", TOM), cf(g, f'C{F0}="S"', SKY), cf(g, f'C{F0}="P"', "6FA37A"), cf(g, f'C{F0}="G"', FOR_L), cf(g, f'C{F0}="H"', SUN)], "fills": [{"range": "B5:Z5", "color": FOR}, {"range": f"B{F0}:B{PZ}", "color": CALC}], "borders": [{"range": f"B5:Z{PZ}", "color": BORDER}],
            "text_styles": [note("B3", 11), head("B5:Z5"), bold(f"B{F0}:B{PZ}", 10), {"range": g, "align": "center", "size": 9, "bold": True}]}


def mp_tab(data):
    f = [cell("B3", "Pick a plant for each square, or type Path or anything else. One square is one square foot.")]
    c0 = 2
    for j in range(MC):
        f.append(cell(f"{col(c0 + j)}4", j + 1))
    for i in range(MR):
        r = 5 + i
        for j in range(MC):
            a, h = f"{col(c0 + j)}{r}", f"{col(28 + j)}{r}"
            if data["map"][i][j] is not None:
                f.append(cell(a, data["map"][i][j]))
            f.append(cell(h, f'=IF({key(a)}="",0,IFERROR(INDEX({pl("U")},MATCH({esc(key(a))},{pl("T")},0)),5))', "0"))
    last, h1, h2 = col(c0 + MC - 1), col(28), col(28 + MC - 1)
    z = 5 + MR - 1
    H = f"${h1}$5:${h2}${z}"
    put(f, 4, ["W", "X"], ["What's planted", "Squares"])
    for i, n in enumerate(["Vegetables", "Herbs", "Flowers", "Fruit", "Paths and other"]):
        f += [cell(f"W{5 + i}", n), cell(f"X{5 + i}", f"=COUNTIF({H},{i + 1})", "0")]
    f += [cell("W10", "Empty"), cell("X10", f"=COUNTIF({H},0)", "0")]
    g = f"B5:{last}{z}"
    hid = [col(28 + j) for j in range(MC)]
    return {"name": MP_T, "columns": [], "hide_gridlines": True, "tab_color": TOM, "grid_rows": z + 2, "grid_cols": 28 + MC, "column_widths": dict({"A": 2.5, "V": 3, "W": 20, "X": 11, "Y": 2.5}, **{col(c0 + j): 9.5 for j in range(MC)}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title(f"B2:{last}2", "GARDEN MAP"), sub("W2:X2", "KEY", "center", SUN)], "formulas": f, "row_heights": {str(r): 30 for r in range(5, z + 1)},
            "conditional_formats": [cf(g, f"{h1}5={i + 1}", TCOL[i]) for i in range(5)], "fills": [{"range": f"B4:{last}4", "color": FOR_L}, {"range": "W4:X4", "color": TOM}] + [{"range": f"W{5 + i}:X{5 + i}", "color": c} for i, c in enumerate(TCOL)] + [{"range": "W10:X10", "color": CALC}], "borders": [{"range": f"B4:{last}{z}", "color": BORDER}, {"range": "W4:X10", "color": BORDER}],
            "validations": [{"range": g, "type": "list_range", "source": PLANTS, "strict": False}], "text_styles": [note("B3", 10), note(f"B4:{last}4", 8) | {"align": "center"}, {"range": g, "size": 8, "align": "center", "wrap": True}, head("W4:X4"), bold("W5:W10", 10), {"range": "X5:X10", "align": "center"}]}


def cr_tab(data):
    TD = V["TD"]
    f = [cell("B3", "After you do a job, change the date in Last done. The next date moves by itself.")]
    put(f, 5, "BCDEF", ["Job", "Every (days)", "Last done", "Next", "Status"])
    for k in range(NJ):
        r = F0 + k
        put(f, r, "BCD", data["jobs"][k])
        f += [cell(f"S{r}", f"=IF(AND({has(f'B{r}')},N(C{r})>=1),IF({okd(f'D{r}')},INT(D{r})+INT(C{r}),{TD}),0)", "0"), cell(f"T{r}", f'=IF(S{r}=0,"",S{r}*1000+{k + 1})', "0"), cell(f"E{r}", f'=IF(S{r}=0,"",S{r})', DATE_FMT), cell(f"F{r}", f'=IF({has(f"B{r}")},IF(S{r}=0,"Add days",IF(S{r}<{TD},"Late",IF(S{r}={TD},"Today",IF(S{r}={TD}+1,"Tomorrow","In "&(S{r}-{TD})&" days")))),"")')]
    put(f, 5, "HIJ", ["Month", "Garden job", "Done"])
    for k in range(NM):
        r = F0 + k
        put(f, r, "HIJ", data["months"][k])
    f.append(cell("U4", f'=LOWER(LEFT(TEXT({TD},"mmmm"),3))'))
    s = f"F{F0}:F{JZ}"
    return {"name": CR_T, "columns": [], "hide_gridlines": True, "tab_color": SUN, "grid_rows": MZ + 1, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 34, "C": 12, "D": 15, "E": 15, "F": 14, "G": 3, "H": 14, "I": 52, "J": 9, "K": 2.5, "S": 3, "T": 3, "U": 3}, "hidden_columns": ["S", "T", "U"], "section_bars": [title("B2:F2", "JOBS THAT REPEAT"), sub("H2:J2", "MONTH BY MONTH", "center", SUN)], "formulas": f,
            "conditional_formats": [eq(s, "Late", WARN), eq(s, "Today", SUN_L), eq(s, "Tomorrow", SUN_L), eq(s, "Add days", WARN), bad_input(f"C{F0}:C{JZ}"), bad_date(f"D{F0}:D{JZ}"), cf(f"H{F0}:J{MZ}", f'AND($I{F0}<>"",$J{F0}<>"",$J{F0}<>FALSE)', GOOD), cf(f"H{F0}:J{MZ}", f'AND($H{F0}<>"",LOWER(LEFT(TRIM($H{F0}),3))=$U$4)', SUN_L)],
            "fills": [{"range": "B5:F5", "color": FOR}, {"range": f"E{F0}:F{JZ}", "color": CALC}, {"range": "H5:J5", "color": TOM}], "borders": [{"range": f"B5:F{JZ}", "color": BORDER}, {"range": f"H5:J{MZ}", "color": BORDER}], "validations": [{"range": f"H{F0}:H{MZ}", "type": "list", "values": MONTHS, "strict": False}, {"range": f"J{F0}:J{MZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"D{F0}:D{JZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:F5"), head("H5:J5"), bold(f"B{F0}:B{JZ}", 10), {"range": f"C{F0}:E{JZ}", "align": "center"}, bold(s, 10, None, "center"), bold(f"H{F0}:H{MZ}", 10, TOM, "center"), bold(f"J{F0}:J{MZ}", 12, FOR, "center")]}


def ha_tab(data):
    U = V["UNIT"]
    f = [cell("B3", "Weigh what you pick. The price comes from Plant List unless you type your own.")]
    put(f, 5, "BCDEF", ["Date", "Plant", f'="Weight ("&{U}&")"', f'="Price per "&{U}', "Worth"])
    for k in range(NH):
        r = F0 + k
        put(f, r, "BCDE", data["harv"][k])
        f += [cell(f"T{r}", f"={key(f'C{r}')}"), cell(f"S{r}", f'=IF(AND({okd(f"B{r}")},T{r}<>"",N(D{r})>0),INT(B{r}),0)', "0"), cell(f"U{r}", f"=IF(S{r}=0,0,IF(YEAR(S{r})={V['YR']},D{r},0))", "0"), cell(f"F{r}", f'=IF(S{r}=0,"",ROUND(D{r}*IF(ISNUMBER(E{r}),MAX(0,E{r}),MAX(0,N(IFERROR(INDEX({pl("I")},MATCH({esc(f"T{r}")},{pl("T")},0)),0)))),2))', MONEY), cell(f"V{r}", f"=IF(U{r}=0,0,F{r})", "0")]
    put(f, 5, "HIJ", ["Month", f'="Picked ("&{U}&")"', "Worth"])
    for m in range(12):
        r = F0 + m
        b = lambda c: f'SUMIFS({c}${F0}:{c}${HZ},$S${F0}:$S${HZ},">="&DATE({V["YR"]},{m + 1},1),$S${F0}:$S${HZ},"<"&DATE({V["YR"]},{m + 2},1))'
        f += [cell(f"H{r}", MON[m]), cell(f"I{r}", f"=ROUND({b('$D')},2)", "0.0"), cell(f"J{r}", f"=ROUND({b('$F')},2)", M0)]
    f += [cell("H18", "This year"), cell("I18", "=ROUND(SUM(I6:I17),2)", "0.0"), cell("J18", "=ROUND(SUM(J6:J17),2)", M0)]
    put(f, 21, "HIJ", ["Plant", f'="Picked ("&{U}&")"', "Worth"])
    for k in range(10):
        r = 22 + k
        f += [cell(f"W{r}", f"=IF(COUNT({pl('X')})<{k + 1},0,MATCH(LARGE({pl('X')},{k + 1}),{pl('X')},0))", "0")]
        for c, s, fm in (("H", "B", None), ("I", "V", "0.0"), ("J", "W", M0)):
            f.append(cell(f"{c}{r}", f'=IF($W{r}=0,"",INDEX({pl(s)},$W{r}))', fm))
    hid = list("STUVW")
    return {"name": HA_T, "columns": [], "hide_gridlines": True, "tab_color": TOM, "grid_rows": HZ + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 22, "D": 13, "E": 13, "F": 12, "G": 3, "H": 20, "I": 14, "J": 13, "K": 2.5, "L": 18, "M": 18, "N": 18, "O": 18}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:F2", "HARVEST LOG"), sub("H2:J2", "MONTH BY MONTH", "center", SUN), sub("H20:J20", "MY TOP 10 PLANTS THIS YEAR", "left", FOR_L), sub("L5:O5", "WORTH EACH MONTH", "left", FOR_L), sub("L20:O20", "WORTH BY PLANT", "left", FOR_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{HZ}"), bad_input(f"D{F0}:E{HZ}"), cf(f"C{F0}:C{HZ}", f'AND($T{F0}<>"",$S{F0}>0,N($F{F0})=0)', SUN_L)], "fills": [{"range": "B5:F5", "color": FOR}, {"range": f"F{F0}:F{HZ}", "color": CALC}, {"range": "H5:J5", "color": TOM}, {"range": "H6:J17", "color": CALC}, {"range": "H18:J18", "color": SUN}, {"range": "H21:J21", "color": FOR}, {"range": "H22:J31", "color": CALC}],
            "borders": [{"range": f"B5:F{HZ}", "color": BORDER}, {"range": "H5:J18", "color": BORDER}, {"range": "H21:J31", "color": BORDER}], "validations": [{"range": f"C{F0}:C{HZ}", "type": "list_range", "source": PLANTS, "strict": False}], "number_formats": [{"range": f"B{F0}:B{HZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{HZ}", "format": MONEY}, {"range": f"D{F0}:D{HZ}", "format": "0.0"}],
            "text_styles": [note("B3", 10), head("B5:F5"), head("H5:J5"), head("H21:J21"), {"range": f"B{F0}:B{HZ}", "align": "center"}, bold(f"C{F0}:C{HZ}", 10), bold(f"D{F0}:D{HZ}", 10, TOM, "center"), {"range": f"E{F0}:F{HZ}", "align": "center"}, bold("H6:H18", 10), {"range": "I6:J17", "align": "center"}, bold("I18:J18", 10, None, "center"), bold("H22:H31", 10), {"range": "I22:J31", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "L6", "data": f"{HA_T}!J5:J17", "categories": f"{HA_T}!H6:H17", "width": 13.5, "height": 6.8, "colors": [TOM], "legend": False}, {"type": "barh", "anchor": "L21", "data": f"{HA_T}!J21:J31", "categories": f"{HA_T}!H22:H31", "width": 13.5, "height": 6.8, "colors": [FOR], "legend": False}]}


def bu_tab(data):
    f = [cell("B3", f'="Costs from "&{V["YR"]}&" count here."')]
    put(f, 5, "BCDE", ["Date", "What", "Category", "Amount"])
    for k in range(NE):
        r = F0 + k
        put(f, r, "BCDE", data["exp"][k])
        f += [cell(f"S{r}", f"=IF(AND({okd(f'B{r}')},ISNUMBER(E{r})),IF(YEAR(B{r})={V['YR']},1,0),0)", "0"), cell(f"T{r}", f"={key(f'D{r}')}")]
    put(f, 5, "GHIJK", ["Category", "Budget", "Spent", "Left", "Progress"])
    for k in range(NC):
        r = F0 + k
        put(f, r, "GH", data["cats"][k])
        w = lambda x: f'=IF({key(f"G{r}")}="","",{x})'
        f += [cell(f"I{r}", w(f"ROUND(SUMIFS($E${F0}:$E${EZ},$S${F0}:$S${EZ},1,$T${F0}:$T${EZ},{esc(key(f'G{r}'))}),2)"), M0), cell(f"J{r}", w(f"ROUND(MAX(0,N(H{r}))-I{r},2)"), MN), cell(f"K{r}", w(f'IF(N(H{r})<=0,"",{bar10(f"I{r}/H{r}")})'))]
    z = CZ + 1
    f += [cell(f"G{z}", "All costs"), cell(f"H{z}", f'=ROUND(SUMIF(H{F0}:H{CZ},">0"),2)', M0), cell(f"I{z}", f"=ROUND(SUMIFS(E{F0}:E{EZ},S{F0}:S{EZ},1),2)", M0), cell(f"J{z}", f"=ROUND(H{z}-I{z},2)", MN), cell(f"K{z}", f'=IF(H{z}=0,"",{bar10(f"I{z}/H{z}")})')]
    a = z + 2
    f += [cell(f"G{a}", "Is it worth it?"), cell(f"G{a + 1}", "Harvest worth"), cell(f"H{a + 1}", f"={HA}!J18", M0), cell(f"G{a + 2}", "Garden costs"), cell(f"H{a + 2}", f"=I{z}", M0), cell(f"G{a + 3}", "Difference"), cell(f"H{a + 3}", f"=ROUND(H{a + 1}-H{a + 2},2)", MN),
          cell(f"G{a + 4}", f'=IF(H{a + 1}+H{a + 2}=0,"Log a harvest or a cost to begin.",IF(H{a + 3}>=0,"Your garden has paid for itself this year!","Pick "&TEXT(-H{a + 3},"$#,##0")&" more to cover this year\'s costs."))')]
    return {"name": BU_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": EZ + 1, "grid_cols": 20, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 15, "C": 30, "D": 22, "E": 13, "F": 3, "G": 24, "H": 12, "I": 12, "J": 12, "K": 18, "L": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:K2", "GARDEN BUDGET"), sub(f"G{a + 6}:K{a + 6}", "BUDGET AND SPENT", "left", FOR_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{EZ}"), cf(f"E{F0}:E{EZ}", f'OR(AND($E{F0}<>"",NOT(ISNUMBER($E{F0}))),AND($E{F0}="",$C{F0}<>""))', WARN), cf(f"D{F0}:D{EZ}", f'AND(ISNUMBER($E{F0}),SUMPRODUCT((LOWER(TRIM($G${F0}:$G${CZ}&""))=$T{F0})*($G${F0}:$G${CZ}<>""))=0)', WARN), bad_input(f"H{F0}:H{CZ}"), cf(f"J{F0}:J{z}", f"N($J{F0})<0", WARN), cf(f"H{a + 3}", f"N($H${a + 3})>0", GOOD)],
            "fills": [{"range": "B5:E5", "color": FOR}, {"range": "G5:K5", "color": TOM}, {"range": f"I{F0}:K{CZ}", "color": CALC}, {"range": f"G{z}:K{z}", "color": SUN}, {"range": f"G{a}:H{a}", "color": FOR}, {"range": f"G{a + 1}:H{a + 2}", "color": CALC}, {"range": f"G{a + 3}:H{a + 3}", "color": SUN_L}], "borders": [{"range": f"B5:E{EZ}", "color": BORDER}, {"range": f"G5:K{z}", "color": BORDER}, {"range": f"G{a}:H{a + 3}", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": f"D{F0}:D{EZ}", "type": "list_range", "source": f"{BU}!$G${F0}:$G${CZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{EZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{EZ}", "format": MONEY}, {"range": f"H{F0}:H{CZ}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:E5"), head("G5:K5"), {"range": f"B{F0}:B{EZ}", "align": "center"}, bold(f"C{F0}:C{EZ}", 10), {"range": f"D{F0}:D{EZ}", "align": "center"}, bold(f"E{F0}:E{EZ}", 10, TOM, "center"), bold(f"G{F0}:G{z}", 10), {"range": f"H{F0}:J{CZ}", "align": "center"}, bold(f"H{z}:J{z}", 10, None, "center"), bold(f"K{F0}:K{z}", 10, FOR), bold(f"G{a}", 10, WHITE, "left"), bold(f"G{a + 1}:G{a + 3}", 10), bold(f"H{a + 1}:H{a + 3}", 11, None, "center"), bold(f"G{a + 4}", 10, TOM)],
            "charts": [{"type": "bar", "anchor": f"G{a + 7}", "data": f"{BU_T}!H5:I{CZ}", "categories": f"{BU_T}!G{F0}:G{CZ}", "width": 15, "height": 7.5, "colors": [SUN, FOR]}]}


def dash_tab(data):
    TD = V["TD"]
    z = CZ + 1
    f = [cell("B3", f'=IF({V["NAME"]}="","Hello! ","Hello, "&{V["NAME"]}&"! ")&IF({has(f"{SET}!C7")},TRIM({SET}!C7)&", ","")&TEXT({TD},"mmmm d, yyyy")'),
         cell("R4", f"=COUNTIF({ga('V')},2)", "0"), cell("R5", f"=COUNTIF({ga('V')},3)+R4", "0"), cell("R6", f"=COUNTIF({ga('V')},4)", "0"), cell("R7", f'=COUNTIFS({cr("S")},">0",{cr("S")},"<="&{TD})', "0")]
    ks = [kpi("B5", "READY TO PICK", "=R4", "0", TOM), kpi("D5", "PLANTINGS GROWING", "=R5", "0", FOR), kpi("F5", "JOBS TO DO TODAY", "=R7", "0", SUN), kpi("H5", "DAYS TO FALL FROST", f'=IF({SET}!C14="","-",{SET}!C14)', "0", TOM),
          kpi("B9", "PICKED THIS YEAR", f'=TEXT({HA}!I18,"#,##0.0")&" "&{V["UNIT"]}', None, FOR), kpi("D9", "HARVEST WORTH", f"={HA}!J18", M0, SUN), kpi("F9", "SPENT THIS YEAR", f"={BU}!I{z}", M0, TOM), kpi("H9", "BEDS IN USE", f'=IF({GA}!O{BDZ + 1}=0,"-",TEXT({GA}!P{BDZ + 1}/{GA}!O{BDZ + 1},"0%"))', None, FOR)]
    n = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f.append(cell("B13", f'=IF({V["LF"]}*{V["FF"]}=0,"Add your two frost dates on Setup to get your planting dates.",IF(R4>0,{n("R4", "planting is", "plantings are")}&" ready to pick. Enjoy!",IF(R6>0,"Time to plant! "&{n("R6", "row on My Garden is", "rows on My Garden are")}&" waiting.",IF(R7>0,{n("R7", "garden job", "garden jobs")}&" to do today.","All caught up. Go smell the flowers!"))))'))
    put(f, 16, "BCDE", ["Plant", "Bed", "Date", "What to do"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({ga(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({ga('X')})<{k + 1},0,MOD(SMALL({ga('X')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("W")})', "mmm d"), cell(f"E{r}", f'=IF($S{r}=0,"",{i("J")})')]
    put(f, 16, "GHI", ["Job", "Next", "Status"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({cr(c)},$T{r})"
        f += [cell(f"T{r}", f"=IF(COUNT({cr('T')})<{k + 1},0,MOD(SMALL({cr('T')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{i("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{i("S")})', "mmm d"), cell(f"I{r}", f'=IF($T{r}=0,"",{i("F")})')]
    y = 27
    s, e = "I17:I25", "E17:E25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 24, "C": 18, "D": 14, "E": 24, "F": 12, "G": 32, "H": 14, "I": 16, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY GARDEN TODAY"), sub("B15:E15", "WHAT'S NEXT"), sub("G15:I15", "GARDEN JOBS", "left", SUN_L), sub(f"B{y}:E{y}", "HARVEST WORTH EACH MONTH", "left", TOM_L), sub(f"G{y}:I{y}", "BUDGET AND SPENT", "left", SUN_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", 'LEFT($B$13,3)="Add"', WARN), cf("B13:I13", 'OR(LEFT($B$13,4)="Time",ISNUMBER(SEARCH("garden job",$B$13)))', SUN_L), cf("B13:I13", '$B$13<>""', GOOD), eq(e, "Ready to pick", GOOD), eq(e, "Plant now", SUN_L), eq(s, "Late", WARN), eq(s, "Today", SUN_L), eq(s, "Tomorrow", SUN_L)],
            "fills": [{"range": "B16:E16", "color": FOR}, {"range": "G16:I16", "color": TOM}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B16:E25", "color": BORDER}, {"range": "G16:I25", "color": BORDER}],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), bold("B17:B25", 10), {"range": "C17:D25", "align": "center"}, bold(e, 10, None, "center"), bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{HA_T}!J5:J17", "categories": f"{HA_T}!H6:H17", "width": 15.5, "height": 7.6, "colors": [TOM], "legend": False}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{BU_T}!H5:I{CZ}", "categories": f"{BU_T}!G{F0}:G{CZ}", "width": 12, "height": 7.6, "colors": [SUN, FOR]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, pl_tab, ga_tab, ca_tab, mp_tab, cr_tab, ha_tab, bu_tab)]
    return {"filename": "Garden Planner", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": TOM, "section_colors": [FOR, SUN_L, TOM_L], "chart_palette": [FOR, SUN, TOM]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
