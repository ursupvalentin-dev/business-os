"""Sheetsmith spec generator: Custom Cake Pricing & Orders (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

BER, COC, BUT, BER_L, COC_L, BUT_L, WHITE = "8C3557", "5B4037", "F4DFA6", "F5E7ED", "EFE8E4", "FDF7E4", "FFFFFF"
C.configure(INK="33262A", DARK=(BER, COC), MAIN=BER, SUBC=BER_L, BORDER="E6DCDC", CALC="FBF9F8")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, put, head, cf, eq, key, esc, okd, bad_date, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
TABS = START, DASH_T, SET_T, IN_T, RC_T, FL_T, SZ_T, QU_T, OD_T, MO_T = ("Start Here", "Dashboard", "Setup", "Ingredients", "Recipes", "Flavors", "Sizes & Prices", "Cake Quote", "Orders", "Monthly")
SET, IN, RC, FL, SI, QU, OD, MO = (f"'{t}'" for t in TABS[2:])
F0, NU, NR, NF, NO, NZ, NT, NX = 6, 60, 300, 40, 300, 20, 5, 10
UZ, RZ, FZ, OZ = (F0 + n - 1 for n in (NU, NR, NF, NO))
Z0, T0, X0 = 15, 16, 24
ZZ, TZ, XZ = Z0 + NZ - 1, T0 + NT - 1, X0 + NX - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "TODAY", "YR", "PAY", "OVH", "LOSS", "MAR", "END", "DEP", "FEE", "MILE", "CAP"])}
TICK, MN, M2N = "✓", "$#,##0;-$#,##0", "$#,##0.00;-$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z, a=F0: (lambda c: f"{s}!${c}${a}:${c}${z}")
ing, rc, fl, od, sz = rng(IN, UZ), rng(RC, RZ), rng(FL, FZ), rng(OD, OZ), rng(SI, ZZ, Z0)
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'
pos = lambda x: f"MAX(0,N({x}))"
week = lambda d: f"INT((INT({d})-2)/7)"
DEN = f"ROUND(1-{V['FEE']}-{V['MAR']},6)"


def end_price(x):
    e = V["END"]
    return f"IF({e}<0,ROUND({x},2),ROUND(INT({x})+{e}+IF(ROUND(INT({x})+{e},2)<ROUND({x},2),1,0),2))"


def default_data():
    d = lambda m, a, y=2027: (y, m, a)
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    ing = [("All-purpose flour", "Dry", "oz", 160, 6.5), ("Sugar", "Dry", "oz", 160, 8), ("Powdered sugar", "Dry", "oz", 112, 8.5), ("Cocoa powder", "Dry", "oz", 16, 8), ("Baking powder", "Dry", "oz", 8, 2.6), ("Butter", "Dairy", "oz", 64, 17), ("Whole milk", "Dairy", "oz", 128, 4.2), ("Heavy cream", "Dairy", "oz", 32, 6), ("Cream cheese", "Dairy", "oz", 48, 10), ("Eggs", "Dairy", "each", 18, 5.4), ("Vanilla extract", "Flavor", "oz", 8, 14), ("Lemons", "Flavor", "each", 6, 4), ("Dark chocolate", "Flavor", "oz", 24, 13), ("Raspberry jam", "Flavor", "oz", 18, 5.5), ("Red food color", "Flavor", "oz", 2, 4), ("Fondant", "Decor", "oz", 80, 24)]
    R = {"Vanilla cake": [("All-purpose flour", 13), ("Sugar", 14), ("Butter", 8), ("Eggs", 4), ("Whole milk", 9), ("Vanilla extract", .5), ("Baking powder", .5)], "Chocolate cake": [("All-purpose flour", 10), ("Sugar", 15), ("Cocoa powder", 3.5), ("Butter", 7), ("Eggs", 4), ("Whole milk", 9), ("Baking powder", .5)], "Red velvet cake": [("All-purpose flour", 12), ("Sugar", 14), ("Butter", 8), ("Eggs", 4), ("Whole milk", 9), ("Cocoa powder", .7), ("Red food color", 1)], "Lemon cake": [("All-purpose flour", 13), ("Sugar", 14), ("Butter", 8), ("Eggs", 4), ("Whole milk", 8), ("Lemons", 2), ("Baking powder", .5)], "Raspberry filling": [("Raspberry jam", 12)], "Chocolate ganache": [("Dark chocolate", 10), ("Heavy cream", 10)], "Vanilla buttercream": [("Butter", 16), ("Powdered sugar", 32), ("Vanilla extract", .4), ("Heavy cream", 2)], "Cream cheese frosting": [("Cream cheese", 16), ("Butter", 8), ("Powdered sugar", 28)], "Fondant over buttercream": [("Fondant", 32), ("Butter", 10), ("Powdered sugar", 20)]}
    rec = [(p, i, a) for p, l in R.items() for i, a in l]
    fla = [("Vanilla cake", "Cake", 24, 35), ("Chocolate cake", "Cake", 24, 35), ("Red velvet cake", "Cake", 24, 40), ("Lemon cake", "Cake", 24, 40), ("Raspberry filling", "Filling", 24, 5), ("Chocolate ganache", "Filling", 24, 15), ("Vanilla buttercream", "Frosting", 24, 20), ("Cream cheese frosting", "Frosting", 24, 20), ("Fondant over buttercream", "Frosting", 24, 50)]
    size = [("6 inch round", 12, 3, 20), ("8 inch round", 24, 3.75, 25), ("10 inch round", 38, 4.75, 30), ("12 inch round", 56, 6, 40), ("6 inch square", 18, 3.25, 25), ("8 inch square", 32, 4.25, 30), ("10 inch square", 50, 5.5, 35), ("Quarter sheet", 24, 4, 20), ("Half sheet", 48, 6.5, 30), ("Cupcakes, 1 dozen", 12, 1.75, 20)]
    style = [("Simple", "Vanilla cake", None, "Vanilla buttercream", 1, None), ("Filled", "Chocolate cake", "Raspberry filling", "Vanilla buttercream", 1.5, .1), ("Fancy", "Lemon cake", "Raspberry filling", "Vanilla buttercream", 3, .4), ("Wedding", "Vanilla cake", "Raspberry filling", "Fondant over buttercream", 4, .6)]
    q = {"who": "Hannah", "date": d(7, 10), "need": 70, "miles": 24, "disc": None, "extra": None, "tiers": pad([("10 inch round", "Vanilla cake", "Raspberry filling", "Fondant over buttercream"), ("8 inch round", "Lemon cake", "Raspberry filling", "Fondant over buttercream"), ("6 inch round", "Vanilla cake", None, "Fondant over buttercream")], NT, 4), "decor": pad([("Sugar roses", 12, .6, 9), ("Gold leaf sheets", 4, 2.5, 5), ("Ribbon trim, per tier", 3, .8, 6), ("Stacking and setup", 1, 6, 45)], NX, 4)}
    o = [((1, 16), "Priya S.", "Chocolate birthday, 8 inch", 24, 145, 3), ((1, 30), "Marcus T.", "Cupcakes, 3 dozen", 36, 126, 3), ((2, 13), "Ella R.", "Red velvet heart", 20, 135, 3), ((2, 27), "The Lee family", "Baby shower, 2 tiers", 36, 285, 3), ((3, 13), "Dana W.", "Half sheet, office party", 48, 210, 3), ((3, 20), "Noor A.", "Lemon birthday, 6 inch", 12, 98, 3), ((4, 3), "Grace O.", "Wedding cake, 3 tiers", 74, 470, 3), ((4, 17), "Joel P.", "Dinosaur birthday", 24, 195, 3), ((4, 24), "Maya K.", "Graduation sheet cake", 48, 225, 4), ((5, 8), "Rosa M.", "Mother's Day cupcakes", 48, 168, 3), ((5, 22), "Chloe B.", "Wedding cake, 4 tiers", 130, 850, 3), ((5, 29), "Sam D.", "Graduation, 10 inch", 38, 240, 3), ((6, 5), "Aisha N.", "Fancy birthday, 2 tiers", 36, 320, 3), ((6, 12), "Tom H.", "Chocolate, 8 inch", 24, 145, 2), ((6, 19), "The Ortiz family", "First birthday, 2 tiers", 36, 295, 2), ((6, 26), "Lena V.", "Wedding cake, 3 tiers", 90, 590, 2), ((6, 26), "Kai F.", "Cupcakes, 4 dozen", 48, 168, 2), ((7, 3), "Beth G.", "Quarter sheet, July 4", 24, 130, 2), ((7, 10), "Hannah J.", "Wedding cake, 3 tiers", 74, 462, 1), ((7, 17), "Omar L.", "Football birthday", 38, 250, 1)]
    st = {1: "Quote", 2: "Booked", 3: "Done", 4: "Cancelled"}
    orders = []
    for i, (a, w, c, s, p, k) in enumerate(o):
        cost = round(p * (.73 + .02 * (i % 4)))
        hrs = round(cost * .62 / 25 * 2) / 2
        if w == "Hannah J.":
            cost, hrs = 355.62, 9.1
        paid = k == 3 and w != "Aisha N."
        orders.append((d(*a), w, c, s, p, cost, hrs, None if k in (1, 4) or w == "Kai F." else round(p / 2, 2), TICK if paid else None, st[k]))
    return {"name": "Sweet Clover Cakes", "today": d(6, 7), "year": 2027, "pay": 22, "ovh": 3, "loss": .05, "mar": .2, "end": 0, "dep": .5, "fee": .03, "mile": .7, "cap": 2, "ing": pad(ing, NU, 5), "rec": pad(rec, NR, 3), "fla": pad(fla, NF, 4), "size": pad(size, NZ, 4), "style": style, "q": q, "orders": pad(orders, NO, 10)}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your hourly pay, the profit you want, and how many cakes you can make in a week.", "2. Ingredients: what you pay for flour, butter, sugar and the rest.", "3. Flavors: name each cake, filling and frosting, and how many servings one batch covers.", "4. Recipes: one row for each ingredient in each flavor.", "5. Sizes & Prices: list your sizes and four styles. You get a ready price list.", "6. Cake Quote: price one custom cake with up to 5 tiers, then copy the message to your client.", "7. Orders: due dates, deposits and who still owes you.", "8. Monthly: your year, month by month."]
    tips = [("Total cost", "It includes your own pay. Profit is what's left on top of it."), ("Servings", "The example sizes are common wedding portions. Party slices are bigger, so change them to yours."), ("From quote to order", "Copy the price, total cost and hours from Cake Quote to a new row on Orders."), ("Kitchen cost", "Power, gas, soap and wear on your mixer, for each hour you work."), ("The example", "Clients, prices and recipes are made up."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab, then type your own.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: ready, done or good to go."), (BUT, "Yellow: coming up, or money still owed."), (WARN, "Red: something to check or fix.")]
    return C.start_tab(START, "CUSTOM CAKE PRICING", "Know what to charge for every cake, tier by tier.", steps, tips, colors, "Thank you for your purchase! Happy baking.", BER, COC, COC_L, COC)


def set_tab(data):
    rows = [("Business name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Clear this to use today's date."), ("Year to show", "year", "0", "Used on Dashboard and Monthly."), ("Your pay per hour", "pay", MONEY, "For baking, decorating and cleaning up."), ("Kitchen cost per hour", "ovh", MONEY, "Power, gas and wear on your tools. A guess is fine."), ("Waste", "loss", "0%", "Trimmings, cracked eggs and leftover frosting."), ("Profit you want", "mar", "0%", "The share of the price you keep after all costs and fees."), ("Price ending", "end", "0.00", "0 gives whole dollars, 0.99 gives $145.99. Leave blank for exact prices."), ("Deposit", "dep", "0%", "What clients pay to book the date."), ("Card fees", "fee", "0.0%", "What your card reader or payment app takes."), ("Delivery, per mile", "mile", MONEY, "Gas and wear on your car."), ("Cakes a week", "cap", "0", "The most you want to make in a week. Leave blank for no limit.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    vals = ['=TRIM(C5&"")', f"=IF({okd('C6')},INT(C6),TODAY())", "=IF(N(C7)>=1900,INT(C7),YEAR(R5))", "=MAX(0,N(C8))", "=MAX(0,N(C9))", "=MIN(0.9,MAX(0,N(C10)))", "=MAX(0,N(C11))", "=IF(ISNUMBER(C12),MIN(0.99,MAX(0,C12)),-1)", "=MIN(1,MAX(0,N(C13)))", "=MAX(0,N(C14))", "=MAX(0,N(C15))", "=INT(MAX(0,N(C16)))"]
    f += [cell(f"R{4 + i}", v, "0") for i, v in enumerate(vals)]
    f.append(cell("B18", f'=IF({DEN}<0.05,"Your fees and profit add up to almost the whole price. Lower one of them.","")'.replace(f"{SET}!", "")))
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": BER, "grid_rows": 21, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 32, "C": 26, "D": 66, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C11"), bad_input("C13:C16"), cf("B18:D18", '$B$18<>""', WARN)], "validations": [{"range": "C12", "type": "list", "values": ["0.99", "0.95", "0.50", "0"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": BUT_L}], "borders": [{"range": "B4:D16", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B16", 10), bold("C5:C16", 11, COC, "center"), note("D5:D16", 9), bold("B18", 10)]}


def in_tab(data):
    f = [cell("B3", "What you buy and what you pay. Weigh in ounces when you can.")]
    put(f, 5, "BCDEFGHI", ["Ingredient", "Type", "Counted in", "Amount per pack", "Price per pack", "Cost for one", "Recipes using it", "Check"])
    for k in range(NU):
        r = F0 + k
        put(f, r, "BCDEF", data["ing"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"G{r}", w(f"IF(N(E{r})>0,ROUND({pos(f'F{r}')}/E{r},4),0)"), "$0.000"), cell(f"H{r}", w(f"COUNTIFS({rc('T')},{k + 1},{rc('U')},\">0\")"), "0"), cell(f"I{r}", w(f'IF(SUMPRODUCT((S${F0}:S${UZ}=S{r})*1)>1,"Listed twice",IF(N(E{r})<=0,"Add amount",IF(N(F{r})<=0,"Add price","Good")))'))]
    s = f"I{F0}:I{UZ}"
    return {"name": IN_T, "columns": [], "hide_gridlines": True, "tab_color": BUT, "grid_rows": UZ + 1, "grid_cols": 19, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 30, "C": 13, "D": 13, "E": 17, "F": 15, "G": 14, "H": 17, "I": 16, "J": 2.5, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:I2", "INGREDIENTS")], "formulas": f,
            "conditional_formats": [bad_input(f"E{F0}:F{UZ}"), eq(s, "Good", GOOD), cf(s, f'$I{F0}<>""', WARN)], "fills": [{"range": "B5:F5", "color": BER}, {"range": "G5:I5", "color": COC}, {"range": f"G{F0}:I{UZ}", "color": CALC}], "borders": [{"range": f"B5:I{UZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{UZ}", "type": "list", "values": ["Dry", "Dairy", "Flavor", "Decor", "Other"], "strict": False}, {"range": f"D{F0}:D{UZ}", "type": "list", "values": ["oz", "gram", "cup", "each"], "strict": False}], "number_formats": [{"range": f"F{F0}:F{UZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:I5"), bold(f"B{F0}:B{UZ}", 10), {"range": f"C{F0}:H{UZ}", "align": "center"}, bold(s, 10, None, "center")]}


def rc_tab(data):
    f = [cell("B3", "One row for each ingredient, for one batch. Add the flavor on Flavors first.")]
    put(f, 5, "BCDEFGH", ["Flavor", "Ingredient", "Amount in a batch", "Counted in", "Cost", "Share of cost", "Check"])
    for k in range(NR):
        r = F0 + k
        put(f, r, "BCD", data["rec"][k])
        i = lambda c: f"INDEX({ing(c)},MAX(1,T{r}))"
        f += [cell(f"S{r}", f"={find(key(f'B{r}'), fl('T'))}", "0"), cell(f"T{r}", f"={find(key(f'C{r}'), ing('S'))}", "0"), cell(f"U{r}", f"=IF(OR(S{r}=0,T{r}=0),0,{pos(f'D{r}')})", "0.00"), cell(f"E{r}", f'=IF(T{r}=0,"",TRIM({i("D")}&""))'), cell(f"F{r}", f'=IF(U{r}=0,"",ROUND(U{r}*{i("G")},4))', MONEY),
              cell(f"G{r}", f'=IF(N(F{r})=0,"",ROUND(F{r}/SUMIFS({rc("F")},{rc("S")},S{r}),3))', "0%"), cell(f"H{r}", f'=IF(AND({key(f"B{r}")}="",{key(f"C{r}")}=""),"",IF(S{r}=0,"Check the flavor",IF(T{r}=0,"Check the ingredient",IF(U{r}=0,"Add the amount",IF(COUNTIFS({rc("S")},S{r},{rc("T")},T{r})>1,"Listed twice","Good")))))')]
    hid, s = list("STU"), f"H{F0}:H{RZ}"
    return {"name": RC_T, "columns": [], "hide_gridlines": True, "tab_color": COC, "grid_rows": RZ + 1, "grid_cols": 21, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 30, "C": 27, "D": 18, "E": 13, "F": 12, "G": 15, "H": 22, "I": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:H2", "RECIPES")], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:D{RZ}"), eq(s, "Good", GOOD), cf(s, f'$H{F0}<>""', WARN)], "fills": [{"range": "B5:D5", "color": BER}, {"range": "E5:H5", "color": COC}, {"range": f"E{F0}:H{RZ}", "color": CALC}], "borders": [{"range": f"B5:H{RZ}", "color": BORDER}],
            "validations": [{"range": f"B{F0}:B{RZ}", "type": "list_range", "source": f"{FL}!$B${F0}:$B${FZ}", "strict": False}, {"range": f"C{F0}:C{RZ}", "type": "list_range", "source": f"{IN}!$B${F0}:$B${UZ}", "strict": False}],
            "text_styles": [note("B3", 10), head("B5:H5"), bold(f"B{F0}:B{RZ}", 10), {"range": f"C{F0}:G{RZ}", "align": "center"}, bold(s, 10, None, "center")]}


def fl_tab(data):
    f = [cell("B3", "Name each cake, filling and frosting here, then add its ingredients on Recipes.")]
    put(f, 5, "BCDEFGHI", ["Flavor", "Part", "One batch serves", "Minutes per batch", "Cost of a batch", "Cost per serving", "Minutes per serving", "Check"])
    for k in range(NF):
        r = F0 + k
        put(f, r, "BCDE", data["fla"][k])
        w = lambda x: f'=IF(U{r}=0,"",{x})'
        f += [cell(f"T{r}", f"={key(f'B{r}')}"), cell(f"V{r}", f"=SUMIFS({rc('F')},{rc('S')},{k + 1})", "0.00"), cell(f"W{r}", f'=IF(T{r}="",0,COUNTIFS({rc("S")},{k + 1},{rc("U")},0))', "0"), cell(f"X{r}", f"=COUNTIFS({rc('S')},{k + 1},{rc('U')},\">0\")", "0"), cell(f"U{r}", f'=IF(AND(T{r}<>"",W{r}=0,X{r}>0,N(D{r})>0),1,0)', "0"), cell(f"Y{r}", f'=IF(U{r}=1,T{r},"")'),
              cell(f"F{r}", w(f"ROUND(V{r},2)"), MONEY), cell(f"G{r}", w(f"ROUND(V{r}/D{r}/(1-{V['LOSS']}),4)"), MONEY), cell(f"H{r}", w(f"ROUND({pos(f'E{r}')}/D{r},4)"), "0.0"),
              cell(f"I{r}", f'=IF(T{r}="","",IF(W{r}>0,"Check the recipe",IF(X{r}=0,"Add the recipe",IF(N(D{r})<=0,"Add the servings","Good"))))')]
    hid, s = list("TUVWXY"), f"I{F0}:I{FZ}"
    return {"name": FL_T, "columns": [], "hide_gridlines": True, "tab_color": BER, "grid_rows": FZ + 1, "grid_cols": 25, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 30, "C": 13, "D": 17, "E": 18, "F": 16, "G": 17, "H": 20, "I": 19, "J": 3, "K": 14, "L": 14, "M": 14, "N": 14}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:I2", "FLAVORS"), sub("K2:N2", "COST PER SERVING", "center", BUT)], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:E{FZ}"), cf(f"B{F0}:B{FZ}", f'AND($T{F0}<>"",SUMPRODUCT(($T${F0}:$T${FZ}=$T{F0})*1)>1)', WARN), eq(s, "Good", GOOD), cf(s, f'$I{F0}<>""', WARN)], "fills": [{"range": "B5:E5", "color": BER}, {"range": "F5:I5", "color": COC}, {"range": f"F{F0}:I{FZ}", "color": CALC}], "borders": [{"range": f"B5:I{FZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{FZ}", "type": "list", "values": ["Cake", "Filling", "Frosting"], "strict": False}],
            "text_styles": [note("B3", 10), head("B5:I5"), bold(f"B{F0}:B{FZ}", 10), {"range": f"C{F0}:F{FZ}", "align": "center"}, bold(f"G{F0}:G{FZ}", 10, BER, "center"), {"range": f"H{F0}:H{FZ}", "align": "center"}, bold(s, 10, None, "center")],
            "charts": [{"type": "barh", "anchor": "K4", "data": f"{FL_T}!G5:G17", "categories": f"{FL_T}!B6:B17", "width": 10.5, "height": 9.5, "colors": [BER], "legend": False}]}


def sz_tab(data):
    f = []
    put(f, 4, "BCD", ["How it works", None, None])
    for k, t in enumerate(["1. Describe four styles you sell, on the right.", "2. List your sizes below.", "3. Your price list fills in by itself.", "4. Change any setting and every price moves with it."]):
        f.append(cell(f"B{5 + k}", t))
    for k, t in enumerate(["Style", "Cake", "Filling", "Frosting", "Decorating minutes per serving", "Extras per serving", "Check"]):
        f.append(cell(f"E{4 + k}", t))
    for j, (c, h) in enumerate(zip("FGHI", "STUV")):
        for k, v in enumerate(data["style"][j]):
            if v is not None:
                f.append(cell(f"{c}{4 + k}", v))
        ks = [key(f"{c}{r}") for r in (4, 5, 6, 7)]
        f += [cell(f"{h}{r}", f"={find(ks[r - 4], fl('Y'))}", "0") for r in (5, 6, 7)]
        f.append(cell(f"{h}8", f'=IF(AND({ks[0]}<>"",{h}5>0,OR({ks[2]}="",{h}6>0),OR({ks[3]}="",{h}7>0)),1,0)', "0"))
        sm = lambda x: "+".join(f"IF({h}{r}=0,0,INDEX({fl(x)},MAX(1,{h}{r})))" for r in (5, 6, 7))
        f += [cell(f"{h}9", f"=IF({h}8=0,0,{sm('G')}+{pos(f'{c}9')})", "0.00"), cell(f"{h}10", f"=IF({h}8=0,0,{sm('H')}+{pos(f'{c}8')})", "0.00")]
        f.append(cell(f"{c}10", f'=IF(AND({",".join(k + chr(61) + chr(34) * 2 for k in ks)}),"",IF({ks[0]}="","Add a name",IF({h}5=0,"Check the cake",IF(AND({ks[2]}<>"",{h}6=0),"Check the filling",IF(AND({ks[3]}<>"",{h}7=0),"Check the frosting","Good")))))'))
    f.append(cell("B12", f'=IF({DEN}<0.05,"Your fees and profit are too high to work out a price. See Setup.","")'))
    put(f, Z0 - 1, "BCDE", ["Size", "Servings", "Board, box, supports", "Extra minutes"])
    for c in "FGHI":
        f.append(cell(f"{c}{Z0 - 1}", f'=IF(TRIM({c}4&"")="","-",TRIM({c}4&""))'))
    for k in range(NZ):
        r = Z0 + k
        put(f, r, "BCDE", data["size"][k])
        f += [cell(f"W{r}", f"={key(f'B{r}')}"), cell(f"X{r}", f'=IF(AND(W{r}<>"",N(C{r})>0),W{r},"")')]
        for c, h in zip("FGHI", "STUV"):
            x = f"{h}{r}"
            f += [cell(x, f"=IF(OR(X{r}=\"\",{h}$8=0,{DEN}<0.05),0,ROUND(C{r}*{h}$9+{pos(f'D{r}')}+(C{r}*{h}$10+{pos(f'E{r}')})/60*({V['PAY']}+{V['OVH']}),2)/{DEN})", "0.00"), cell(f"{c}{r}", f'=IF({x}=0,"",{end_price(x)})', MONEY)]
    hid = list("STUVWX")
    ff = {"type": "list_range", "source": f"{FL}!$B${F0}:$B${FZ}", "strict": False}
    return {"name": SZ_T, "columns": [], "hide_gridlines": True, "tab_color": BUT, "grid_rows": ZZ + 2, "grid_cols": 24, "column_widths": dict({"A": 2.5, "B": 28, "C": 12, "D": 21, "E": 31, "F": 25, "G": 25, "H": 25, "I": 25, "J": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:I2", "SIZES & PRICES")], "formulas": f,
            "conditional_formats": [bad_input("F8:I9"), eq("F10:I10", "Good", GOOD), cf("F10:I10", 'F$10<>""', WARN), cf("B12:I12", '$B$12<>""', WARN), bad_input(f"C{Z0}:E{ZZ}"), cf(f"B{Z0}:B{ZZ}", f'AND($W{Z0}<>"",SUMPRODUCT(($W${Z0}:$W${ZZ}=$W{Z0})*1)>1)', WARN), cf(f"C{Z0}:C{ZZ}", f'AND($W{Z0}<>"",N($C{Z0})<=0)', WARN)],
            "fills": [{"range": "B4:D4", "color": BUT_L}, {"range": "E4:E10", "color": BUT_L}, {"range": "F4:I4", "color": BUT}, {"range": "F10:I10", "color": CALC}, {"range": f"B{Z0 - 1}:E{Z0 - 1}", "color": BER}, {"range": f"F{Z0 - 1}:I{Z0 - 1}", "color": COC}, {"range": f"F{Z0}:I{ZZ}", "color": BUT_L}], "borders": [{"range": "E4:I10", "color": BORDER}, {"range": f"B{Z0 - 1}:I{ZZ}", "color": BORDER}],
            "validations": [dict(ff, range="F5:I7")], "number_formats": [{"range": "F9:I9", "format": MONEY}, {"range": f"D{Z0}:D{ZZ}", "format": MONEY}],
            "text_styles": [bold("B4", 10), note("B5:B8", 10), bold("E4:E10", 10), bold("F4:I4", 11, None, "center"), {"range": "F5:I9", "align": "center"}, bold("F10:I10", 10, None, "center"), bold("B12", 10), head(f"B{Z0 - 1}:I{Z0 - 1}"), bold(f"B{Z0}:B{ZZ}", 10), {"range": f"C{Z0}:E{ZZ}", "align": "center"}, bold(f"F{Z0}:I{ZZ}", 12, None, "center")]}


def qu_tab(data):
    q = data["q"]
    f = [cell("B3", "Price one custom cake, from the bottom tier to the top.")]
    put(f, 4, "BC", ["About the order", "Yours"])
    for k, (n, kk) in enumerate([("Client", "who"), ("Date they need it", "date"), ("Servings they need", "need"), ("Miles to drive, there and back", "miles"), ("Discount", "disc"), ("Rush or extra charge", "extra")]):
        put(f, 5 + k, "BC", [n, q[kk]])
    put(f, T0 - 1, "BCDEFGHI", ["Size", "Cake", "Filling", "Frosting", "Servings", "Ingredients", "Minutes", "Check"])
    for k in range(NT):
        r = T0 + k
        put(f, r, "BCDE", q["tiers"][k])
        ks = [key(f"{c}{r}") for c in "BCDE"]
        z = lambda c: f"INDEX({sz(c)},MAX(1,S{r}))"
        sm = lambda x: "+".join(f"IF({h}{r}=0,0,INDEX({fl(x)},MAX(1,{h}{r})))" for h in "TUV")
        f += [cell(f"S{r}", f"={find(ks[0], sz('X'))}", "0")] + [cell(f"{h}{r}", f"={find(ks[i], fl('Y'))}", "0") for i, h in ((1, "T"), (2, "U"), (3, "V"))]
        f += [cell(f"W{r}", f'=IF(AND(S{r}>0,T{r}>0,OR({ks[2]}="",U{r}>0),OR({ks[3]}="",V{r}>0)),1,0)', "0"), cell(f"X{r}", f"=IF(W{r}=0,0,{pos(z('D'))})", "0.00"), cell(f"F{r}", f'=IF(W{r}=0,"",{z("C")})', "#,##0"), cell(f"G{r}", f'=IF(W{r}=0,"",ROUND({z("C")}*({sm("G")}),2))', MONEY), cell(f"H{r}", f'=IF(W{r}=0,"",ROUND({z("C")}*({sm("H")})+{pos(z("E"))},1))', "#,##0"),
              cell(f"I{r}", f'=IF(AND({",".join(x + chr(61) + chr(34) * 2 for x in ks)}),"",IF(S{r}=0,"Check the size",IF(T{r}=0,"Check the cake",IF(AND({ks[2]}<>"",U{r}=0),"Check the filling",IF(AND({ks[3]}<>"",V{r}=0),"Check the frosting","Good")))))')]
    put(f, X0 - 1, "BCDEFG", ["Decoration or extra work", "How many", "Cost each", "Minutes each", "Cost", "Minutes"])
    for k in range(NX):
        r = X0 + k
        put(f, r, "BCDE", q["decor"][k])
        f += [cell(f"F{r}", f'=IF(N(C{r})<=0,"",ROUND(C{r}*{pos(f"D{r}")},2))', MONEY), cell(f"G{r}", f'=IF(N(C{r})<=0,"",ROUND(C{r}*{pos(f"E{r}")},1))', "#,##0")]
    t = lambda c: f"{c}{T0}:{c}{TZ}"
    x = lambda c: f"{c}{X0}:{c}{XZ}"
    f += [cell("S5", f"=SUM({t('W')})", "0"), cell("S6", f'=COUNTIF({t("I")},"Check*")', "0"), cell("S7", f"=SUM({t('F')})", "0"), cell("S8", f"=ROUND(SUM({t('H')})+SUM({x('G')}),1)", "0"), cell("S9", "=IF(S5=0,0,ROUND(SUM(L5:L10),2))", "0.00"), cell("S13", f"=IF(OR(S5=0,{DEN}<0.05),0,S9/{DEN})", "0.00"), cell("S10", f"=IF(S13=0,0,{end_price('S13')})", "0.00"), cell("S11", f"=ROUND((S10+IF(S10=0,0,{pos('C10')}))*(1-MIN(1,{pos('C9')})),2)", "0.00"), cell("S12", f"=IF({okd('C6')},COUNTIF({od('U')},{week('C6')}),0)", "0")]
    put(f, 4, "EF", ["Your quote", "Amount"])
    y = lambda a: f'=IF(S11=0,"",{a})'
    for k, (n, a, fm) in enumerate([("Price to charge", y("S11"), MONEY), ("Price per serving", y("ROUND(S11/S7,2)"), MONEY), ("Deposit to book", y(f"ROUND(S11*{V['DEP']},2)"), MONEY), ("Left to pay", y("ROUND(S11-F7,2)"), MONEY), ("Total cost", '=IF(S5=0,"",S9)', MONEY), ("Hours of work", '=IF(S5=0,"",ROUND(S8/60,1))', "0.0"), ("You earn per hour", '=IF(OR(S11=0,S8=0),"",ROUND((L12+L8)/S8*60,2))', M2N)]):
        f += [cell(f"E{5 + k}", n), cell(f"F{5 + k}", a, fm)]
    put(f, 4, "KL", ["What makes up the price", "Amount"])
    c0 = lambda a: f'=IF(S5=0,"",ROUND({a},2))'
    for k, (n, a, fm) in enumerate([("Ingredients", c0(f"SUM({t('G')})"), MONEY), ("Boards, boxes, supports", c0(f"SUM({t('X')})"), MONEY), ("Decorations", c0(f"SUM({x('F')})"), MONEY), ("Your time", c0(f"S8/60*{V['PAY']}"), MONEY), ("Kitchen", c0(f"S8/60*{V['OVH']}"), MONEY), ("Delivery", c0(f"{pos('C8')}*{V['MILE']}"), MONEY), ("Card fees", y(f"ROUND(S11*{V['FEE']},2)"), MONEY), ("Profit", y("ROUND(S11-S9-L11,2)"), M2N), ("Price", y("S11"), MONEY)]):
        f += [cell(f"K{5 + k}", n), cell(f"L{5 + k}", a, fm)]
    f.append(cell("B12", f'=IF(S6>0,"Check the tiers in red.",IF(S5=0,"Pick a size and a cake below.",IF({DEN}<0.05,"Your fees and profit are too high. See Setup.",IF(N(L12)<0,"You\'d lose money at this price.",IF(S7<N(C7),"This cake serves "&S7&". They need "&C7&".",IF(AND({V["CAP"]}>0,S12>={V["CAP"]}),"That week is full. You already have "&S12&IF(S12=1," cake."," cakes."),"Looks good. It serves "&S7&". Send the message below."))))))'))
    m = X0 + NX + 2
    f += [cell(f"B{m}", f'=IF(S11=0,"","Hi"&IF(TRIM(C5&"")="",""," "&TRIM(C5&""))&"! Your cake"&IF({okd("C6")}," for "&TEXT(C6,"mmmm d"),"")&" serves "&S7&".")'), cell(f"B{m + 1}", f'=IF(S11=0,"","The price is "&TEXT(S11,"$#,##0.00")&IF({pos("C8")}>0,", with delivery.","."))'), cell(f"B{m + 2}", '=IF(S11=0,"",IF(N(F7)=0,"Shall I save the date for you?","To book the date, the deposit is "&TEXT(F7,"$#,##0.00")&IF(F8>0,". The rest, "&TEXT(F8,"$#,##0.00")&", is due before the day.",".")))')]
    ff = {"type": "list_range", "source": f"{FL}!$B${F0}:$B${FZ}", "strict": False}
    ch = f"I{T0}:I{TZ}"
    hid = list("STUVWX")
    return {"name": QU_T, "columns": [], "hide_gridlines": True, "tab_color": COC, "grid_rows": m + 5, "grid_cols": 24, "column_widths": dict({"A": 2.5, "B": 31, "C": 25, "D": 23, "E": 27, "F": 14, "G": 14, "H": 12, "I": 20, "J": 3, "K": 27, "L": 16, "M": 12}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:I2", "CAKE QUOTE"), sub("K2:M2", "WHERE THE MONEY GOES", "center", BUT), sub(f"B{T0 - 2}:I{T0 - 2}", "TIERS"), sub(f"B{X0 - 2}:I{X0 - 2}", "DECORATIONS", "left", BUT_L), sub(f"B{m - 1}:I{m - 1}", "MESSAGE TO COPY", "left", COC_L)], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C10"), cf("B12:F12", 'LEFT($B$12,5)="Looks"', GOOD), cf("B12:F12", 'OR(LEFT($B$12,4)="Pick",LEFT($B$12,4)="That")', BUT), cf("B12:F12", '$B$12<>""', WARN), eq(ch, "Good", GOOD), cf(ch, f'$I{T0}<>""', WARN), bad_input(f"C{X0}:E{XZ}"), cf(f"C{X0}:C{XZ}", f'AND($B{X0}<>"",N($C{X0})<=0)', WARN), cf("L12", "N($L$12)<0", WARN)],
            "fills": [{"range": "B4:C4", "color": BER}, {"range": "E4:F4", "color": COC}, {"range": "E5:F11", "color": CALC}, {"range": "E5:F5", "color": BUT}, {"range": "K4:L4", "color": COC}, {"range": "K5:L12", "color": CALC}, {"range": "K13:L13", "color": BUT}, {"range": f"B{T0 - 1}:E{T0 - 1}", "color": BER}, {"range": f"F{T0 - 1}:I{T0 - 1}", "color": COC}, {"range": f"F{T0}:I{TZ}", "color": CALC}, {"range": f"B{X0 - 1}:E{X0 - 1}", "color": BER}, {"range": f"F{X0 - 1}:G{X0 - 1}", "color": COC}, {"range": f"F{X0}:G{XZ}", "color": CALC}],
            "borders": [{"range": x_, "color": BORDER} for x_ in ("B4:C10", "E4:F11", "K4:L13", f"B{T0 - 1}:I{TZ}", f"B{X0 - 1}:G{XZ}")],
            "validations": [{"range": f"B{T0}:B{TZ}", "type": "list_range", "source": f"{SI}!$B${Z0}:$B${ZZ}", "strict": False}, dict(ff, range=f"C{T0}:E{TZ}")], "number_formats": [{"range": "C6", "format": DATE_FMT}, {"range": "C9", "format": "0%"}, {"range": "C10", "format": MONEY}, {"range": f"D{X0}:D{XZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B4:C4"), head("E4:F4"), head("K4:L4"), bold("B5:B10", 10), bold("C5:C10", 11, COC, "center"), bold("E5:E11", 10), bold("F5", 14, None, "center"), bold("F6:F11", 11, None, "center"), bold("K5:K13", 10), {"range": "L5:L12", "align": "center"}, bold("L13", 11, None, "center"), bold("B12", 11), head(f"B{T0 - 1}:I{T0 - 1}"), bold(f"B{T0}:B{TZ}", 10), {"range": f"C{T0}:H{TZ}", "align": "center"}, bold(ch, 10, None, "center"), head(f"B{X0 - 1}:G{X0 - 1}"), bold(f"B{X0}:B{XZ}", 10), {"range": f"C{X0}:G{XZ}", "align": "center"}, {"range": f"B{m}:B{m + 2}", "size": 11}],
            "charts": [{"type": "barh", "anchor": f"K{T0 - 1}", "data": f"{QU_T}!L4:L12", "categories": f"{QU_T}!K5:K12", "width": 10.5, "height": 9.5, "colors": [BER], "legend": False}]}


def od_tab(data):
    TD, LAST = V["TODAY"], "O"
    f = [cell("B3", "One row per cake. Copy the price, total cost and hours from Cake Quote.")]
    put(f, 5, "BCDEFGHIJKLMNO", ["Due date", "Client", "Cake", "Servings", "Price", "Total cost", "Hours", "Paid so far", "Paid in full", "Status", "Still owed", "Profit", "You earn per hour", "What's next"])
    for k in range(NO):
        r = F0 + k
        put(f, r, "BCDEFGHIJK", data["orders"][k])
        dd = okd(f"B{r}")
        ks = key(f"K{r}")
        live = f"OR(S{r}=2,S{r}=3)"
        f += [cell(f"S{r}", f'=IF(AND({key(f"C{r}")}="",{key(f"D{r}")}="",N(F{r})<=0),0,IF({ks}="",2,IFERROR(MATCH({esc(ks)},{{"quote","booked","done","cancelled"}},0),9)))', "0"), cell(f"T{r}", f"=IF(AND({live},{dd}),YEAR(B{r})*100+MONTH(B{r}),0)", "0"), cell(f"U{r}", f"=IF(AND({live},{dd}),{week(f'B{r}')},0)", "0"),
              cell(f"L{r}", f'=IF({live},IF({tick(f"J{r}")},0,MAX(0,ROUND({pos(f"F{r}")}-{pos(f"I{r}")},2))),"")', MONEY), cell(f"X{r}", f"=IF({live},ROUND({pos(f'F{r}')}*{V['FEE']},2),0)", "0.00"), cell(f"M{r}", f'=IF(OR(NOT({live}),N(F{r})<=0),"",ROUND(F{r}-X{r}-{pos(f"G{r}")},2))', M2N), cell(f"N{r}", f'=IF(OR(M{r}="",N(H{r})<=0),"",ROUND((M{r}+H{r}*{V["PAY"]})/H{r},2))', M2N),
              cell(f"O{r}", f'=IF(S{r}=0,"",IF(S{r}=9,"Check the status",IF(S{r}=4,"Cancelled",IF(S{r}=3,IF(L{r}>0,"Money owed","All done"),IF(NOT({dd}),"Add a date",IF(INT(B{r})<{TD},IF(S{r}=1,"Old quote","Mark as Done"),IF(S{r}=1,"Waiting to hear",IF(INT(B{r})={TD},"Today",IF(INT(B{r})={TD}+1,"Tomorrow","In "&(INT(B{r})-{TD})&" days")))))))))'),
              cell(f"V{r}", f'=IF(S{r}=2,IF({dd},INT(B{r}),99999)*1000+{k + 1},"")', "0"), cell(f"W{r}", f'=IF(N(L{r})>0,IF({dd},INT(B{r}),99999)*1000+{k + 1},"")', "0"), cell(f"Y{r}", f'=IF(AND(INT(T{r}/100)={V["YR"]},M{r}<>""),M{r}+{NO - k}/1000000,"")', "0")]
    hid = list("STUVWXY")
    s = f"O{F0}:O{OZ}"
    return {"name": OD_T, "columns": [], "hide_gridlines": True, "tab_color": BER, "grid_rows": OZ + 1, "grid_cols": 25, "freeze": f"D{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 14, "C": 20, "D": 28, "E": 11, "F": 12, "G": 12, "H": 9, "I": 12, "J": 9, "K": 13, "L": 12, "M": 12, "N": 13, "O": 18, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:O2", "ORDERS")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{OZ}"), bad_input(f"E{F0}:I{OZ}"), cf(f"B{F0}:O{OZ}", f"$S{F0}=4", COC_L), cf(f"L{F0}:L{OZ}", f"N($L{F0})>0", BUT), cf(f"M{F0}:N{OZ}", f"N(M{F0})<0", WARN), eq(s, "All done", GOOD), eq(s, "Waiting to hear", BER_L), eq(s, "Old quote", COC_L), cf(s, f'OR($O{F0}="Check the status",$O{F0}="Add a date",$O{F0}="Mark as Done")', WARN), cf(s, f'$O{F0}<>""', BUT)], "fills": [{"range": "B5:K5", "color": BER}, {"range": "L5:O5", "color": COC}, {"range": f"L{F0}:O{OZ}", "color": CALC}], "borders": [{"range": f"B5:O{OZ}", "color": BORDER}],
            "validations": [{"range": f"J{F0}:J{OZ}", "type": "list", "values": [TICK], "strict": False}, {"range": f"K{F0}:K{OZ}", "type": "list", "values": ["Quote", "Booked", "Done", "Cancelled"], "strict": False}], "number_formats": [{"range": f"B{F0}:B{OZ}", "format": DATE_FMT}, {"range": f"F{F0}:G{OZ}", "format": MONEY}, {"range": f"I{F0}:I{OZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), dict(head("B5:O5"), wrap=True), {"range": f"B{F0}:B{OZ}", "align": "center"}, bold(f"C{F0}:C{OZ}", 10), {"range": f"E{F0}:I{OZ}", "align": "center"}, bold(f"J{F0}:J{OZ}", 12, COC, "center"), {"range": f"K{F0}:L{OZ}", "align": "center"}, bold(f"M{F0}:M{OZ}", 10, None, "center"), {"range": f"N{F0}:N{OZ}", "align": "center"}, bold(s, 10, None, "center")]}


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Booked and done cakes for "&{Y}&", by due date. Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Cakes", "Servings", "Sales", "Card fees", "Costs", "Profit", "Pay and profit", "Hours", "You earn per hour", "Price per serving"])
    for m in range(1, 13):
        r = 5 + m
        S = lambda c: f'SUMIFS({od(c)},{od("T")},{Y}*100+{m},{od(c)},">0")'
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", f"=COUNTIF({od('T')},{Y}*100+{m})", "0"), cell(f"D{r}", "=" + S("E"), "#,##0")] + [cell(f"{c}{r}", f"=ROUND({S(x)},2)", MN) for c, x in (("E", "F"), ("F", "X"), ("G", "G"))]
        f += [cell(f"H{r}", f"=ROUND(E{r}-F{r}-G{r},2)", MN), cell(f"J{r}", f"=ROUND({S('H')},1)", "0.0")]
    for c, fm in (("C", "0"), ("D", "#,##0"), ("E", MN), ("F", MN), ("G", MN), ("H", MN), ("J", "0.0")):
        f.append(cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", fm))
    for r in range(6, 19):
        f += [cell(f"I{r}", f"=ROUND(H{r}+J{r}*{V['PAY']},2)", MN), cell(f"K{r}", f'=IF(J{r}=0,"",ROUND(I{r}/J{r},2))', M2N), cell(f"L{r}", f'=IF(D{r}=0,"",ROUND(E{r}/D{r},2))', MONEY)]
        if r < 18:
            f += [cell(f"U{r}", f"=E{r}", MN), cell(f"V{r}", f"=I{r}", MN)]
    f += [cell("U5", "Sales"), cell("V5", "Pay and profit"), cell("B18", "Year")]
    put(f, 21, "BCDEF", ["Best orders", "Cake", None, "Price", "Profit"])
    for k in range(10):
        r = 22 + k
        i = lambda c: f"INDEX({od(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({od('Y')})<{k + 1},0,MATCH(LARGE({od('Y')},{k + 1}),{od('Y')},0))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("D")}&"")'), cell(f"E{r}", f'=IF($S{r}=0,"",{i("F")})', MN), cell(f"F{r}", f'=IF($S{r}=0,"",{i("M")})', MN)]
    put(f, 21, "HIJ", ["All your orders", "How many", "Worth"])
    for k, n in enumerate(["Quotes waiting", "Booked", "Done", "Cancelled"]):
        r = 22 + k
        f += [cell(f"H{r}", n), cell(f"I{r}", f"=COUNTIF({od('S')},{k + 1})", "0"), cell(f"J{r}", f'=ROUND(SUMIFS({od("F")},{od("S")},{k + 1},{od("F")},">0"),2)', MN)]
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": BER, "grid_rows": 53, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 24, "C": 14, "D": 14, "E": 13, "F": 13, "G": 12, "H": 18, "I": 16, "J": 13, "K": 19, "L": 18, "M": 2.5, "S": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:F20", "WHAT EARNED THE MOST", "left", BUT_L), sub("H20:J20", "WHERE THINGS STAND", "left", COC_L), sub("B33:F33", "SALES, PAY AND PROFIT"), sub("H33:L33", "CAKES", "left", BUT_L)], "formulas": f,
            "conditional_formats": [cf("H6:I18", "N(H6)<0", WARN), cf("F22:F31", "N($F22)<0", WARN)], "fills": [{"range": "B5:L5", "color": BER}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": BUT}, {"range": "B21:F21", "color": COC}, {"range": "B22:F31", "color": CALC}, {"range": "H21:J21", "color": COC}, {"range": "H22:J25", "color": CALC}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:F31", "color": BORDER, "inner_vertical": False}, {"range": "H21:J25", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("B21"), bold("C21", 9, WHITE, "left"), head("E21:F21"), head("H21:J21"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), bold("B22:B31", 10), {"range": "E22:F31", "align": "center"}, bold("H22:H25", 10), {"range": "I22:J25", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B34", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 14, "height": 7.6, "colors": [BUT, BER]}, {"type": "bar", "anchor": "H34", "data": f"{MO_T}!C5:C17", "categories": f"{MO_T}!B6:B17", "width": 14, "height": 7.6, "colors": [COC], "legend": False}]}


def dash_tab(data):
    TD, CAP = V["TODAY"], V["CAP"]
    ks = [kpi("B5", "SALES THIS YEAR", f"={MO}!E18", MN, BER), kpi("D5", "YOUR PAY AND PROFIT", f"={MO}!I18", MN, COC), kpi("F5", "YOU EARN PER HOUR", f'=IF({MO}!K18="","-",{MO}!K18)', M2N, BUT), kpi("H5", "STILL OWED TO YOU", "=R8", MN, BER),
          kpi("B9", "CAKES THIS WEEK", "=R5", "0", COC), kpi("D9", "BOOKED AHEAD", f"=COUNT({od('V')})", "0", BUT), kpi("F9", "QUOTES WAITING", f"={MO}!I22", "0", BER), kpi("H9", "PRICE PER SERVING", f'=IF({MO}!L18="","-",{MO}!L18)', MONEY, COC)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&TEXT({TD},"mmmm d, yyyy")'), cell("R4", f'=COUNTIF({od("O")},"Mark as Done")', "0"), cell("R5", f"=COUNTIF({od('U')},{week(TD)})", "0"), cell("R6", f'=COUNTIF({od("O")},"Money owed")', "0"), cell("R7", f'=COUNTIF({od("S")},">0")', "0"), cell("R8", f"=ROUND(SUM({od('L')}),2)", "0"), cell("R9", f'=COUNTIF({od("O")},"Check the status")+COUNTIF({od("O")},"Add a date")', "0"),
         cell("B13", f'=IF(R7=0,"Add your first cake on Orders.",IF(R9>0,{pl("R9", "order needs", "orders need")}&" a fix. See the red cells on Orders.",IF(R4>0,{pl("R4", "cake is", "cakes are")}&" past the due date. Mark them Done on Orders.",IF(R6>0,{pl("R6", "finished cake isn\'t", "finished cakes aren\'t")}&" paid for yet. See the list below.",IF(AND({CAP}>0,R5>{CAP}),"You have "&R5&" cakes this week. That\'s over your limit.",IF(R5>0,{pl("R5", "cake", "cakes")}&" this week. Happy baking!","No cakes this week. Time to rest or find new orders."))))))')]
    put(f, 16, "BCDE", ["Client", "Cake", None, "When"])
    put(f, 16, "GHI", ["Client", "Due", "Still owed"])
    put(f, 28, "BCDE", ["Week of", "Cakes", "Hours", "Room"])
    put(f, 28, "GHI", ["Client", "Price", "Profit"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({od(c)},$S{r})"
        j = lambda c: f"INDEX({od(c)},$T{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({od('V')})<{k + 1},0,MOD(SMALL({od('V')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("D")}&"")'), cell(f"E{r}", f'=IF($S{r}=0,"",IF({okd(i("B"))},TEXT({i("B")},"mmm d")&", ","")&LOWER({i("O")}))'),
              cell(f"T{r}", f"=IF(COUNT({od('W')})<{k + 1},0,MOD(SMALL({od('W')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{j("C")}&"")'), cell(f"H{r}", f'=IF($T{r}=0,"",IF({okd(j("B"))},INT({j("B")}),"No date"))', "mmm d"), cell(f"I{r}", f'=IF($T{r}=0,"",{j("L")})', MONEY)]
    for k in range(7):
        r = 29 + k
        f += [cell(f"S{r}", f"={week(TD)}+{k}", "0"), cell(f"B{r}", f"=S{r}*7+2", "mmm d"), cell(f"C{r}", f"=COUNTIF({od('U')},S{r})", "0"), cell(f"D{r}", f'=ROUND(SUMIFS({od("H")},{od("U")},S{r},{od("H")},">0"),1)', "0.0"), cell(f"E{r}", f'=IF({CAP}=0,"-",IF(C{r}>{CAP},"Over by "&(C{r}-{CAP}),IF(C{r}={CAP},"Full",({CAP}-C{r})&" open")))')]
        f += [cell(f"{a}{r}", f"={MO}!{b}{22 + k}", fm) for a, b, fm in (("G", "B", None), ("H", "E", MN), ("I", "F", MN))]
    f = [{a: b for a, b in x.items() if b is not None} for x in f]
    y, rm = 37, "E29:E35"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": BER, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 24, "C": 17, "D": 14, "E": 25, "F": 14, "G": 27, "H": 15, "I": 16, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY CAKE BUSINESS"), sub("B15:E15", "NEXT CAKES"), sub("G15:I15", "WHO OWES YOU", "left", BUT_L), sub("B27:E27", "THE NEXT 7 WEEKS", "left", BUT_L), sub("G27:I27", "WHAT EARNED THE MOST", "left", COC_L), sub(f"B{y}:E{y}", "SALES, PAY AND PROFIT", "left", COC_L), sub(f"G{y}:I{y}", "CAKES BY MONTH")], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$7=0,$R$9+$R$4>0)", WARN), cf("B13:I13", f'OR($R$6>0,LEFT($B$13,8)="You have")', BUT), cf("B13:I13", '$B$13<>""', GOOD), eq(rm, "Full", BUT), cf(rm, 'LEFT($E29,4)="Over"', WARN), cf(rm, 'RIGHT($E29,4)="open"', GOOD), cf("I29:I35", "N($I29)<0", WARN)],
            "fills": [{"range": "B16:E16", "color": BER}, {"range": "G16:I16", "color": COC}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}, {"range": "B28:E28", "color": COC}, {"range": "G28:I28", "color": BER}, {"range": "B29:E35", "color": CALC}, {"range": "G29:I35", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B16:E25", "color": BORDER, "inner_vertical": False}] + [{"range": x, "color": BORDER} for x in ("G16:I25", "B28:E35", "G28:I35")],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16"), bold("C16", 9, WHITE, "left"), head("E16"), head("G16:I16"), head("B28:E28"), head("G28:I28"), bold("B17:B25", 10), {"range": "E17:E25", "align": "center"}, bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold("I17:I25", 10, None, "center"), bold("B29:B35", 10, None, "center"), {"range": "C29:D35", "align": "center"}, bold(rm, 10, None, "center"), bold("G29:G35", 10), {"range": "H29:I35", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 15.3, "height": 7.6, "colors": [BUT, BER]}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{MO_T}!C5:C17", "categories": f"{MO_T}!B6:B17", "width": 11.3, "height": 7.6, "colors": [COC], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, in_tab, rc_tab, fl_tab, sz_tab, qu_tab, od_tab, mo_tab)]
    return {"filename": "Custom Cake Pricing & Orders", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": COC, "section_colors": [BER, BUT_L, COC_L], "chart_palette": [BER, BUT, COC]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
