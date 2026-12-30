"""Sheetsmith spec generator: Soap & Skincare Pricing & Profit (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

LAV, EUC, LIL, LAV_L, EUC_L, LIL_L, WHITE = "54477E", "3F7D6E", "D8CCEE", "EAE7F2", "E1EFEB", "F3EFFA", "FFFFFF"
C.configure(INK="2B2838", DARK=(LAV, EUC), MAIN=LAV, SUBC=LAV_L, BORDER="DFDDE6", CALC="F9F9FB")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, IN_T, RC_T, PD_T, BA_T, PO_T, SA_T, MO_T = ("Start Here", "Dashboard", "Setup", "Ingredients", "Recipes", "Products", "Batch Planner", "Batch Log", "Sales", "Monthly")
SET, IN, RC, CA, BA, PO, SA, MO = (f"'{t}'" for t in (SET_T, IN_T, RC_T, PD_T, BA_T, PO_T, SA_T, MO_T))
F0, NU, NR, ND, NL, NS, NC, NB = 6, 60, 300, 40, 300, 300, 6, 20
UZ, RZ, DZ, LZ, SZ = (F0 + n - 1 for n in (NU, NR, ND, NL, NS))
CH0, B0 = 19, 15
CHZ, BZ = CH0 + NC - 1, B0 + NB - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "TODAY", "YR", "PAY", "LOSS", "MAR", "END", "PACK", "WS", "SOON", "FEE", "FIX"])}
TICK, M0, MN, M2N = "✓", "$#,##0", "$#,##0;-$#,##0", "$#,##0.00;-$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z: (lambda c: f"{s}!${c}${F0}:${c}${z}")
ing, rc, ca, po, sa = rng(IN, UZ), rng(RC, RZ), rng(CA, DZ), rng(PO, LZ), rng(SA, SZ)
CHK = f"{SET}!$S${CH0}:$S${CHZ}"
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'
pos = lambda x: f"MAX(0,N({x}))"


def default_data():
    X = TICK
    d = lambda m, a, y=2027: (y, m, a)
    ing = [("Goat milk soap base", "Base", "oz", 160, 38, 3, 80, d(3, 1, 2028)), ("Clear soap base", "Base", "oz", 160, 34, 2, 80, d(3, 1, 2028)), ("Coconut oil", "Oil", "oz", 128, 26, 1, 32, d(11, 1)), ("Sweet almond oil", "Oil", "oz", 32, 15, 3, 16, d(7, 20)), ("Shea butter", "Butter", "oz", 80, 28, 2, 24, d(1, 15, 2028)), ("Beeswax", "Wax", "oz", 16, 12, 1, 4, None), ("Lavender oil", "Scent", "oz", 4, 18, 3, 2, d(2, 1, 2028)), ("Peppermint oil", "Scent", "oz", 4, 14, 1, 1, d(2, 1, 2028)), ("Dried lavender", "Add-in", "oz", 8, 9, 1, 2, d(12, 1)), ("Oat powder", "Add-in", "oz", 16, 6, 1, 4, d(5, 1)), ("Sea salt", "Add-in", "oz", 160, 18, 3, 80, None), ("Soap box", "Packaging", "each", 100, 28, 2, 50, None), ("Glass jar", "Packaging", "each", 24, 22, 4, 24, None), ("Glass bottle", "Packaging", "each", 24, 20, 1, 12, None), ("Lip balm tube", "Packaging", "each", 50, 14, 2, 25, None), ("Paper pouch", "Packaging", "each", 50, 13, 1, 20, None), ("Label", "Packaging", "each", 200, 20, 2, 50, None)]
    R = {"Lavender goat milk bar": [("Goat milk soap base", 40), ("Lavender oil", .8), ("Dried lavender", .3), ("Soap box", 10), ("Label", 10)], "Oat and milk bar": [("Goat milk soap base", 40), ("Oat powder", 1.5), ("Soap box", 10), ("Label", 10)], "Peppermint clear bar": [("Clear soap base", 40), ("Peppermint oil", .6), ("Soap box", 10), ("Label", 10)], "Sea salt body scrub": [("Sea salt", 44), ("Coconut oil", 14), ("Peppermint oil", .3), ("Glass jar", 8), ("Label", 8)], "Whipped shea butter": [("Shea butter", 18), ("Sweet almond oil", 6), ("Lavender oil", .2), ("Glass jar", 6), ("Label", 6)], "Lip balm": [("Beeswax", 1), ("Coconut oil", 1.2), ("Shea butter", 1), ("Lip balm tube", 20), ("Label", 20)], "Lavender bath soak": [("Sea salt", 48), ("Dried lavender", 1), ("Lavender oil", .4), ("Paper pouch", 6), ("Label", 6)], "Body oil": [("Sweet almond oil", 30), ("Lavender oil", .3), ("Glass bottle", 8), ("Label", 8)]}
    rec = [(p, i, a) for p, l in R.items() for i, a in l]
    prod = [("Lavender goat milk bar", "Soap", 10, 45, 3, 12, .05, 8.5), ("Oat and milk bar", "Soap", 10, 45, 3, 12, .05, 8.5), ("Peppermint clear bar", "Soap", 10, 40, 3, 12, .05, 5), ("Sea salt body scrub", "Scrub", 8, 40, 0, 6, .05, 18), ("Whipped shea butter", "Body butter", 6, 45, 1, 8, .05, 20), ("Lip balm", "Lip care", 20, 60, 0, 12, 0, 5), ("Lavender bath soak", "Bath", 6, 25, 0, 12, .05, 14), ("Body oil", "Oil", 8, 30, 0, 9, .05, None)]
    log = [(d(10, 6, 2026), "Sea salt body scrub", 8, None), (d(1, 7), "Lavender goat milk bar", 20, None), (d(1, 15), "Lip balm", 20, 1), (d(1, 28), "Sea salt body scrub", 16, None), (d(2, 9), "Oat and milk bar", 20, None), (d(2, 22), "Whipped shea butter", 12, None), (d(3, 6), "Lavender bath soak", 12, None), (d(3, 18), "Lavender goat milk bar", 19, 1), (d(4, 2), "Peppermint clear bar", 20, None), (d(4, 14), "Body oil", 8, None), (d(4, 29), "Lip balm", 40, None), (d(5, 10), "Sea salt body scrub", 15, 1), (d(5, 24), "Lavender goat milk bar", 20, None), (d(6, 2), "Whipped shea butter", 12, None), (d(6, 10), "Oat and milk bar", 20, None), (d(6, 11), "Lavender goat milk bar", 10, None), (d(6, 12), "Whipped shea butter", 6, None)]
    s = [((1, 14), "Lavender goat milk bar", 4, 1), ((1, 23), "Lip balm", 6, 1), ((2, 3), "Sea salt body scrub", 2, 1), ((2, 11), "Lavender goat milk bar", 8, 1), ((2, 20), "Oat and milk bar", 5, 1), ((3, 5), "Whipped shea butter", 3, 1), ((3, 13), "Sea salt body scrub", 6, 2), ((3, 13), "Lip balm", 10, 2), ((3, 26), "Lavender bath soak", 4, 1), ((4, 3), "Lavender goat milk bar", 10, 1), ((4, 11), "Oat and milk bar", 24, 3), ((4, 20), "Body oil", 2, 1), ((4, 30), "Whipped shea butter", 4, 1), ((5, 1), "Lip balm", 15, 2), ((5, 8), "Lavender bath soak", 6, 2), ((5, 8), "Sea salt body scrub", 8, 2), ((5, 9), "Lavender goat milk bar", 12, 2), ((5, 22), "Peppermint clear bar", 6, 1), ((6, 3), "Body oil", 3, 1), ((6, 7), "Whipped shea butter", 5, 1), ((6, 9), "Sea salt body scrub", 3, 1), ((6, 11), "Lavender goat milk bar", 6, 1)]
    s[10] = ((4, 11), "Oat and milk bar", 12, 3)
    ch = [None, "Online shop", "Farmers market", "Wholesale"]
    sales = [(d(*a), f"#{701 + i}", b, q, 4.25 if c == 3 else None, 6 if c == 1 else None, 6.8 if c == 1 else None, ch[c], X if i < 20 else None) for i, (a, b, q, c) in enumerate(s)]
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Fern & Oat", "today": (2027, 6, 12), "year": 2027, "pay": 16, "loss": .03, "mar": .3, "end": .5, "pack": 1.4, "ws": .5, "soon": 45, "ch": pad([("Online shop", .095, .45), ("Farmers market", .026, .1), ("Wholesale", 0, 0)], NC, 3), "ing": pad(ing, NU, 8), "rec": pad(rec, NR, 3), "prod": pad(prod, ND, 8), "log": pad(log, NL, 4), "sales": pad(sales, NS, 9), "b": {"c": "Lavender goat milk bar", "n": 30, "x": .05}}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your hourly pay, the profit you want and your shop fees.", "2. Ingredients: oils, bases, scents and packaging. You'll see what's left and what's going out of date.", "3. Recipes: one row for each ingredient in each product, packaging too.", "4. Products: how many a batch makes and your price. You get the real cost and the lowest price to charge.", "5. Batch Planner: how much of everything to weigh out for any number.", "6. Batch Log: log each batch. You get a batch code, a ready date and a use-by date.", "7. Sales: log each order to see your true profit.", "8. Monthly: your year, month by month."]
    tips = [("Your recipes", "Use recipes you've tested. This sheet doesn't work out lye or preservatives."), ("Pounds to ounces", "1 pound is 16 ounces. Weigh oils too, don't use fluid ounces."), ("Days before sale", "Cold process soap often needs 4 to 6 weeks. Lotions and scrubs may need none."), ("Good for (months)", "Use the shortest date of your ingredients, or what your testing shows."), ("The example", "Products, prices and dates are made up. They aren't real recipes to make."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab, then type your own.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: good margin, ready, or plenty left."), (LIL, "Lilac: running low, not ready yet, or still to send."), (WARN, "Red: losing money, out of date, or something to check.")]
    return C.start_tab(START, "SOAP & SKINCARE PRICING", "Know what every bar and jar costs and what to charge.", steps, tips, colors, "Thank you for your purchase! Happy making.", LAV, EUC, EUC_L, EUC)


def set_tab(data):
    rows = [("Shop name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Clear this to use today's date."), ("Year to show", "year", "0", "Used on Dashboard and Monthly."), ("Your pay per hour", "pay", MONEY, "For making, wrapping, labeling and packing."), ("Batches that spoil", "loss", "0%", "Spills, testers and ones you can't sell. A guess is fine."), ("Profit you want", "mar", "0%", "The share of the price you keep after all costs and fees."), ("Price ending", "end", "0.00", "0 gives whole dollars, 0.50 gives $7.50. Leave blank for exact prices."), ("Packaging per order", "pack", MONEY, "Box, filler, tape and card."), ("Wholesale discount", "ws", "0%", "What stores get off your normal price. Half off is common."), ("Warn me early (days)", "soon", "0", "How many days before a use-by date you want to know.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    put(f, CH0 - 1, "BCD", ["Where you sell", "Fees (% of the sale)", "Fee per order"])
    for k in range(NC):
        r = CH0 + k
        put(f, r, "BCD", data["ch"][k])
        f.append(cell(f"S{r}", f"={key(f'B{r}')}"))
    fm += [{"range": f"C{CH0}:C{CHZ}", "format": "0.0%"}, {"range": f"D{CH0}:D{CHZ}", "format": MONEY}]
    vals = ['=TRIM(C5&"")', f"=IF({okd('C6')},INT(C6),TODAY())", "=IF(N(C7)>=1900,INT(C7),YEAR(R5))", "=MAX(0,N(C8))", "=MIN(0.9,MAX(0,N(C9)))", "=MAX(0,N(C10))", "=IF(ISNUMBER(C11),MIN(0.99,MAX(0,C11)),-1)", "=MAX(0,N(C12))", "=MIN(1,MAX(0,N(C13)))", "=INT(MAX(0,N(C14)))", f"=MAX(0,N(C{CH0}))", f"=MAX(0,N(D{CH0}))"]
    f += [cell(f"R{4 + i}", v, "0") for i, v in enumerate(vals)]
    f += [cell(f"B{CHZ + 1}", "The first shop is used to price your products."), cell("B16", '=IF(ROUND(R14+R9,6)>=0.95,"Your fees and profit add up to almost the whole price. Lower one of them.","")')]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": LAV, "grid_rows": CHZ + 4, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 24, "D": 66, "E": 2.5, "R": 10, "S": 10}, "hidden_columns": ["R", "S"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C10"), bad_input("C12:C14"), bad_input(f"C{CH0}:D{CHZ}"), cf("B16:D16", '$B$16<>""', WARN)], "validations": [{"range": "C11", "type": "list", "values": ["0.99", "0.95", "0.50", "0"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": LIL_L}, {"range": f"B{CH0 - 1}:D{CH0 - 1}", "color": LIL_L}], "borders": [{"range": "B4:D14", "color": BORDER}, {"range": f"B{CH0 - 1}:D{CHZ}", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B{CH0 - 1}:D{CH0 - 1}", 10, None, "center"), bold("B5:B14", 10), bold("C5:C14", 11, EUC, "center"), note("D5:D14", 9), bold(f"B{CH0}:B{CHZ}", 10), bold(f"C{CH0}:D{CHZ}", 11, EUC, "center"), note(f"B{CHZ + 1}", 9), bold("B16", 10)]}


def sa_tab(data):
    f = [cell("B3", "One row per order. Packaging and the order fee count once on each row. Leave Price blank to use the one on Products.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Date", "Order", "Product", "How many", "Price each", "Shipping paid by customer", "Shipping you paid", "Where", "Sent", "Sales", "Fees", "Costs", "Profit"])
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["sales"][k])
        w = lambda x: f'=IF(S{r}*V{r}=0,"",{x})'
        f += [cell(f"S{r}", f"={find(key(f'D{r}'), ca('T'))}", "0"), cell(f"T{r}", f'=IF({key(f"I{r}")}="",1,{find(key(f"I{r}"), CHK)})', "0"), cell(f"V{r}", f"=IF(S{r}=0,0,MAX(0,N(E{r})))", "0"), cell(f"X{r}", f"=IF(AND(V{r}>0,{okd(f'B{r}')}),IF(YEAR(B{r})={V['YR']},1,0),0)", "0"), cell(f"W{r}", f"=IF(X{r}=1,MONTH(B{r}),0)", "0"),
              cell(f"K{r}", w(f"ROUND(V{r}*IF(ISNUMBER(F{r}),MAX(0,F{r}),INDEX({ca('Y')},S{r}))+MAX(0,N(G{r})),2)"), MONEY), cell(f"L{r}", w(f"IF(T{r}=0,0,ROUND(K{r}*MAX(0,N(INDEX({SET}!$C${CH0}:$C${CHZ},T{r})))+MAX(0,N(INDEX({SET}!$D${CH0}:$D${CHZ},T{r}))),2))"), MONEY), cell(f"M{r}", w(f"ROUND(V{r}*N(INDEX({ca('M')},S{r}))+{V['PACK']}+MAX(0,N(H{r})),2)"), MONEY), cell(f"N{r}", w(f"ROUND(K{r}-L{r}-M{r},2)"), M2N),
              cell(f"Y{r}", f'=IF(AND(V{r}>0,NOT({tick(f"J{r}")})),IF({okd(f"B{r}")},INT(B{r}),99999)*1000+{k + 1},"")', "0")]
    hid = list("STVWXY")
    return {"name": SA_T, "columns": [], "hide_gridlines": True, "tab_color": EUC, "grid_rows": SZ + 1, "grid_cols": 25, "freeze": f"A{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 14, "C": 13, "D": 28, "E": 10, "F": 11, "G": 16, "H": 13, "I": 16, "J": 8, "K": 12, "L": 11, "M": 11, "N": 12, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:N2", "SALES")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{SZ}"), cf(f"B{F0}:B{SZ}", f'AND($B{F0}="",$D{F0}<>"")', WARN), cf(f"D{F0}:D{SZ}", f'AND($D{F0}<>"",$S{F0}=0)', WARN), cf(f"E{F0}:E{SZ}", f'AND($D{F0}<>"",N($E{F0})<=0)', WARN), bad_input(f"F{F0}:H{SZ}"), cf(f"I{F0}:I{SZ}", f"$T{F0}=0", WARN), cf(f"J{F0}:J{SZ}", f'$Y{F0}<>""', LIL), cf(f"N{F0}:N{SZ}", f"N($N{F0})<0", WARN)],
            "fills": [{"range": "B5:J5", "color": LAV}, {"range": "K5:N5", "color": EUC}, {"range": f"K{F0}:N{SZ}", "color": CALC}], "borders": [{"range": f"B5:N{SZ}", "color": BORDER}], "validations": [{"range": f"D{F0}:D{SZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}, {"range": f"I{F0}:I{SZ}", "type": "list_range", "source": f"{SET}!$B${CH0}:$B${CHZ}", "strict": False}, {"range": f"J{F0}:J{SZ}", "type": "list", "values": [TICK], "strict": False}],
            "number_formats": [{"range": f"B{F0}:B{SZ}", "format": DATE_FMT}, {"range": f"F{F0}:H{SZ}", "format": MONEY}], "text_styles": [note("B3", 10), dict(head("B5:N5"), wrap=True), {"range": f"B{F0}:C{SZ}", "align": "center"}, bold(f"D{F0}:D{SZ}", 10), {"range": f"E{F0}:I{SZ}", "align": "center"}, bold(f"J{F0}:J{SZ}", 12, EUC, "center"), {"range": f"K{F0}:M{SZ}", "align": "center"}, bold(f"N{F0}:N{SZ}", 10, None, "center")]}


def in_tab(data):
    TD = V["TODAY"]
    f = [cell("B3", "Weigh in ounces, count packaging by the piece. Bought another pack? Add 1 to Packs bought and update Use by.")]
    put(f, 5, "BCDEFGHIJKLMNO", ["Ingredient", "Type", "Counted in", "Amount per pack", "Price per pack", "Packs bought", "Low below", "Use by", "Cost for one", "Used", "Left", "How much is left", "Status", "Worth"])
    for k in range(NU):
        r = F0 + k
        put(f, r, "BCDEFGHI", data["ing"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        tot = f"{pos(f'E{r}')}*{pos(f'G{r}')}"
        d = okd(f"I{r}")
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"J{r}", w(f"IF(N(E{r})>0,ROUND({pos(f'F{r}')}/E{r},4),0)"), "$0.000"), cell(f"K{r}", w(f"ROUND(SUMIFS({rc('V')},{rc('T')},{k + 1}),1)"), "#,##0.0"), cell(f"L{r}", w(f"ROUND({tot}-K{r},1)"), "#,##0.0;-#,##0.0"), cell(f"M{r}", f'=IF(OR(S{r}="",{tot}=0),"",{bar10(f"MAX(0,L{r})/({tot})")})'),
              cell(f"N{r}", w(f'IF(N(E{r})<=0,"Add amount",IF(L{r}<=0,"Out",IF(IF({d},INT(I{r})<{TD},FALSE),"Out of date",IF(L{r}<N(H{r}),"Low",IF(IF({d},INT(I{r})<={TD}+{V["SOON"]},FALSE),"Use soon","Good")))))')), cell(f"O{r}", w(f"ROUND(MAX(0,L{r})*J{r},2)"), MONEY), cell(f"T{r}", w(f"ROUND((IF({tot}=0,0,MAX(-9,L{r}/({tot})))+10)*100000,0)*1000+{k + 1}"), "0")]
    z = UZ + 1
    f += [cell(f"B{z}", "Everything on the shelf"), cell(f"O{z}", f"=ROUND(SUM(O{F0}:O{UZ}),2)", MONEY)]
    s = f"N{F0}:N{UZ}"
    return {"name": IN_T, "columns": [], "hide_gridlines": True, "tab_color": LIL, "grid_rows": z + 1, "grid_cols": 20, "freeze": f"C{F0}", "column_widths": {"A": 2.5, "B": 27, "C": 13, "D": 13, "E": 16, "F": 15, "G": 14, "H": 12, "I": 14, "J": 13, "K": 11, "L": 11, "M": 18, "N": 14, "O": 12, "P": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:O2", "INGREDIENTS")], "formulas": f,
            "conditional_formats": [bad_input(f"E{F0}:H{UZ}"), bad_date(f"I{F0}:I{UZ}"), cf(f"B{F0}:B{UZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${UZ}=$S{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Low", LIL), eq(s, "Use soon", LIL), cf(s, f'$N{F0}<>""', WARN)], "fills": [{"range": "B5:I5", "color": LAV}, {"range": "J5:O5", "color": EUC}, {"range": f"J{F0}:O{UZ}", "color": CALC}, {"range": f"B{z}:O{z}", "color": LIL}], "borders": [{"range": f"B5:O{z}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{UZ}", "type": "list", "values": ["Base", "Oil", "Butter", "Wax", "Scent", "Add-in", "Preservative", "Packaging", "Other"], "strict": False}, {"range": f"D{F0}:D{UZ}", "type": "list", "values": ["oz", "each"], "strict": False}], "number_formats": [{"range": f"F{F0}:F{UZ}", "format": MONEY}, {"range": f"I{F0}:I{UZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:O5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:L{UZ}", "align": "center"}, bold(f"M{F0}:M{UZ}", 10, EUC), bold(s, 10, None, "center"), {"range": f"O{F0}:O{UZ}", "align": "center"}, bold(f"O{z}", 10, None, "center")]}


def rc_tab(data):
    f = [cell("B3", "One row for each ingredient, for one full batch. Add jars, boxes and labels the same way.")]
    put(f, 5, "BCDEFGH", ["Product", "Ingredient", "Amount in a batch", "Counted in", "Cost", "Share by weight", "Check"])
    for k in range(NR):
        r = F0 + k
        put(f, r, "BCD", data["rec"][k])
        i = lambda c: f"INDEX({ing(c)},MAX(1,T{r}))"
        ok = f"OR(S{r}=0,T{r}=0)"
        mk = f"INDEX({ca('D')},MAX(1,S{r}))"
        f += [cell(f"S{r}", f"={find(key(f'B{r}'), ca('T'))}", "0"), cell(f"T{r}", f"={find(key(f'C{r}'), ing('S'))}", "0"), cell(f"U{r}", f"=IF({ok},0,{pos(f'D{r}')})", "0.00"), cell(f"E{r}", f'=IF(T{r}=0,"",TRIM({i("D")}&""))'), cell(f"F{r}", f'=IF(U{r}=0,"",ROUND(U{r}*{i("J")},4))', MONEY), cell(f"W{r}", f'=IF(LOWER(E{r})="oz",U{r},0)', "0.00"),
              cell(f"G{r}", f'=IF(W{r}=0,"",ROUND(W{r}/SUMIFS({rc("W")},{rc("S")},S{r}),3))', "0.0%"), cell(f"H{r}", f'=IF(AND({key(f"B{r}")}="",{key(f"C{r}")}=""),"",IF(S{r}=0,"Check the product",IF(T{r}=0,"Check the ingredient",IF(U{r}=0,"Add the amount",IF(COUNTIFS({rc("S")},S{r},{rc("T")},T{r})>1,"Listed twice","Good")))))'),
              cell(f"V{r}", f"=IF(U{r}=0,0,IF(N({mk})<=0,0,U{r}*INDEX({ca('Z')},MAX(1,S{r}))/{mk}))", "0.00"), cell(f"X{r}", f'=IF(AND(S{r}>0,U{r}>0,S{r}={BA}!$S$5),{k + 1},"")', "0")]
    hid, s = list("STUVWX"), f"H{F0}:H{RZ}"
    return {"name": RC_T, "columns": [], "hide_gridlines": True, "tab_color": EUC, "grid_rows": RZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 28, "C": 27, "D": 18, "E": 13, "F": 12, "G": 17, "H": 22, "I": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:H2", "RECIPES")], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:D{RZ}"), eq(s, "Good", GOOD), cf(s, f'$H{F0}<>""', WARN)], "fills": [{"range": "B5:D5", "color": LAV}, {"range": "E5:H5", "color": EUC}, {"range": f"E{F0}:H{RZ}", "color": CALC}], "borders": [{"range": f"B5:H{RZ}", "color": BORDER}],
            "validations": [{"range": f"B{F0}:B{RZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}, {"range": f"C{F0}:C{RZ}", "type": "list_range", "source": f"{IN}!$B${F0}:$B${UZ}", "strict": False}],
            "text_styles": [note("B3", 10), head("B5:H5"), bold(f"B{F0}:B{RZ}", 10), {"range": f"C{F0}:G{RZ}", "align": "center"}, bold(s, 10, None, "center")]}


def end_price(x):
    e = V["END"]
    return f"IF({e}<0,ROUND({x},2),ROUND(INT({x})+{e}+IF(ROUND(INT({x})+{e},2)<ROUND({x},2),1,0),2))"


def pd_tab(data):
    f = [cell("B3", "Add the product here first, then its ingredients on Recipes. Profit is for an order of one, sold in your first shop.")]
    put(f, 5, "BCDEFGHI", ["Product", "Kind", "A batch makes", "Minutes per batch", "Days before sale", "Good for (months)", "Extras each", "Your price"])
    put(f, 5, "JKLMNOPQRS", ["Ingredients each", "Your time", "Spoiled", "Cost each", "Lowest price to charge", "Wholesale price", "Profit each", "Profit %", "Check", "Ready to sell"])
    FEE, FIX, LOSS = V["FEE"], f"({V['FIX']}+{V['PACK']})", V["LOSS"]
    for k in range(ND):
        r = F0 + k
        put(f, r, "BCDEFGHI", data["prod"][k])
        w = lambda x: f'=IF(U{r}=0,"",{x})'
        f += [cell(f"T{r}", f"={key(f'B{r}')}"), cell(f"W{r}", f'=IF(T{r}="",0,COUNTIFS({rc("S")},{k + 1},{rc("U")},0))', "0"), cell(f"V{r}", f"=SUMIFS({rc('F')},{rc('S')},{k + 1})", "0.00"), cell(f"AE{r}", f"=COUNTIF({rc('X')},\">0\")*0+COUNTIFS({rc('S')},{k + 1},{rc('U')},\">0\")", "0"), cell(f"U{r}", f'=IF(AND(T{r}<>"",W{r}=0,AE{r}>0,N(D{r})>0),1,0)', "0"),
              cell(f"J{r}", w(f"ROUND(V{r}/D{r},2)"), MONEY), cell(f"K{r}", w(f"ROUND({pos(f'E{r}')}/60*{V['PAY']}/D{r},2)"), MONEY), cell(f"L{r}", w(f"ROUND(J{r}*{LOSS}/(1-{LOSS}),2)"), MONEY), cell(f"M{r}", w(f"ROUND(J{r}+K{r}+L{r}+{pos(f'H{r}')},2)"), MONEY),
              cell(f"X{r}", f"=IF(OR(U{r}=0,ROUND(1-{FEE}-{V['MAR']},6)<0.05),0,(M{r}+{FIX})/(1-{FEE}-{V['MAR']}))", "0.00"), cell(f"N{r}", f'=IF(X{r}=0,"",{end_price(f"X{r}")})', MONEY), cell(f"Y{r}", f'=IF(T{r}="",0,IF(N(I{r})>0,I{r},N(N{r})))', "0.00"), cell(f"O{r}", f'=IF(Y{r}=0,"",ROUND(Y{r}*(1-{V["WS"]}),2))', MONEY),
              cell(f"P{r}", f'=IF(OR(U{r}=0,Y{r}=0),"",ROUND(Y{r}*(1-{FEE})-{FIX}-M{r},2))', M2N), cell(f"Q{r}", f'=IF(P{r}="","",ROUND(P{r}/Y{r},3))', "0%"),
              cell(f"R{r}", f'=IF(T{r}="","",IF(W{r}>0,"Check the recipe",IF(AE{r}=0,"Add the recipe",IF(N(D{r})<=0,"Add how many it makes",IF(P{r}="","Add a price",IF(P{r}<0,"Losing money",IF(Q{r}<{V["MAR"]}-0.02,"Price is low","Good")))))))')]
        S = lambda c, *a: f"SUMIFS({po(c)},{po('S')},{k + 1}" + "".join(f",{po(x)},{y}" for x, y in a) + ")"
        f += [cell(f"AA{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1})", "0"), cell(f"S{r}", f'=IF(T{r}="","",{S("U", ("V", 1))}-AA{r})', "0;-0"), cell(f"AF{r}", "=" + S("U", ("V", 0)), "0"), cell(f"Z{r}", "=" + S("W"), "0"),
              cell(f"AB{r}", f"=ROUND(SUMIFS({sa('N')},{sa('S')},{k + 1},{sa('X')},1),2)", "0"), cell(f"AC{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1},{sa('X')},1)", "0"), cell(f"AD{r}", f'=IF(AC{r}>0,AB{r}+(100-{k + 1})/1000000,"")', "0")]
    for x in f:
        if isinstance(x.get("formula"), str):
            x["formula"] = x["formula"].replace(f"COUNTIF({rc('X')},\">0\")*0+", "")
    s, hid = f"R{F0}:R{DZ}", ["T", "U", "V", "W", "X", "Y", "Z", "AA", "AB", "AC", "AD", "AE", "AF"]
    return {"name": PD_T, "columns": [], "hide_gridlines": True, "tab_color": LAV, "grid_rows": DZ + 1, "grid_cols": 33, "freeze": f"C{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 27, "C": 13, "D": 10, "E": 11, "F": 11, "G": 11, "H": 10, "I": 11, "J": 12, "K": 10, "L": 10, "M": 10, "N": 13, "O": 11, "P": 11, "Q": 10, "R": 23, "S": 10}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:S2", "PRODUCTS")], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:I{DZ}"), cf(f"B{F0}:B{DZ}", f'AND($T{F0}<>"",SUMPRODUCT(($T${F0}:$T${DZ}=$T{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Price is low", LIL), cf(s, f'$R{F0}<>""', WARN), cf(f"O{F0}:O{DZ}", f'AND($U{F0}=1,N($O{F0})<N($M{F0}))', WARN), cf(f"S{F0}:S{DZ}", f"N($S{F0})<0", WARN)],
            "fills": [{"range": "B5:I5", "color": LAV}, {"range": "J5:S5", "color": EUC}, {"range": f"J{F0}:S{DZ}", "color": CALC}, {"range": f"N{F0}:N{DZ}", "color": LIL_L}], "borders": [{"range": f"B5:S{DZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{DZ}", "type": "list", "values": ["Soap", "Scrub", "Body butter", "Lotion", "Lip care", "Bath", "Oil", "Other"], "strict": False}], "number_formats": [{"range": f"H{F0}:I{DZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), dict(head("B5:S5"), wrap=True), bold(f"B{F0}:B{DZ}", 10), {"range": f"C{F0}:H{DZ}", "align": "center"}, bold(f"I{F0}:I{DZ}", 10, EUC, "center"), {"range": f"J{F0}:L{DZ}", "align": "center"}, bold(f"M{F0}:R{DZ}", 10, None, "center"), {"range": f"S{F0}:S{DZ}", "align": "center"}]}


def ba_tab(data):
    b = data["b"]
    f = [cell("B3", "Pick a product and how many. You'll see what to weigh out and if you have enough.")]
    for k, (n, v) in enumerate([("Product", b["c"]), ("How many", b["n"]), ("Extra for spills", b["x"])]):
        put(f, 5 + k, "BC", [n, v])
    I = lambda c: f"INDEX({ca(c)},MAX(1,$S$5))"
    f += [cell("S5", f"={find(key('C5'), ca('T'))}", "0"), cell("S6", "=INT(MAX(0,N(C6)))", "0"), cell("S7", f"=IF(S5=0,0,{I('U')})", "0"), cell("S8", "=1+MAX(0,N(C7))", "0.00"), cell("S9", f"=IF(S7=0,0,S6/{I('D')})", "0.00")]
    put(f, 5, "EF", ["This batch", "Amount"])
    rows = [("Full batches", '=IF(S7=0,"",ROUND(S9,2))', "0.0#"), ("Weight of ingredients", f'=IF(S7=0,"",ROUND(SUMIFS({rc("W")},{rc("S")},S5)*S9*S8/16,2))', '0.00" lb"'), ("Hands-on time (hours)", f'=IF(S7=0,"",ROUND(S9*{pos(I("E"))}/60,1))', "0.0"), ("Cost with your time", f'=IF(S7=0,"",ROUND(S6*{I("M")},2))', MONEY), ("What it sells for", f'=IF(S7=0,"",ROUND(S6*{I("Y")},2))', MONEY), ("Ready to sell on", f'=IF(S7=0,"",{V["TODAY"]}+INT({pos(I("F"))}))', DATE_FMT)]
    for k, (n, x, fm) in enumerate(rows):
        f += [cell(f"E{6 + k}", n), cell(f"F{6 + k}", x, fm)]
    put(f, 14, "BCDEFGH", ["Ingredient", "You need", "In grams", "You have", "Left after", "Cost", "Check"])
    for k in range(NB):
        r = B0 + k
        i = lambda c: f"INDEX({ing(c)},MAX(1,T{r}))"
        l = lambda c: f"INDEX({rc(c)},MAX(1,S{r}))"
        w = lambda x: f'=IF(S{r}=0,"",{x})'
        f += [cell(f"S{r}", f"=IF(OR($S$7=0,COUNT({rc('X')})<{k + 1}),0,SMALL({rc('X')},{k + 1}))", "0"), cell(f"T{r}", f"=IF(S{r}=0,0,{l('T')})", "0"), cell(f"U{r}", f"=IF(S{r}=0,0,IF({l('W')}>0,1,0))", "0"), cell(f"B{r}", w(i("B"))), cell(f"C{r}", w(f"IF(U{r}=1,ROUNDUP(ROUND({l('U')}*$S$9*$S$8,6),1),ROUNDUP(ROUND({l('U')}*$S$9,6),0))"), "#,##0.0"), cell(f"D{r}", w(f'IF(U{r}=1,ROUND({l("U")}*$S$9*$S$8*28.3495,0),"-")'), "#,##0"),
              cell(f"E{r}", w(f"MAX(0,N({i('L')}))"), "#,##0.0"), cell(f"F{r}", w(f"ROUND(E{r}-C{r},1)"), "#,##0.0;-#,##0.0"), cell(f"G{r}", w(f"ROUND(C{r}*{i('J')},2)"), MONEY), cell(f"H{r}", w(f'IF({i("N")}="Out of date","Out of date",IF(F{r}<0,"Buy more","Enough"))'))]
    h = f"H{B0}:H{BZ}"
    f.append(cell("B9", f'=IF(S5=0,"Pick a product from your list.",IF(S7=0,"Finish this product on Products and Recipes.",IF(S6=0,"Add how many you want to make.",IF({I("AE")}>{NB},"This recipe is long. Only the first {NB} rows show.",IF(COUNTIF({h},"Buy more")>0,"You need more of "&COUNTIF({h},"Buy more")&IF(COUNTIF({h},"Buy more")=1," ingredient."," ingredients."),IF(COUNTIF({h},"Out of date")>0,"Something is out of date.","You have everything you need."))))))'))
    f.append(cell(f"B{BZ + 1}", "Weights are in ounces and grams. Packaging is by the piece and doesn't get the extra."))
    return {"name": BA_T, "columns": [], "hide_gridlines": True, "tab_color": LIL, "grid_rows": BZ + 4, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 30, "C": 26, "D": 13, "E": 24, "F": 15, "G": 13, "H": 15, "I": 3, "J": 14, "K": 14, "L": 14, "M": 14, "S": 3, "T": 3, "U": 3}, "hidden_columns": ["S", "T", "U"], "section_bars": [title("B2:H2", "BATCH PLANNER"), sub("J2:M2", "WHERE THE COST GOES", "center", LIL)], "formulas": f,
            "conditional_formats": [bad_input("C6:C7"), cf("C5", 'AND($C$5<>"",$S$5=0)', WARN), cf("B9:C9", 'LEFT($B$9,8)="You have"', GOOD), cf("B9:C9", '$B$9<>""', LIL), eq(h, "Enough", GOOD), cf(h, f'$H{B0}<>""', WARN)],
            "fills": [{"range": "E5:F5", "color": EUC}, {"range": "E6:F11", "color": CALC}, {"range": "B14:H14", "color": LAV}, {"range": f"B{B0}:H{BZ}", "color": CALC}, {"range": f"C{B0}:D{BZ}", "color": LIL_L}], "borders": [{"range": "B5:C7", "color": BORDER}, {"range": "E5:F11", "color": BORDER}, {"range": f"B14:H{BZ}", "color": BORDER}],
            "validations": [{"range": "C5", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": [{"range": "C7", "format": "0%"}],
            "text_styles": [note("B3", 10), bold("B5:B7", 10), bold("C5:C7", 12, EUC, "center"), bold("B9", 11), head("E5:F5"), bold("E6:E11", 10), bold("F6:F11", 10, None, "center"), head("B14:H14"), bold(f"B{B0}:B{BZ}", 10), bold(f"C{B0}:D{BZ}", 12, None, "center"), {"range": f"E{B0}:G{BZ}", "align": "center"}, bold(h, 10, None, "center"), note(f"B{BZ + 1}", 9)],
            "charts": [{"type": "barh", "anchor": "J4", "data": f"{BA_T}!G14:G{B0 + 9}", "categories": f"{BA_T}!B{B0}:B{B0 + 9}", "width": 10.5, "height": 9.5, "colors": [EUC], "legend": False}]}


def po_tab(data):
    f = [cell("B3", "One row for each batch. Write the batch code on your labels. Status counts the top rows as sold first.")]
    put(f, 5, "BCDEFGHIJK", ["Date made", "Product", "Good ones", "Spoiled", "Batch code", "Ready on", "Use by", "Status", "What it cost", "Lost to spoiled"])
    TD = V["TODAY"]
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDE", data["log"][k])
        i = lambda c: f"N(INDEX({ca(c)},MAX(1,S{r})))"
        f += [cell(f"Y{r}", f'=IF(T{r}<=1,"",UPPER(LEFT(SUBSTITUTE(TRIM(C{r})," ",""),3))&"-"&TEXT(B{r},"yymmdd"))'), cell(f"S{r}", f"={find(key(f'C{r}'), ca('T'))}", "0"), cell(f"U{r}", f"=IF(S{r}=0,0,{pos(f'D{r}')})", "0"), cell(f"W{r}", f"=IF(S{r}=0,0,U{r}+{pos(f'E{r}')})", "0"), cell(f"T{r}", f"=IF(W{r}=0,0,IF({okd(f'B{r}')},YEAR(B{r})*100+MONTH(B{r}),1))", "0"),
              cell(f"F{r}", f'=IF(T{r}<=1,"",Y{r}&IF(SUMPRODUCT((Y${F0}:Y{r}=Y{r})*1)>1,"-"&SUMPRODUCT((Y${F0}:Y{r}=Y{r})*1),""))'), cell(f"G{r}", f'=IF(T{r}<=1,"",INT(B{r})+INT(MAX(0,{i("F")})))', DATE_FMT), cell(f"H{r}", f'=IF(T{r}<=1,"",IF({i("G")}<=0,"",EDATE(INT(B{r}),INT({i("G")}))))', DATE_FMT), cell(f"V{r}", f"=IF(N(G{r})>{TD},0,1)", "0"),
              cell(f"I{r}", f'=IF(W{r}=0,"",IF(T{r}=1,"Add a date",IF(U{r}=0,"All spoiled",IF(SUMIFS(U${F0}:U{r},S${F0}:S{r},S{r})<={i("AA")},"Sold out",IF(IF(N(H{r})>0,H{r}<{TD},FALSE),"Past its date",IF(V{r}=0,"Not ready",IF(IF(N(H{r})>0,H{r}<={TD}+{V["SOON"]},FALSE),"Use soon","Ready")))))))'),
              cell(f"J{r}", f'=IF(W{r}=0,"",ROUND(W{r}*{i("M")},2))', MONEY), cell(f"K{r}", f'=IF(W{r}=0,"",ROUND((W{r}-U{r})*{i("M")},2))', MONEY), cell(f"X{r}", f'=IF(AND(V{r}=0,U{r}>0),G{r}*1000+{k + 1},"")', "0")]
    hid = list("STUVWXY")
    s = f"I{F0}:I{LZ}"
    return {"name": PO_T, "columns": [], "hide_gridlines": True, "tab_color": EUC, "grid_rows": LZ + 1, "grid_cols": 25, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 28, "D": 12, "E": 10, "F": 16, "G": 15, "H": 15, "I": 15, "J": 14, "K": 16, "L": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:K2", "BATCH LOG")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{LZ}"), cf(f"B{F0}:B{LZ}", f'AND($B{F0}="",$C{F0}<>"")', WARN), cf(f"C{F0}:C{LZ}", f'AND($C{F0}<>"",$S{F0}=0)', WARN), bad_input(f"D{F0}:E{LZ}"), cf(f"E{F0}:E{LZ}", f"N($E{F0})>0", LIL), eq(s, "Ready", GOOD), eq(s, "Sold out", LAV_L), eq(s, "Not ready", LIL), eq(s, "Use soon", LIL), cf(s, f'$I{F0}<>""', WARN)], "fills": [{"range": "B5:E5", "color": LAV}, {"range": "F5:K5", "color": EUC}, {"range": f"F{F0}:K{LZ}", "color": CALC}], "borders": [{"range": f"B5:K{LZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{LZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{LZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:K5"), {"range": f"B{F0}:B{LZ}", "align": "center"}, bold(f"C{F0}:C{LZ}", 10), {"range": f"D{F0}:H{LZ}", "align": "center"}, bold(s, 10, None, "center"), {"range": f"J{F0}:K{LZ}", "align": "center"}]}


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Everything here is for "&{Y}&". Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Order rows", "Items sold", "Sales", "Fees", "Costs", "Profit", "Profit %", "Items made", "Spoiled", "Spoiled %"])
    S = lambda c, m: f"SUMIFS({sa(c)},{sa('W')},{m})"
    for m in range(1, 13):
        r = 5 + m
        L = lambda c: f"SUMIFS({po(c)},{po('T')},{Y}*100+{m})"
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", f"=COUNTIF({sa('W')},{m})", "0"), cell(f"D{r}", "=" + S("V", m), "0")] + [cell(f"{c}{r}", f"=ROUND({S(x, m)},2)", MN) for c, x in (("E", "K"), ("F", "L"), ("G", "M"), ("H", "N"))]
        f += [cell(f"I{r}", f'=IF(E{r}=0,"",ROUND(H{r}/E{r},3))', "0%"), cell(f"J{r}", "=" + L("U"), "#,##0"), cell(f"K{r}", f"={L('W')}-J{r}", "#,##0"), cell(f"L{r}", f'=IF(J{r}+K{r}=0,"",ROUND(K{r}/(J{r}+K{r}),3))', "0%"), cell(f"U{r}", f"=E{r}", MN), cell(f"V{r}", f"=H{r}", MN)]
    f += [cell("U5", "Sales"), cell("V5", "Profit"), cell("B18", "Year")] + [cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", fm) for c, fm in (("C", "0"), ("D", "0"), ("E", MN), ("F", MN), ("G", MN), ("H", MN), ("J", "#,##0"), ("K", "#,##0"))]
    f += [cell("I18", '=IF(E18=0,"",ROUND(H18/E18,3))', "0%"), cell("L18", '=IF(J18+K18=0,"",ROUND(K18/(J18+K18),3))', "0%")]
    put(f, 21, "BCDEF", ["Best products", "Sold", "Profit", "Per item", "Ready to sell"])
    for k in range(10):
        r = 22 + k
        i = lambda c: f"INDEX({ca(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({ca('AD')})<{k + 1},0,MATCH(LARGE({ca('AD')},{k + 1}),{ca('AD')},0))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("AC")})', "0"), cell(f"D{r}", f'=IF($S{r}=0,"",{i("AB")})', MN), cell(f"E{r}", f'=IF($S{r}=0,"",ROUND(D{r}/C{r},2))', M2N), cell(f"F{r}", f'=IF($S{r}=0,"",{i("S")})', "0;-0")]
    put(f, 21, "HIJK", ["Where you sell", "Sales", "Profit", "Profit %"])
    for k in range(NC):
        r = 22 + k
        q = lambda c: f"ROUND(SUMIFS({sa(c)},{sa('T')},{k + 1},{sa('X')},1),2)"
        kk = f"{SET}!S{CH0 + k}"
        f += [cell(f"H{r}", f'=TRIM({SET}!B{CH0 + k}&"")'), cell(f"I{r}", f'=IF({kk}="","",{q("K")})', MN), cell(f"J{r}", f'=IF({kk}="","",{q("N")})', MN), cell(f"K{r}", f'=IF(N(I{r})=0,"",ROUND(J{r}/I{r},3))', "0%")]
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": LAV, "grid_rows": 53, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 28, "C": 12, "D": 13, "E": 12, "F": 14, "G": 12, "H": 18, "I": 12, "J": 14, "K": 12, "L": 12, "M": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:F20", "WHAT EARNS THE MOST", "left", LIL_L), sub("H20:K20", "BY SHOP", "left", EUC_L), sub("B33:F33", "SALES AND PROFIT", "left", LAV_L), sub("H33:L33", "ITEMS MADE", "left", LIL_L)], "formulas": f,
            "conditional_formats": [cf("H6:H18", "N($H6)<0", WARN), cf("D22:F31", "N(D22)<0", WARN)], "fills": [{"range": "B5:L5", "color": LAV}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": LIL}, {"range": "B21:F21", "color": EUC}, {"range": "B22:F31", "color": CALC}, {"range": "H21:K21", "color": EUC}, {"range": "H22:K27", "color": CALC}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:F31", "color": BORDER}, {"range": "H21:K27", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("B21:F21"), head("H21:K21"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), bold("B22:B31", 10), {"range": "C22:F31", "align": "center"}, bold("H22:H27", 10), {"range": "I22:K27", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B34", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 14, "height": 7.6, "colors": [LIL, EUC]}, {"type": "bar", "anchor": "H34", "data": f"{MO_T}!J5:K17", "categories": f"{MO_T}!B6:B17", "width": 12.5, "height": 7.6, "colors": [LAV, LIL]}]}


def dash_tab(data):
    ks = [kpi("B5", "SALES THIS YEAR", f"={MO}!E18", MN, EUC), kpi("D5", "PROFIT", f"={MO}!H18", MN, LAV), kpi("F5", "PROFIT %", f'=IF({MO}!I18="","-",{MO}!I18)', "0%", LIL), kpi("H5", "ORDERS TO SEND", "=R5", "0", EUC),
          kpi("B9", "READY TO SELL", f"=SUM({ca('S')})", "#,##0;-#,##0", LAV), kpi("D9", "NOT READY YET", f"=SUM({ca('AF')})", "#,##0", LIL), kpi("F9", "ITEMS MADE", f"={MO}!J18+{MO}!K18", "#,##0", EUC), kpi("H9", "INGREDIENTS TO BUY", "=R6", "0", LAV)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&TEXT({V["TODAY"]},"mmmm d, yyyy")'), cell("R4", f'=COUNTIF({ca("R")},"Losing money")', "0"), cell("R5", f"=COUNT({sa('Y')})", "0"), cell("R6", f'=COUNTIF({ing("N")},"Low")+COUNTIF({ing("N")},"Out")+COUNTIF({ing("N")},"Out of date")', "0"), cell("R7", f'=SUMPRODUCT(({ca("T")}<>"")*1)', "0"),
         cell("B13", f'=IF(R7=0,"Add your first product on Products.",IF(R4>0,{pl("R4", "product is", "products are")}&" losing money. See Products.",IF(R5>0,{pl("R5", "order", "orders")}&" to send. See the list below.",IF(R6>0,{pl("R6", "ingredient needs", "ingredients need")}&" buying. See Ingredients.","All sent and stocked. Nice work!"))))')]
    put(f, 16, "BCDE", ["Product", "Order", "How many", "Ordered"])
    put(f, 16, "GHI", ["Ingredient", "Left", "Status"])
    put(f, 28, "BCDE", ["Product", "How many", "Made", "Ready on"])
    put(f, 28, "GHI", ["Product", "Sold", "Profit"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({sa(c)},$S{r})"
        j = lambda c: f"INDEX({ing(c)},$T{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({sa('Y')})<{k + 1},0,MOD(SMALL({sa('Y')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("D")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("E")})', "0"), cell(f"E{r}", f'=IF($S{r}=0,"",IF({okd(i("B"))},INT({i("B")}),"No date"))', "mmm d"),
              cell(f"T{r}", f"=IF(COUNT({ing('T')})<{k + 1},0,MOD(SMALL({ing('T')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{j("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{j("L")})', "#,##0.0;-#,##0.0"), cell(f"I{r}", f'=IF($T{r}=0,"",{j("N")})')]
    for k in range(7):
        r = 29 + k
        i = lambda c: f"INDEX({po(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({po('X')})<{k + 1},0,MOD(SMALL({po('X')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("U")})', "0"), cell(f"D{r}", f'=IF($S{r}=0,"",INT({i("B")}))', "mmm d"), cell(f"E{r}", f'=IF($S{r}=0,"",{i("G")})', "mmm d")]
        f += [cell(f"{a}{r}", f"={MO}!{b}{22 + k}", fm) for a, b, fm in (("G", "B", None), ("H", "C", "0"), ("I", "D", MN))]
    f = [{a: b for a, b in x.items() if b is not None} for x in f]
    y, s = 37, "I17:I25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": LAV, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 17, "D": 14, "E": 22, "F": 14, "G": 30, "H": 14, "I": 16, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY SOAP & SKINCARE SHOP"), sub("B15:E15", "ORDERS TO SEND"), sub("G15:I15", "INGREDIENTS, LOWEST FIRST", "left", LIL_L), sub("B27:E27", "NOT READY YET", "left", LIL_L), sub("G27:I27", "WHAT EARNS THE MOST", "left", EUC_L), sub(f"B{y}:E{y}", "SALES AND PROFIT", "left", EUC_L), sub(f"G{y}:I{y}", "ITEMS MADE", "left", LAV_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$7=0,$R$4>0)", WARN), cf("B13:I13", "$R$5+$R$6>0", LIL_L), cf("B13:I13", '$B$13<>""', GOOD), eq(s, "Good", GOOD), eq(s, "Low", LIL), eq(s, "Use soon", LIL), cf(s, '$I17<>""', WARN)],
            "fills": [{"range": "B16:E16", "color": LAV}, {"range": "G16:I16", "color": EUC}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}, {"range": "B28:E28", "color": EUC}, {"range": "G28:I28", "color": LAV}, {"range": "B29:E35", "color": CALC}, {"range": "G29:I35", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("B16:E25", "G16:I25", "B28:E35", "G28:I35")],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), head("B28:E28"), head("G28:I28"), bold("B17:B25", 10), {"range": "C17:E25", "align": "center"}, bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center"), bold("B29:B35", 10), {"range": "C29:E35", "align": "center"}, bold("G29:G35", 10), {"range": "H29:I35", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 15.5, "height": 7.6, "colors": [LIL, EUC]}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{MO_T}!J5:K17", "categories": f"{MO_T}!B6:B17", "width": 11.8, "height": 7.6, "colors": [LAV, LIL]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, in_tab, rc_tab, pd_tab, ba_tab, po_tab, sa_tab, mo_tab)]
    return {"filename": "Soap & Skincare Pricing & Profit", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": EUC, "section_colors": [LAV, LIL_L, EUC_L], "chart_palette": [LAV, LIL, EUC]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
