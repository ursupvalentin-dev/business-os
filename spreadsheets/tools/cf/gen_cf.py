"""Sheetsmith spec generator: Craft Fair & Market Tracker (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

FOR, TER, SKY, FOR_L, TER_L, SKY_L, WHITE = "2E4D45", "AD4F2C", "C5E0E6", "E6EDEA", "F8E8E0", "EFF7F9", "FFFFFF"
C.configure(INK="25302D", DARK=(FOR, TER), MAIN=FOR, SUBC=FOR_L, BORDER="DDE3E0", CALC="F9FAF9")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
TABS = START, DASH_T, SET_T, PR_T, FA_T, SL_T, BP_T, PK_T, CB_T, MO_T = ("Start Here", "Dashboard", "Setup", "Products", "Fairs", "Fair Sales", "Booth Planner", "Packing List", "Cash Box", "Monthly")
SET, PR, FA, SL, BP, PK, CB, MO = (f"'{t}'" for t in TABS[2:])
F0, NP, NF, NL, NK, NC, NB = 6, 60, 60, 400, 60, 60, 25
PZ, FZ, LZ, CZ = (F0 + n - 1 for n in (NP, NF, NL, NC))
K0, B0 = 8, 16
KZ, BZ = K0 + NK - 1, B0 + NB - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "TODAY", "YR", "FEE", "MILE", "PACK", "GOAL", "WANT", "SOON"])}
TICK, MN, M2N = "✓", "$#,##0;-$#,##0", "$#,##0.00;-$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
CATS = ["Booth", "Display", "Money", "Selling", "Comfort", "Weather"]
STAT = ["To apply", "Applied", "Booked", "Done", "Not going"]
PAYS = ["Cash", "Card", "App"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z, a=F0: (lambda c: f"{s}!${c}${a}:${c}${z}")
pr, fa, sl, cb = rng(PR, PZ), rng(FA, FZ), rng(SL, LZ), rng(CB, CZ)
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'
pos = lambda x: f"MAX(0,N({x}))"
arr = lambda l: "{" + ",".join(f'"{x.lower()}"' for x in l) + "}"


def default_data():
    d = lambda m, a, y=2027: (y, m, a)
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    prod = [("Speckled mug", "Pottery", 7.5, 28, 3), ("Small planter", "Pottery", 6, 24, 2), ("Trinket dish", "Pottery", 3, 14, 4), ("Clay ornament", "Pottery", 2, 12, 3), ("Beaded earrings", "Jewelry", 3.5, 18, 4), ("Printed tea towel", "Fabric", 4.5, 16, 3), ("Greeting card", "Paper", .6, 5, 8), ("Sticker", "Paper", .35, 4, 10), ("Carved spoon", "Wood", 5, 15, 2), ("Canvas tote", "Fabric", 6, 22, 2)]
    F = [((1, 23), "Winter Makers Market", "Town Hall", 4, 7, 60, 12, 18, None, 1), ((2, 13), "Valentine Pop-Up", "Mill Street Cafe", 4, 5, 45, 8, 10, None, .8), ((3, 13), "Spring Craft Fair", "County Fairgrounds", 4, 9, 95, 20, 42, None, 1.5), ((4, 10), "Farmers Market, April", "Main Square", 4, 6, 35, 6, 12, None, 1), ((4, 24), "School Spring Fair", "Lincoln Elementary", 4, 5, 25, 5, 8, None, .3), ((5, 8), "Mother's Day Market", "Riverside Park", 4, 8, 85, 14, 22, None, 1.9), ((5, 22), "Harbor Art Walk", "Harbor District", 4, 10, 140, 25, 60, None, 2.2), ((6, 5), "Farmers Market, June", "Main Square", 4, 6, 35, 6, 12, None, 1.1), ((6, 19), "Strawberry Festival", "Orchard Farm", 3, 9, 120, 20, 48, None, 0), ((7, 3), "Fourth of July Fair", "County Fairgrounds", 3, 10, 150, 25, 42, None, 0), ((7, 17), "Farmers Market, July", "Main Square", 3, 6, 35, 6, 12, None, 0), ((8, 7), "Beach Craft Expo", "Convention Center", 5, 12, 320, 60, 130, None, 0), ((9, 18), "Fall Harvest Fair", "Orchard Farm", 2, 9, 110, 20, 48, (6, 1), 0), ((10, 23), "Autumn Artisan Show", "Town Hall", 1, 8, 90, 15, 18, (6, 25), 0), ((12, 4), "Holiday Makers Market", "Town Hall", 1, 9, 120, 15, 18, (8, 15), 0)]
    fairs = [(d(*a), n, w, STAT[s - 1], h, b, o, m, d(*ap) if ap else None) for a, n, w, s, h, b, o, m, ap, _ in F]
    sales, tot = [], {}
    for i, f in enumerate(x for x in F if x[9]):
        for j, p in enumerate(prod):
            q = max(1, round(p[4] * f[9]))
            pay = ["Card", "Cash", "Card", "App", "Cash"][(i + j) % 5]
            sales.append((f[1], p[0], q, 24 if (i, j) == (4, 0) else None, pay))
            tot[j] = tot.get(j, 0) + q
    left = [9, 3, 22, 30, 14, 18, 60, 85, 0, 12]
    low = [10, 6, 12, 10, 12, 10, 25, 30, 5, 8]
    made = [(p[0], p[1], p[2], p[3], tot[j] + left[j] + (4 if j in (0, 4) else 0), 4 if j in (0, 4) else None, low[j]) for j, p in enumerate(prod)]
    pack = [("Booth", "Canopy tent", 1), ("Booth", "Tent weights", 4), ("Booth", "Folding tables", 2), ("Booth", "Tablecloths", 2), ("Booth", "Chair", 1), ("Booth", "Banner or sign", 1), ("Booth", "Clamps and zip ties", 10), ("Display", "Crates and risers", 4), ("Display", "Earring stand", 2), ("Display", "Price tags", 60), ("Display", "Price list sign", 1), ("Display", "String lights, battery", 2), ("Display", "Mirror", 1), ("Money", "Cash box with change", 1), ("Money", "Card reader, charged", 1), ("Money", "Phone and charger", 1), ("Money", "Power bank", 1), ("Money", "Payment code sign", 1), ("Selling", "Bags and tissue", 80), ("Selling", "Business cards", 100), ("Selling", "Email sign-up sheet", 1), ("Selling", "Pens and tape", 3), ("Selling", "Permit or booth papers", 1), ("Comfort", "Water and snacks", 1), ("Comfort", "Hand sanitizer", 1), ("Comfort", "Lunch", 1), ("Comfort", "First aid kit", 1), ("Weather", "Tent walls", 3), ("Weather", "Plastic covers", 3), ("Weather", "Sunscreen", 1), ("Weather", "Extra layer", 1)]
    pack = [(c, n, q, TICK if i < 14 else None) for i, (c, n, q) in enumerate(pack)]
    cash = lambda n: round(sum(q * (pr_ or next(p[3] for p in prod if p[0] == it)) for a, it, q, pr_, pay in sales if a == n and pay == "Cash"), 2)
    box = [(f[1], 100, o, 100 + cash(f[1]) - (o or 0) + x) for f, o, x in zip(F[:8], (None, None, 12, None, None, None, 15, None), (0, 0, 0, 2, 0, 0, -5, 0))]
    return {"name": "Juniper & Clay", "today": d(6, 8), "year": 2027, "fee": .027, "mile": .7, "pack": .35, "goal": 9000, "want": 25, "soon": 21, "prod": pad(made, NP, 7), "fairs": pad(fairs, NF, 9), "sales": pad(sales, NL, 5), "pack_": pad(pack, NK, 4), "box": pad(box, NC, 4), "b": {"fair": "Strawberry Festival", "goal": 800, "x": .2}}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: card fees, gas, your sales goal and what a good fair pays you per hour.", "2. Products: what each one costs you, your price and how many you've made.", "3. Fairs: dates, booth fees and hours. Mark each one To apply, Applied, Booked or Done.", "4. Booth Planner: pick your next fair. See how much to sell and what to bring.", "5. Packing List: tick things off as you load the car.", "6. Fair Sales: after the fair, one row for each product you sold.", "7. Cash Box: count your cash and see if it matches.", "8. Monthly: your year, and which fairs are worth going back to."]
    tips = [("Profit", "Sales, minus what your products cost, bags, card fees, the booth, gas and other costs."), ("Fair names", "Give each fair its own name, like Farmers Market, June and Farmers Market, July."), ("Cash and card", "Sold some for cash and some by card? Use two rows."), ("Hours", "Count driving, setting up and packing away too."), ("The example", "Fairs, prices and sales are made up."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab, then type your own.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: worth it, plenty left, or all done."), (SKY, "Blue: coming up or running low."), (WARN, "Red: losing money, sold out, or something to check.")]
    return C.start_tab(START, "CRAFT FAIR & MARKET TRACKER", "Know which fairs are worth it, and what to bring.", steps, tips, colors, "Thank you for your purchase! Happy selling.", FOR, TER, TER_L, TER)


def set_tab(data):
    rows = [("Business name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Clear this to use today's date."), ("Year to show", "year", "0", "Used on Dashboard and Monthly."), ("Card fees", "fee", "0.0%", "What your card reader takes from each card sale."), ("Driving, per mile", "mile", MONEY, "Gas and wear on your car."), ("Bags and wrap per item", "pack", MONEY, "Bag, tissue and tag."), ("Sales goal for the year", "goal", "$#,##0", "What you want to sell at fairs this year."), ("A good fair pays, per hour", "want", MONEY, "Fairs that pay this much or more get a Go again."), ("Warn me early (days)", "soon", "0", "How many days before an application is due you want to know.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    vals = ['=TRIM(C5&"")', f"=IF({okd('C6')},INT(C6),TODAY())", "=IF(N(C7)>=1900,INT(C7),YEAR(R5))", "=MIN(1,MAX(0,N(C8)))"] + [f"=MAX(0,N(C{r}))" for r in range(9, 13)] + ["=INT(MAX(0,N(C13)))"]
    f += [cell(f"R{4 + i}", v, "0") for i, v in enumerate(vals)]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": 17, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 32, "C": 26, "D": 66, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C13")], "fills": [{"range": "B4:D4", "color": SKY_L}], "borders": [{"range": "B4:D13", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B13", 10), bold("C5:C13", 11, TER, "center"), note("D5:D13", 9)]}


def pr_tab(data):
    f = [cell("B3", "Made more? Add them to Made so far. What you sell at fairs comes off by itself.")]
    put(f, 5, "BCDEFGHIJKLMNO", ["Product", "Kind", "Cost to make", "Price", "Made so far", "Sold elsewhere", "Low below", "Profit each", "Profit %", "Sold at fairs", "Left", "Fair sales", "Fair profit", "Status"])
    for k in range(NP):
        r = F0 + k
        put(f, r, "BCDEFGH", data["prod"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"I{r}", f'=IF(OR(S{r}="",N(E{r})<=0),"",ROUND(E{r}*(1-{V["FEE"]})-{pos(f"D{r}")}-{V["PACK"]},2))', M2N), cell(f"J{r}", f'=IF(I{r}="","",ROUND(I{r}/E{r},3))', "0%"), cell(f"K{r}", w(f"SUMIFS({sl('U')},{sl('T')},{k + 1})"), "#,##0"), cell(f"L{r}", w(f"{pos(f'F{r}')}-{pos(f'G{r}')}-K{r}"), "#,##0;-#,##0"),
              cell(f"M{r}", w(f"ROUND(SUMIFS({sl('Y')},{sl('T')},{k + 1}),2)"), MN), cell(f"N{r}", w(f"ROUND(SUMIFS({sl('Z')},{sl('T')},{k + 1}),2)"), MN), cell(f"O{r}", w(f'IF(I{r}="","Add a price",IF(I{r}<0,"Losing money",IF(L{r}<0,"Check the count",IF(L{r}=0,"Sold out",IF(L{r}<N(H{r}),"Make more","Good")))))')),
              cell(f"T{r}", f'=IF(N(K{r})>0,N{r}+{NP - k}/1000000,"")', "0"), cell(f"U{r}", w(f"ROUND(L{r}+10000,0)*1000+{k + 1}"), "0"), cell(f"V{r}", f"=IF(S{r}=\"\",0,SUMIFS({sl('X')},{sl('T')},{k + 1}))", "0"), cell(f"W{r}", w(f"ROUND(V{r},0)*1000+{NP - k}"), "0")]
    s, hid = f"O{F0}:O{PZ}", list("STUVW")
    return {"name": PR_T, "columns": [], "hide_gridlines": True, "tab_color": TER, "grid_rows": PZ + 1, "grid_cols": 23, "freeze": f"C{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 27, "C": 13, "D": 12, "E": 11, "F": 11, "G": 12, "H": 11, "I": 11, "J": 10, "K": 11, "L": 9, "M": 12, "N": 12, "O": 18, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:O2", "PRODUCTS")], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:H{PZ}"), cf(f"B{F0}:B{PZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${PZ}=$S{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Make more", SKY), cf(s, f'$O{F0}<>""', WARN), cf(f"N{F0}:N{PZ}", f"N($N{F0})<0", WARN)], "fills": [{"range": "B5:H5", "color": FOR}, {"range": "I5:O5", "color": TER}, {"range": f"I{F0}:O{PZ}", "color": CALC}], "borders": [{"range": f"B5:O{PZ}", "color": BORDER}],
            "number_formats": [{"range": f"D{F0}:E{PZ}", "format": MONEY}], "text_styles": [note("B3", 10), dict(head("B5:O5"), wrap=True), bold(f"B{F0}:B{PZ}", 10), {"range": f"C{F0}:K{PZ}", "align": "center"}, bold(f"L{F0}:L{PZ}", 10, TER, "center"), {"range": f"M{F0}:N{PZ}", "align": "center"}, bold(s, 10, None, "center")]}


def fa_tab(data):
    TD = V["TODAY"]
    f = [cell("B3", "One row per fair. Change Status as you go: To apply, Applied, Booked, then Done.")]
    put(f, 5, "BCDEFGHIJKLMNO", ["Date", "Fair", "Where", "Status", "Hours", "Booth fee", "Other costs", "Miles, there and back", "Apply by", "Sales", "All costs", "Profit", "You earn per hour", "What's next"])
    for k in range(NF):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["fairs"][k])
        dd, aa, ks = okd(f"B{r}"), okd(f"J{r}"), key(f"E{r}")
        q = lambda c: f"SUMIFS({sl(c)},{sl('S')},{k + 1})"
        w = lambda x: f'=IF(V{r}=0,"",{x})'
        f += [cell(f"S{r}", f"={key(f'C{r}')}"), cell(f"T{r}", f'=IF(S{r}="",0,IF({ks}="",3,IFERROR(MATCH({esc(ks)},{arr(STAT)},0),9)))', "0"), cell(f"V{r}", f"=IF(OR(T{r}=4,AND(T{r}=3,{q('U')}>0)),1,0)", "0"), cell(f"U{r}", f"=IF(AND(V{r}=1,{dd}),YEAR(B{r})*100+MONTH(B{r}),0)", "0"), cell(f"W{r}", f"=IF(V{r}=0,0,ROUND({pos(f'G{r}')}+{pos(f'H{r}')}+{pos(f'I{r}')}*{V['MILE']},2))", "0.00"),
              cell(f"K{r}", w(f"ROUND({q('G')},2)"), MONEY), cell(f"L{r}", w(f"ROUND(W{r}+{q('H')}+{q('I')},2)"), MONEY), cell(f"M{r}", w(f"ROUND(K{r}-L{r},2)"), M2N), cell(f"N{r}", f'=IF(OR(V{r}=0,N(F{r})<=0),"",ROUND(M{r}/F{r},2))', M2N),
              cell(f"O{r}", f'=IF(T{r}=0,"",IF(T{r}=9,"Check the status",IF(T{r}=5,"Not going",IF(T{r}=2,"Waiting to hear",IF(T{r}=1,IF(NOT({aa}),"To apply",IF(INT(J{r})<{TD},"Missed the date",IF(INT(J{r})<={TD}+{V["SOON"]},"Apply soon","To apply"))),IF(NOT({dd}),"Add a date",IF(T{r}=3,IF(INT(B{r})<{TD},"Mark as Done",IF(INT(B{r})={TD},"Today",IF(INT(B{r})={TD}+1,"Tomorrow","In "&(INT(B{r})-{TD})&" days"))),IF(K{r}=0,"Add your sales",IF(M{r}<0,"Lost money",IF(N{r}="","Add your hours",IF(N{r}>={V["WANT"]},"Go again","Maybe")))))))))))'),
              cell(f"X{r}", f'=IF(T{r}=3,IF({dd},INT(B{r}),99999)*1000+{k + 1},"")', "0"), cell(f"Y{r}", f'=IF(T{r}=1,IF({aa},INT(J{r}),99999)*1000+{k + 1},"")', "0"), cell(f"Z{r}", f'=IF(AND(N(K{r})>0,N{r}<>""),N{r}+{NF - k}/1000000,"")', "0")]
    hid, s = list("STUVWXYZ"), f"O{F0}:O{FZ}"
    return {"name": FA_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": FZ + 1, "grid_cols": 26, "freeze": f"D{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 14, "C": 26, "D": 21, "E": 12, "F": 8, "G": 11, "H": 11, "I": 13, "J": 14, "K": 12, "L": 12, "M": 12, "N": 13, "O": 18, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:O2", "FAIRS")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{FZ}"), bad_date(f"J{F0}:J{FZ}"), bad_input(f"F{F0}:I{FZ}"), cf(f"C{F0}:C{FZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${FZ}=$S{F0})*1)>1)', WARN), cf(f"M{F0}:N{FZ}", f"N(M{F0})<0", WARN), eq(s, "Go again", GOOD), eq(s, "Not going", FOR_L), eq(s, "Waiting to hear", FOR_L), eq(s, "To apply", FOR_L), eq(s, "Maybe", TER_L), cf(s, f'OR($O{F0}="Check the status",$O{F0}="Add a date",$O{F0}="Mark as Done",$O{F0}="Missed the date",$O{F0}="Lost money",$O{F0}="Add your sales",$O{F0}="Add your hours")', WARN), cf(s, f'$O{F0}<>""', SKY)],
            "fills": [{"range": "B5:J5", "color": FOR}, {"range": "K5:O5", "color": TER}, {"range": f"K{F0}:O{FZ}", "color": CALC}], "borders": [{"range": f"B5:O{FZ}", "color": BORDER}],
            "validations": [{"range": f"E{F0}:E{FZ}", "type": "list", "values": STAT, "strict": False}], "number_formats": [{"range": f"B{F0}:B{FZ}", "format": DATE_FMT}, {"range": f"J{F0}:J{FZ}", "format": DATE_FMT}, {"range": f"G{F0}:H{FZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), dict(head("B5:O5"), wrap=True), {"range": f"B{F0}:B{FZ}", "align": "center"}, bold(f"C{F0}:C{FZ}", 10), {"range": f"E{F0}:L{FZ}", "align": "center"}, bold(f"M{F0}:N{FZ}", 10, None, "center"), bold(s, 10, None, "center")]}


def sl_tab(data):
    f = [cell("B3", "One row for each product you sold at a fair. Leave Price blank to use the one on Products.")]
    put(f, 5, "BCDEFGHIJK", ["Fair", "Product", "How many", "Price each", "Paid by", "Sales", "Card fee", "Cost of items", "Profit", "Check"])
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDEF", data["sales"][k])
        ks = key(f"F{r}")
        i = lambda c: f"INDEX({pr(c)},MAX(1,T{r}))"
        st = f"INDEX({fa('T')},MAX(1,S{r}))"
        w = lambda x: f'=IF(U{r}=0,"",{x})'
        f += [cell(f"S{r}", f"={find(key(f'B{r}'), fa('S'))}", "0"), cell(f"T{r}", f"={find(key(f'C{r}'), pr('S'))}", "0"), cell(f"U{r}", f"=IF(OR(S{r}=0,T{r}=0),0,IF(OR({st}=3,{st}=4),{pos(f'D{r}')},0))", "0"), cell(f"W{r}", f'=IF({ks}="",1,IFERROR(MATCH({esc(ks)},{arr(PAYS)},0),3))', "0"),
              cell(f"G{r}", w(f"ROUND(U{r}*IF(ISNUMBER(E{r}),MAX(0,E{r}),{pos(i('E'))}),2)"), MONEY), cell(f"H{r}", w(f"IF(W{r}=2,ROUND(G{r}*{V['FEE']},2),0)"), MONEY), cell(f"I{r}", w(f"ROUND(U{r}*({pos(i('D'))}+{V['PACK']}),2)"), MONEY), cell(f"J{r}", w(f"ROUND(G{r}-H{r}-I{r},2)"), M2N),
              cell(f"V{r}", f"=IF(U{r}=0,0,INDEX({fa('U')},S{r}))", "0"), cell(f"X{r}", f"=IF(U{r}=0,0,IF({st}=4,U{r},0))", "0"), cell(f"Y{r}", f"=N(G{r})", "0"), cell(f"Z{r}", f"=N(J{r})", "0"),
              cell(f"K{r}", f'=IF(AND({key(f"B{r}")}="",{key(f"C{r}")}=""),"",IF(S{r}=0,"Check the fair",IF(T{r}=0,"Check the product",IF(AND({st}<>3,{st}<>4),"Mark the fair Done",IF(U{r}=0,"Add how many","Good")))))')]
    hid, s = list("STUVWXYZ"), f"K{F0}:K{LZ}"
    return {"name": SL_T, "columns": [], "hide_gridlines": True, "tab_color": TER, "grid_rows": LZ + 1, "grid_cols": 26, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 27, "C": 25, "D": 11, "E": 12, "F": 11, "G": 12, "H": 11, "I": 14, "J": 12, "K": 21, "L": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:K2", "FAIR SALES")], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:E{LZ}"), eq(s, "Good", GOOD), cf(s, f'$K{F0}<>""', WARN), cf(f"J{F0}:J{LZ}", f"N($J{F0})<0", WARN)], "fills": [{"range": "B5:F5", "color": FOR}, {"range": "G5:K5", "color": TER}, {"range": f"G{F0}:K{LZ}", "color": CALC}], "borders": [{"range": f"B5:K{LZ}", "color": BORDER}],
            "validations": [{"range": f"B{F0}:B{LZ}", "type": "list_range", "source": f"{FA}!$C${F0}:$C${FZ}", "strict": False}, {"range": f"C{F0}:C{LZ}", "type": "list_range", "source": f"{PR}!$B${F0}:$B${PZ}", "strict": False}, {"range": f"F{F0}:F{LZ}", "type": "list", "values": PAYS, "strict": False}], "number_formats": [{"range": f"E{F0}:E{LZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:K5"), bold(f"B{F0}:C{LZ}", 10), {"range": f"D{F0}:I{LZ}", "align": "center"}, bold(f"J{F0}:K{LZ}", 10, None, "center")]}


def bp_tab(data):
    b = data["b"]
    f = [cell("B3", "Pick your next fair. The list uses what you've sold at past fairs.")]
    put(f, 4, "BC", ["Your plan", "Yours"])
    for k, (n, v) in enumerate([("Fair", b["fair"]), ("Sales you hope for", b["goal"]), ("Extra, to be safe", b["x"])]):
        put(f, 5 + k, "BC", [n, v])
    f.append(cell("B8", "Leave Sales blank to use your average."))
    I = lambda c: f"INDEX({fa(c)},MAX(1,S5))"
    f += [cell("S5", f"={find(key('C5'), fa('S'))}", "0"), cell("S6", f'=COUNTIFS({fa("T")},4,{fa("K")},">0")', "0"), cell("S7", f'=IF(S6=0,0,SUMIFS({fa("K")},{fa("T")},4,{fa("K")},">0")/S6)', "0"), cell("S8", "=IF(N(C6)>0,C6,S7)", "0"), cell("S9", "=IF(S7=0,1,S8/S7)", "0.00"), cell("S10", f"=IF(SUM({sl('Y')})=0,0,ROUND(SUM({sl('Z')})/SUM({sl('Y')}),4))", "0.00"), cell("S11", f"=IF(S5=0,0,ROUND({pos(I('G'))}+{pos(I('H'))}+{pos(I('I'))}*{V['MILE']},2))", "0.00")]
    w = lambda x: f'=IF(S5=0,"",{x})'
    put(f, 4, "EFG", ["This fair", None, "Amount"])
    for k, (n, x, fm) in enumerate([("Booth fee", w(f"ROUND({pos(I('G'))},2)"), MONEY), ("Gas and other costs", w("ROUND(S11-G5,2)"), MONEY), ("You keep from each $1 sold", '=IF(S10=0,"",ROUND(S10,2))', M2N), ("Sales to break even", '=IF(OR(S5=0,S10<=0),"",ROUND(S11/S10,2))', MONEY), ("Sales you hope for", '=IF(S8=0,"",ROUND(S8,2))', MONEY), ("Profit if you get there", '=IF(OR(S5=0,S10=0,S8=0),"",ROUND(S8*S10-S11,2))', M2N), ("That's per hour", f'=IF(OR(G10="",N({I("F")})<=0),"",ROUND(G10/{I("F")},2))', M2N)]):
        f += [cell(f"E{5 + k}", n), cell(f"G{5 + k}", x, fm)]
    put(f, B0 - 1, "BCDEFGH", ["Product", "Sold at a usual fair", "Bring", "You have", "Make", "Price", "Check"])
    for k in range(NB):
        r = B0 + k
        i = lambda c: f"INDEX({pr(c)},MAX(1,S{r}))"
        w = lambda x: f'=IF(S{r}=0,"",{x})'
        f += [cell(f"S{r}", f"=IF(COUNT({pr('W')})<{k + 1},0,{NP + 1}-MOD(LARGE({pr('W')},{k + 1}),1000))", "0"), cell(f"T{r}", f"=IF(OR(S{r}=0,$S$6=0),0,{i('V')}/MAX(1,$S$6))", "0.0"), cell(f"B{r}", w(i("B"))), cell(f"C{r}", w(f"ROUND(T{r},1)"), "0.0"), cell(f"D{r}", w(f"ROUNDUP(ROUND(T{r}*$S$9*(1+{pos('$C$7')}),6),0)"), "0;-0;-"), cell(f"E{r}", w(f"MAX(0,{i('L')})"), "0"), cell(f"F{r}", w(f"MAX(0,D{r}-E{r})"), "0;-0;-"), cell(f"G{r}", w(pos(i("E"))), MONEY),
              cell(f"H{r}", w(f'IF(T{r}=0,"New, try a few",IF(F{r}>0,"Make more","Ready"))'))]
    h = f"H{B0}:H{BZ}"
    f.append(cell("B12", f'=IF(S5=0,"Pick a fair from your list.",IF(S10=0,"Add some fair sales first. Then this fills in.",IF(S10<0,"Your products cost more than you sell them for. See Products.",IF(N(G10)<0,"You\'d lose money here. You need about "&TEXT(G8,"$#,##0")&" in sales to break even.",IF(COUNTIF({h},"Make more")>0,"You need about "&TEXT(G8,"$#,##0")&" in sales to break even. "&COUNTIF({h},"Make more")&IF(COUNTIF({h},"Make more")=1," product runs"," products run")&" short.","You need about "&TEXT(G8,"$#,##0")&" in sales to break even. Your stock is ready.")))))'))
    return {"name": BP_T, "columns": [], "hide_gridlines": True, "tab_color": SKY, "grid_rows": BZ + 2, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 26, "D": 11, "E": 12, "F": 17, "G": 14, "H": 18, "I": 3, "J": 14, "K": 14, "L": 14, "M": 14, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:H2", "BOOTH PLANNER"), sub("J2:M2", "WHAT TO BRING", "center", SKY), sub(f"B{B0 - 2}:H{B0 - 2}", "BEST SELLERS FIRST")], "formulas": f,
            "conditional_formats": [bad_input("C6:C7"), cf("C5", 'AND($C$5<>"",$S$5=0)', WARN), cf("B12:H12", 'OR(LEFT($B$12,6)="You\'d l",LEFT($B$12,4)="Your")', WARN), cf("B12:H12", 'RIGHT($B$12,6)="ready."', GOOD), cf("B12:H12", '$B$12<>""', SKY), eq(h, "Ready", GOOD), eq(h, "Make more", WARN), cf(h, f'$H{B0}<>""', SKY), cf("G10:G11", "N(G10)<0", WARN)],
            "fills": [{"range": "B4:C4", "color": FOR}, {"range": "E4:G4", "color": TER}, {"range": "E5:G11", "color": CALC}, {"range": "E8:G8", "color": SKY}, {"range": f"B{B0 - 1}:H{B0 - 1}", "color": FOR}, {"range": f"B{B0}:H{BZ}", "color": CALC}, {"range": f"D{B0}:D{BZ}", "color": SKY_L}], "borders": [{"range": "B4:C7", "color": BORDER}, {"range": "E4:G11", "color": BORDER, "inner_vertical": False}, {"range": f"B{B0 - 1}:H{BZ}", "color": BORDER}],
            "validations": [{"range": "C5", "type": "list_range", "source": f"{FA}!$C${F0}:$C${FZ}", "strict": False}], "number_formats": [{"range": "C6", "format": MONEY}, {"range": "C7", "format": "0%"}],
            "text_styles": [note("B3", 10), head("B4:C4"), bold("E4", 9, WHITE, "left"), head("G4"), bold("B5:B7", 10), bold("C5:C7", 12, TER, "center"), note("B8", 9), bold("E5:E11", 10), bold("G5:G11", 11, None, "center"), bold("B12", 11), head(f"B{B0 - 1}:H{B0 - 1}"), bold(f"B{B0}:B{BZ}", 10), {"range": f"C{B0}:C{BZ}", "align": "center"}, bold(f"D{B0}:D{BZ}", 12, None, "center"), {"range": f"E{B0}:G{BZ}", "align": "center"}, bold(h, 10, None, "center")],
            "charts": [{"type": "barh", "anchor": "J4", "data": f"{BP_T}!D{B0 - 1}:D{B0 + 11}", "categories": f"{BP_T}!B{B0}:B{B0 + 11}", "width": 10.5, "height": 11, "colors": [TER], "legend": False}]}


def pk_tab(data):
    K = lambda c: f"{c}{K0}:{c}{KZ}"
    f = [cell("B3", "Tick things off as you load the car. Clear the ticks before the next fair."), cell("B5", '=IF(S5=0,"Add what you need to bring.",IF(S6=S5,"All packed. Have a great fair!","Packed "&S6&" of "&S5&". "&(S5-S6)&" to go."))'), cell("S5", f"=SUM({K('S')})", "0"), cell("S6", f"=SUM({K('T')})", "0"), cell("E5", f'=IF(S5=0,"",{bar10("S6/S5")})')]
    put(f, K0 - 1, "BCDEF", ["Group", "What to bring", "How many", "Packed", "Status"])
    for k in range(NK):
        r = K0 + k
        put(f, r, "BCDE", data["pack_"][k])
        f += [cell(f"S{r}", f'=IF({key(f"C{r}")}="",0,1)', "0"), cell(f"T{r}", f"=IF(AND(S{r}=1,{tick(f'E{r}')}),1,0)", "0"), cell(f"F{r}", f'=IF(S{r}=0,"",IF(T{r}=1,"Packed","To pack"))')]
    put(f, K0 - 1, "HIJK", ["Group", "Things", "Still to pack", "How far"])
    for k, c in enumerate(CATS + ["Everything else"]):
        r = K0 + k
        cnt = lambda x: f'SUMIFS({K(x)},{K("B")},H{r})'
        n, left = (cnt("S"), f"I{r}-{cnt('T')}") if k < 6 else (f"SUM({K('S')})-SUM(I{K0}:I{r - 1})", f"SUM({K('S')})-SUM({K('T')})-SUM(J{K0}:J{r - 1})")
        f += [cell(f"H{r}", c), cell(f"I{r}", f"={n}", "0"), cell(f"J{r}", f"={left}", "0"), cell(f"K{r}", f'=IF(I{r}=0,"",{bar10(f"(I{r}-J{r})/I{r}")})')]
    s = f"F{K0}:F{KZ}"
    return {"name": PK_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": KZ + 1, "grid_cols": 20, "freeze": f"A{K0}", "column_widths": {"A": 2.5, "B": 15, "C": 34, "D": 12, "E": 18, "F": 14, "G": 3, "H": 18, "I": 11, "J": 14, "K": 18, "L": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:K2", "PACKING LIST")], "formulas": f,
            "conditional_formats": [cf("B5:D5", "AND($S$5>0,$S$6=$S$5)", GOOD), cf("B5:D5", '$B$5<>""', SKY), eq(s, "Packed", GOOD), eq(s, "To pack", SKY_L), bad_input(f"D{K0}:D{KZ}")], "fills": [{"range": f"B{K0 - 1}:E{K0 - 1}", "color": FOR}, {"range": f"F{K0 - 1}", "color": TER}, {"range": f"F{K0}:F{KZ}", "color": CALC}, {"range": f"H{K0 - 1}:K{K0 - 1}", "color": TER}, {"range": f"H{K0}:K{K0 + 6}", "color": CALC}], "borders": [{"range": f"B{K0 - 1}:F{KZ}", "color": BORDER}, {"range": f"H{K0 - 1}:K{K0 + 6}", "color": BORDER}],
            "validations": [{"range": f"B{K0}:B{KZ}", "type": "list", "values": CATS, "strict": False}, {"range": f"E{K0}:E{KZ}", "type": "list", "values": [TICK], "strict": False}],
            "text_styles": [note("B3", 10), bold("B5", 12), bold("E5", 12, TER), head(f"B{K0 - 1}:F{K0 - 1}"), head(f"H{K0 - 1}:K{K0 - 1}"), {"range": f"B{K0}:B{KZ}", "align": "center"}, bold(f"C{K0}:C{KZ}", 10), {"range": f"D{K0}:D{KZ}", "align": "center"}, bold(f"E{K0}:E{KZ}", 12, TER, "center"), bold(s, 10, None, "center"), bold(f"H{K0}:H{K0 + 6}", 10), {"range": f"I{K0}:J{K0 + 6}", "align": "center"}, bold(f"K{K0}:K{K0 + 6}", 10, TER)]}


def cb_tab(data):
    f = [cell("B3", "One row per fair. Count the box at the end of the day, with the change you started with.")]
    put(f, 5, "BCDEFGHIJ", ["Fair", "Cash to start", "Cash you took out", "Cash at the end", "Cash sales", "Should be there", "Over or short", "Card and app sales", "Status"])
    for k in range(NC):
        r = F0 + k
        put(f, r, "BCDE", data["box"][k])
        w = lambda x: f'=IF(S{r}=0,"",{x})'
        q = lambda m: f'SUMIFS({sl("Y")},{sl("S")},S{r},{sl("W")},"{m}")'
        f += [cell(f"S{r}", f"={find(key(f'B{r}'), fa('S'))}", "0"), cell(f"F{r}", w(f"ROUND({q('1')},2)"), MONEY), cell(f"G{r}", w(f"ROUND({pos(f'C{r}')}+F{r}-{pos(f'D{r}')},2)"), M2N), cell(f"H{r}", f'=IF(OR(S{r}=0,NOT(ISNUMBER(E{r}))),"",ROUND(E{r}-G{r},2))', M2N), cell(f"I{r}", w(f"ROUND({q('>1')},2)"), MONEY),
              cell(f"J{r}", f'=IF({key(f"B{r}")}="","",IF(S{r}=0,"Check the fair",IF(COUNTIF({cb("S")},S{r})>1,"Listed twice",IF(H{r}="","Count your cash",IF(H{r}=0,"Matches",IF(H{r}>0,"Over","Short"))))))')]
    z = CZ + 1
    f += [cell(f"B{z}", "All fairs")] + [cell(f"{c}{z}", f"=ROUND(SUM({c}{F0}:{c}{CZ}),2)", M2N) for c in "FHI"]
    s = f"J{F0}:J{CZ}"
    return {"name": CB_T, "columns": [], "hide_gridlines": True, "tab_color": TER, "grid_rows": z + 1, "grid_cols": 19, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 28, "C": 14, "D": 18, "E": 16, "F": 13, "G": 16, "H": 14, "I": 19, "J": 17, "K": 2.5, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:J2", "CASH BOX")], "formulas": f,
            "conditional_formats": [bad_input(f"C{F0}:E{CZ}"), eq(s, "Matches", GOOD), eq(s, "Over", SKY), eq(s, "Count your cash", SKY), cf(s, f'$J{F0}<>""', WARN), cf(f"H{F0}:H{CZ}", f"N($H{F0})<0", WARN)], "fills": [{"range": "B5:E5", "color": FOR}, {"range": "F5:J5", "color": TER}, {"range": f"F{F0}:J{CZ}", "color": CALC}, {"range": f"B{z}:J{z}", "color": SKY}], "borders": [{"range": f"B5:J{z}", "color": BORDER}],
            "validations": [{"range": f"B{F0}:B{CZ}", "type": "list_range", "source": f"{FA}!$C${F0}:$C${FZ}", "strict": False}], "number_formats": [{"range": f"C{F0}:E{CZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:J5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:I{CZ}", "align": "center"}, bold(f"F{z}:I{z}", 10, None, "center"), bold(s, 10, None, "center")]}


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Everything here is for "&{Y}&". Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Fairs", "Items sold", "Sales", "Card fees", "Cost of items", "Booth and travel", "Profit", "Hours", "You earn per hour", "Sales per fair"])
    for m in range(1, 13):
        r = 5 + m
        S = lambda c: f"SUMIFS({sl(c)},{sl('V')},{Y}*100+{m})"
        T = lambda c, x="": f"SUMIFS({fa(c)},{fa('U')},{Y}*100+{m}{x})"
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", f"=COUNTIF({fa('U')},{Y}*100+{m})", "0"), cell(f"D{r}", "=" + S("U"), "#,##0")] + [cell(f"{c}{r}", f"=ROUND({S(x)},2)", MN) for c, x in (("E", "G"), ("F", "H"), ("G", "I"))]
        hx = f',{fa("F")},">0"'
        f += [cell(f"H{r}", f"=ROUND({T('W')},2)", MN), cell(f"I{r}", f"=ROUND(E{r}-F{r}-G{r}-H{r},2)", MN), cell(f"J{r}", f"=ROUND({T('F', hx)},1)", "0.0"), cell(f"U{r}", f"=E{r}", MN), cell(f"V{r}", f"=I{r}", MN)]
    for c, fm in (("C", "0"), ("D", "#,##0"), ("E", MN), ("F", MN), ("G", MN), ("H", MN), ("I", MN), ("J", "0.0")):
        f.append(cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", fm))
    for r in range(6, 19):
        f += [cell(f"K{r}", f'=IF(J{r}=0,"",ROUND(I{r}/J{r},2))', M2N), cell(f"L{r}", f'=IF(C{r}=0,"",ROUND(E{r}/C{r},2))', MN)]
    f += [cell("U5", "Sales"), cell("V5", "Profit"), cell("B18", "Year")]
    put(f, 21, "BCDEFG", ["Best fairs, all years", "Date", "Sales", "Profit", "Per hour", "Go back?"])
    for k in range(10):
        r = 22 + k
        i = lambda c: f"INDEX({fa(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({fa('Z')})<{k + 1},0,MATCH(LARGE({fa('Z')},{k + 1}),{fa('Z')},0))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")})'), cell(f"C{r}", f'=IF($S{r}=0,"",IF({okd(i("B"))},INT({i("B")}),"No date"))', DATE_FMT), cell(f"D{r}", f'=IF($S{r}=0,"",{i("K")})', MN), cell(f"E{r}", f'=IF($S{r}=0,"",{i("M")})', MN), cell(f"F{r}", f'=IF($S{r}=0,"",{i("N")})', M2N), cell(f"G{r}", f'=IF($S{r}=0,"",{i("O")})')]
    put(f, 21, "IJK", ["How people paid", "Sales", "Share"])
    for k, n in enumerate(["Cash", "Card", "App or other"]):
        r = 22 + k
        f += [cell(f"I{r}", n), cell(f"J{r}", f'=ROUND(SUMIFS({sl("Y")},{sl("W")},{k + 1},{sl("V")},">="&{Y}*100,{sl("V")},"<"&{Y}*100+100),2)', MN), cell(f"K{r}", f'=IF(SUM(J$22:J$24)=0,"",ROUND(J{r}/SUM(J$22:J$24),3))', "0%")]
    s = "G22:G31"
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": 53, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 28, "C": 14, "D": 12, "E": 12, "F": 12, "G": 16, "H": 17, "I": 18, "J": 12, "K": 18, "L": 16, "M": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:G20", "WHICH FAIRS PAY THE MOST", "left", SKY_L), sub("I20:K20", "CASH OR CARD", "left", TER_L), sub("B33:G33", "SALES AND PROFIT"), sub("I33:L33", "ITEMS SOLD", "left", SKY_L)], "formulas": f,
            "conditional_formats": [cf("I6:I18", "N($I6)<0", WARN), cf("E22:F31", "N(E22)<0", WARN), eq(s, "Go again", GOOD), eq(s, "Maybe", TER_L), cf(s, '$G22="Lost money"', WARN)], "fills": [{"range": "B5:L5", "color": FOR}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": SKY}, {"range": "B21:G21", "color": TER}, {"range": "B22:G31", "color": CALC}, {"range": "I21:K21", "color": TER}, {"range": "I22:K24", "color": CALC}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:G31", "color": BORDER}, {"range": "I21:K24", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("B21:G21"), head("I21:K21"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), bold("B22:B31", 10), {"range": "C22:F31", "align": "center"}, bold(s, 10, None, "center"), bold("I22:I24", 10), {"range": "J22:K24", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B34", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 16.5, "height": 7.6, "colors": [SKY, TER]}, {"type": "bar", "anchor": "I34", "data": f"{MO_T}!D5:D17", "categories": f"{MO_T}!B6:B17", "width": 11.8, "height": 7.6, "colors": [FOR], "legend": False}]}


def dash_tab(data):
    G_ = V["GOAL"]
    ks = [kpi("B5", "SALES THIS YEAR", f"={MO}!E18", MN, TER), kpi("D5", "PROFIT", f"={MO}!I18", MN, FOR), kpi("F5", "YOU EARN PER HOUR", f'=IF({MO}!K18="","-",{MO}!K18)', M2N, SKY), kpi("H5", "SALES GOAL", f'=IF({G_}=0,"-",ROUND({MO}!E18/{G_},3))', "0%", TER),
          kpi("B9", "FAIRS DONE", f"={MO}!C18", "0", FOR), kpi("D9", "FAIRS BOOKED", f"=COUNT({fa('X')})", "0", SKY), kpi("F9", "SALES PER FAIR", f'=IF({MO}!L18="","-",{MO}!L18)', MN, TER), kpi("H9", "THINGS TO MAKE", "=R6", "0", FOR)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    n = lambda s: f'COUNTIF({fa("O")},"{s}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&TEXT({V["TODAY"]},"mmmm d, yyyy")'), cell("R4", f"={n('Mark as Done')}+{n('Add your sales')}", "0"), cell("R5", f"={n('Apply soon')}", "0"), cell("R6", f'=COUNTIF({pr("O")},"Make more")+COUNTIF({pr("O")},"Sold out")', "0"), cell("R7", f'=COUNTIF({fa("T")},">0")', "0"), cell("R8", f"={n('Check the status')}+{n('Add a date')}+{n('Add your hours')}", "0"),
         cell("B13", f'=IF(R7=0,"Add your first fair on Fairs.",IF(R8>0,{pl("R8", "fair needs", "fairs need")}&" a fix. See the red cells on Fairs.",IF(R4>0,{pl("R4", "past fair needs", "past fairs need")}&" sales added or a Done.",IF(R5>0,{pl("R5", "application is", "applications are")}&" due soon. See the list below.",IF(R6>0,{pl("R6", "product is", "products are")}&" running low. See Products.","All set. Enjoy your next fair!")))))')]
    put(f, 16, "BCDE", ["Fair", "Date", "Booth fee", "When"])
    put(f, 16, "GHI", ["Product", "Left", "Status"])
    put(f, 28, "BCDE", ["Fair", "Date", "Apply by", "What's next"])
    put(f, 28, "GHI", ["Product", "Sold", "Profit"])
    rk = lambda r, col, k, src: cell(r, f"=IF(COUNT({src(col)})<{k + 1},0,MOD(SMALL({src(col)},{k + 1}),1000))", "0")
    dt = lambda x: f'IF({okd(x)},INT({x}),"No date")'
    for k in range(9):
        r = 17 + k
        i, j = (lambda c: f"INDEX({fa(c)},$S{r})"), (lambda c: f"INDEX({pr(c)},$T{r})")
        f += [rk(f"S{r}", "X", k, fa), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{dt(i("B"))})', "mmm d"), cell(f"D{r}", f'=IF($S{r}=0,"",{pos(i("G"))})', MONEY), cell(f"E{r}", f'=IF($S{r}=0,"",{i("O")})'),
              rk(f"T{r}", "U", k, pr), cell(f"G{r}", f'=IF($T{r}=0,"",{j("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{j("L")})', "#,##0;-#,##0"), cell(f"I{r}", f'=IF($T{r}=0,"",{j("O")})')]
    for k in range(7):
        r = 29 + k
        i, j = (lambda c: f"INDEX({fa(c)},$S{r})"), (lambda c: f"INDEX({pr(c)},$T{r})")
        f += [rk(f"S{r}", "Y", k, fa), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{dt(i("B"))})', "mmm d"), cell(f"D{r}", f'=IF($S{r}=0,"",{dt(i("J"))})', "mmm d"), cell(f"E{r}", f'=IF($S{r}=0,"",{i("O")})'),
              cell(f"T{r}", f"=IF(COUNT({pr('T')})<{k + 1},0,MATCH(LARGE({pr('T')},{k + 1}),{pr('T')},0))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{j("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{j("K")})', "#,##0"), cell(f"I{r}", f'=IF($T{r}=0,"",{j("N")})', MN)]
    y, s, e1, e2 = 37, "I17:I25", "E17:E25", "E29:E35"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": FOR, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 15, "D": 14, "E": 21, "F": 14, "G": 28, "H": 14, "I": 17, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY CRAFT FAIRS"), sub("B15:E15", "COMING UP"), sub("G15:I15", "STOCK, LOWEST FIRST", "left", TER_L), sub("B27:E27", "FAIRS TO APPLY FOR", "left", SKY_L), sub("G27:I27", "WHAT EARNS THE MOST AT FAIRS"), sub(f"B{y}:E{y}", "SALES AND PROFIT", "left", TER_L), sub(f"G{y}:I{y}", "BEST FAIRS, PER HOUR", "left", SKY_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$7=0,$R$8+$R$4>0)", WARN), cf("B13:I13", "$R$5+$R$6>0", SKY), cf("B13:I13", '$B$13<>""', GOOD), eq(s, "Good", GOOD), eq(s, "Make more", SKY), cf(s, '$I17<>""', WARN), cf(e1, 'OR($E17="Mark as Done",$E17="Add a date")', WARN), cf(e1, '$E17<>""', SKY), eq(e2, "Apply soon", SKY), eq(e2, "Missed the date", WARN)],
            "fills": [{"range": "B16:E16", "color": FOR}, {"range": "G16:I16", "color": TER}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}, {"range": "B28:E28", "color": TER}, {"range": "G28:I28", "color": FOR}, {"range": "B29:E35", "color": CALC}, {"range": "G29:I35", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("B16:E25", "G16:I25", "B28:E35", "G28:I35")],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), head("B28:E28"), head("G28:I28"), bold("B17:B25", 10), {"range": "C17:D25", "align": "center"}, bold(e1, 10, None, "center"), bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center"), bold("B29:B35", 10), {"range": "C29:D35", "align": "center"}, bold(e2, 10, None, "center"), bold("G29:G35", 10), {"range": "H29:I35", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 15, "height": 7.6, "colors": [SKY, TER]}, {"type": "barh", "anchor": f"G{y + 1}", "data": f"{MO_T}!F21:F29", "categories": f"{MO_T}!B22:B29", "width": 11.6, "height": 7.6, "colors": [FOR], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, pr_tab, fa_tab, sl_tab, bp_tab, pk_tab, cb_tab, mo_tab)]
    return {"filename": "Craft Fair & Market Tracker", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": TER, "section_colors": [FOR, SKY_L, TER_L], "chart_palette": [FOR, SKY, TER]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
