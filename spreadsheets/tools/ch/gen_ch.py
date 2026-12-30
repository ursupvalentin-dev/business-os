"""Sheetsmith spec generator: Crochet Business Pricing & Profit (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

GRN, ROS, BLU, GRN_L, ROS_L, BLU_L, WHITE = "3E5C4C", "B9566E", "F2D588", "E4EDE7", "F8E3E7", "FDF5DF", "FFFFFF"
C.configure(INK="26332C", DARK=(GRN, ROS), MAIN=GRN, SUBC=GRN_L, BORDER="DDE2DC", CALC="F9FAF7")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, YR_T, IT_T, PC_T, CU_T, ML_T, SA_T, MO_T = ("Start Here", "Dashboard", "Setup", "Yarn Stash", "Items", "Price Check", "Custom Orders", "Make Log", "Sales", "Monthly")
SET, YR, CA, PC, CU, ML, SA, MO = (f"'{t}'" for t in (SET_T, YR_T, IT_T, PC_T, CU_T, ML_T, SA_T, MO_T))
F0, NU, ND, NQ, NL, NS, NC = 6, 60, 50, 60, 300, 300, 6
UZ, DZ, QZ, LZ, SZ = (F0 + n - 1 for n in (NU, ND, NQ, NL, NS))
CH0 = 16
CHZ = CH0 + NC - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "TODAY", "YR", "PAY", "MAR", "END", "PACK", "FEE", "FIX"])}
TICK, M0, MN, M2N = "✓", "$#,##0", "$#,##0;-$#,##0", "$#,##0.00;-$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z: (lambda c: f"{s}!${c}${F0}:${c}${z}")
yr, ca, cu, ml, sa = rng(YR, UZ), rng(CA, DZ), rng(CU, QZ), rng(ML, LZ), rng(SA, SZ)
CHK = f"{SET}!$S${CH0}:$S${CHZ}"
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'
pos = lambda x: f"MAX(0,N({x}))"


def default_data():
    X = TICK
    yarn = [("Cotton, sage", "Cotton", "Worsted", 200, 5.5, 5, 150), ("Cotton, cream", "Cotton", "Worsted", 200, 5.5, 5, 150), ("Cotton, rust", "Cotton", "Worsted", 200, 5.5, 3, 150), ("Chenille, honey", "Chenille", "Bulky", 130, 7, 5, 130), ("Chenille, black", "Chenille", "Bulky", 130, 7, 2, 100), ("Chenille, cocoa", "Chenille", "Bulky", 130, 7, 6, 130), ("Soft acrylic, blush", "Acrylic", "Worsted", 315, 6.5, 5, 300), ("Soft acrylic, gray", "Acrylic", "Worsted", 315, 6.5, 5, 300), ("Wool blend, forest", "Blend", "Bulky", 110, 9, 8, 110), ("Baby blend, white", "Bamboo", "DK", 280, 8, 4, 200)]
    items = [("Bumblebee plush", "Chenille, honey", 40, "Chenille, black", 18, .8, .75, 20), ("Teddy bear plush", "Chenille, cocoa", 120, None, None, 2.5, 1.6, 50), ("Bucket hat", "Cotton, sage", 150, "Cotton, cream", 20, 2, 0, 38), ("Market bag", "Cotton, cream", 180, None, None, 2.4, .5, 45), ("Coasters, set of 4", "Cotton, rust", 60, None, None, .9, .2, 18), ("Chunky beanie", "Wool blend, forest", 90, None, None, 1.2, 1.25, 32), ("Baby booties", "Baby blend, white", 65, None, None, 1.1, .3, 22), ("Baby blanket", "Soft acrylic, blush", 900, None, None, 13, .5, 145), ("Ear warmer", "Soft acrylic, gray", 85, None, None, .8, .4, 18), ("Scrunchie", "Soft acrylic, blush", 25, None, None, .25, .3, 7), ("Plant hanger", "Cotton, cream", 70, None, None, 1, .9, None)]
    d = lambda m, a: (2027, m, a)
    cust = [("Dana", "Baby blanket in gray", d(3, 20), "Soft acrylic, gray", 850, 12, .5, 190, 190, d(3, 16)), ("Priya", "Pair of matching beanies", d(4, 12), "Wool blend, forest", 180, 2.5, 2.5, 60, 60, d(4, 9)), ("Marcus", "Large bear with a scarf", d(5, 25), "Chenille, cocoa", 170, 4, 3, 85, 40, d(5, 24)), ("Elena", "Wedding basket", d(6, 10), "Cotton, cream", 140, 3, 2, 62, 30, None), ("Sam", "Six coasters, rust", d(6, 16), "Cotton, rust", 90, 1.4, .3, 27, 27, None), ("Tori", "Bumblebee mobile", d(7, 2), "Chenille, honey", 150, 4.5, 6, 98, 45, None), ("Lee", "Blush throw", None, "Soft acrylic, blush", 1300, 18, .5, None, None, None)]
    log = [(d(1, 8), "Bumblebee plush", 4, 3.4), (d(1, 15), "Scrunchie", 12, 2.8), (d(1, 24), "Chunky beanie", 4, 4.6), (d(2, 5), "Teddy bear plush", 2, 5.6), (d(2, 14), "Bucket hat", 2, 4.1), (d(2, 26), "Ear warmer", 5, 3.5), (d(3, 4), "Coasters, set of 4", 4, 3.5), (d(3, 11), "Market bag", 2, 5), (d(3, 28), "Bumblebee plush", 4, 3), (d(4, 3), "Baby booties", 4, 4.5), (d(4, 20), "Baby blanket", 1, 14.5), (d(5, 2), "Teddy bear plush", 2, 4.8), (d(5, 9), "Bucket hat", 1, 2.2), (d(5, 18), "Scrunchie", 10, 2.4), (d(5, 30), "Market bag", 1, 2.3), (d(6, 6), "Bumblebee plush", 3, 2.2)]
    s = [((1, 20), "Bumblebee plush", 2, 1), ((1, 29), "Chunky beanie", 2, 1), ((2, 8), "Scrunchie", 6, 2), ((2, 13), "Teddy bear plush", 1, 1), ((2, 20), "Bumblebee plush", 2, 1), ((3, 2), "Ear warmer", 2, 1), ((3, 9), "Bucket hat", 1, 1), ((3, 20), "Coasters, set of 4", 2, 2), ((3, 20), "Scrunchie", 5, 2), ((4, 3), "Market bag", 1, 1), ((4, 11), "Bumblebee plush", 3, 1), ((4, 24), "Baby booties", 2, 1), ((5, 1), "Baby blanket", 1, 1), ((5, 8), "Teddy bear plush", 2, 2), ((5, 8), "Chunky beanie", 1, 2), ((5, 15), "Coasters, set of 4", 1, 1), ((5, 27), "Scrunchie", 6, 1), ((6, 5), "Bucket hat", 1, 1), ((6, 9), "Bumblebee plush", 2, 1), ((6, 11), "Baby booties", 1, 1)]
    ch = [None, "Online shop", "Craft fair", "Friends"]
    sales = [(d(*a), f"#{301 + i}", b, q, None, 5 if c == 1 else None, 5.2 if c == 1 else None, ch[c], X if i < 18 else None) for i, (a, b, q, c) in enumerate(s)]
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Loop & Honey", "today": (2027, 6, 12), "year": 2027, "pay": 12, "mar": .1, "end": 0, "pack": 1.1, "ch": pad([("Online shop", .095, .45), ("Craft fair", .026, .1), ("Friends", 0, 0)], NC, 3), "yarn": pad(yarn, NU, 7), "items": pad(items, ND, 8), "cust": pad(cust, NQ, 10), "log": pad(log, NL, 4), "sales": pad(sales, NS, 9), "p": {"i": "Baby blanket", "o": 130, "y": .15, "m": 3}}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: what your time is worth, the profit you want and your shop fees.", "2. Yarn Stash: your yarn by color. Yards go down as you finish things.", "3. Items: yards and hours for each thing you make. You get the lowest price to charge.", "4. Price Check: compare four ways to price one item, and see what you'd earn an hour.", "5. Custom Orders: due dates, deposits and what's still owed.", "6. Make Log: log what you finish and how long it took.", "7. Sales: log each order to see your true profit.", "8. Monthly: your year, month by month."]
    tips = [("You earn per hour", "What's left for you after yarn, extras, packaging and fees, for each hour."), ("Below your pay", "It makes money, but less an hour than you asked for on Setup."), ("Pay and profit", "Profit is on top of your pay. Add the two and that's what you keep."), ("Yards", "It's on the yarn label. No label? Weigh what you used and work it out from a full skein."), ("Extras", "Safety eyes, stuffing, buttons and tags."), ("The example", "Items, prices and fees are made up to show how it works."), ("Start fresh", "Clear the white cells on each tab, then type your own.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: good price, or plenty left."), (BLU, "Honey: running low, a low price, or due soon."), (WARN, "Red: losing money, late, or something to check.")]
    return C.start_tab(START, "CROCHET PRICING & PROFIT", "Know what your work is worth.", steps, tips, colors, "Thank you for your purchase! Happy crocheting.", GRN, ROS, ROS_L, ROS)


def set_tab(data):
    rows = [("Shop name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Clear this to use today's date."), ("Year to show", "year", "0", "Used on Dashboard and Monthly."), ("Your pay per hour", "pay", MONEY, "What you want to earn for each hour you crochet."), ("Profit on top", "mar", "0%", "Extra for the shop after yarn, fees and your pay. 10% is a gentle start."), ("Price ending", "end", "0.00", "0 gives whole dollars, 0.99 gives $17.99. Leave blank for exact prices."), ("Packaging per order", "pack", MONEY, "Mailer, tissue, tag and card.")]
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
    vals = ['=TRIM(C5&"")', f"=IF({okd('C6')},INT(C6),TODAY())", "=IF(N(C7)>=1900,INT(C7),YEAR(R5))", "=MAX(0,N(C8))", "=MAX(0,N(C9))", "=IF(ISNUMBER(C10),MIN(0.99,MAX(0,C10)),-1)", "=MAX(0,N(C11))", f"=MIN(1,MAX(0,N(C{CH0})))", f"=MAX(0,N(D{CH0}))"]
    f += [cell(f"R{4 + i}", v, "0") for i, v in enumerate(vals)]
    f += [cell(f"B{CHZ + 1}", "The first shop is used to price your items."), cell("B13", '=IF(ROUND(R11+R8,6)>=0.95,"Your fees and profit add up to almost the whole price. Lower one of them.","")')]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": GRN, "grid_rows": CHZ + 4, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 24, "D": 66, "E": 2.5, "R": 10, "S": 10}, "hidden_columns": ["R", "S"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C9"), bad_input("C11"), bad_input(f"C{CH0}:D{CHZ}"), cf("B13:D13", '$B$13<>""', WARN)], "validations": [{"range": "C10", "type": "list", "values": ["0.99", "0.95", "0.50", "0"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": BLU_L}, {"range": f"B{CH0 - 1}:D{CH0 - 1}", "color": BLU_L}], "borders": [{"range": "B4:D11", "color": BORDER}, {"range": f"B{CH0 - 1}:D{CHZ}", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B{CH0 - 1}:D{CH0 - 1}", 10, None, "center"), bold("B5:B11", 10), bold("C5:C11", 11, ROS, "center"), note("D5:D11", 9), bold(f"B{CH0}:B{CHZ}", 10), bold(f"C{CH0}:D{CHZ}", 11, ROS, "center"), note(f"B{CHZ + 1}", 9), bold("B13", 10)]}


def sa_tab(data):
    f = [cell("B3", "One row per order. Packaging and the order fee count once on each row. Leave Price blank to use the one on Items.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Date", "Order", "Item", "How many", "Price each", "Shipping paid by customer", "Shipping you paid", "Where", "Sent", "Sales", "Fees", "Costs", "Profit"])
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["sales"][k])
        w = lambda x: f'=IF(S{r}*V{r}=0,"",{x})'
        f += [cell(f"S{r}", f"={find(key(f'D{r}'), ca('T'))}", "0"), cell(f"T{r}", f'=IF({key(f"I{r}")}="",1,{find(key(f"I{r}"), CHK)})', "0"), cell(f"V{r}", f"=IF(S{r}=0,0,MAX(0,N(E{r})))", "0"), cell(f"X{r}", f"=IF(AND(V{r}>0,{okd(f'B{r}')}),IF(YEAR(B{r})={V['YR']},1,0),0)", "0"), cell(f"W{r}", f"=IF(X{r}=1,MONTH(B{r}),0)", "0"),
              cell(f"K{r}", w(f"ROUND(V{r}*IF(ISNUMBER(F{r}),MAX(0,F{r}),INDEX({ca('Y')},S{r}))+MAX(0,N(G{r})),2)"), MONEY), cell(f"L{r}", w(f"IF(T{r}=0,0,ROUND(K{r}*MAX(0,N(INDEX({SET}!$C${CH0}:$C${CHZ},T{r})))+MAX(0,N(INDEX({SET}!$D${CH0}:$D${CHZ},T{r}))),2))"), MONEY), cell(f"M{r}", w(f"ROUND(V{r}*N(INDEX({ca('L')},S{r}))+{V['PACK']}+MAX(0,N(H{r})),2)"), MONEY), cell(f"N{r}", w(f"ROUND(K{r}-L{r}-M{r},2)"), M2N),
              cell(f"Z{r}", f"=IF(X{r}=1,ROUND(V{r}*N(INDEX({ca('K')},MAX(1,S{r}))),2),0)", "0.00"), cell(f"Y{r}", f'=IF(AND(V{r}>0,NOT({tick(f"J{r}")})),IF({okd(f"B{r}")},INT(B{r}),99999)*1000+{k + 1},"")', "0")]
    hid = list("STVWXYZ")
    return {"name": SA_T, "columns": [], "hide_gridlines": True, "tab_color": ROS, "grid_rows": SZ + 1, "grid_cols": 26, "freeze": f"A{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 14, "C": 13, "D": 24, "E": 10, "F": 11, "G": 16, "H": 13, "I": 16, "J": 8, "K": 12, "L": 11, "M": 11, "N": 12, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:N2", "SALES")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{SZ}"), cf(f"B{F0}:B{SZ}", f'AND($B{F0}="",$D{F0}<>"")', WARN), cf(f"D{F0}:D{SZ}", f'AND($D{F0}<>"",$S{F0}=0)', WARN), cf(f"E{F0}:E{SZ}", f'AND($D{F0}<>"",N($E{F0})<=0)', WARN), bad_input(f"F{F0}:H{SZ}"), cf(f"I{F0}:I{SZ}", f"$T{F0}=0", WARN), cf(f"J{F0}:J{SZ}", f'$Y{F0}<>""', BLU), cf(f"N{F0}:N{SZ}", f"N($N{F0})<0", WARN)],
            "fills": [{"range": "B5:J5", "color": GRN}, {"range": "K5:N5", "color": ROS}, {"range": f"K{F0}:N{SZ}", "color": CALC}], "borders": [{"range": f"B5:N{SZ}", "color": BORDER}], "validations": [{"range": f"D{F0}:D{SZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}, {"range": f"I{F0}:I{SZ}", "type": "list_range", "source": f"{SET}!$B${CH0}:$B${CHZ}", "strict": False}, {"range": f"J{F0}:J{SZ}", "type": "list", "values": [TICK], "strict": False}],
            "number_formats": [{"range": f"B{F0}:B{SZ}", "format": DATE_FMT}, {"range": f"F{F0}:H{SZ}", "format": MONEY}], "text_styles": [note("B3", 10), dict(head("B5:N5"), wrap=True), {"range": f"B{F0}:C{SZ}", "align": "center"}, bold(f"D{F0}:D{SZ}", 10), {"range": f"E{F0}:I{SZ}", "align": "center"}, bold(f"J{F0}:J{SZ}", 12, ROS, "center"), {"range": f"K{F0}:M{SZ}", "align": "center"}, bold(f"N{F0}:N{SZ}", 10, None, "center")]}


def yr_tab(data):
    f = [cell("B3", "Give each color its own row and name. Bought another skein? Add 1 to Skeins bought.")]
    put(f, 5, "BCDEFGHIJKLMNO", ["Yarn", "Fiber", "Weight", "Yards per skein", "Price per skein", "Skeins bought", "Low below (yards)", "Cost per yard", "Yards used", "Yards left", "Skeins left", "How much is left", "Status", "Worth"])
    use = [(ca, "AE", "U"), (ca, "AF", "V"), (cu, "Y", "S")]
    for k in range(NU):
        r = F0 + k
        put(f, r, "BCDEFGH", data["yarn"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        tot = f"{pos(f'E{r}')}*{pos(f'G{r}')}"
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"I{r}", w(f"IF(N(E{r})>0,ROUND({pos(f'F{r}')}/E{r},4),0)"), "$0.000"), cell(f"J{r}", w("ROUND(" + "+".join(f"SUMIFS({t(a)},{t(b)},{k + 1})" for t, a, b in use) + ",0)"), "#,##0"), cell(f"K{r}", w(f"ROUND({tot}-J{r},0)"), "#,##0;-#,##0"), cell(f"L{r}", w(f"IF(N(E{r})>0,ROUND(MAX(0,K{r})/E{r},1),0)"), "0.0"), cell(f"M{r}", f'=IF(OR(S{r}="",{tot}=0),"",{bar10(f"MAX(0,K{r})/({tot})")})'),
              cell(f"N{r}", w(f'IF(N(E{r})<=0,"Add yards",IF(K{r}<=0,"Out",IF(K{r}<N(H{r}),"Low","Good")))')), cell(f"O{r}", w(f"ROUND(MAX(0,K{r})*I{r},2)"), MONEY), cell(f"T{r}", w(f"ROUND((IF({tot}=0,0,MAX(-9,K{r}/({tot})))+10)*100000,0)*1000+{k + 1}"), "0")]
    z = UZ + 1
    f += [cell(f"B{z}", "Your whole stash")] + [cell(f"{c}{z}", f"=ROUND(SUM({c}{F0}:{c}{UZ}),2)", m) for c, m in (("J", "#,##0"), ("K", "#,##0;-#,##0"), ("L", "0.0"), ("O", MONEY))]
    s = f"N{F0}:N{UZ}"
    return {"name": YR_T, "columns": [], "hide_gridlines": True, "tab_color": BLU, "grid_rows": z + 1, "grid_cols": 20, "freeze": f"C{F0}", "column_widths": {"A": 2.5, "B": 27, "C": 14, "D": 14, "E": 15, "F": 15, "G": 14, "H": 17, "I": 13, "J": 11, "K": 11, "L": 11, "M": 18, "N": 12, "O": 12, "P": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:O2", "YARN STASH")], "formulas": f,
            "conditional_formats": [bad_input(f"E{F0}:H{UZ}"), cf(f"B{F0}:B{UZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${UZ}=$S{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Low", BLU), cf(s, f'$N{F0}<>""', WARN)], "fills": [{"range": "B5:H5", "color": GRN}, {"range": "I5:O5", "color": ROS}, {"range": f"I{F0}:O{UZ}", "color": CALC}, {"range": f"B{z}:O{z}", "color": BLU}], "borders": [{"range": f"B5:O{z}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{UZ}", "type": "list", "values": ["Cotton", "Acrylic", "Wool", "Chenille", "Bamboo", "Blend"], "strict": False}, {"range": f"D{F0}:D{UZ}", "type": "list", "values": ["Lace", "Fingering", "Sport", "DK", "Worsted", "Bulky", "Super bulky", "Jumbo"], "strict": False}], "number_formats": [{"range": f"F{F0}:F{UZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:O5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:L{UZ}", "align": "center"}, bold(f"J{z}:O{z}", 10, None, "center"), bold(f"M{F0}:M{UZ}", 10, ROS), bold(s, 10, None, "center"), {"range": f"O{F0}:O{UZ}", "align": "center"}]}


def end_price(x):
    e = V["END"]
    return f"IF({e}<0,ROUND({x},2),ROUND(INT({x})+{e}+IF(ROUND(INT({x})+{e},2)<ROUND({x},2),1,0),2))"


def it_tab(data):
    f = [cell("B3", "Yards and hours for one finished item. Leave Yarn 2 blank if you use one color. Prices are for your first shop.")]
    put(f, 5, "BCDEFGHIJKLMNOPQR", ["Item", "Yarn 1", "Yards", "Yarn 2", "Yards", "Hours each", "Extras each", "Your price", "Yarn cost", "Your time", "Cost each", "Lowest price to charge", "Profit each", "Profit %", "You earn per hour", "Check", "In stock"])
    FEE, FIX = V["FEE"], f"({V['FIX']}+{V['PACK']})"
    for k in range(ND):
        r = F0 + k
        put(f, r, "BCDEFGHI", data["items"][k])
        w = lambda x: f'=IF(W{r}=0,"",{x})'
        ix = lambda h: f"IF({h}{r}=0,0,INDEX({yr('I')},MAX(1,{h}{r})))"
        o2 = f'OR(V{r}>0,{key(f"E{r}")}="")'
        f += [cell(f"T{r}", f"={key(f'B{r}')}"), cell(f"U{r}", f"={find(key(f'C{r}'), yr('S'))}", "0"), cell(f"V{r}", f"={find(key(f'E{r}'), yr('S'))}", "0"), cell(f"W{r}", f'=IF(AND(T{r}<>"",U{r}>0,{o2},N(D{r})>0,N(G{r})>0),1,0)', "0"),
              cell(f"J{r}", w(f"ROUND(D{r}*{ix('U')}+{pos(f'F{r}')}*{ix('V')},2)"), MONEY), cell(f"K{r}", w(f"ROUND(G{r}*{V['PAY']},2)"), MONEY), cell(f"L{r}", w(f"ROUND(J{r}+K{r}+{pos(f'H{r}')},2)"), MONEY), cell(f"X{r}", f"=IF(OR(W{r}=0,ROUND(1-{FEE}-{V['MAR']},6)<0.05),0,(L{r}+{FIX})/(1-{FEE}-{V['MAR']}))", "0.00"), cell(f"M{r}", f'=IF(X{r}=0,"",{end_price(f"X{r}")})', MONEY),
              cell(f"Y{r}", f'=IF(T{r}="",0,IF(N(I{r})>0,I{r},N(M{r})))', "0.00"), cell(f"N{r}", f'=IF(OR(W{r}=0,Y{r}=0),"",ROUND(Y{r}*(1-{FEE})-{FIX}-L{r},2))', M2N), cell(f"O{r}", f'=IF(N{r}="","",ROUND(N{r}/Y{r},3))', "0%"), cell(f"P{r}", f'=IF(N{r}="","",ROUND((N{r}+K{r})/G{r},2))', M2N),
              cell(f"Q{r}", f'=IF(T{r}="","",IF(U{r}=0,"Check yarn 1",IF(NOT({o2}),"Check yarn 2",IF(W{r}=0,"Add yards and hours",IF(N{r}="","Add a price",IF(P{r}<0,"Losing money",IF(N{r}<0,"Below your pay",IF(O{r}<{V["MAR"]}-0.02,"A little low","Good"))))))))'),
              cell(f"Z{r}", f"=SUMIFS({ml('U')},{ml('S')},{k + 1})", "0"), cell(f"AA{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1})", "0"), cell(f"R{r}", f'=IF(T{r}="","",Z{r}-AA{r})', "0;-0"), cell(f"AB{r}", f"=ROUND(SUMIFS({sa('N')},{sa('S')},{k + 1},{sa('X')},1),2)", "0"), cell(f"AC{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1},{sa('X')},1)", "0"), cell(f"AD{r}", f'=IF(AC{r}>0,AB{r}+(100-{k + 1})/1000000,"")', "0"),
              cell(f"AE{r}", f"=Z{r}*{pos(f'D{r}')}", "0"), cell(f"AF{r}", f"=Z{r}*{pos(f'F{r}')}", "0")]
    s, hid = f"Q{F0}:Q{DZ}", ["T", "U", "V", "W", "X", "Y", "Z", "AA", "AB", "AC", "AD", "AE", "AF"]
    yn = {"type": "list_range", "source": f"{YR}!$B${F0}:$B${UZ}", "strict": False}
    return {"name": IT_T, "columns": [], "hide_gridlines": True, "tab_color": ROS, "grid_rows": DZ + 1, "grid_cols": 32, "freeze": f"C{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 24, "C": 21, "D": 9, "E": 21, "F": 9, "G": 9, "H": 10, "I": 11, "J": 10, "K": 10, "L": 10, "M": 13, "N": 11, "O": 10, "P": 12, "Q": 20, "R": 10, "S": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:R2", "ITEMS")], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:D{DZ}"), bad_input(f"F{F0}:I{DZ}"), cf(f"B{F0}:B{DZ}", f'AND($T{F0}<>"",SUMPRODUCT(($T${F0}:$T${DZ}=$T{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "A little low", BLU), eq(s, "Below your pay", BLU), cf(s, f'$Q{F0}<>""', WARN), cf(f"R{F0}:R{DZ}", f"N($R{F0})<0", WARN)],
            "fills": [{"range": "B5:I5", "color": GRN}, {"range": "J5:R5", "color": ROS}, {"range": f"J{F0}:R{DZ}", "color": CALC}, {"range": f"M{F0}:M{DZ}", "color": BLU_L}, {"range": f"P{F0}:P{DZ}", "color": GRN_L}], "borders": [{"range": f"B5:R{DZ}", "color": BORDER}],
            "validations": [dict(yn, range=f"C{F0}:C{DZ}"), dict(yn, range=f"E{F0}:E{DZ}")], "number_formats": [{"range": f"H{F0}:I{DZ}", "format": MONEY}, {"range": f"G{F0}:G{DZ}", "format": "0.0#"}],
            "text_styles": [note("B3", 10), dict(head("B5:R5"), wrap=True), bold(f"B{F0}:B{DZ}", 10), {"range": f"C{F0}:H{DZ}", "align": "center"}, bold(f"I{F0}:I{DZ}", 10, ROS, "center"), {"range": f"J{F0}:K{DZ}", "align": "center"}, bold(f"L{F0}:Q{DZ}", 10, None, "center"), {"range": f"R{F0}:R{DZ}", "align": "center"}]}


def pc_tab(data):
    p = data["p"]
    f = [cell("B3", "Pick an item to compare four common ways to price crochet.")]
    for k, (n, v) in enumerate([("Item", p["i"]), ("What others charge", p["o"]), ("Price for each yard", p["y"]), ("Yarn cost times", p["m"])]):
        put(f, 5 + k, "BC", [n, v])
    I = lambda c: f"INDEX({ca(c)},MAX(1,$S$5))"
    FEE, FIX = V["FEE"], f"({V['FIX']}+{V['PACK']})"
    f += [cell("S5", f"={find(key('C5'), ca('T'))}", "0"), cell("S6", f"=IF(S5=0,0,{I('W')})", "0"), cell("S7", f"=IF(S6=0,0,{I('J')}+MAX(0,N({I('H')})))", "0.00"), cell("S8", f"=IF(S6=0,0,{I('G')})", "0.00")]
    put(f, 12, "BCDEF", ["Way to price", "Price", "Profit", "You earn per hour", "Check"])
    ways = [("Pay for your time", f"N({I('M')})"), ("By the yard", f"ROUND(({I('D')}+MAX(0,N({I('F')})))*{pos('C7')}+$S$7,2)"), ("Yarn cost times", f"ROUND({I('J')}*{pos('C8')}+MAX(0,N({I('H')})),2)"), ("What others charge", pos("C6")), ("Your price now", I("Y"))]
    for k, (n, x) in enumerate(ways):
        r = 13 + k
        f += [cell(f"B{r}", n), cell(f"C{r}", f"=IF($S$6=0,0,{x})", MONEY), cell(f"D{r}", f'=IF(C{r}=0,"",ROUND(C{r}*(1-{FEE})-{FIX}-{I("L")},2))', M2N), cell(f"E{r}", f'=IF(C{r}=0,"",ROUND((D{r}+{I("K")})/$S$8,2))', M2N), cell(f"F{r}", f'=IF(C{r}=0,"",IF(E{r}<0,"Losing money",IF(D{r}<0,"Below your pay","Pays you well")))')]
    f += [cell("B10", f'=IF(S5=0,"Pick an item from your list.",IF(S6=0,"Finish this item on the Items tab first.",IF(C17=0,"Add a price on the Items tab.",IF(D17>=0,"Your price pays you "&TEXT(E17,"$#,##0.00")&" an hour. That covers your pay.","Your price pays you "&TEXT(E17,"$#,##0.00")&" an hour. You wanted "&TEXT({V["PAY"]},"$#,##0.00")&"."))))')]
    put(f, 20, "BC", ["To earn your full pay", "Amount"])
    f += [cell("B21", "Charge at least"), cell("C21", f'=IF(OR(S6=0,1-{FEE}<0.05),"",ROUNDUP(ROUND(({I("L")}+{FIX})/(1-{FEE}),4),2))', MONEY), cell("B22", "Or finish it in (hours)"), cell("C22", f'=IF(OR(C17=0,{V["PAY"]}=0),"",ROUND(MAX(0,C17*(1-{FEE})-{FIX}-S7)/{V["PAY"]},1))', "0.0"), cell("B23", "Hours it takes you now"), cell("C23", '=IF(S6=0,"",S8)', "0.0#"), cell("B24", "Yarn and extras"), cell("C24", '=IF(S6=0,"",S7)', MONEY)]
    s = "F13:F17"
    return {"name": PC_T, "columns": [], "hide_gridlines": True, "tab_color": BLU, "grid_rows": 28, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 30, "C": 24, "D": 14, "E": 20, "F": 20, "G": 3, "H": 14, "I": 14, "J": 14, "K": 14, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:F2", "PRICE CHECK"), sub("H2:K2", "THE PRICES SIDE BY SIDE", "center", BLU)], "formulas": f,
            "conditional_formats": [bad_input("C6:C8"), cf("C5", 'AND($C$5<>"",$S$5=0)', WARN), cf("B10:F10", "AND($S$6=1,N($C$17)>0,N($D$17)>=0)", GOOD), cf("B10:F10", '$B$10<>""', BLU), eq(s, "Pays you well", GOOD), eq(s, "Below your pay", BLU), eq(s, "Losing money", WARN)],
            "fills": [{"range": "B12:F12", "color": GRN}, {"range": "B13:F17", "color": CALC}, {"range": "B17:E17", "color": BLU_L}, {"range": "B20:C20", "color": ROS}, {"range": "B21:C24", "color": CALC}], "borders": [{"range": "B5:C8", "color": BORDER}, {"range": "B12:F17", "color": BORDER}, {"range": "B20:C24", "color": BORDER}], "validations": [{"range": "C5", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": [{"range": "C6:C7", "format": MONEY}, {"range": "C8", "format": "0.0"}],
            "text_styles": [note("B3", 10), bold("B5:B8", 10), bold("C5:C8", 12, ROS, "center"), bold("B10", 11), head("B12:F12"), bold("B13:B17", 10), bold("C13:C17", 11, None, "center"), {"range": "D13:E17", "align": "center"}, bold(s, 10, None, "center"), head("B20:C20"), bold("B21:B24", 10), bold("C21:C24", 11, None, "center")],
            "charts": [{"type": "bar", "anchor": "H4", "data": f"{PC_T}!C12:C17", "categories": f"{PC_T}!B13:B17", "width": 10.5, "height": 9, "colors": [ROS], "legend": False}]}


def cu_tab(data):
    f = [cell("B3", "Made-to-order pieces. When one is done, type the date in Finished on. No shop fees are taken off here.")]
    put(f, 5, "BCDEFGHIJKLMNOP", ["Customer", "What they want", "Due", "Yarn", "Yards", "Hours", "Extras", "Price", "Paid so far", "Finished on", "Your cost", "Suggested price", "Profit", "Still owed", "Status"])
    for k in range(NQ):
        r = F0 + k
        put(f, r, "BCDEFGHIJK", data["cust"][k])
        w = lambda x: f'=IF(U{r}=0,"",{x})'
        T_ = V["TODAY"]
        f += [cell(f"U{r}", f'=IF(OR({key(f"B{r}")}<>"",{key(f"C{r}")}<>""),1,0)', "0"), cell(f"S{r}", f"={find(key(f'E{r}'), yr('S'))}", "0"), cell(f"T{r}", f"=IF(AND(U{r}=1,{okd(f'K{r}')}),YEAR(K{r})*100+MONTH(K{r}),0)", "0"), cell(f"L{r}", w(f"ROUND({pos(f'F{r}')}*IF(S{r}=0,0,INDEX({yr('I')},MAX(1,S{r})))+{pos(f'G{r}')}*{V['PAY']}+{pos(f'H{r}')},2)"), MONEY),
              cell(f"M{r}", w(f'IF(OR(L{r}=0,ROUND(1-{V["MAR"]},6)<0.05),"",{end_price(f"(L{r}+{V["PACK"]})/(1-{V["MAR"]})")})'), MONEY), cell(f"W{r}", f"=IF(U{r}=0,0,{pos(f'I{r}')})", "0.00"), cell(f"N{r}", f'=IF(W{r}=0,"",ROUND(W{r}-L{r}-{V["PACK"]},2))', M2N), cell(f"X{r}", f"=IF(W{r}=0,0,L{r}+{V['PACK']})", "0.00"), cell(f"O{r}", w(f"ROUND(MAX(0,W{r}-{pos(f'J{r}')}),2)"), MONEY),
              cell(f"P{r}", w(f'IF(T{r}>0,IF(O{r}>0,"Money owed","Done"),IF(NOT({okd(f"D{r}")}),"No due date",IF(INT(D{r})<{T_},"Late",IF(INT(D{r})={T_},"Today",IF(INT(D{r})<={T_}+7,"This week","Later")))))')),
              cell(f"V{r}", f'=IF(AND(U{r}=1,T{r}=0),IF({okd(f"D{r}")},INT(D{r}),99999)*1000+{k + 1},"")', "0"), cell(f"Y{r}", f"=IF(T{r}>0,{pos(f'F{r}')},0)", "0"), cell(f"Z{r}", f"=IF(T{r}>0,{pos(f'G{r}')},0)", "0.0"), cell(f"AA{r}", f"=IF(W{r}>0,ROUND(Z{r}*{V['PAY']},2),0)", "0.00")]
    hid = list("STUVWXYZ") + ["AA"]
    s = f"P{F0}:P{QZ}"
    return {"name": CU_T, "columns": [], "hide_gridlines": True, "tab_color": GRN, "grid_rows": QZ + 1, "grid_cols": 27, "freeze": f"C{F0}", "column_widths": dict({"A": 2.5, "B": 18, "C": 26, "D": 14, "E": 21, "F": 9, "G": 9, "H": 10, "I": 11, "J": 12, "K": 14, "L": 11, "M": 16, "N": 11, "O": 12, "P": 15, "Q": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:P2", "CUSTOM ORDERS")], "formulas": f,
            "conditional_formats": [bad_date(f"D{F0}:D{QZ}"), bad_date(f"K{F0}:K{QZ}"), cf(f"E{F0}:E{QZ}", f'AND($E{F0}<>"",$S{F0}=0)', WARN), bad_input(f"F{F0}:J{QZ}"), eq(s, "Done", GOOD), eq(s, "Later", GRN_L), eq(s, "This week", BLU), eq(s, "Today", BLU), cf(s, f'$P{F0}<>""', WARN), cf(f"N{F0}:N{QZ}", f"N($N{F0})<0", WARN)], "fills": [{"range": "B5:K5", "color": GRN}, {"range": "L5:P5", "color": ROS}, {"range": f"L{F0}:P{QZ}", "color": CALC}], "borders": [{"range": f"B5:P{QZ}", "color": BORDER}],
            "validations": [{"range": f"E{F0}:E{QZ}", "type": "list_range", "source": f"{YR}!$B${F0}:$B${UZ}", "strict": False}], "number_formats": [{"range": f"D{F0}:D{QZ}", "format": DATE_FMT}, {"range": f"K{F0}:K{QZ}", "format": DATE_FMT}, {"range": f"H{F0}:J{QZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:P5"), bold(f"B{F0}:C{QZ}", 10), {"range": f"D{F0}:H{QZ}", "align": "center"}, bold(f"I{F0}:I{QZ}", 10, ROS, "center"), {"range": f"J{F0}:M{QZ}", "align": "center"}, bold(f"N{F0}:P{QZ}", 10, None, "center")]}


def ml_tab(data):
    f = [cell("B3", "One row each time you finish something. Yarn goes down in your stash by itself.")]
    put(f, 5, "BCDEFGHI", ["Date", "Item", "How many", "Hours spent", "Yards used", "Yarn cost", "Hours each", "Against your plan"])
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDE", data["log"][k])
        i = lambda c: f"N(INDEX({ca(c)},MAX(1,S{r})))"
        f += [cell(f"S{r}", f"={find(key(f'C{r}'), ca('T'))}", "0"), cell(f"U{r}", f"=IF(S{r}=0,0,{pos(f'D{r}')})", "0"), cell(f"T{r}", f"=IF(U{r}=0,0,IF({okd(f'B{r}')},YEAR(B{r})*100+MONTH(B{r}),1))", "0"), cell(f"F{r}", f'=IF(U{r}=0,"",ROUND(U{r}*(MAX(0,{i("D")})+MAX(0,{i("F")})),0))', "#,##0"), cell(f"G{r}", f'=IF(U{r}=0,"",ROUND(U{r}*{i("J")},2))', MONEY),
              cell(f"H{r}", f'=IF(OR(U{r}=0,N(E{r})<=0),"",ROUND(E{r}/U{r},2))', "0.0#"), cell(f"I{r}", f'=IF(OR(N(H{r})=0,{i("G")}<=0),"",IF(H{r}>ROUND({i("G")}*1.1,4),"Slower",IF(H{r}<ROUND({i("G")}*0.9,4),"Faster","On plan")))'), cell(f"V{r}", f"=IF(T{r}=0,0,{pos(f'E{r}')})", "0.0")]
    hid, s = list("STUV"), f"I{F0}:I{LZ}"
    return {"name": ML_T, "columns": [], "hide_gridlines": True, "tab_color": BLU, "grid_rows": LZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 26, "D": 13, "E": 14, "F": 13, "G": 13, "H": 13, "I": 18, "J": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:I2", "MAKE LOG")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{LZ}"), cf(f"B{F0}:B{LZ}", f'AND($B{F0}="",$C{F0}<>"")', WARN), cf(f"C{F0}:C{LZ}", f'AND($C{F0}<>"",$S{F0}=0)', WARN), bad_input(f"D{F0}:E{LZ}"), eq(s, "Faster", GOOD), eq(s, "On plan", GOOD), eq(s, "Slower", BLU)], "fills": [{"range": "B5:E5", "color": GRN}, {"range": "F5:I5", "color": ROS}, {"range": f"F{F0}:I{LZ}", "color": CALC}], "borders": [{"range": f"B5:I{LZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{LZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{LZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{LZ}", "format": "0.0#"}], "text_styles": [note("B3", 10), head("B5:I5"), {"range": f"B{F0}:B{LZ}", "align": "center"}, bold(f"C{F0}:C{LZ}", 10), {"range": f"D{F0}:H{LZ}", "align": "center"}, bold(s, 10, None, "center")]}


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Everything here is for "&{Y}&". Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Items sold", "Custom orders", "Sales", "Fees", "Costs", "Profit", "Pay and profit", "Items made", "Hours", "Yards used"])
    for m in range(1, 13):
        r = 5 + m
        S = lambda c: f"SUMIFS({sa(c)},{sa('W')},{m})"
        L = lambda c: f"SUMIFS({ml(c)},{ml('T')},{Y}*100+{m})"
        Q = lambda c: f"SUMIFS({cu(c)},{cu('T')},{Y}*100+{m})"
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", "=" + S("V"), "0"), cell(f"D{r}", f"=COUNTIF({cu('T')},{Y}*100+{m})", "0"), cell(f"E{r}", f"=ROUND({S('K')}+{Q('W')},2)", MN), cell(f"F{r}", f"=ROUND({S('L')},2)", MN), cell(f"G{r}", f"=ROUND({S('M')}+{Q('X')},2)", MN), cell(f"H{r}", f"=ROUND(E{r}-F{r}-G{r},2)", MN),
              cell(f"I{r}", f"=ROUND(H{r}+{S('Z')}+{Q('AA')},2)", MN), cell(f"J{r}", f"={L('U')}+D{r}", "#,##0"), cell(f"K{r}", f"=ROUND({L('V')}+{Q('Z')},1)", "#,##0.0"), cell(f"L{r}", f"=ROUND({L('F')}+{Q('Y')},0)", "#,##0"), cell(f"U{r}", f"=E{r}", MN), cell(f"V{r}", f"=I{r}", MN)]
    f += [cell("U5", "Sales"), cell("V5", "Pay and profit"), cell("B18", "Year")] + [cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", fm) for c, fm in (("C", "0"), ("D", "0"), ("E", MN), ("F", MN), ("G", MN), ("H", MN), ("I", MN), ("J", "#,##0"), ("K", "#,##0.0"), ("L", "#,##0"))]
    put(f, 21, "BCDEF", ["Best items", "Sold", "Profit", "Per item", "You earn per hour"])
    for k in range(10):
        r = 22 + k
        i = lambda c: f"INDEX({ca(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({ca('AD')})<{k + 1},0,MATCH(LARGE({ca('AD')},{k + 1}),{ca('AD')},0))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("AC")})', "0"), cell(f"D{r}", f'=IF($S{r}=0,"",{i("AB")})', MN), cell(f"E{r}", f'=IF($S{r}=0,"",ROUND(D{r}/C{r},2))', M2N), cell(f"F{r}", f'=IF($S{r}=0,"",{i("P")})', M2N)]
    put(f, 21, "HIJK", ["Where you sell", "Sales", "Profit", "Profit %"])
    for k in range(NC + 1):
        r = 22 + k
        if k == NC:
            yy = lambda c: f"ROUND(SUMIFS({cu(c)},{cu('T')},\">=\"&{Y}*100+1,{cu('T')},\"<=\"&{Y}*100+12),2)"
            f += [cell(f"H{r}", "Custom orders"), cell(f"I{r}", "=" + yy("W"), MN), cell(f"J{r}", "=" + yy("N"), MN)]
        else:
            q = lambda c: f"ROUND(SUMIFS({sa(c)},{sa('T')},{k + 1},{sa('X')},1),2)"
            kk = f"{SET}!S{CH0 + k}"
            f += [cell(f"H{r}", f'=TRIM({SET}!B{CH0 + k}&"")'), cell(f"I{r}", f'=IF({kk}="","",{q("K")})', MN), cell(f"J{r}", f'=IF({kk}="","",{q("N")})', MN)]
        f.append(cell(f"K{r}", f'=IF(N(I{r})=0,"",ROUND(J{r}/I{r},3))', "0%"))
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": GRN, "grid_rows": 53, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 26, "C": 12, "D": 14, "E": 12, "F": 18, "G": 12, "H": 18, "I": 15, "J": 13, "K": 12, "L": 12, "M": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:F20", "WHAT EARNS THE MOST", "left", BLU_L), sub("H20:K20", "WHERE IT COMES FROM", "left", ROS_L), sub("B33:F33", "SALES, PAY AND PROFIT", "left", GRN_L), sub("H33:L33", "HOURS CROCHETED", "left", BLU_L)], "formulas": f,
            "conditional_formats": [cf("H6:H18", "N($H6)<0", WARN), cf("D22:F31", "N(D22)<0", WARN)], "fills": [{"range": "B5:L5", "color": GRN}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": BLU}, {"range": "B21:F21", "color": ROS}, {"range": "B22:F31", "color": CALC}, {"range": "H21:K21", "color": ROS}, {"range": "H22:K28", "color": CALC}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:F31", "color": BORDER}, {"range": "H21:K28", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("B21:F21"), head("H21:K21"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), bold("B22:B31", 10), {"range": "C22:F31", "align": "center"}, bold("H22:H28", 10), {"range": "I22:K28", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B34", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 14.5, "height": 7.6, "colors": [BLU, ROS]}, {"type": "bar", "anchor": "H34", "data": f"{MO_T}!K5:K17", "categories": f"{MO_T}!B6:B17", "width": 12.5, "height": 7.6, "colors": [GRN], "legend": False}]}


def dash_tab(data):
    ks = [kpi("B5", "SALES THIS YEAR", f"={MO}!E18", MN, ROS), kpi("D5", "PROFIT", f"={MO}!H18", MN, GRN), kpi("F5", "YOUR PAY AND PROFIT", f"={MO}!I18", MN, BLU), kpi("H5", "CUSTOM ORDERS OPEN", "=R8", "0", ROS),
          kpi("B9", "IN STOCK", f"=SUM({ca('R')})", "#,##0;-#,##0", GRN), kpi("D9", "HOURS CROCHETED", f"={MO}!K18", "#,##0", BLU), kpi("F9", "YARDS USED", f"={MO}!L18", "#,##0", ROS), kpi("H9", "YARNS TO BUY", "=R6", "0", GRN)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&TEXT({V["TODAY"]},"mmmm d, yyyy")'), cell("R4", f'=COUNTIF({cu("P")},"Late")', "0"), cell("R5", f"=COUNT({sa('Y')})", "0"), cell("R6", f'=COUNTIF({yr("N")},"Low")+COUNTIF({yr("N")},"Out")', "0"), cell("R7", f'=SUMPRODUCT(({ca("T")}<>"")*1)', "0"), cell("R8", f"=COUNT({cu('V')})", "0"),
         cell("B13", f'=IF(R7+R8=0,"Add your first item on Items.",IF(R4>0,{pl("R4", "custom order is", "custom orders are")}&" late. See the list below.",IF(R5>0,{pl("R5", "order", "orders")}&" to send. See the list below.",IF(R6>0,{pl("R6", "yarn is", "yarns are")}&" running low. See Yarn Stash.","All caught up. Time to crochet!"))))')]
    put(f, 16, "BCDE", ["Customer", "What", "Due", "Status"])
    put(f, 16, "GHI", ["Yarn", "Yards left", "Status"])
    put(f, 28, "BCDE", ["Item", "Order", "How many", "Ordered"])
    put(f, 28, "GHI", ["Item", "Sold", "Profit"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({cu(c)},$S{r})"
        j = lambda c: f"INDEX({yr(c)},$T{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({cu('V')})<{k + 1},0,MOD(SMALL({cu('V')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")}&"")'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",IF({okd(i("D"))},INT({i("D")}),"-"))', "mmm d"), cell(f"E{r}", f'=IF($S{r}=0,"",{i("P")})'),
              cell(f"T{r}", f"=IF(COUNT({yr('T')})<{k + 1},0,MOD(SMALL({yr('T')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{j("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{j("K")})', "#,##0;-#,##0"), cell(f"I{r}", f'=IF($T{r}=0,"",{j("N")})')]
    for k in range(7):
        r = 29 + k
        i = lambda c: f"INDEX({sa(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({sa('Y')})<{k + 1},0,MOD(SMALL({sa('Y')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("D")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("E")})', "0"), cell(f"E{r}", f'=IF($S{r}=0,"",IF({okd(i("B"))},INT({i("B")}),"No date"))', "mmm d")]
        f += [cell(f"{a}{r}", f"={MO}!{b}{22 + k}", fm) for a, b, fm in (("G", "B", None), ("H", "C", "0"), ("I", "D", MN))]
    y, s, q = 37, "I17:I25", "E17:E25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": GRN, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 27, "D": 14, "E": 18, "F": 14, "G": 30, "H": 14, "I": 18, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY CROCHET SHOP"), sub("B15:E15", "CUSTOM ORDERS, DUE FIRST"), sub("G15:I15", "YARN, LOWEST FIRST", "left", BLU_L), sub("B27:E27", "ORDERS TO SEND", "left", BLU_L), sub("G27:I27", "WHAT EARNS THE MOST", "left", ROS_L), sub(f"B{y}:E{y}", "SALES, PAY AND PROFIT", "left", ROS_L), sub(f"G{y}:I{y}", "HOURS CROCHETED", "left", GRN_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$7+$R$8=0,$R$4>0)", WARN), cf("B13:I13", "$R$5+$R$6>0", BLU_L), cf("B13:I13", '$B$13<>""', GOOD), eq(s, "Good", GOOD), eq(s, "Low", BLU), cf(s, '$I17<>""', WARN), eq(q, "Later", GRN_L), eq(q, "This week", BLU), eq(q, "Today", BLU), cf(q, '$E17<>""', WARN)],
            "fills": [{"range": "B16:E16", "color": GRN}, {"range": "G16:I16", "color": ROS}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}, {"range": "B28:E28", "color": ROS}, {"range": "G28:I28", "color": GRN}, {"range": "B29:E35", "color": CALC}, {"range": "G29:I35", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("B16:E25", "G16:I25", "B28:E35", "G28:I35")],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), head("B28:E28"), head("G28:I28"), bold("B17:B25", 10), {"range": "C17:D25", "align": "center"}, bold(q, 10, None, "center"), bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center"), bold("B29:B35", 10), {"range": "C29:E35", "align": "center"}, bold("G29:G35", 10), {"range": "H29:I35", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 16.5, "height": 7.6, "colors": [BLU, ROS]}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{MO_T}!K5:K17", "categories": f"{MO_T}!B6:B17", "width": 12, "height": 7.6, "colors": [GRN], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, yr_tab, it_tab, pc_tab, cu_tab, ml_tab, sa_tab, mo_tab)]
    for t in tabs:
        for c in t["formulas"]:
            if c.get("number_format") is None: c.pop("number_format", None)
    return {"filename": "Crochet Pricing & Profit", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": ROS, "section_colors": [GRN, BLU_L, ROS_L], "chart_palette": [GRN, BLU, ROS]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
