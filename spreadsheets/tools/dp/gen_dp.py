"""Sheetsmith spec generator: 3D Print Pricing & Profit (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

GRA, CYA, LIM, GRA_L, CYA_L, LIM_L, WHITE = "30343F", "14798C", "C9DB74", "E9EAEE", "DDF1F4", "F3F7DD", "FFFFFF"
C.configure(INK="262A33", DARK=(GRA, CYA), MAIN=GRA, SUBC=GRA_L, BORDER="D9DCE2", CALC="F7F9FA")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, PR_T, FI_T, PD_T, QU_T, LG_T, SA_T, MO_T = ("Start Here", "Dashboard", "Setup", "Printers", "Filament", "Products", "Custom Quote", "Print Log", "Sales", "Monthly")
SET, PR, FI, PD, QU, LG, SA, MO = (f"'{t}'" for t in (SET_T, PR_T, FI_T, PD_T, QU_T, LG_T, SA_T, MO_T))
F0, NR, NF, ND, NL, NS, NC = 6, 8, 30, 60, 300, 300, 6
RZ, FZ, DZ, LZ, SZ = (F0 + n - 1 for n in (NR, NF, ND, NL, NS))
CH0 = 17
CHZ = CH0 + NC - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "YR", "KWH", "PAY", "FAIL", "MAR", "END", "PACK", "FEE", "FIX"])}
TICK, M0, MN, M2N = "✓", "$#,##0", "$#,##0;-$#,##0", "$#,##0.00;-$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z: (lambda c: f"{s}!${c}${F0}:${c}${z}")
pr, fi, pd, lg, sa = rng(PR, RZ), rng(FI, FZ), rng(PD, DZ), rng(LG, LZ), rng(SA, SZ)
CHK = f"{SET}!$S${CH0}:$S${CHZ}"
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'


def default_data():
    X = TICK
    d = lambda m, a: (2027, m, a)
    printers = [("Workhorse A", 289, 4000, 120, .05), ("Workhorse B", 289, 4000, 120, .05), ("Big Bed", 749, 5000, 260, .09)]
    fil = [("PLA Black", "PLA", 1000, 18, 3, 300), ("PLA White", "PLA", 1000, 18, 3, 300), ("PLA Silk Gold", "PLA", 1000, 24, 1, 300), ("PLA Rainbow", "PLA", 1000, 26, 2, 250), ("PLA Matte Sage", "PLA", 1000, 22, 2, 300), ("PETG Clear", "PETG", 1000, 21, 1, 250), ("PETG Gray", "PETG", 1000, 20, 1, 250), ("TPU Black", "TPU", 500, 19, 1, 150), ("PLA Marble", "PLA", 1000, 23, 2, 300)]
    prod = [("Flexi dragon", "PLA Rainbow", "Workhorse A", 2, 150, 9, 6, .1, 18), ("Hex planter", "PLA Matte Sage", "Workhorse B", 1, 165, 7.5, 6, .6, 24), ("Cable clips, set of 6", "TPU Black", "Workhorse A", 4, 48, 3, 8, .05, 9.5), ("Phone stand", "PLA Black", "Workhorse B", 3, 126, 6.5, 6, 0, 13), ("Desk organizer", "PLA White", "Big Bed", 1, 310, 12, 8, 0, 29), ("Cookie cutters, set of 4", "PETG Clear", "Workhorse A", 2, 76, 4.5, 8, .15, 15.5), ("Marble vase", "PLA Marble", "Big Bed", 1, 240, 10, 5, 0, 32), ("Name keychain", "PLA White", "Workhorse A", 8, 64, 3.5, 24, .12, 8), ("Headphone hook", "PETG Gray", "Workhorse B", 4, 140, 7, 6, .3, 12), ("Gold trophy cup", "PLA Silk Gold", "Big Bed", 1, 185, 9.5, 12, .4, 21), ("Mini monster", "PLA Rainbow", "Workhorse A", 6, 108, 6, 12, 0, None)]
    log = [(d(1, 5), "Flexi dragon", 2, None), (d(1, 9), "Phone stand", 2, None), (d(1, 16), "Name keychain", 3, 1), (d(1, 24), "Hex planter", 2, None), (d(2, 2), "Flexi dragon", 2, 1), (d(2, 8), "Cookie cutters, set of 4", 3, None), (d(2, 15), "Marble vase", 2, None), (d(2, 22), "Desk organizer", 2, None), (d(3, 3), "Cable clips, set of 6", 3, 1), (d(3, 9), "Phone stand", 2, None), (d(3, 18), "Hex planter", 3, None), (d(3, 27), "Headphone hook", 2, None), (d(4, 4), "Flexi dragon", 2, None), (d(4, 11), "Gold trophy cup", 3, 1), (d(4, 19), "Marble vase", 3, None), (d(5, 1), "Name keychain", 2, None), (d(5, 8), "Mini monster", 2, None), (d(5, 16), "Desk organizer", 2, 1), (d(5, 25), "Cookie cutters, set of 4", 2, None), (d(6, 2), "Hex planter", 2, None), (d(6, 7), "Flexi dragon", 2, None)]
    log = [(a, b, c, f, None, None) for a, b, c, f in log]
    s = [((1, 12), "Flexi dragon", 2, 1), ((1, 19), "Phone stand", 1, 1), ((1, 28), "Name keychain", 6, 3), ((2, 6), "Hex planter", 1, 1), ((2, 11), "Flexi dragon", 1, 1), ((2, 13), "Cookie cutters, set of 4", 3, 1), ((2, 20), "Marble vase", 1, 2), ((2, 27), "Phone stand", 2, 1), ((3, 6), "Desk organizer", 1, 1), ((3, 12), "Cable clips, set of 6", 4, 1), ((3, 20), "Name keychain", 10, 3), ((3, 25), "Hex planter", 2, 1), ((4, 3), "Headphone hook", 2, 1), ((4, 10), "Flexi dragon", 3, 2), ((4, 17), "Gold trophy cup", 2, 3), ((4, 24), "Marble vase", 2, 1), ((5, 2), "Phone stand", 3, 1), ((5, 8), "Hex planter", 2, 2), ((5, 9), "Marble vase", 1, 2), ((5, 9), "Name keychain", 8, 2), ((5, 20), "Mini monster", 4, 1), ((5, 28), "Cookie cutters, set of 4", 3, 1), ((6, 3), "Desk organizer", 2, 1), ((6, 8), "Flexi dragon", 2, 1), ((6, 10), "Hex planter", 1, 1), ((6, 11), "Headphone hook", 3, 1)]
    ch = [None, "Online shop", "Craft fair", "Direct"]
    sales = [(d(*a), f"#{1041 + i}", b, q, None, 5 if c == 1 else None, 4.6 if c == 1 else None, ch[c], X if i < 23 else None) for i, (a, b, q, c) in enumerate(s)]
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Layer Lab Prints", "year": 2027, "kwh": .17, "pay": 15, "fail": .08, "mar": .4, "end": 0.99, "pack": .85, "ch": pad([("Online shop", .095, .45), ("Craft fair", .026, .1), ("Direct", .029, .3)], NC, 3), "printers": pad(printers, NR, 5), "fil": pad(fil, NF, 6), "prod": pad(prod, ND, 9), "log": pad(log, NL, 6), "sales": pad(sales, NS, 9),
            "q": {"who": "Jamie", "what": "Custom logo sign", "fil": "PLA Black", "pr": "Big Bed", "g": 210, "h": 8.5, "min": 10, "des": 1.5, "ext": 1.2, "qty": 5, "rush": .15, "disc": .1, "ship": 12}}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: what you pay for power, what your time is worth and your shop fees.", "2. Printers: what each one cost and how long it should last.", "3. Filament: your spools. You'll see what's left and what to reorder.", "4. Products: grams and hours from your slicer. You get the real cost and the lowest price to charge.", "5. Custom Quote: price a one-off job in a minute.", "6. Print Log: log each run, good or failed. Filament goes down by itself.", "7. Sales: log each order to see your true profit.", "8. Monthly: your year, month by month."]
    tips = [("Grams and hours", "Use the totals your slicer shows for the whole plate, with supports."), ("Made at once", "Six on a plate? Type 6. The cost is split between them."), ("Fails", "A failed run counts as using the full amount of filament."), ("Fees", "Fees change. Copy yours from your shop's help page."), ("The example", "Printers, prices and fees are made up to show how it works."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab, then type your own.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: good margin, or plenty left."), (LIM_L, "Yellow: running low, or still to send."), (WARN, "Red: losing money, out of stock, or something to check.")]
    return C.start_tab(START, "3D PRINT PRICING & PROFIT", "Know what every print costs and what to charge.", steps, tips, colors, "Thank you for your purchase! Happy printing.", GRA, CYA, CYA_L, CYA)


def set_tab(data):
    rows = [("Shop name", "name", None, "Shown on the Dashboard."), ("Year to show", "year", "0", "Used on Dashboard and Monthly."), ("Power price per kWh", "kwh", MONEY, "It's on your electricity bill."), ("Your pay per hour", "pay", MONEY, "For slicing, removing supports, cleaning up and packing."), ("Runs that fail", "fail", "0%", "A guess is fine. Dashboard shows your real number later."), ("Profit you want", "mar", "0%", "The share of the price you keep after all costs and fees."), ("Price ending", "end", "0.00", "0.99 turns $17.20 into $17.99. Leave blank for exact prices."), ("Packaging per order", "pack", MONEY, "Box, filler, label and card.")]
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
    vals = ['=TRIM(C5&"")', "=IF(N(C6)>=1900,INT(C6),YEAR(TODAY()))", "=MAX(0,N(C7))", "=MAX(0,N(C8))", "=MIN(0.9,MAX(0,N(C9)))", "=MAX(0,N(C10))", "=IF(ISNUMBER(C11),MIN(0.99,MAX(0,C11)),-1)", "=MAX(0,N(C12))", f"=MAX(0,N(C{CH0}))", f"=MAX(0,N(D{CH0}))"]
    f += [cell(f"R{4 + i}", v, "0") for i, v in enumerate(vals)]
    f += [cell(f"B{CHZ + 1}", "The first shop is used to price your products and quotes."), cell("B15", '=IF(ROUND(R12+R9,6)>=0.95,"Your fees and profit add up to almost the whole price. Lower one of them.","")')]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": GRA, "grid_rows": CHZ + 4, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 24, "D": 62, "E": 2.5, "R": 10, "S": 10}, "hidden_columns": ["R", "S"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_input("C6:C10"), bad_input("C12"), bad_input(f"C{CH0}:D{CHZ}"), cf("B15:D15", '$B$15<>""', WARN)], "validations": [{"range": "C11", "type": "list", "values": ["0.99", "0.95", "0.50", "0"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": LIM_L}, {"range": f"B{CH0 - 1}:D{CH0 - 1}", "color": LIM_L}], "borders": [{"range": "B4:D12", "color": BORDER}, {"range": f"B{CH0 - 1}:D{CHZ}", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B{CH0 - 1}:D{CH0 - 1}", 10, None, "center"), bold("B5:B12", 10), bold("C5:C12", 11, CYA, "center"), note("D5:D12", 9), bold(f"B{CH0}:B{CHZ}", 10), bold(f"C{CH0}:D{CHZ}", 11, CYA, "center"), note(f"B{CHZ + 1}", 9), bold("B15", 10)]}


def pr_tab(data):
    f = [cell("B3", "Watts while printing are usually in the printer's manual or on a plug-in power meter.")]
    put(f, 5, "BCDEFGHIJKL", ["Printer", "Price you paid", "Hours it should last", "Watts", "Upkeep per hour", "Wear per hour", "Power per hour", "Cost per hour", "Hours printed", "Life used", "Check"])
    for k in range(NR):
        r = F0 + k
        put(f, r, "BCDEF", data["printers"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"G{r}", w(f"ROUND(IF(N(D{r})>0,MAX(0,N(C{r}))/D{r},0)+MAX(0,N(F{r})),4)"), "$0.000"), cell(f"H{r}", w(f"ROUND(MAX(0,N(E{r}))/1000*{V['KWH']},4)"), "$0.000"), cell(f"I{r}", w(f"ROUND(G{r}+H{r},4)"), "$0.000"), cell(f"J{r}", w(f"ROUND(SUMIFS({lg('I')},{lg('U')},{k + 1}),1)"), "#,##0.0"), cell(f"K{r}", f'=IF(OR(S{r}="",N(D{r})<=0),"",{bar10(f"J{r}/D{r}")}&" "&TEXT(J{r}/D{r},"0%"))'), cell(f"L{r}", w(f'IF(N(D{r})<=0,"Add hours it should last",IF(J{r}>D{r},"Past its hours","Good"))'))]
    z = RZ + 1
    f += [cell(f"B{z}", "All printers"), cell(f"C{z}", f'=ROUND(SUMIF(C{F0}:C{RZ},">0"),2)', M0), cell(f"J{z}", f"=ROUND(SUM(J{F0}:J{RZ}),1)", "#,##0.0")]
    s = f"L{F0}:L{RZ}"
    return {"name": PR_T, "columns": [], "hide_gridlines": True, "tab_color": CYA, "grid_rows": z + 20, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 24, "C": 14, "D": 18, "E": 10, "F": 16, "G": 14, "H": 15, "I": 14, "J": 14, "K": 22, "L": 24, "M": 2.5, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:L2", "PRINTERS"), sub(f"B{z + 2}:G{z + 2}", "HOURS PRINTED", "left", CYA_L)], "formulas": f,
            "conditional_formats": [bad_input(f"C{F0}:F{RZ}"), cf(f"B{F0}:B{RZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${RZ}=$S{F0})*1)>1)', WARN), eq(s, "Good", GOOD), cf(s, f'$L{F0}<>""', WARN)], "fills": [{"range": "B5:F5", "color": GRA}, {"range": "G5:L5", "color": CYA}, {"range": f"G{F0}:L{RZ}", "color": CALC}, {"range": f"B{z}:L{z}", "color": LIM}], "borders": [{"range": f"B5:L{z}", "color": BORDER}],
            "number_formats": [{"range": f"C{F0}:C{RZ}", "format": M0}, {"range": f"D{F0}:D{RZ}", "format": "#,##0"}, {"range": f"F{F0}:F{RZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:L5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:J{RZ}", "align": "center"}, bold(f"C{z}:J{z}", 10, None, "center"), bold(f"K{F0}:K{RZ}", 9, CYA), bold(s, 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"B{z + 3}", "data": f"{PR_T}!J5:J{RZ}", "categories": f"{PR_T}!B{F0}:B{RZ}", "width": 17, "height": 7.5, "colors": [CYA], "legend": False}]}


def fi_tab(data):
    f = [cell("B3", "One row for each kind. Bought another spool? Add 1 to Spools bought.")]
    put(f, 5, "BCDEFGHIJKLM", ["Filament", "Material", "Grams per spool", "Price per spool", "Spools bought", "Reorder below (g)", "Price per gram", "Used (g)", "Left (g)", "How much is left", "Status", "Worth"])
    for k in range(NF):
        r = F0 + k
        put(f, r, "BCDEFG", data["fil"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        tot = f"MAX(0,N(D{r}))*MAX(0,N(F{r}))"
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"H{r}", w(f"IF(N(D{r})>0,ROUND(MAX(0,N(E{r}))/D{r},4),0)"), "$0.000"), cell(f"I{r}", w(f"ROUND(SUMIFS({lg('H')},{lg('T')},{k + 1}),0)"), "#,##0"), cell(f"J{r}", w(f"ROUND({tot}-I{r},0)"), "#,##0;-#,##0"), cell(f"K{r}", f'=IF(OR(S{r}="",{tot}=0),"",{bar10(f"MAX(0,J{r})/({tot})")})'),
              cell(f"L{r}", w(f'IF(N(D{r})<=0,"Add grams",IF(J{r}<=0,"Out",IF(J{r}<N(G{r}),"Reorder","Good")))')), cell(f"M{r}", w(f"ROUND(MAX(0,J{r})*H{r},2)"), MONEY), cell(f"T{r}", f'=IF(S{r}="","",(J{r}+1000000)*1000+{k + 1})', "0")]
    z = FZ + 1
    f += [cell(f"B{z}", "All filament"), cell(f"F{z}", f'=SUMIF(F{F0}:F{FZ},">0")', "0"), cell(f"I{z}", f"=SUM(I{F0}:I{FZ})", "#,##0"), cell(f"J{z}", f"=SUM(J{F0}:J{FZ})", "#,##0;-#,##0"), cell(f"M{z}", f"=ROUND(SUM(M{F0}:M{FZ}),2)", MONEY)]
    s = f"L{F0}:L{FZ}"
    return {"name": FI_T, "columns": [], "hide_gridlines": True, "tab_color": LIM, "grid_rows": z + 20, "grid_cols": 20, "freeze": f"C{F0}", "column_widths": {"A": 2.5, "B": 24, "C": 12, "D": 16, "E": 15, "F": 14, "G": 17, "H": 14, "I": 11, "J": 11, "K": 18, "L": 13, "M": 12, "N": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:M2", "FILAMENT"), sub(f"B{z + 2}:I{z + 2}", "GRAMS LEFT", "left", LIM_L)], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:G{FZ}"), cf(f"B{F0}:B{FZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${FZ}=$S{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Reorder", LIM), cf(s, f'$L{F0}<>""', WARN)], "fills": [{"range": "B5:G5", "color": GRA}, {"range": "H5:M5", "color": CYA}, {"range": f"H{F0}:M{FZ}", "color": CALC}, {"range": f"B{z}:M{z}", "color": LIM}], "borders": [{"range": f"B5:M{z}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{FZ}", "type": "list", "values": ["PLA", "PETG", "ABS", "ASA", "TPU", "Nylon", "Resin"], "strict": False}], "number_formats": [{"range": f"D{F0}:D{FZ}", "format": "#,##0"}, {"range": f"E{F0}:E{FZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:M5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:J{FZ}", "align": "center"}, bold(f"F{z}:M{z}", 10, None, "center"), bold(f"K{F0}:K{FZ}", 10, CYA), bold(s, 10, None, "center"), {"range": f"M{F0}:M{FZ}", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{z + 3}", "data": f"{FI_T}!J5:J{F0 + 14}", "categories": f"{FI_T}!B{F0}:B{F0 + 14}", "width": 20, "height": 8, "colors": [CYA], "legend": False}]}


def end_price(x):
    """Round a price up to the chosen ending (R10 on Setup)."""
    e = V["END"]
    return f"IF({e}<0,ROUND({x},2),ROUND(INT({x})+{e}+IF(ROUND(INT({x})+{e},2)<ROUND({x},2),1,0),2))"


def pd_tab(data):
    f = [cell("B3", "Copy grams and hours from your slicer for the whole plate. Profit is for an order of one, sold in your first shop.")]
    put(f, 5, "BCDEFGHIJKLMNOPQRST", ["Product", "Filament", "Printer", "Made at once", "Grams", "Hours", "Hands-on minutes", "Extras each", "Your price", "Filament cost", "Printer cost", "Your time", "Fails", "Cost each", "Lowest price to charge", "Profit each", "Profit %", "Check", "In stock"])
    FEE, FIX = V["FEE"], f"({V['FIX']}+{V['PACK']})"
    for k in range(ND):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["prod"][k])
        n = f"IF(N(E{r})>=1,INT(E{r}),1)"
        w = lambda x: f'=IF(Z{r}=0,"",{x})'
        f += [cell(f"V{r}", f"={key(f'B{r}')}"), cell(f"X{r}", f"={find(key(f'C{r}'), fi('S'))}", "0"), cell(f"Y{r}", f"={find(key(f'D{r}'), pr('S'))}", "0"), cell(f"Z{r}", f'=IF(AND(V{r}<>"",X{r}>0,Y{r}>0,N(F{r})>0,N(G{r})>0),1,0)', "0"),
              cell(f"K{r}", w(f"ROUND(F{r}*INDEX({fi('H')},X{r})/{n},2)"), MONEY), cell(f"L{r}", w(f"ROUND(G{r}*INDEX({pr('I')},Y{r})/{n},2)"), MONEY), cell(f"M{r}", w(f"ROUND(MAX(0,N(H{r}))/60*{V['PAY']}/{n},2)"), MONEY), cell(f"N{r}", w(f"ROUND((K{r}+L{r})*{V['FAIL']}/(1-{V['FAIL']}),2)"), MONEY), cell(f"O{r}", w(f"ROUND(K{r}+L{r}+M{r}+N{r}+MAX(0,N(I{r})),2)"), MONEY),
              cell(f"AA{r}", f"=IF(OR(Z{r}=0,ROUND(1-{FEE}-{V['MAR']},6)<0.05),0,(O{r}+{FIX})/(1-{FEE}-{V['MAR']}))", "0.00"), cell(f"P{r}", f'=IF(AA{r}=0,"",{end_price(f"AA{r}")})', MONEY), cell(f"AB{r}", f'=IF(V{r}="",0,IF(N(J{r})>0,J{r},N(P{r})))', "0.00"),
              cell(f"Q{r}", f'=IF(OR(Z{r}=0,AB{r}=0),"",ROUND(AB{r}*(1-{FEE})-{FIX}-O{r},2))', M2N), cell(f"R{r}", f'=IF(Q{r}="","",ROUND(Q{r}/AB{r},3))', "0%"),
              cell(f"S{r}", f'=IF(V{r}="","",IF(X{r}=0,"Check the filament",IF(Y{r}=0,"Check the printer",IF(Z{r}=0,"Add grams and hours",IF(Q{r}="","Add a price",IF(Q{r}<0,"Losing money",IF(R{r}<{V["MAR"]}-0.02,"Price is low","Good")))))))'),
              cell(f"AC{r}", f"=SUMIFS({lg('D')},{lg('S')},{k + 1},{lg('V')},\">0\",{lg('D')},\">0\")*{n}", "0"), cell(f"AD{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1})", "0"), cell(f"T{r}", f'=IF(V{r}="","",AC{r}-AD{r})', "0;-0"),
              cell(f"AE{r}", f"=ROUND(SUMIFS({sa('N')},{sa('S')},{k + 1},{sa('X')},1),2)", "0"), cell(f"AF{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1},{sa('X')},1)", "0"), cell(f"AG{r}", f'=IF(AF{r}>0,AE{r}+(100-{k + 1})/1000000,"")', "0")]
    s, hid = f"S{F0}:S{DZ}", ["V", "X", "Y", "Z", "AA", "AB", "AC", "AD", "AE", "AF", "AG"]
    return {"name": PD_T, "columns": [], "hide_gridlines": True, "tab_color": GRA, "grid_rows": DZ + 1, "grid_cols": 33, "freeze": f"C{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 26, "C": 18, "D": 16, "E": 9, "F": 9, "G": 9, "H": 11, "I": 10, "J": 11, "K": 10, "L": 10, "M": 10, "N": 9, "O": 11, "P": 12, "Q": 11, "R": 10, "S": 20, "T": 10, "U": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:T2", "PRODUCTS")], "formulas": f,
            "conditional_formats": [bad_input(f"E{F0}:J{DZ}"), cf(f"B{F0}:B{DZ}", f'AND($V{F0}<>"",SUMPRODUCT(($V${F0}:$V${DZ}=$V{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Price is low", LIM), cf(s, f'$S{F0}<>""', WARN), cf(f"T{F0}:T{DZ}", f"N($T{F0})<0", WARN)], "fills": [{"range": "B5:J5", "color": GRA}, {"range": "K5:T5", "color": CYA}, {"range": f"K{F0}:T{DZ}", "color": CALC}, {"range": f"P{F0}:P{DZ}", "color": LIM_L}], "borders": [{"range": f"B5:T{DZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{DZ}", "type": "list_range", "source": f"{FI}!$B${F0}:$B${FZ}", "strict": False}, {"range": f"D{F0}:D{DZ}", "type": "list_range", "source": f"{PR}!$B${F0}:$B${RZ}", "strict": False}], "number_formats": [{"range": f"I{F0}:J{DZ}", "format": MONEY}, {"range": f"G{F0}:G{DZ}", "format": "0.0"}],
            "text_styles": [note("B3", 10), dict(head("B5:T5"), wrap=True), bold(f"B{F0}:B{DZ}", 10), {"range": f"C{F0}:I{DZ}", "align": "center"}, bold(f"J{F0}:J{DZ}", 10, CYA, "center"), {"range": f"K{F0}:N{DZ}", "align": "center"}, bold(f"O{F0}:S{DZ}", 10, None, "center"), {"range": f"T{F0}:T{DZ}", "align": "center"}]}


def qu_tab(data):
    q = data["q"]
    rows = [("Customer", "who", None), ("What they want", "what", None), ("Filament", "fil", None), ("Printer", "pr", None), ("How many", "qty", "0"), ("Grams each", "g", "0"), ("Hours each", "h", "0.0"), ("Hands-on minutes each", "min", "0"), ("Extras each", "ext", MONEY), ("Design time (hours, once)", "des", "0.0"), ("Rush fee", "rush", "0%"), ("Discount", "disc", "0%"), ("Shipping (what it costs)", "ship", MONEY)]
    f, fm = [cell("B3", "Fill in the left side. You get a price, your profit and a message to send.")], []
    put(f, 5, "BC", ["The job", "Yours"])
    for k, (n, kk, fmt) in enumerate(rows):
        put(f, 6 + k, "BC", [n, q[kk]])
        if fmt:
            fm.append({"range": f"C{6 + k}", "format": fmt})
    put(f, 5, "EF", ["What it costs you", "Amount"])
    N_ = "S8"
    f += [cell("S6", f"={find(key('C8'), fi('S'))}", "0"), cell("S7", f"={find(key('C9'), pr('S'))}", "0"), cell("S8", "=IF(N(C10)>=1,INT(C10),1)", "0"), cell("S9", "=IF(AND(S6>0,S7>0,N(C11)>0,N(C12)>0),1,0)", "0")]
    FEE, FIX = V["FEE"], f"({V['FIX']}+{V['PACK']})"
    lines = [("Filament", f"ROUND(C11*{N_}*INDEX({fi('H')},MAX(1,S6)),2)"), ("Printer and power", f"ROUND(C12*{N_}*INDEX({pr('I')},MAX(1,S7)),2)"), ("Fails", f"ROUND((F6+F7)*{V['FAIL']}/(1-{V['FAIL']}),2)"), ("Your time", f"ROUND(MAX(0,N(C13))/60*{V['PAY']}*{N_},2)"), ("Design", f"ROUND(MAX(0,N(C15))*{V['PAY']},2)"), ("Extras", f"ROUND(MAX(0,N(C14))*{N_},2)"), ("Packaging", f"ROUND({V['PACK']},2)")]
    for k, (n, x) in enumerate(lines):
        f += [cell(f"E{6 + k}", n), cell(f"F{6 + k}", f"=IF(S9=0,0,{x})", MONEY)]
    sh = "MAX(0,N(C18))"
    den = f"(1-{FEE}-{V['MAR']})"
    f += [cell("E13", "Total cost"), cell("F13", "=ROUND(SUM(F6:F12),2)", MONEY), cell("E15", "Your price"), cell("F15", "Amount"),
          cell("E16", "Price before rush and discount"), cell("F16", f"=IF(OR(S9=0,ROUND({den},6)<0.05),0,ROUND((F13+{V['FIX']}+{sh}*{FEE})/{den},2))", MONEY), cell("E17", "Rush fee"), cell("F17", "=ROUND(F16*MAX(0,N(C16)),2)", MONEY), cell("E18", "Discount"), cell("F18", "=-ROUND((F16+F17)*MIN(1,MAX(0,N(C17))),2)", M2N), cell("E19", "Price for the job"), cell("F19", "=ROUND(F16+F17+F18,2)", MONEY), cell("E20", "Price each"), cell("F20", "=ROUND(F19/S8,2)", MONEY),
          cell("E21", "Shop fees"), cell("F21", f"=IF(F19=0,0,ROUND((F19+{sh})*{FEE}+{V['FIX']},2))", MONEY), cell("E22", "Your profit"), cell("F22", "=IF(F19=0,0,ROUND(F19-F21-F13,2))", M2N), cell("E23", "Profit %"), cell("F23", '=IF(F19=0,"",ROUND(F22/F19,3))', "0%"),
          cell("B25", "Message to copy"), cell("B26", f'=IF(S9=0,IF(S6=0,"Pick a filament from your list.",IF(S7=0,"Pick a printer from your list.","Add grams and hours.")),IF(F16=0,"Check your fees and profit on Setup.","Hi"&IF({key("C6")}="",""," "&TRIM(C6))&"! "&S8&" x "&IF({key("C7")}="","your print",TRIM(C7))&" would be "&TEXT(F19,"$#,##0.00")&IF(S8>1," ("&TEXT(F20,"$#,##0.00")&" each)","")&IF({sh}>0,", plus "&TEXT({sh},"$#,##0.00")&" shipping","")&". Shall I start?"))'),
          cell("B20", '=IF(F19=0,"",IF(F22<0,"You\'d lose money on this job. Lower the discount.",IF(F23<' + V["MAR"] + '-0.02,"The discount takes you below the profit you want.","This job reaches the profit you want.")))')]
    return {"name": QU_T, "columns": [], "hide_gridlines": True, "tab_color": CYA, "grid_rows": 30, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 28, "C": 26, "D": 3, "E": 32, "F": 16, "G": 3, "H": 14, "I": 14, "J": 14, "K": 14, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:F2", "CUSTOM QUOTE"), sub("H2:K2", "WHERE THE COST GOES", "center", LIM)], "formulas": f,
            "conditional_formats": [bad_input("C10:C18"), cf("C8", "AND($C$8<>\"\",$S$6=0)", WARN), cf("C9", "AND($C$9<>\"\",$S$7=0)", WARN), cf("B20:C20", 'LEFT($B$20,4)="This"', GOOD), cf("B20:C20", 'LEFT($B$20,3)="The"', LIM), cf("B20:C20", '$B$20<>""', WARN)],
            "fills": [{"range": "B5:C5", "color": GRA}, {"range": "E5:F5", "color": CYA}, {"range": "E6:F12", "color": CALC}, {"range": "E13:F13", "color": LIM}, {"range": "E15:F15", "color": CYA}, {"range": "E16:F18", "color": CALC}, {"range": "E19:F20", "color": LIM}, {"range": "E21:F23", "color": CALC}, {"range": "B25:F25", "color": GRA}, {"range": "B26:F26", "color": LIM_L}], "borders": [{"range": "B5:C18", "color": BORDER}, {"range": "E5:F13", "color": BORDER}, {"range": "E15:F23", "color": BORDER}, {"range": "B25:F26", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": "C8", "type": "list_range", "source": f"{FI}!$B${F0}:$B${FZ}", "strict": False}, {"range": "C9", "type": "list_range", "source": f"{PR}!$B${F0}:$B${RZ}", "strict": False}], "number_formats": fm,
            "text_styles": [note("B3", 10), head("B5:C5"), head("E5:F5"), head("E15:F15"), bold("B6:B18", 10), bold("C6:C18", 11, CYA, "center"), bold("E6:E13", 10), {"range": "F6:F12", "align": "center"}, bold("F13", 11, None, "center"), bold("E16:E23", 10), bold("F16:F18", 10, None, "center"), bold("F19:F20", 12, None, "center"), bold("F21:F23", 10, None, "center"), bold("B25", 10, WHITE, "left"), bold("B26", 11), bold("B20", 10)],
            "charts": [{"type": "bar", "anchor": "H4", "data": f"{QU_T}!F5:F12", "categories": f"{QU_T}!E6:E12", "width": 10.5, "height": 8, "colors": [CYA], "legend": False}]}


def lg_tab(data):
    f = [cell("B3", "One row each time you print. Leave printer and filament blank to use the ones on Products.")]
    put(f, 5, "BCDEFGHIJ", ["Date", "Product", "Good runs", "Failed runs", "Other printer", "Other filament", "Grams used", "Hours", "Lost to fails"])
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDEFG", data["log"][k])
        g = lambda c: f"INDEX({pd(c)},S{r})"
        runs = f"(MAX(0,N(D{r}))+MAX(0,N(E{r})))"
        f += [cell(f"S{r}", f"={find(key(f'C{r}'), pd('V'))}", "0"), cell(f"T{r}", f'=IF({key(f"G{r}")}<>"",{find(key(f"G{r}"), fi("S"))},IF(S{r}=0,0,{g("X")}))', "0"), cell(f"U{r}", f'=IF({key(f"F{r}")}<>"",{find(key(f"F{r}"), pr("S"))},IF(S{r}=0,0,{g("Y")}))', "0"), cell(f"V{r}", f"=IF(AND(S{r}>0,{runs}>0),IF({okd(f'B{r}')},YEAR(B{r})*100+MONTH(B{r}),1),0)", "0"),
              cell(f"H{r}", f'=IF(V{r}=0,"",ROUND({runs}*MAX(0,N({g("F")})),1))', "#,##0"), cell(f"I{r}", f'=IF(V{r}=0,"",ROUND({runs}*MAX(0,N({g("G")})),2))', "0.0"), cell(f"J{r}", f'=IF(V{r}=0,"",IF(T{r}=0,0,ROUND(MAX(0,N(E{r}))*MAX(0,N({g("F")}))*INDEX({fi("H")},T{r}),2)))', MONEY)]
    hid = list("STUV")
    return {"name": LG_T, "columns": [], "hide_gridlines": True, "tab_color": LIM, "grid_rows": LZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 28, "D": 12, "E": 12, "F": 18, "G": 18, "H": 13, "I": 11, "J": 14, "K": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:J2", "PRINT LOG")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{LZ}"), cf(f"B{F0}:B{LZ}", f'AND($B{F0}="",$C{F0}<>"")', WARN), cf(f"C{F0}:C{LZ}", f'AND($C{F0}<>"",$S{F0}=0)', WARN), bad_input(f"D{F0}:E{LZ}"), cf(f"E{F0}:E{LZ}", f"N($E{F0})>0", LIM), cf(f"F{F0}:F{LZ}", f'AND($F{F0}<>"",$U{F0}=0)', WARN), cf(f"G{F0}:G{LZ}", f'AND($G{F0}<>"",$T{F0}=0)', WARN)], "fills": [{"range": "B5:G5", "color": GRA}, {"range": "H5:J5", "color": CYA}, {"range": f"H{F0}:J{LZ}", "color": CALC}], "borders": [{"range": f"B5:J{LZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{LZ}", "type": "list_range", "source": f"{PD}!$B${F0}:$B${DZ}", "strict": False}, {"range": f"F{F0}:F{LZ}", "type": "list_range", "source": f"{PR}!$B${F0}:$B${RZ}", "strict": False}, {"range": f"G{F0}:G{LZ}", "type": "list_range", "source": f"{FI}!$B${F0}:$B${FZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{LZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:J5"), {"range": f"B{F0}:B{LZ}", "align": "center"}, bold(f"C{F0}:C{LZ}", 10), {"range": f"D{F0}:J{LZ}", "align": "center"}]}


def sa_tab(data):
    f = [cell("B3", "One row per order. Packaging and the order fee count once on each row. Leave Price blank to use the one on Products.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Date", "Order", "Product", "How many", "Price each", "Shipping paid by customer", "Shipping you paid", "Where", "Sent", "Sales", "Fees", "Costs", "Profit"])
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["sales"][k])
        w = lambda x: f'=IF(S{r}*V{r}=0,"",{x})'
        f += [cell(f"S{r}", f"={find(key(f'D{r}'), pd('V'))}", "0"), cell(f"T{r}", f'=IF({key(f"I{r}")}="",1,{find(key(f"I{r}"), CHK)})', "0"), cell(f"V{r}", f"=IF(S{r}=0,0,MAX(0,N(E{r})))", "0"), cell(f"X{r}", f"=IF(AND(V{r}>0,{okd(f'B{r}')}),IF(YEAR(B{r})={V['YR']},1,0),0)", "0"), cell(f"W{r}", f"=IF(X{r}=1,MONTH(B{r}),0)", "0"),
              cell(f"K{r}", w(f"ROUND(V{r}*IF(ISNUMBER(F{r}),MAX(0,F{r}),INDEX({pd('AB')},S{r}))+MAX(0,N(G{r})),2)"), MONEY), cell(f"L{r}", w(f"IF(T{r}=0,0,ROUND(K{r}*MAX(0,N(INDEX({SET}!$C${CH0}:$C${CHZ},T{r})))+MAX(0,N(INDEX({SET}!$D${CH0}:$D${CHZ},T{r}))),2))"), MONEY), cell(f"M{r}", w(f"ROUND(V{r}*N(INDEX({pd('O')},S{r}))+{V['PACK']}+MAX(0,N(H{r})),2)"), MONEY), cell(f"N{r}", w(f"ROUND(K{r}-L{r}-M{r},2)"), M2N),
              cell(f"Y{r}", f'=IF(AND(V{r}>0,NOT({tick(f"J{r}")})),IF({okd(f"B{r}")},INT(B{r}),99999)*1000+{k + 1},"")', "0")]
    hid = list("STVWXY")
    return {"name": SA_T, "columns": [], "hide_gridlines": True, "tab_color": CYA, "grid_rows": SZ + 1, "grid_cols": 25, "freeze": f"A{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 14, "C": 13, "D": 26, "E": 10, "F": 11, "G": 16, "H": 13, "I": 16, "J": 8, "K": 12, "L": 11, "M": 11, "N": 12, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:N2", "SALES")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{SZ}"), cf(f"B{F0}:B{SZ}", f'AND($B{F0}="",$D{F0}<>"")', WARN), cf(f"D{F0}:D{SZ}", f'AND($D{F0}<>"",$S{F0}=0)', WARN), cf(f"E{F0}:E{SZ}", f'AND($D{F0}<>"",N($E{F0})<=0)', WARN), bad_input(f"F{F0}:H{SZ}"), cf(f"I{F0}:I{SZ}", f"$T{F0}=0", WARN), cf(f"J{F0}:J{SZ}", f'$Y{F0}<>""', LIM), cf(f"N{F0}:N{SZ}", f"N($N{F0})<0", WARN)],
            "fills": [{"range": "B5:J5", "color": GRA}, {"range": "K5:N5", "color": CYA}, {"range": f"K{F0}:N{SZ}", "color": CALC}], "borders": [{"range": f"B5:N{SZ}", "color": BORDER}], "validations": [{"range": f"D{F0}:D{SZ}", "type": "list_range", "source": f"{PD}!$B${F0}:$B${DZ}", "strict": False}, {"range": f"I{F0}:I{SZ}", "type": "list_range", "source": f"{SET}!$B${CH0}:$B${CHZ}", "strict": False}, {"range": f"J{F0}:J{SZ}", "type": "list", "values": [TICK], "strict": False}],
            "number_formats": [{"range": f"B{F0}:B{SZ}", "format": DATE_FMT}, {"range": f"F{F0}:H{SZ}", "format": MONEY}], "text_styles": [note("B3", 10), dict(head("B5:N5"), wrap=True), {"range": f"B{F0}:C{SZ}", "align": "center"}, bold(f"D{F0}:D{SZ}", 10), {"range": f"E{F0}:I{SZ}", "align": "center"}, bold(f"J{F0}:J{SZ}", 12, CYA, "center"), {"range": f"K{F0}:M{SZ}", "align": "center"}, bold(f"N{F0}:N{SZ}", 10, None, "center")]}


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Everything here is for "&{Y}&". Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Order rows", "Items sold", "Sales", "Fees", "Costs", "Profit", "Profit %", "Print hours", "Grams used", "Runs that failed"])
    S = lambda c, m: f"SUMIFS({sa(c)},{sa('W')},{m})"
    for m in range(1, 13):
        r = 5 + m
        L = lambda c: f"SUMIFS({lg(c)},{lg('V')},{Y}*100+{m})"
        L0 = lambda c: f'SUMIFS({lg(c)},{lg("V")},{Y}*100+{m},{lg(c)},">0")'
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", f"=COUNTIF({sa('W')},{m})", "0"), cell(f"D{r}", "=" + S("V", m), "0")] + [cell(f"{c}{r}", f"=ROUND({S(x, m)},2)", MN) for c, x in (("E", "K"), ("F", "L"), ("G", "M"), ("H", "N"))]
        f += [cell(f"I{r}", f'=IF(E{r}=0,"",ROUND(H{r}/E{r},3))', "0%"), cell(f"J{r}", f"=ROUND({L('I')},1)", "#,##0.0"), cell(f"K{r}", f"=ROUND({L('H')},0)", "#,##0"), cell(f"S{r}", "=" + L0("D"), "0"), cell(f"T{r}", "=" + L0("E"), "0"), cell(f"L{r}", f'=IF(S{r}+T{r}=0,"",ROUND(T{r}/(S{r}+T{r}),3))', "0%")]
    f += [cell("U5", "Sales"), cell("V5", "Profit")] + [cell(f"{a}{r}", f"={b}{r}", MN) for r in range(6, 18) for a, b in (("U", "E"), ("V", "H"))]
    f += [cell("B18", "Year")] + [cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", fm) for c, fm in (("C", "0"), ("D", "0"), ("E", MN), ("F", MN), ("G", MN), ("H", MN), ("J", "#,##0.0"), ("K", "#,##0"), ("S", "0"), ("T", "0"))]
    f += [cell("I18", '=IF(E18=0,"",ROUND(H18/E18,3))', "0%"), cell("L18", '=IF(S18+T18=0,"",ROUND(T18/(S18+T18),3))', "0%")]
    put(f, 21, "BCDEF", ["Best products", "Sold", "Profit", "Per item", "Profit per print hour"])
    for k in range(10):
        r = 22 + k
        i = lambda c: f"INDEX({pd(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({pd('AG')})<{k + 1},0,MATCH(LARGE({pd('AG')},{k + 1}),{pd('AG')},0))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("AF")})', "0"), cell(f"D{r}", f'=IF($S{r}=0,"",{i("AE")})', MN), cell(f"E{r}", f'=IF($S{r}=0,"",ROUND(D{r}/C{r},2))', M2N),
              cell(f"F{r}", f'=IF($S{r}=0,"",IF({i("Z")}=0,"",ROUND(E{r}/({i("G")}/IF(N({i("E")})>=1,INT({i("E")}),1)),2)))', M2N)]
    put(f, 21, "HIJK", ["Where you sell", "Sales", "Profit", "Profit %"])
    for k in range(NC):
        r = 22 + k
        q = lambda c: f"ROUND(SUMIFS({sa(c)},{sa('T')},{k + 1},{sa('X')},1),2)"
        kk = f"{SET}!S{CH0 + k}"
        f += [cell(f"H{r}", f'=TRIM({SET}!B{CH0 + k}&"")'), cell(f"I{r}", f'=IF({kk}="","",{q("K")})', MN), cell(f"J{r}", f'=IF({kk}="","",{q("N")})', MN), cell(f"K{r}", f'=IF(N(I{r})=0,"",ROUND(J{r}/I{r},3))', "0%")]
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": GRA, "grid_rows": 53, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 26, "C": 12, "D": 12, "E": 12, "F": 20, "G": 12, "H": 18, "I": 12, "J": 13, "K": 13, "L": 16, "M": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:F20", "WHAT EARNS THE MOST", "left", LIM_L), sub("H20:K20", "BY SHOP", "left", CYA_L), sub("B33:F33", "SALES AND PROFIT", "left", GRA_L), sub("H33:L33", "GRAMS USED EACH MONTH", "left", LIM_L)], "formulas": f,
            "conditional_formats": [cf("H6:H18", "N($H6)<0", WARN), cf("D22:F31", "N(D22)<0", WARN)], "fills": [{"range": "B5:L5", "color": GRA}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": LIM}, {"range": "B21:F21", "color": CYA}, {"range": "B22:F31", "color": CALC}, {"range": "H21:K21", "color": CYA}, {"range": "H22:K27", "color": CALC}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:F31", "color": BORDER}, {"range": "H21:K27", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("B21:F21"), head("H21:K21"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), bold("B22:B31", 10), {"range": "C22:F31", "align": "center"}, bold("H22:H27", 10), {"range": "I22:K27", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B34", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 15, "height": 7.6, "colors": [LIM, CYA]}, {"type": "bar", "anchor": "H34", "data": f"{MO_T}!K5:K17", "categories": f"{MO_T}!B6:B17", "width": 13, "height": 7.6, "colors": [GRA], "legend": False}]}


def dash_tab(data):
    ks = [kpi("B5", "SALES THIS YEAR", f"={MO}!E18", MN, CYA), kpi("D5", "PROFIT", f"={MO}!H18", MN, GRA), kpi("F5", "PROFIT %", f'=IF({MO}!I18="","-",{MO}!I18)', "0%", LIM), kpi("H5", "ORDERS TO SEND", "=R5", "0", CYA),
          kpi("B9", "PRINT HOURS", f"={MO}!J18", "#,##0", GRA), kpi("D9", "FILAMENT USED (KG)", f"=ROUND({MO}!K18/1000,1)", "0.0", LIM), kpi("F9", "RUNS THAT FAILED", f'=IF({MO}!L18="","-",{MO}!L18)', "0%", CYA), kpi("H9", "SPOOLS TO REORDER", "=R6", "0", GRA)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&{V["YR"]}'), cell("R4", f'=COUNTIF({pd("S")},"Losing money")', "0"), cell("R5", f"=COUNT({sa('Y')})", "0"), cell("R6", f'=COUNTIF({fi("L")},"Reorder")+COUNTIF({fi("L")},"Out")', "0"), cell("R7", f'=SUMPRODUCT(({pd("V")}<>"")*1)', "0"),
         cell("B13", f'=IF(R7=0,"Add your first product on Products.",IF(R4>0,{pl("R4", "product is", "products are")}&" losing money. See Products.",IF(R5>0,{pl("R5", "order", "orders")}&" to send. See the list below.",IF(R6>0,{pl("R6", "filament is", "filaments are")}&" running low. See Filament.","All sent and stocked. Nice work!"))))')]
    put(f, 16, "BCDE", ["Product", "Order", "How many", "Ordered"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({sa(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({sa('Y')})<{k + 1},0,MOD(SMALL({sa('Y')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("D")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("E")})', "0"), cell(f"E{r}", f'=IF($S{r}=0,"",IF({okd(i("B"))},INT({i("B")}),"No date"))', "mmm d")]
    put(f, 16, "GHI", ["Filament", "Grams left", "Status"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({fi(c)},$T{r})"
        f += [cell(f"T{r}", f"=IF(COUNT({fi('T')})<{k + 1},0,MOD(SMALL({fi('T')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{i("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{i("J")})', "#,##0;-#,##0"), cell(f"I{r}", f'=IF($T{r}=0,"",{i("L")})')]
    y, s = 27, "I17:I25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": GRA, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 17, "D": 14, "E": 22, "F": 14, "G": 30, "H": 14, "I": 16, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY 3D PRINT SHOP"), sub("B15:E15", "ORDERS TO SEND"), sub("G15:I15", "FILAMENT, LOWEST FIRST", "left", LIM_L), sub(f"B{y}:E{y}", "SALES AND PROFIT", "left", CYA_L), sub(f"G{y}:I{y}", "WHAT EARNS THE MOST", "left", LIM_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$7=0,$R$4>0)", WARN), cf("B13:I13", "$R$5+$R$6>0", LIM_L), cf("B13:I13", '$B$13<>""', GOOD), eq(s, "Good", GOOD), eq(s, "Reorder", LIM), cf(s, '$I17<>""', WARN)],
            "fills": [{"range": "B16:E16", "color": GRA}, {"range": "G16:I16", "color": CYA}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B16:E25", "color": BORDER}, {"range": "G16:I25", "color": BORDER}],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), bold("B17:B25", 10), {"range": "C17:E25", "align": "center"}, bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 15.5, "height": 7.6, "colors": [LIM, CYA]}, {"type": "barh", "anchor": f"G{y + 1}", "data": f"{MO_T}!D21:D31", "categories": f"{MO_T}!B22:B31", "width": 11.8, "height": 7.6, "colors": [CYA], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, pr_tab, fi_tab, pd_tab, qu_tab, lg_tab, sa_tab, mo_tab)]
    return {"filename": "3D Print Pricing & Profit", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": CYA, "section_colors": [GRA, LIM_L, CYA_L], "chart_palette": [GRA, LIM, CYA]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
