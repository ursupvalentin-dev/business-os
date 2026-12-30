"""Sheetsmith spec generator: Jewelry Pricing & Profit (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

NAV, GLD, CHA, NAV_L, GLD_L, CHA_L, WHITE = "26324A", "8F6F34", "EBD9AE", "E5E8EE", "F4EDDF", "FBF6E9", "FFFFFF"
C.configure(INK="202839", DARK=(NAV, GLD), MAIN=NAV, SUBC=NAV_L, BORDER="DEDFE3", CALC="F9F9F8")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, MT_T, ME_T, PI_T, CU_T, ML_T, SA_T, MO_T = ("Start Here", "Dashboard", "Setup", "Materials", "Metal Calculator", "Pieces", "Consignment", "Make Log", "Sales", "Monthly")
SET, MT, CA, ME, CU, ML, SA, MO = (f"'{t}'" for t in (SET_T, MT_T, PI_T, ME_T, CU_T, ML_T, SA_T, MO_T))
F0, NU, ND, NQ, NL, NS, NC, NM = 6, 60, 50, 60, 300, 300, 6, 12
UZ, DZ, QZ, LZ, SZ = (F0 + n - 1 for n in (NU, ND, NQ, NL, NS))
CH0 = 18
CHZ = CH0 + NC - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "TODAY", "YR", "PAY", "MAR", "END", "PACK", "WS", "KEEP", "FEE", "FIX"])}
TICK, M0, MN, M2N = "✓", "$#,##0", "$#,##0;-$#,##0", "$#,##0.00;-$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z: (lambda c: f"{s}!${c}${F0}:${c}${z}")
mt, ca, cu, ml, sa = rng(MT, UZ), rng(CA, DZ), rng(CU, QZ), rng(ML, LZ), rng(SA, SZ)
CHK = f"{SET}!$S${CH0}:$S${CHZ}"
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'
pos = lambda x: f"MAX(0,N({x}))"


METALS = [("24K gold", 0, .999), ("18K gold", 0, .75), ("14K gold", 0, .583), ("10K gold", 0, .417), ("Fine silver", 1, .999), ("Sterling silver", 1, .925), ("Platinum 950", 2, .95), ("Other", 0, None)]
M0R, MWR = 12, 24
MZR = MWR + NM - 1


def default_data():
    X = TICK
    mats = [("Gold filled chain", "Chain", "inch", 120, 42, 5, 120), ("Sterling chain", "Chain", "inch", 120, 36, 2, 60), ("Gold filled wire", "Metal", "inch", 240, 34, 2, 60), ("Sterling sheet", "Metal", "gram", 50, 72, 2, 15), ("Gold filled ear hooks", "Finding", "pair", 20, 15, 3, 10), ("Sterling ear posts", "Finding", "pair", 20, 12, 2, 10), ("Freshwater pearls", "Bead", "each", 40, 16, 5, 40), ("Turquoise beads", "Bead", "each", 60, 14, 4, 40), ("Moonstone", "Stone", "each", 10, 26, 2, 6), ("Birthstone charms", "Charm", "each", 24, 26, 2, 12), ("Gold filled clasps", "Finding", "each", 20, 18, 2, 10), ("Jump rings", "Finding", "each", 200, 9, 2, 60), ("Beading thread", "Other", "foot", 90, 5, 1, 20)]
    q = lambda n, m, mi, ex, p: (n,) + tuple(x for a in (m + [(None, None)] * 4)[:4] for x in a) + (mi, ex, p)
    items = [q("Pearl drop earrings", [("Gold filled ear hooks", 1), ("Freshwater pearls", 2), ("Gold filled wire", 4)], 15, .4, 34), q("Turquoise bracelet", [("Turquoise beads", 24), ("Beading thread", 2), ("Gold filled clasps", 1)], 20, .4, 42), q("Birthstone necklace", [("Gold filled chain", 18), ("Birthstone charms", 1), ("Gold filled clasps", 1), ("Jump rings", 3)], 15, .4, 48), q("Moonstone ring", [("Sterling sheet", 4), ("Moonstone", 1)], 50, .8, 88), q("Hammered hoops", [("Gold filled wire", 9)], 20, .4, 30), q("Silver disc studs", [("Sterling sheet", 1.5), ("Sterling ear posts", 1)], 25, .4, 36), q("Pearl choker", [("Freshwater pearls", 30), ("Beading thread", 2), ("Gold filled clasps", 1)], 35, .8, 78), q("Layered necklace", [("Gold filled chain", 34), ("Gold filled clasps", 1), ("Jump rings", 4)], 20, .4, 62), q("Stacking ring", [("Gold filled wire", 4)], 12, .3, 11), q("Charm anklet", [("Sterling chain", 10), ("Birthstone charms", 2), ("Jump rings", 3)], 15, .3, None)]
    d = lambda m, a: (2027, m, a)
    cust = [("Harbor Gallery", "Moonstone ring", d(2, 20), 2, 2, None, None, None, d(4, 5)), ("Harbor Gallery", "Pearl drop earrings", d(2, 20), 4, 3, 1, None, None, d(4, 5)), ("The Blue Door", "Birthstone necklace", d(3, 28), 4, 2, None, 52, .45, None), ("The Blue Door", "Hammered hoops", d(4, 2), 4, None, None, None, .45, None), ("Harbor Gallery", "Layered necklace", d(5, 22), 2, None, None, None, None, None)]
    log = [(d(1, 7), "Pearl drop earrings", 8, 118), (d(1, 16), "Birthstone necklace", 6, 85), (d(1, 29), "Moonstone ring", 4, 230), (d(2, 6), "Turquoise bracelet", 4, 84), (d(2, 18), "Hammered hoops", 8, 150), (d(3, 1), "Layered necklace", 4, 82), (d(3, 12), "Silver disc studs", 6, 140), (d(3, 24), "Stacking ring", 10, 122), (d(4, 7), "Pearl choker", 3, 100), (d(4, 19), "Birthstone necklace", 6, 88), (d(5, 3), "Pearl drop earrings", 6, 80), (d(5, 14), "Moonstone ring", 3, 160), (d(5, 27), "Turquoise bracelet", 3, 58), (d(6, 4), "Layered necklace", 4, 78), (d(6, 8), "Hammered hoops", 4, 76)]
    s = [((1, 18), "Pearl drop earrings", 1, 1), ((1, 27), "Birthstone necklace", 1, 1), ((2, 5), "Birthstone necklace", 2, 1), ((2, 9), "Pearl drop earrings", 2, 1), ((2, 13), "Moonstone ring", 1, 1), ((2, 27), "Hammered hoops", 1, 1), ((3, 6), "Turquoise bracelet", 1, 1), ((3, 20), "Stacking ring", 3, 2), ((3, 20), "Silver disc studs", 2, 2), ((3, 29), "Layered necklace", 1, 1), ((4, 10), "Turquoise bracelet", 2, 2), ((4, 10), "Stacking ring", 2, 2), ((4, 23), "Pearl choker", 1, 1), ((5, 1), "Birthstone necklace", 3, 1), ((5, 6), "Pearl choker", 1, 1), ((5, 8), "Pearl drop earrings", 3, 2), ((5, 8), "Layered necklace", 1, 2), ((5, 20), "Moonstone ring", 1, 1), ((6, 3), "Silver disc studs", 1, 1), ((6, 10), "Birthstone necklace", 1, 1), ((6, 11), "Moonstone ring", 1, 1)]
    ch = [None, "Online shop", "Craft market", "Friends"]
    sales = [(d(*a), f"#{501 + i}", b, q_, None, 5 if c == 1 else None, 4.9 if c == 1 else None, ch[c], X if i < 19 else None) for i, (a, b, q_, c) in enumerate(s)]
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    me = {"spot": [4000, 50, 1600], "metals": [(n, p, "" if p is None else ("Gold", "Silver", "Platinum")[s]) for n, s, p in METALS], "rows": pad([("Sterling sheet, new", "Sterling silver", 50, .3), ("14K ring blank", "14K gold", 2.4, .2), ("Bench scraps", "Sterling silver", 38, -.15), ("Old 10K chain", "10K gold", 3.1, -.15)], NM, 4)}
    me["metals"][7] = (None, None, None)
    return {"name": "Marlow & Moon", "today": (2027, 6, 12), "year": 2027, "pay": 20, "mar": .25, "end": 0, "pack": 2.2, "ws": .5, "keep": .4, "ch": pad([("Online shop", .095, .45), ("Craft market", .026, .1), ("Friends", 0, 0)], NC, 3), "mats": pad(mats, NU, 7), "items": pad(items, ND, 12), "cust": pad(cust, NQ, 9), "log": pad(log, NL, 4), "sales": pad(sales, NS, 9), "me": me}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: what your time is worth, the profit you want and your shop fees.", "2. Materials: metal, chain, stones, beads and findings. You'll see what's left.", "3. Metal Calculator: what gold, silver or platinum is worth by weight.", "4. Pieces: pick up to four materials for each piece. You get the lowest price to charge.", "5. Consignment: what's at each store, and who owes you.", "6. Make Log: log what you finish and how long it took.", "7. Sales: log each order to see your true profit.", "8. Monthly: your year, month by month."]
    tips = [("You earn per hour", "What's left for you after materials, packaging and fees, for each hour."), ("Pay and profit", "Profit is on top of your pay. Add the two and that's what you keep."), ("Wholesale price", "It turns red if a store would pay less than the piece costs you."), ("Consignment", "The store sells for you, keeps a share and pays you later."), ("Extras", "Polishing cloth, ear backs, glue, tags."), ("The example", "Materials, prices and fees are made up to show how it works."), ("Start fresh", "Clear the white cells on each tab, then type your own.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: good price, paid, or plenty left."), (CHA, "Gold: running low, a low price, or money owed."), (WARN, "Red: losing money, out of stock, or something to check.")]
    return C.start_tab(START, "JEWELRY PRICING & PROFIT", "Know what every piece costs and what to charge.", steps, tips, colors, "Thank you for your purchase! Happy making.", NAV, GLD, GLD_L, GLD)


def set_tab(data):
    rows = [("Shop name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Clear this to use today's date."), ("Year to show", "year", "0", "Used on Dashboard and Monthly."), ("Your pay per hour", "pay", MONEY, "What you want to earn for each hour you work."), ("Profit on top", "mar", "0%", "Extra for the shop after materials, fees and your pay."), ("Price ending", "end", "0.00", "0 gives whole dollars, 0.99 gives $17.99. Leave blank for exact prices."), ("Packaging per order", "pack", MONEY, "Box, pouch, card and mailer."), ("Wholesale discount", "ws", "0%", "What stores get off your normal price when they buy up front."), ("Stores keep", "keep", "0%", "The share a store keeps when it sells your pieces for you.")]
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
    vals = ['=TRIM(C5&"")', f"=IF({okd('C6')},INT(C6),TODAY())", "=IF(N(C7)>=1900,INT(C7),YEAR(R5))", "=MAX(0,N(C8))", "=MAX(0,N(C9))", "=IF(ISNUMBER(C10),MIN(0.99,MAX(0,C10)),-1)", "=MAX(0,N(C11))", "=MIN(1,MAX(0,N(C12)))", "=MIN(1,MAX(0,N(C13)))", f"=MIN(1,MAX(0,N(C{CH0})))", f"=MAX(0,N(D{CH0}))"]
    f += [cell(f"R{4 + i}", v, "0") for i, v in enumerate(vals)]
    f += [cell(f"B{CHZ + 1}", "The first shop is used to price your pieces."), cell("B15", '=IF(ROUND(R13+R8,6)>=0.95,"Your fees and profit add up to almost the whole price. Lower one of them.","")')]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": CHZ + 4, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 24, "D": 66, "E": 2.5, "R": 10, "S": 10}, "hidden_columns": ["R", "S"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C9"), bad_input("C11:C13"), bad_input(f"C{CH0}:D{CHZ}"), cf("B15:D15", '$B$15<>""', WARN)], "validations": [{"range": "C10", "type": "list", "values": ["0.99", "0.95", "0.50", "0"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": CHA_L}, {"range": f"B{CH0 - 1}:D{CH0 - 1}", "color": CHA_L}], "borders": [{"range": "B4:D13", "color": BORDER}, {"range": f"B{CH0 - 1}:D{CHZ}", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B{CH0 - 1}:D{CH0 - 1}", 10, None, "center"), bold("B5:B13", 10), bold("C5:C13", 11, GLD, "center"), note("D5:D13", 9), bold(f"B{CH0}:B{CHZ}", 10), bold(f"C{CH0}:D{CHZ}", 11, GLD, "center"), note(f"B{CHZ + 1}", 9), bold("B15", 10)]}


def sa_tab(data):
    f = [cell("B3", "One row per order. Packaging and the order fee count once on each row. Leave Price blank to use the one on Pieces.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Date", "Order", "Piece", "How many", "Price each", "Shipping paid by customer", "Shipping you paid", "Where", "Sent", "Sales", "Fees", "Costs", "Profit"])
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["sales"][k])
        w = lambda x: f'=IF(S{r}*V{r}=0,"",{x})'
        f += [cell(f"S{r}", f"={find(key(f'D{r}'), ca('AA'))}", "0"), cell(f"T{r}", f'=IF({key(f"I{r}")}="",1,{find(key(f"I{r}"), CHK)})', "0"), cell(f"V{r}", f"=IF(S{r}=0,0,MAX(0,N(E{r})))", "0"), cell(f"X{r}", f"=IF(AND(V{r}>0,{okd(f'B{r}')}),IF(YEAR(B{r})={V['YR']},1,0),0)", "0"), cell(f"W{r}", f"=IF(X{r}=1,MONTH(B{r}),0)", "0"),
              cell(f"K{r}", w(f"ROUND(V{r}*IF(ISNUMBER(F{r}),MAX(0,F{r}),INDEX({ca('AH')},S{r}))+MAX(0,N(G{r})),2)"), MONEY), cell(f"L{r}", w(f"IF(T{r}=0,0,ROUND(K{r}*MAX(0,N(INDEX({SET}!$C${CH0}:$C${CHZ},T{r})))+MAX(0,N(INDEX({SET}!$D${CH0}:$D${CHZ},T{r}))),2))"), MONEY), cell(f"M{r}", w(f"ROUND(V{r}*N(INDEX({ca('P')},S{r}))+{V['PACK']}+MAX(0,N(H{r})),2)"), MONEY), cell(f"N{r}", w(f"ROUND(K{r}-L{r}-M{r},2)"), M2N),
              cell(f"Z{r}", f"=IF(X{r}=1,ROUND(V{r}*N(INDEX({ca('O')},MAX(1,S{r}))),2),0)", "0.00"), cell(f"Y{r}", f'=IF(AND(V{r}>0,NOT({tick(f"J{r}")})),IF({okd(f"B{r}")},INT(B{r}),99999)*1000+{k + 1},"")', "0")]
    hid = list("STVWXYZ")
    return {"name": SA_T, "columns": [], "hide_gridlines": True, "tab_color": GLD, "grid_rows": SZ + 1, "grid_cols": 26, "freeze": f"A{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 14, "C": 13, "D": 26, "E": 10, "F": 11, "G": 16, "H": 13, "I": 16, "J": 8, "K": 12, "L": 11, "M": 11, "N": 12, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:N2", "SALES")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{SZ}"), cf(f"B{F0}:B{SZ}", f'AND($B{F0}="",$D{F0}<>"")', WARN), cf(f"D{F0}:D{SZ}", f'AND($D{F0}<>"",$S{F0}=0)', WARN), cf(f"E{F0}:E{SZ}", f'AND($D{F0}<>"",N($E{F0})<=0)', WARN), bad_input(f"F{F0}:H{SZ}"), cf(f"I{F0}:I{SZ}", f"$T{F0}=0", WARN), cf(f"J{F0}:J{SZ}", f'$Y{F0}<>""', CHA), cf(f"N{F0}:N{SZ}", f"N($N{F0})<0", WARN)],
            "fills": [{"range": "B5:J5", "color": NAV}, {"range": "K5:N5", "color": GLD}, {"range": f"K{F0}:N{SZ}", "color": CALC}], "borders": [{"range": f"B5:N{SZ}", "color": BORDER}], "validations": [{"range": f"D{F0}:D{SZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}, {"range": f"I{F0}:I{SZ}", "type": "list_range", "source": f"{SET}!$B${CH0}:$B${CHZ}", "strict": False}, {"range": f"J{F0}:J{SZ}", "type": "list", "values": [TICK], "strict": False}],
            "number_formats": [{"range": f"B{F0}:B{SZ}", "format": DATE_FMT}, {"range": f"F{F0}:H{SZ}", "format": MONEY}], "text_styles": [note("B3", 10), dict(head("B5:N5"), wrap=True), {"range": f"B{F0}:C{SZ}", "align": "center"}, bold(f"D{F0}:D{SZ}", 10), {"range": f"E{F0}:I{SZ}", "align": "center"}, bold(f"J{F0}:J{SZ}", 12, GLD, "center"), {"range": f"K{F0}:M{SZ}", "align": "center"}, bold(f"N{F0}:N{SZ}", 10, None, "center")]}


def mt_tab(data):
    f = [cell("B3", "Count each material your way: by the inch, gram, pair or piece. Bought another pack? Add 1 to Packs bought.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Material", "Type", "Counted in", "Amount per pack", "Price per pack", "Packs bought", "Low below", "Cost for one", "Used", "Left", "How much is left", "Status", "Worth"])
    use = [("AN", "AB"), ("AO", "AC"), ("AP", "AD"), ("AQ", "AE")]
    for k in range(NU):
        r = F0 + k
        put(f, r, "BCDEFGH", data["mats"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        tot = f"{pos(f'E{r}')}*{pos(f'G{r}')}"
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"I{r}", w(f"IF(N(E{r})>0,ROUND({pos(f'F{r}')}/E{r},4),0)"), "$0.000"), cell(f"J{r}", w("ROUND(" + "+".join(f"SUMIFS({ca(a)},{ca(b)},{k + 1})" for a, b in use) + ",1)"), "#,##0.0"), cell(f"K{r}", w(f"ROUND({tot}-J{r},1)"), "#,##0.0;-#,##0.0"), cell(f"L{r}", f'=IF(OR(S{r}="",{tot}=0),"",{bar10(f"MAX(0,K{r})/({tot})")})'),
              cell(f"M{r}", w(f'IF(N(E{r})<=0,"Add amount",IF(K{r}<=0,"Out",IF(K{r}<N(H{r}),"Low","Good")))')), cell(f"N{r}", w(f"ROUND(MAX(0,K{r})*I{r},2)"), MONEY), cell(f"T{r}", w(f"ROUND((IF({tot}=0,0,MAX(-9,K{r}/({tot})))+10)*100000,0)*1000+{k + 1}"), "0")]
    z = UZ + 1
    f += [cell(f"B{z}", "All your materials"), cell(f"N{z}", f"=ROUND(SUM(N{F0}:N{UZ}),2)", MONEY)]
    s = f"M{F0}:M{UZ}"
    return {"name": MT_T, "columns": [], "hide_gridlines": True, "tab_color": CHA, "grid_rows": z + 1, "grid_cols": 20, "freeze": f"C{F0}", "column_widths": {"A": 2.5, "B": 27, "C": 12, "D": 13, "E": 16, "F": 15, "G": 14, "H": 12, "I": 13, "J": 11, "K": 11, "L": 18, "M": 13, "N": 12, "O": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:N2", "MATERIALS")], "formulas": f,
            "conditional_formats": [bad_input(f"E{F0}:H{UZ}"), cf(f"B{F0}:B{UZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${UZ}=$S{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Low", CHA), cf(s, f'$M{F0}<>""', WARN)], "fills": [{"range": "B5:H5", "color": NAV}, {"range": "I5:N5", "color": GLD}, {"range": f"I{F0}:N{UZ}", "color": CALC}, {"range": f"B{z}:N{z}", "color": CHA}], "borders": [{"range": f"B5:N{z}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{UZ}", "type": "list", "values": ["Metal", "Chain", "Stone", "Bead", "Finding", "Charm", "Other"], "strict": False}, {"range": f"D{F0}:D{UZ}", "type": "list", "values": ["inch", "gram", "each", "pair", "foot"], "strict": False}], "number_formats": [{"range": f"F{F0}:F{UZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:N5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:K{UZ}", "align": "center"}, bold(f"L{F0}:L{UZ}", 10, GLD), bold(s, 10, None, "center"), {"range": f"N{F0}:N{UZ}", "align": "center"}, bold(f"N{z}", 10, None, "center")]}


def end_price(x):
    e = V["END"]
    return f"IF({e}<0,ROUND({x},2),ROUND(INT({x})+{e}+IF(ROUND(INT({x})+{e},2)<ROUND({x},2),1,0),2))"


SLOTS = [("C", "D", "AB"), ("E", "F", "AC"), ("G", "H", "AD"), ("I", "J", "AE")]


def pi_tab(data):
    f = [cell("B3", "Up to four materials for each piece, and how much of each. Prices are for your first shop.")]
    put(f, 5, "BCDEFGHIJKLM", ["Piece", "Material 1", "How much", "Material 2", "How much", "Material 3", "How much", "Material 4", "How much", "Minutes each", "Extras each", "Your price"])
    put(f, 5, "NOPQRSTUVW", ["Materials", "Your time", "Cost each", "Lowest price to charge", "Wholesale price", "Profit each", "Profit %", "You earn per hour", "Check", "In stock"])
    FEE, FIX = V["FEE"], f"({V['FIX']}+{V['PACK']})"
    for k in range(ND):
        r = F0 + k
        put(f, r, "BCDEFGHIJKLM", data["items"][k])
        w = lambda x: f'=IF(AF{r}=0,"",{x})'
        f += [cell(f"AA{r}", f"={key(f'B{r}')}")] + [cell(f"{h}{r}", f"={find(key(f'{c}{r}'), mt('S'))}", "0") for c, _, h in SLOTS]
        op = [f'OR({h}{r}>0,{key(f"{c}{r}")}="")' for c, _, h in SLOTS[1:]]
        f += [cell(f"AF{r}", f'=IF(AND(AA{r}<>"",AB{r}>0,N(D{r})>0,{",".join(op)},N(K{r})>0),1,0)', "0"),
              cell(f"N{r}", w("ROUND(" + "+".join(f"{pos(f'{q}{r}')}*IF({h}{r}=0,0,INDEX({mt('I')},MAX(1,{h}{r})))" for _, q, h in SLOTS) + ",2)"), MONEY), cell(f"O{r}", w(f"ROUND(K{r}/60*{V['PAY']},2)"), MONEY), cell(f"P{r}", w(f"ROUND(N{r}+O{r}+{pos(f'L{r}')},2)"), MONEY), cell(f"AG{r}", f"=IF(OR(AF{r}=0,ROUND(1-{FEE}-{V['MAR']},6)<0.05),0,(P{r}+{FIX})/(1-{FEE}-{V['MAR']}))", "0.00"), cell(f"Q{r}", f'=IF(AG{r}=0,"",{end_price(f"AG{r}")})', MONEY),
              cell(f"AH{r}", f'=IF(AA{r}="",0,IF(N(M{r})>0,M{r},N(Q{r})))', "0.00"), cell(f"R{r}", f'=IF(AH{r}=0,"",ROUND(AH{r}*(1-{V["WS"]}),2))', MONEY), cell(f"S{r}", f'=IF(OR(AF{r}=0,AH{r}=0),"",ROUND(AH{r}*(1-{FEE})-{FIX}-P{r},2))', M2N), cell(f"T{r}", f'=IF(S{r}="","",ROUND(S{r}/AH{r},3))', "0%"), cell(f"U{r}", f'=IF(S{r}="","",ROUND((S{r}+O{r})/K{r}*60,2))', M2N)]
        chk = f'IF(AF{r}=0,"Add amounts and minutes",IF(S{r}="","Add a price",IF(U{r}<0,"Losing money",IF(S{r}<0,"Below your pay",IF(T{r}<{V["MAR"]}-0.02,"A little low","Good")))))'
        for i, o in reversed(list(enumerate(op))):
            chk = f'IF(NOT({o}),"Check material {i + 2}",{chk})'
        f += [cell(f"V{r}", f'=IF(AA{r}="","",IF(AB{r}=0,"Check material 1",{chk}))'), cell(f"AI{r}", f"=SUMIFS({ml('U')},{ml('S')},{k + 1})", "0"), cell(f"AJ{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1})+SUMIFS({cu('Y')},{cu('S')},{k + 1})", "0"), cell(f"W{r}", f'=IF(AA{r}="","",AI{r}-AJ{r})', "0;-0"),
              cell(f"AK{r}", f"=ROUND(SUMIFS({sa('N')},{sa('S')},{k + 1},{sa('X')},1),2)", "0"), cell(f"AL{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1},{sa('X')},1)", "0"), cell(f"AM{r}", f'=IF(AL{r}>0,AK{r}+(100-{k + 1})/1000000,"")', "0")] + [cell(f"{h}{r}", f"=AI{r}*{pos(f'{q}{r}')}", "0.0") for h, (_, q, _x) in zip(("AN", "AO", "AP", "AQ"), SLOTS)]
    s, hid = f"V{F0}:V{DZ}", ["AA", "AB", "AC", "AD", "AE", "AF", "AG", "AH", "AI", "AJ", "AK", "AL", "AM", "AN", "AO", "AP", "AQ"]
    mm = {"type": "list_range", "source": f"{MT}!$B${F0}:$B${UZ}", "strict": False}
    return {"name": PI_T, "columns": [], "hide_gridlines": True, "tab_color": GLD, "grid_rows": DZ + 1, "grid_cols": 43, "freeze": f"C{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 25, "C": 21, "D": 8, "E": 21, "F": 8, "G": 21, "H": 8, "I": 21, "J": 8, "K": 9, "L": 9, "M": 10, "N": 11, "O": 10, "P": 10, "Q": 13, "R": 11, "S": 10, "T": 9, "U": 11, "V": 23, "W": 9, "X": 2.5, "Y": 2.5, "Z": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:W2", "PIECES")], "formulas": f,
            "conditional_formats": [bad_input(f"{q}{F0}:{q}{DZ}") for q in "DFHJ"] + [bad_input(f"K{F0}:M{DZ}"), cf(f"B{F0}:B{DZ}", f'AND($AA{F0}<>"",SUMPRODUCT(($AA${F0}:$AA${DZ}=$AA{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "A little low", CHA), eq(s, "Below your pay", CHA), cf(s, f'$V{F0}<>""', WARN), cf(f"R{F0}:R{DZ}", f'AND($AF{F0}=1,N($R{F0})<N($P{F0}))', WARN), cf(f"W{F0}:W{DZ}", f"N($W{F0})<0", WARN)],
            "fills": [{"range": "B5:M5", "color": NAV}, {"range": "N5:W5", "color": GLD}, {"range": f"N{F0}:W{DZ}", "color": CALC}, {"range": f"Q{F0}:Q{DZ}", "color": CHA_L}], "borders": [{"range": f"B5:W{DZ}", "color": BORDER}],
            "validations": [dict(mm, range=f"{c}{F0}:{c}{DZ}") for c in "CEGI"], "number_formats": [{"range": f"L{F0}:M{DZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), dict(head("B5:W5"), wrap=True), bold(f"B{F0}:B{DZ}", 10), {"range": f"C{F0}:L{DZ}", "align": "center"}, bold(f"M{F0}:M{DZ}", 10, GLD, "center"), {"range": f"N{F0}:O{DZ}", "align": "center"}, bold(f"P{F0}:V{DZ}", 10, None, "center"), {"range": f"W{F0}:W{DZ}", "align": "center"}]}


def me_tab(data):
    m = data["me"]
    f = [cell("B3", "Work out what gold, silver or platinum is worth by weight, for new metal or scrap.")]
    put(f, 5, "BCD", ["Market price", "Per troy ounce", "Note"])
    for k, n in enumerate(("Gold", "Silver", "Platinum")):
        put(f, 6 + k, "BC", [n, m["spot"][k]])
    f.append(cell("D6", "Example prices. Look up today's and type them here."))
    put(f, M0R - 1, "BCDE", ["Metal", "How pure", "Made from", "Worth per gram"])
    for k, (n, s, p) in enumerate(METALS):
        r = M0R + k
        put(f, r, "BC", [m["metals"][k][0], m["metals"][k][1]])
        f += [cell(f"D{r}", m["metals"][k][2]), cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"T{r}", f'=IF({key(f"D{r}")}="gold",{pos("C6")},IF({key(f"D{r}")}="silver",{pos("C7")},IF({key(f"D{r}")}="platinum",{pos("C8")},0)))', "0.00"), cell(f"E{r}", f'=IF(OR(S{r}="",N(C{r})<=0,T{r}=0),"",ROUND(T{r}/31.1035*MIN(1,C{r}),2))', MONEY)]
    put(f, MWR - 1, "BCDEFG", ["What it is", "Metal", "Grams", "Add or take off", "Metal value", "Your number"])
    a, b = M0R, M0R + len(METALS) - 1
    for k in range(NM):
        r = MWR + k
        put(f, r, "BCDE", m["rows"][k])
        f += [cell(f"S{r}", f"={find(key(f'C{r}'), f'$S${a}:$S${b}')}", "0"), cell(f"F{r}", f'=IF(OR(S{r}=0,N(D{r})<=0),"",ROUND(D{r}*N(INDEX($E${a}:$E${b},MAX(1,S{r}))),2))', MONEY), cell(f"G{r}", f'=IF(F{r}="","",ROUND(F{r}*MAX(0,1+N(E{r})),2))', MONEY)]
    z = MZR + 1
    f += [cell(f"B{z}", "Everything"), cell(f"D{z}", f'=ROUND(SUMIF(D{MWR}:D{MZR},">0"),2)', "0.0#"), cell(f"F{z}", f"=ROUND(SUM(F{MWR}:F{MZR}),2)", MONEY), cell(f"G{z}", f"=ROUND(SUM(G{MWR}:G{MZR}),2)", MONEY), cell(f"B{z + 1}", "Buying? Add what your supplier charges, like 20%. Selling scrap? Take off the buyer's cut, like -15%.")]
    return {"name": ME_T, "columns": [], "hide_gridlines": True, "tab_color": CHA, "grid_rows": z + 4, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 18, "D": 15, "E": 17, "F": 15, "G": 15, "H": 3, "I": 14, "J": 14, "K": 14, "L": 14, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:G2", "METAL CALCULATOR"), sub("I2:L2", "WHAT EACH ONE IS WORTH", "center", CHA)], "formulas": f,
            "conditional_formats": [bad_input("C6:C8"), bad_input(f"C{a}:C{b}"), bad_input(f"D{MWR}:D{MZR}"), cf(f"C{MWR}:C{MZR}", f'AND($C{MWR}<>"",$S{MWR}=0)', WARN)],
            "fills": [{"range": "B5:D5", "color": NAV}, {"range": f"B{a - 1}:D{a - 1}", "color": NAV}, {"range": f"E{a - 1}", "color": GLD}, {"range": f"E{a}:E{b}", "color": CHA_L}, {"range": f"B{MWR - 1}:E{MWR - 1}", "color": NAV}, {"range": f"F{MWR - 1}:G{MWR - 1}", "color": GLD}, {"range": f"F{MWR}:G{MZR}", "color": CALC}, {"range": f"B{z}:G{z}", "color": CHA}], "borders": [{"range": "B5:C8", "color": BORDER}, {"range": f"B{a - 1}:E{b}", "color": BORDER}, {"range": f"B{MWR - 1}:G{z}", "color": BORDER}],
            "validations": [{"range": f"C{MWR}:C{MZR}", "type": "list_range", "source": f"{ME}!$B${a}:$B${b}", "strict": False}, {"range": f"D{a}:D{b}", "type": "list", "values": ["Gold", "Silver", "Platinum"], "strict": False}], "number_formats": [{"range": "C6:C8", "format": "$#,##0.00"}, {"range": f"C{a}:C{b}", "format": "0.0%"}, {"range": f"E{MWR}:E{MZR}", "format": "0%"}, {"range": f"D{MWR}:D{MZR}", "format": "0.0#"}],
            "text_styles": [note("B3", 10), head("B5:D5"), bold("B6:B8", 10), bold("C6:C8", 12, GLD, "center"), note("D6", 9), head(f"B{a - 1}:E{a - 1}"), bold(f"B{a}:B{b}", 10), {"range": f"C{a}:D{b}", "align": "center"}, bold(f"E{a}:E{b}", 11, None, "center"), head(f"B{MWR - 1}:G{MWR - 1}"), bold(f"B{MWR}:B{z}", 10), {"range": f"C{MWR}:F{MZR}", "align": "center"}, bold(f"G{MWR}:G{MZR}", 10, None, "center"), bold(f"D{z}:G{z}", 10, None, "center"), note(f"B{z + 1}", 9)],
            "charts": [{"type": "bar", "anchor": "I4", "data": f"{ME_T}!G{MWR - 1}:G{MZR}", "categories": f"{ME_T}!B{MWR}:B{MZR}", "width": 10.2, "height": 9, "colors": [GLD], "legend": False}]}


def cu_tab(data):
    f = [cell("B3", "Pieces you leave at a store. When they pay you, type the date in Paid on. If some are still there, lower Sent and start a new row for them.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Store", "Piece", "Sent on", "Sent", "Sold", "Came back", "Price each", "Store keeps", "Paid on", "Still there", "You get", "Profit", "Status"])
    TD = V["TODAY"]
    for k in range(NQ):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["cust"][k])
        w = lambda x: f'=IF(S{r}=0,"",{x})'
        i = lambda c: f"N(INDEX({ca(c)},MAX(1,S{r})))"
        e, g, h = (pos(f"{c}{r}") for c in "EFG")
        f += [cell(f"U{r}", f'=IF(OR({key(f"B{r}")}<>"",{key(f"C{r}")}<>""),1,0)', "0"), cell(f"S{r}", f"={find(key(f'C{r}'), ca('AA'))}", "0"), cell(f"T{r}", f"=IF(AND(S{r}>0,{okd(f'J{r}')}),YEAR(J{r})*100+MONTH(J{r}),0)", "0"), cell(f"K{r}", w(f"{e}-{g}-{h}"), "0;-0"),
              cell(f"L{r}", w(f"ROUND({g}*IF(ISNUMBER(H{r}),MAX(0,H{r}),{i('AH')})*(1-IF(ISNUMBER(I{r}),MIN(1,MAX(0,I{r})),{V['KEEP']})),2)"), MONEY), cell(f"M{r}", w(f"ROUND(L{r}-{g}*{i('P')},2)"), M2N), cell(f"Y{r}", f"=IF(S{r}=0,0,MAX(0,{e}-{h}))", "0"),
              cell(f"N{r}", f'=IF(U{r}=0,"",IF(S{r}=0,"Check the piece",IF(K{r}<0,"Check the numbers",IF(T{r}>0,IF(K{r}>0,"Split the row","Paid"),IF({g}>0,"Money owed",IF(K{r}=0,"Came back",IF({okd(f"D{r}")},IF({TD}-INT(D{r})>=60,"Time to check in","At the store"),"At the store")))))))'),
              cell(f"V{r}", f'=IF(OR(N{r}="Money owed",N{r}="Time to check in",N{r}="At the store"),(IF(N{r}="Money owed",0,100000)+IF({okd(f"D{r}")},INT(D{r}),99999))*1000+{k + 1},"")', "0"), cell(f"W{r}", f"=IF(T{r}>0,L{r},0)", "0.00"), cell(f"X{r}", f"=IF(T{r}>0,L{r}-M{r},0)", "0.00"), cell(f"Z{r}", f'=IF(N{r}="Money owed",L{r},0)', "0.00"), cell(f"AA{r}", f"=IF(T{r}>0,ROUND({g}*{i('O')},2),0)", "0.00")]
    hid = list("STUVWXYZ") + ["AA"]
    s = f"N{F0}:N{QZ}"
    return {"name": CU_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": QZ + 1, "grid_cols": 27, "freeze": f"D{F0}", "column_widths": dict({"A": 2.5, "B": 23, "C": 25, "D": 14, "E": 9, "F": 9, "G": 12, "H": 12, "I": 13, "J": 14, "K": 12, "L": 12, "M": 12, "N": 19, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:N2", "CONSIGNMENT")], "formulas": f,
            "conditional_formats": [bad_date(f"D{F0}:D{QZ}"), bad_date(f"J{F0}:J{QZ}"), cf(f"C{F0}:C{QZ}", f'AND($U{F0}=1,$S{F0}=0)', WARN), bad_input(f"E{F0}:I{QZ}"), eq(s, "Paid", GOOD), eq(s, "At the store", NAV_L), eq(s, "Came back", NAV_L), eq(s, "Money owed", CHA), eq(s, "Time to check in", CHA), cf(s, f'$N{F0}<>""', WARN), cf(f"M{F0}:M{QZ}", f"N($M{F0})<0", WARN)], "fills": [{"range": "B5:J5", "color": NAV}, {"range": "K5:N5", "color": GLD}, {"range": f"K{F0}:N{QZ}", "color": CALC}], "borders": [{"range": f"B5:N{QZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{QZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": [{"range": f"D{F0}:D{QZ}", "format": DATE_FMT}, {"range": f"J{F0}:J{QZ}", "format": DATE_FMT}, {"range": f"H{F0}:H{QZ}", "format": MONEY}, {"range": f"I{F0}:I{QZ}", "format": "0%"}],
            "text_styles": [note("B3", 10), head("B5:N5"), bold(f"B{F0}:C{QZ}", 10), {"range": f"D{F0}:K{QZ}", "align": "center"}, bold(f"L{F0}:N{QZ}", 10, None, "center")]}


def ml_tab(data):
    f = [cell("B3", "One row each time you finish something. Your materials go down by themselves.")]
    put(f, 5, "BCDEFGH", ["Date", "Piece", "How many", "Minutes spent", "Materials used", "Minutes each", "Against your plan"])
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDE", data["log"][k])
        i = lambda c: f"N(INDEX({ca(c)},MAX(1,S{r})))"
        f += [cell(f"S{r}", f"={find(key(f'C{r}'), ca('AA'))}", "0"), cell(f"U{r}", f"=IF(S{r}=0,0,{pos(f'D{r}')})", "0"), cell(f"T{r}", f"=IF(U{r}=0,0,IF({okd(f'B{r}')},YEAR(B{r})*100+MONTH(B{r}),1))", "0"), cell(f"F{r}", f'=IF(U{r}=0,"",ROUND(U{r}*{i("N")},2))', MONEY),
              cell(f"G{r}", f'=IF(OR(U{r}=0,N(E{r})<=0),"",ROUND(E{r}/U{r},1))', "0.0"), cell(f"H{r}", f'=IF(OR(N(G{r})=0,{i("K")}<=0),"",IF(G{r}>ROUND({i("K")}*1.1,4),"Slower",IF(G{r}<ROUND({i("K")}*0.9,4),"Faster","On plan")))'), cell(f"V{r}", f"=IF(T{r}=0,0,{pos(f'E{r}')}/60)", "0.0")]
    hid, s = list("STUV"), f"H{F0}:H{LZ}"
    return {"name": ML_T, "columns": [], "hide_gridlines": True, "tab_color": CHA, "grid_rows": LZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 27, "D": 13, "E": 15, "F": 16, "G": 14, "H": 18, "I": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:H2", "MAKE LOG")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{LZ}"), cf(f"B{F0}:B{LZ}", f'AND($B{F0}="",$C{F0}<>"")', WARN), cf(f"C{F0}:C{LZ}", f'AND($C{F0}<>"",$S{F0}=0)', WARN), bad_input(f"D{F0}:E{LZ}"), eq(s, "Faster", GOOD), eq(s, "On plan", GOOD), eq(s, "Slower", CHA)], "fills": [{"range": "B5:E5", "color": NAV}, {"range": "F5:H5", "color": GLD}, {"range": f"F{F0}:H{LZ}", "color": CALC}], "borders": [{"range": f"B5:H{LZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{LZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{LZ}", "format": DATE_FMT}], "text_styles": [note("B3", 10), head("B5:H5"), {"range": f"B{F0}:B{LZ}", "align": "center"}, bold(f"C{F0}:C{LZ}", 10), {"range": f"D{F0}:G{LZ}", "align": "center"}, bold(s, 10, None, "center")]}


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Everything here is for "&{Y}&". Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Pieces sold", "Store payments", "Sales", "Fees", "Costs", "Profit", "Pay and profit", "Pieces made", "Hours", "Materials used"])
    for m in range(1, 13):
        r = 5 + m
        S = lambda c: f"SUMIFS({sa(c)},{sa('W')},{m})"
        L = lambda c: f"SUMIFS({ml(c)},{ml('T')},{Y}*100+{m})"
        Q = lambda c: f"SUMIFS({cu(c)},{cu('T')},{Y}*100+{m})"
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", "=" + S("V"), "0"), cell(f"D{r}", f"=COUNTIF({cu('T')},{Y}*100+{m})", "0"), cell(f"E{r}", f"=ROUND({S('K')}+{Q('W')},2)", MN), cell(f"F{r}", f"=ROUND({S('L')},2)", MN), cell(f"G{r}", f"=ROUND({S('M')}+{Q('X')},2)", MN), cell(f"H{r}", f"=ROUND(E{r}-F{r}-G{r},2)", MN),
              cell(f"I{r}", f"=ROUND(H{r}+{S('Z')}+{Q('AA')},2)", MN), cell(f"J{r}", f"={L('U')}", "#,##0"), cell(f"K{r}", f"=ROUND({L('V')},1)", "#,##0.0"), cell(f"L{r}", f"=ROUND({L('F')},2)", MN), cell(f"U{r}", f"=E{r}", MN), cell(f"V{r}", f"=I{r}", MN)]
    f += [cell("U5", "Sales"), cell("V5", "Pay and profit"), cell("B18", "Year")] + [cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", fm) for c, fm in (("C", "0"), ("D", "0"), ("E", MN), ("F", MN), ("G", MN), ("H", MN), ("I", MN), ("J", "#,##0"), ("K", "#,##0.0"), ("L", MN))]
    put(f, 21, "BCDEF", ["Best pieces", "Sold", "Profit", "Per piece", "You earn per hour"])
    for k in range(10):
        r = 22 + k
        i = lambda c: f"INDEX({ca(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({ca('AM')})<{k + 1},0,MATCH(LARGE({ca('AM')},{k + 1}),{ca('AM')},0))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("AL")})', "0"), cell(f"D{r}", f'=IF($S{r}=0,"",{i("AK")})', MN), cell(f"E{r}", f'=IF($S{r}=0,"",ROUND(D{r}/C{r},2))', M2N), cell(f"F{r}", f'=IF($S{r}=0,"",{i("U")})', M2N)]
    put(f, 21, "HIJK", ["Where you sell", "Sales", "Profit", "Profit %"])
    for k in range(NC + 1):
        r = 22 + k
        if k == NC:
            yy = lambda c: f"ROUND(SUMIFS({cu(c)},{cu('T')},\">=\"&{Y}*100+1,{cu('T')},\"<=\"&{Y}*100+12),2)"
            f += [cell(f"H{r}", "Stores"), cell(f"I{r}", "=" + yy("W"), MN), cell(f"J{r}", "=" + yy("M"), MN)]
        else:
            q = lambda c: f"ROUND(SUMIFS({sa(c)},{sa('T')},{k + 1},{sa('X')},1),2)"
            kk = f"{SET}!S{CH0 + k}"
            f += [cell(f"H{r}", f'=TRIM({SET}!B{CH0 + k}&"")'), cell(f"I{r}", f'=IF({kk}="","",{q("K")})', MN), cell(f"J{r}", f'=IF({kk}="","",{q("N")})', MN)]
        f.append(cell(f"K{r}", f'=IF(N(I{r})=0,"",ROUND(J{r}/I{r},3))', "0%"))
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": 53, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 26, "C": 12, "D": 15, "E": 12, "F": 18, "G": 12, "H": 18, "I": 15, "J": 13, "K": 12, "L": 15, "M": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:F20", "WHAT EARNS THE MOST", "left", CHA_L), sub("H20:K20", "WHERE IT COMES FROM", "left", GLD_L), sub("B33:F33", "SALES, PAY AND PROFIT", "left", NAV_L), sub("H33:L33", "HOURS AT THE BENCH", "left", CHA_L)], "formulas": f,
            "conditional_formats": [cf("H6:H18", "N($H6)<0", WARN), cf("D22:F31", "N(D22)<0", WARN)], "fills": [{"range": "B5:L5", "color": NAV}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": CHA}, {"range": "B21:F21", "color": GLD}, {"range": "B22:F31", "color": CALC}, {"range": "H21:K21", "color": GLD}, {"range": "H22:K28", "color": CALC}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:F31", "color": BORDER}, {"range": "H21:K28", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("B21:F21"), head("H21:K21"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), bold("B22:B31", 10), {"range": "C22:F31", "align": "center"}, bold("H22:H28", 10), {"range": "I22:K28", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B34", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 14.5, "height": 7.6, "colors": [CHA, GLD]}, {"type": "bar", "anchor": "H34", "data": f"{MO_T}!K5:K17", "categories": f"{MO_T}!B6:B17", "width": 12.5, "height": 7.6, "colors": [NAV], "legend": False}]}


def dash_tab(data):
    ks = [kpi("B5", "SALES THIS YEAR", f"={MO}!E18", MN, GLD), kpi("D5", "PROFIT", f"={MO}!H18", MN, NAV), kpi("F5", "YOUR PAY AND PROFIT", f"={MO}!I18", MN, CHA), kpi("H5", "STORES OWE YOU", "=R8", M0, GLD),
          kpi("B9", "IN STOCK", f"=SUM({ca('W')})", "#,##0;-#,##0", NAV), kpi("D9", "HOURS AT THE BENCH", f"={MO}!K18", "#,##0", CHA), kpi("F9", "MATERIALS USED", f"={MO}!L18", M0, GLD), kpi("H9", "MATERIALS TO BUY", "=R6", "0", NAV)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&TEXT({V["TODAY"]},"mmmm d, yyyy")'), cell("R4", f'=COUNTIF({ca("V")},"Losing money")', "0"), cell("R5", f"=COUNT({sa('Y')})", "0"), cell("R6", f'=COUNTIF({mt("M")},"Low")+COUNTIF({mt("M")},"Out")', "0"), cell("R7", f'=SUMPRODUCT(({ca("AA")}<>"")*1)', "0"), cell("R8", f"=ROUND(SUM({cu('Z')}),2)", "0"),
         cell("B13", f'=IF(R7=0,"Add your first piece on Pieces.",IF(R4>0,{pl("R4", "piece is", "pieces are")}&" losing money. See Pieces.",IF(R5>0,{pl("R5", "order", "orders")}&" to send. See the list below.",IF(R8>0,"Stores owe you "&TEXT(R8,"$#,##0.00")&". See the list below.",IF(R6>0,{pl("R6", "material is", "materials are")}&" running low. See Materials.","All caught up. Time to make something!")))))')]
    put(f, 16, "BCDE", ["Store", "Piece", "You get", "Status"])
    put(f, 16, "GHI", ["Material", "Left", "Status"])
    put(f, 28, "BCDE", ["Piece", "Order", "How many", "Ordered"])
    put(f, 28, "GHI", ["Piece", "Sold", "Profit"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({cu(c)},$S{r})"
        j = lambda c: f"INDEX({mt(c)},$T{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({cu('V')})<{k + 1},0,MOD(SMALL({cu('V')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")}&"")'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("L")})', MONEY), cell(f"E{r}", f'=IF($S{r}=0,"",{i("N")})'),
              cell(f"T{r}", f"=IF(COUNT({mt('T')})<{k + 1},0,MOD(SMALL({mt('T')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{j("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{j("K")})', "#,##0.0;-#,##0.0"), cell(f"I{r}", f'=IF($T{r}=0,"",{j("M")})')]
    for k in range(7):
        r = 29 + k
        i = lambda c: f"INDEX({sa(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({sa('Y')})<{k + 1},0,MOD(SMALL({sa('Y')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("D")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("E")})', "0"), cell(f"E{r}", f'=IF($S{r}=0,"",IF({okd(i("B"))},INT({i("B")}),"No date"))', "mmm d")]
        f += [cell(f"{a}{r}", f"={MO}!{b}{22 + k}", fm) for a, b, fm in (("G", "B", None), ("H", "C", "0"), ("I", "D", MN))]
    y, s, q = 37, "I17:I25", "E17:E25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 27, "D": 14, "E": 18, "F": 14, "G": 30, "H": 14, "I": 18, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY JEWELRY SHOP"), sub("B15:E15", "PIECES AT STORES"), sub("G15:I15", "MATERIALS, LOWEST FIRST", "left", CHA_L), sub("B27:E27", "ORDERS TO SEND", "left", CHA_L), sub("G27:I27", "WHAT EARNS THE MOST", "left", GLD_L), sub(f"B{y}:E{y}", "SALES, PAY AND PROFIT", "left", GLD_L), sub(f"G{y}:I{y}", "HOURS AT THE BENCH", "left", NAV_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$7=0,$R$4>0)", WARN), cf("B13:I13", "$R$5+$R$6+$R$8>0", CHA_L), cf("B13:I13", '$B$13<>""', GOOD), eq(s, "Good", GOOD), eq(s, "Low", CHA), cf(s, '$I17<>""', WARN), eq(q, "At the store", NAV_L), cf(q, '$E17<>""', CHA)],
            "fills": [{"range": "B16:E16", "color": NAV}, {"range": "G16:I16", "color": GLD}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}, {"range": "B28:E28", "color": GLD}, {"range": "G28:I28", "color": NAV}, {"range": "B29:E35", "color": CALC}, {"range": "G29:I35", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("B16:E25", "G16:I25", "B28:E35", "G28:I35")],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), head("B28:E28"), head("G28:I28"), bold("B17:B25", 10), {"range": "C17:D25", "align": "center"}, bold(q, 10, None, "center"), bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center"), bold("B29:B35", 10), {"range": "C29:E35", "align": "center"}, bold("G29:G35", 10), {"range": "H29:I35", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 16.5, "height": 7.6, "colors": [CHA, GLD]}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{MO_T}!K5:K17", "categories": f"{MO_T}!B6:B17", "width": 12, "height": 7.6, "colors": [NAV], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, mt_tab, me_tab, pi_tab, cu_tab, ml_tab, sa_tab, mo_tab)]
    for t in tabs:
        for c in t["formulas"]:
            if c.get("number_format") is None: c.pop("number_format", None)
    return {"filename": "Jewelry Pricing & Profit", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": GLD, "section_colors": [NAV, CHA_L, GLD_L], "chart_palette": [NAV, CHA, GLD]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
