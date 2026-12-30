"""Sheetsmith spec generator: Candle Business Pricing & Profit (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

PLU, AMB, HON, PLU_L, AMB_L, HON_L, WHITE = "4B3342", "B4602A", "EBCB9B", "EEE6EB", "F8E6DA", "FBF3E4", "FFFFFF"
C.configure(INK="33262D", DARK=(PLU, AMB), MAIN=PLU, SUBC=PLU_L, BORDER="E4DAD6", CALC="FBF8F6")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, SU_T, CA_T, BA_T, WH_T, PO_T, SA_T, MO_T = ("Start Here", "Dashboard", "Setup", "Supplies", "Candles", "Batch Calculator", "Wholesale", "Pour Log", "Sales", "Monthly")
SET, SU, CA, BA, WH, PO, SA, MO = (f"'{t}'" for t in (SET_T, SU_T, CA_T, BA_T, WH_T, PO_T, SA_T, MO_T))
F0, NU, ND, NL, NS, NC, NW = 6, 40, 40, 300, 300, 6, 10
UZ, DZ, LZ, SZ = (F0 + n - 1 for n in (NU, ND, NL, NS))
CH0, W0 = 19, 13
CHZ, WZ = CH0 + NC - 1, W0 + NW - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "TODAY", "YR", "PAY", "LOSS", "MAR", "END", "PACK", "WS", "CURE", "FEE", "FIX"])}
TICK, M0, MN, M2N = "✓", "$#,##0", "$#,##0;-$#,##0", "$#,##0.00;-$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z: (lambda c: f"{s}!${c}${F0}:${c}${z}")
su, ca, po, sa = rng(SU, UZ), rng(CA, DZ), rng(PO, LZ), rng(SA, SZ)
CHK = f"{SET}!$S${CH0}:$S${CHZ}"
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'
pos = lambda x: f"MAX(0,N({x}))"


def default_data():
    X = TICK
    sup = [("Soy wax flakes", "Wax", "oz", 160, 32, 8, 160), ("Coconut wax blend", "Wax", "oz", 160, 54, 3, 120), ("Vanilla oil", "Scent", "oz", 16, 24, 2, 8), ("Sandalwood oil", "Scent", "oz", 16, 31, 2, 8), ("Lavender oil", "Scent", "oz", 16, 27, 2, 8), ("Sea salt oil", "Scent", "oz", 16, 26, 2, 8), ("Cinnamon oil", "Scent", "oz", 16, 23, 2, 8), ("Eucalyptus oil", "Scent", "oz", 16, 25, 2, 8), ("Amber jar with lid", "Jar", "each", 12, 19.8, 12, 24), ("Travel tin", "Jar", "each", 24, 18, 4, 24), ("Ceramic tumbler", "Jar", "each", 12, 45, 5, 12), ("Cotton wick, medium", "Wick", "each", 100, 9, 2, 40), ("Cotton wick, small", "Wick", "each", 100, 8, 1, 30), ("Wooden wick", "Wick", "each", 50, 14, 2, 20), ("Front label", "Label", "each", 100, 21, 3, 50)]
    c = [("Vanilla Oak", "Soy wax flakes", "Vanilla oil", "Amber jar with lid", "Cotton wick, medium", 1, 7.5, .08, 6, 22), ("Lavender Fields", "Soy wax flakes", "Lavender oil", "Amber jar with lid", "Cotton wick, medium", 1, 7.5, .08, 6, 22), ("Sea Salt Morning", "Soy wax flakes", "Sea salt oil", "Amber jar with lid", "Cotton wick, medium", 1, 7.5, .09, 6, 22), ("Cinnamon Hearth", "Soy wax flakes", "Cinnamon oil", "Amber jar with lid", "Cotton wick, medium", 1, 7.5, .07, 6, 22), ("Sandalwood Night", "Coconut wax blend", "Sandalwood oil", "Ceramic tumbler", "Wooden wick", 1, 10, .09, 9, 38), ("Eucalyptus Spa", "Coconut wax blend", "Eucalyptus oil", "Ceramic tumbler", "Wooden wick", 1, 10, .08, 9, 38), ("Vanilla Oak travel", "Soy wax flakes", "Vanilla oil", "Travel tin", "Cotton wick, small", 1, 3.5, .08, 4, 11), ("Lavender travel", "Soy wax flakes", "Lavender oil", "Travel tin", "Cotton wick, small", 1, 3.5, .08, 4, 8), ("Sea Salt big jar", "Coconut wax blend", "Sea salt oil", "Ceramic tumbler", "Cotton wick, medium", 2, 11, .09, 10, None), ("Plain and simple", "Soy wax flakes", None, "Amber jar with lid", "Cotton wick, medium", 1, 7.5, None, 5, 18)]
    candles = [(n, w, s, j, k, kn, "Front label", f, l, m, .06, p) for n, w, s, j, k, kn, f, l, m, p in c]
    d = lambda m, a: (2027, m, a)
    log = [(d(1, 6), "Vanilla Oak", 12, None), (d(1, 13), "Lavender Fields", 12, None), (d(1, 25), "Vanilla Oak travel", 18, 1), (d(2, 1), "Sandalwood Night", 10, None), (d(2, 9), "Sea Salt Morning", 12, 1), (d(2, 20), "Cinnamon Hearth", 10, None), (d(3, 3), "Eucalyptus Spa", 10, None), (d(3, 14), "Vanilla Oak", 12, None), (d(3, 27), "Lavender travel", 18, None), (d(4, 6), "Sea Salt big jar", 8, 1), (d(4, 15), "Lavender Fields", 12, None), (d(4, 28), "Plain and simple", 8, None), (d(5, 7), "Sandalwood Night", 8, None), (d(5, 19), "Vanilla Oak travel", 18, None), (d(6, 1), "Sea Salt Morning", 12, None), (d(6, 4), "Vanilla Oak", 12, 1), (d(6, 9), "Eucalyptus Spa", 8, None)]
    log = [(a, b, g, s, None) for a, b, g, s in log]
    s = [((1, 24), "Vanilla Oak", 2, 1), ((2, 3), "Lavender Fields", 3, 1), ((2, 11), "Vanilla Oak", 4, 1), ((2, 13), "Vanilla Oak travel", 8, 2), ((2, 25), "Sandalwood Night", 2, 1), ((3, 6), "Sea Salt Morning", 3, 1), ((3, 13), "Cinnamon Hearth", 6, 2), ((3, 21), "Eucalyptus Spa", 3, 1), ((3, 30), "Vanilla Oak", 5, 1), ((4, 10), "Lavender Fields", 6, 2), ((4, 10), "Sandalwood Night", 4, 2), ((4, 18), "Vanilla Oak travel", 6, 1), ((4, 27), "Sea Salt Morning", 6, 1), ((5, 4), "Sea Salt big jar", 3, 1), ((5, 8), "Lavender travel", 12, 2), ((5, 8), "Eucalyptus Spa", 5, 2), ((5, 15), "Vanilla Oak", 10, 3), ((5, 15), "Lavender Fields", 10, 3), ((5, 23), "Plain and simple", 3, 1), ((6, 2), "Sandalwood Night", 3, 1), ((6, 8), "Vanilla Oak travel", 5, 1), ((6, 10), "Cinnamon Hearth", 2, 1), ((6, 11), "Lavender travel", 3, 1)]
    ch = [None, "Online shop", "Craft market", "Wholesale"]
    sales = [(d(*a), f"#{201 + i}", b, q, 11 if c == 3 else None, 6 if c == 1 else None, 7.4 if c == 1 else None, ch[c], X if i < 20 else None) for i, (a, b, q, c) in enumerate(s)]
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Amber & Wick", "today": (2027, 6, 12), "year": 2027, "pay": 16, "loss": .04, "mar": .4, "end": 0, "pack": 1.35, "ws": .5, "cure": 14, "ch": pad([("Online shop", .095, .45), ("Craft market", .026, .1), ("Wholesale", 0, 0)], NC, 3), "sup": pad(sup, NU, 7), "candles": pad(candles, ND, 12), "log": pad(log, NL, 5), "sales": pad(sales, NS, 9),
            "b": {"c": "Lavender Fields", "n": 18, "x": .05}, "w": {"who": "The Corner Shop", "disc": None, "ship": 18, "min": 150, "lines": [("Vanilla Oak", 12), ("Sea Salt Morning", 6), ("Sandalwood Night", 6), ("Vanilla Oak travel", 12)] + [(None, None)] * (NW - 4)}}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your hourly pay, the profit you want and your shop fees.", "2. Supplies: wax, scents, jars, wicks and labels. You'll see what's left.", "3. Candles: pick the supplies for each candle. You get the real cost and the lowest price to charge.", "4. Batch Calculator: how much wax and scent to weigh out, in ounces and grams.", "5. Wholesale: price an order for a store.", "6. Pour Log: log each batch. It tells you when the candles are ready.", "7. Sales: log each order to see your true profit.", "8. Monthly: your year, month by month."]
    tips = [("Pounds to ounces", "1 pound is 16 ounces. A 10 lb bag of wax is 160."), ("Fill weight", "The wax and scent together that go in one jar."), ("Scent load", "Scent as a share of the wax. Check the most your wax maker allows."), ("Cure time", "Days before a candle is ready to sell. Set your usual on Setup."), ("The example", "Supplies, prices and fees are made up to show how it works."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab, then type your own.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: good margin, or plenty left."), (HON, "Honey: running low, curing, or still to send."), (WARN, "Red: losing money, out of stock, or something to check.")]
    return C.start_tab(START, "CANDLE PRICING & PROFIT", "Know what every candle costs and what to charge.", steps, tips, colors, "Thank you for your purchase! Happy pouring.", PLU, AMB, AMB_L, AMB)


def set_tab(data):
    rows = [("Shop name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Clear this to use today's date."), ("Year to show", "year", "0", "Used on Dashboard and Monthly."), ("Your pay per hour", "pay", MONEY, "For melting, pouring, labeling and packing."), ("Candles that spoil", "loss", "0%", "Spills, testers and ones you can't sell. A guess is fine."), ("Profit you want", "mar", "0%", "The share of the price you keep after all costs and fees."), ("Price ending", "end", "0.00", "0 gives whole dollars, 0.99 gives $17.99. Leave blank for exact prices."), ("Packaging per order", "pack", MONEY, "Box, filler, tape and card."), ("Wholesale discount", "ws", "0%", "What stores get off your normal price. Half off is common."), ("Cure time (days)", "cure", "0", "How long you wait before you sell. Soy often gets about two weeks.")]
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
    f += [cell(f"B{CHZ + 1}", "The first shop is used to price your candles."), cell("B16", '=IF(ROUND(R14+R9,6)>=0.95,"Your fees and profit add up to almost the whole price. Lower one of them.","")')]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": PLU, "grid_rows": CHZ + 4, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 24, "D": 66, "E": 2.5, "R": 10, "S": 10}, "hidden_columns": ["R", "S"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C10"), bad_input("C12:C14"), bad_input(f"C{CH0}:D{CHZ}"), cf("B16:D16", '$B$16<>""', WARN)], "validations": [{"range": "C11", "type": "list", "values": ["0.99", "0.95", "0.50", "0"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": HON_L}, {"range": f"B{CH0 - 1}:D{CH0 - 1}", "color": HON_L}], "borders": [{"range": "B4:D14", "color": BORDER}, {"range": f"B{CH0 - 1}:D{CHZ}", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B{CH0 - 1}:D{CH0 - 1}", 10, None, "center"), bold("B5:B14", 10), bold("C5:C14", 11, AMB, "center"), note("D5:D14", 9), bold(f"B{CH0}:B{CHZ}", 10), bold(f"C{CH0}:D{CHZ}", 11, AMB, "center"), note(f"B{CHZ + 1}", 9), bold("B16", 10)]}


def su_tab(data):
    f = [cell("B3", "Wax and scent in ounces, everything else by the piece. Bought another pack? Add 1 to Packs bought.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Supply", "Type", "Counted in", "Amount per pack", "Price per pack", "Packs bought", "Reorder below", "Cost per unit", "Used", "Left", "How much is left", "Status", "Worth"])
    use = [("AR", "AC"), ("AS", "AD"), ("AM", "AE"), ("AT", "AF"), ("AM", "AG")]
    for k in range(NU):
        r = F0 + k
        put(f, r, "BCDEFGH", data["sup"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        tot = f"{pos(f'E{r}')}*{pos(f'G{r}')}"
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"I{r}", w(f"IF(N(E{r})>0,ROUND({pos(f'F{r}')}/E{r},4),0)"), "$0.000"), cell(f"J{r}", w("ROUND(" + "+".join(f"SUMIFS({ca(a)},{ca(b)},{k + 1})" for a, b in use) + ",1)"), "#,##0.0"), cell(f"K{r}", w(f"ROUND({tot}-J{r},1)"), "#,##0.0;-#,##0.0"), cell(f"L{r}", f'=IF(OR(S{r}="",{tot}=0),"",{bar10(f"MAX(0,K{r})/({tot})")})'),
              cell(f"M{r}", w(f'IF(N(E{r})<=0,"Add amount",IF(K{r}<=0,"Out",IF(K{r}<N(H{r}),"Reorder","Good")))')), cell(f"N{r}", w(f"ROUND(MAX(0,K{r})*I{r},2)"), MONEY), cell(f"T{r}", w(f"ROUND((IF({tot}=0,0,MAX(-9,K{r}/({tot})))+10)*100000,0)*1000+{k + 1}"), "0")]
    z = UZ + 1
    f += [cell(f"B{z}", "Everything on the shelf"), cell(f"N{z}", f"=ROUND(SUM(N{F0}:N{UZ}),2)", MONEY)]
    s = f"M{F0}:M{UZ}"
    return {"name": SU_T, "columns": [], "hide_gridlines": True, "tab_color": HON, "grid_rows": z + 1, "grid_cols": 20, "freeze": f"C{F0}", "column_widths": {"A": 2.5, "B": 27, "C": 12, "D": 13, "E": 16, "F": 15, "G": 14, "H": 15, "I": 14, "J": 11, "K": 11, "L": 18, "M": 13, "N": 12, "O": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:N2", "SUPPLIES")], "formulas": f,
            "conditional_formats": [bad_input(f"E{F0}:H{UZ}"), cf(f"B{F0}:B{UZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${UZ}=$S{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Reorder", HON), cf(s, f'$M{F0}<>""', WARN)], "fills": [{"range": "B5:H5", "color": PLU}, {"range": "I5:N5", "color": AMB}, {"range": f"I{F0}:N{UZ}", "color": CALC}, {"range": f"B{z}:N{z}", "color": HON}], "borders": [{"range": f"B5:N{z}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{UZ}", "type": "list", "values": ["Wax", "Scent", "Jar", "Wick", "Label", "Other"], "strict": False}, {"range": f"D{F0}:D{UZ}", "type": "list", "values": ["oz", "each"], "strict": False}], "number_formats": [{"range": f"E{F0}:E{UZ}", "format": "#,##0"}, {"range": f"F{F0}:F{UZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:N5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:K{UZ}", "align": "center"}, bold(f"L{F0}:L{UZ}", 10, AMB), bold(s, 10, None, "center"), {"range": f"N{F0}:N{UZ}", "align": "center"}, bold(f"N{z}", 10, None, "center")]}


def end_price(x):
    e = V["END"]
    return f"IF({e}<0,ROUND({x},2),ROUND(INT({x})+{e}+IF(ROUND(INT({x})+{e},2)<ROUND({x},2),1,0),2))"


def ca_tab(data):
    f = [cell("B3", "Pick from your Supplies. Leave Scent blank for plain candles. Profit is for an order of one, sold in your first shop.")]
    put(f, 5, "BCDEFGHIJKLM", ["Candle", "Wax", "Scent", "Jar", "Wick", "Wicks each", "Label", "Fill weight (oz)", "Scent load", "Minutes each", "Extras each", "Your price"])
    put(f, 5, "NOPQRSTUVWXYZ", ["Wax cost", "Scent cost", "Jar, wick, label", "Your time", "Spoiled", "Cost each", "Lowest price to charge", "Wholesale price", "Profit each", "Profit %", "Check", "Ready to sell", "Curing"])
    FEE, FIX, LOSS = V["FEE"], f"({V['FIX']}+{V['PACK']})", V["LOSS"]
    roles = [("C", "AC", "wax"), ("D", "AD", "scent"), ("E", "AE", "jar"), ("F", "AF", "wick"), ("H", "AG", "label")]
    for k in range(ND):
        r = F0 + k
        put(f, r, "BCDEFGHIJKLM", data["candles"][k])
        w = lambda x: f'=IF(AH{r}=0,"",{x})'
        ix = lambda h: f"IF({h}{r}=0,0,INDEX({su('I')},MAX(1,{h}{r})))"
        wk = f"IF(ISNUMBER(G{r}),MAX(0,G{r}),1)"
        f += [cell(f"AB{r}", f"={key(f'B{r}')}")] + [cell(f"{h}{r}", f"={find(key(f'{c}{r}'), su('S'))}", "0") for c, h, _ in roles]
        opt = lambda c, h: f'OR({h}{r}>0,{key(f"{c}{r}")}="")'
        f += [cell(f"AH{r}", f'=IF(AND(AB{r}<>"",AC{r}>0,AE{r}>0,{opt("D", "AD")},{opt("F", "AF")},{opt("H", "AG")},N(I{r})>0),1,0)', "0"),
              cell(f"AI{r}", f"=IF(AH{r}=0,0,ROUND(I{r}/(1+IF(AD{r}=0,0,{pos(f'J{r}')})),4))", "0.00"), cell(f"AJ{r}", f"=IF(AH{r}=0,0,ROUND(I{r}-AI{r},4))", "0.00"),
              cell(f"N{r}", w(f"ROUND(AI{r}*{ix('AC')},2)"), MONEY), cell(f"O{r}", w(f"ROUND(AJ{r}*{ix('AD')},2)"), MONEY), cell(f"P{r}", w(f"ROUND({ix('AE')}+{wk}*{ix('AF')}+{ix('AG')},2)"), MONEY), cell(f"Q{r}", w(f"ROUND({pos(f'K{r}')}/60*{V['PAY']},2)"), MONEY), cell(f"R{r}", w(f"ROUND((N{r}+O{r}+P{r})*{LOSS}/(1-{LOSS}),2)"), MONEY), cell(f"S{r}", w(f"ROUND(N{r}+O{r}+P{r}+Q{r}+R{r}+{pos(f'L{r}')},2)"), MONEY),
              cell(f"AK{r}", f"=IF(OR(AH{r}=0,ROUND(1-{FEE}-{V['MAR']},6)<0.05),0,(S{r}+{FIX})/(1-{FEE}-{V['MAR']}))", "0.00"), cell(f"T{r}", f'=IF(AK{r}=0,"",{end_price(f"AK{r}")})', MONEY), cell(f"AL{r}", f'=IF(AB{r}="",0,IF(N(M{r})>0,M{r},N(T{r})))', "0.00"), cell(f"U{r}", f'=IF(AL{r}=0,"",ROUND(AL{r}*(1-{V["WS"]}),2))', MONEY),
              cell(f"V{r}", f'=IF(OR(AH{r}=0,AL{r}=0),"",ROUND(AL{r}*(1-{FEE})-{FIX}-S{r},2))', M2N), cell(f"W{r}", f'=IF(V{r}="","",ROUND(V{r}/AL{r},3))', "0%")]
        chk = f'IF(N(I{r})<=0,"Add the fill weight",IF(V{r}="","Add a price",IF(V{r}<0,"Losing money",IF(W{r}<{V["MAR"]}-0.02,"Price is low","Good"))))'
        for c, h, n in reversed(roles):
            chk = f'IF({h}{r}=0,"Check the {n}",{chk})' if n in ("wax", "jar") else f'IF(NOT({opt(c, h)}),"Check the {n}",{chk})'
        S = lambda c, *a: f"SUMIFS({po(c)},{po('S')},{k + 1}" + "".join(f",{po(x)},{y}" for x, y in a) + ")"
        f += [cell(f"X{r}", f'=IF(AB{r}="","",{chk})'), cell(f"AN{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1})", "0"), cell(f"Y{r}", f'=IF(AB{r}="","",{S("U", ("V", 1))}-AN{r})', "0;-0"), cell(f"Z{r}", f'=IF(AB{r}="","",{S("U", ("V", 0))})', "0"),
              cell(f"AM{r}", "=" + S("W"), "0"), cell(f"AR{r}", f"=AM{r}*AI{r}", "0.00"), cell(f"AS{r}", f"=AM{r}*AJ{r}", "0.00"), cell(f"AT{r}", f"=AM{r}*{wk}", "0"),
              cell(f"AO{r}", f"=ROUND(SUMIFS({sa('N')},{sa('S')},{k + 1},{sa('X')},1),2)", "0"), cell(f"AP{r}", f"=SUMIFS({sa('V')},{sa('S')},{k + 1},{sa('X')},1)", "0"), cell(f"AQ{r}", f'=IF(AP{r}>0,AO{r}+(100-{k + 1})/1000000,"")', "0")]
    s, hid = f"X{F0}:X{DZ}", ["AB", "AC", "AD", "AE", "AF", "AG", "AH", "AI", "AJ", "AK", "AL", "AM", "AN", "AO", "AP", "AQ", "AR", "AS", "AT"]
    sup = {"type": "list_range", "source": f"{SU}!$B${F0}:$B${UZ}", "strict": False}
    return {"name": CA_T, "columns": [], "hide_gridlines": True, "tab_color": AMB, "grid_rows": DZ + 1, "grid_cols": 46, "freeze": f"C{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 24, "C": 20, "D": 17, "E": 20, "F": 21, "G": 8, "H": 14, "I": 10, "J": 9, "K": 9, "L": 9, "M": 10, "N": 9, "O": 9, "P": 11, "Q": 9, "R": 9, "S": 10, "T": 12, "U": 11, "V": 10, "W": 9, "X": 19, "Y": 9, "Z": 9, "AA": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:Z2", "CANDLES")], "formulas": f,
            "conditional_formats": [bad_input(f"G{F0}:G{DZ}"), bad_input(f"I{F0}:M{DZ}"), cf(f"J{F0}:J{DZ}", f"N($J{F0})>0.12", HON), cf(f"B{F0}:B{DZ}", f'AND($AB{F0}<>"",SUMPRODUCT(($AB${F0}:$AB${DZ}=$AB{F0})*1)>1)', WARN), eq(s, "Good", GOOD), eq(s, "Price is low", HON), cf(s, f'$X{F0}<>""', WARN), cf(f"U{F0}:U{DZ}", f'AND($AH{F0}=1,N($U{F0})<N($S{F0}))', WARN), cf(f"Y{F0}:Y{DZ}", f"N($Y{F0})<0", WARN)],
            "fills": [{"range": "B5:M5", "color": PLU}, {"range": "N5:Z5", "color": AMB}, {"range": f"N{F0}:Z{DZ}", "color": CALC}, {"range": f"T{F0}:T{DZ}", "color": HON_L}], "borders": [{"range": f"B5:Z{DZ}", "color": BORDER}],
            "validations": [dict(sup, range=f"C{F0}:F{DZ}"), dict(sup, range=f"H{F0}:H{DZ}")], "number_formats": [{"range": f"I{F0}:I{DZ}", "format": "0.0"}, {"range": f"J{F0}:J{DZ}", "format": "0%"}, {"range": f"L{F0}:M{DZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), dict(head("B5:Z5"), wrap=True), bold(f"B{F0}:B{DZ}", 10), {"range": f"C{F0}:L{DZ}", "align": "center"}, bold(f"M{F0}:M{DZ}", 10, AMB, "center"), {"range": f"N{F0}:R{DZ}", "align": "center"}, bold(f"S{F0}:X{DZ}", 10, None, "center"), {"range": f"Y{F0}:Z{DZ}", "align": "center"}]}


def ba_tab(data):
    b = data["b"]
    f = [cell("B3", "Pick a candle and how many. You'll see what to weigh out and if you have enough.")]
    for k, (n, v) in enumerate([("Candle", b["c"]), ("How many", b["n"]), ("Extra for spills", b["x"])]):
        put(f, 5 + k, "BC", [n, v])
    f += [cell("S5", f"={find(key('C5'), ca('AB'))}", "0"), cell("S6", "=INT(MAX(0,N(C6)))", "0"), cell("S7", f"=IF(S5=0,0,INDEX({ca('AH')},MAX(1,S5)))", "0"), cell("S8", "=1+MAX(0,N(C7))", "0.00")]
    I = lambda c: f"INDEX({ca(c)},MAX(1,$S$5))"
    put(f, 10, "BCDEFGH", ["Part", "Supply", "You need", "In grams", "You have", "Left after", "Check"])
    wk = f"IF(ISNUMBER({I('G')}),MAX(0,{I('G')}),1)"
    parts = [("Wax", "AC", f"{I('AI')}*$S$8", True), ("Scent", "AD", f"{I('AJ')}*$S$8", True), ("Jar", "AE", "1", False), ("Wick", "AF", wk, False), ("Label", "AG", "1", False)]
    for k, (n, h, per, oz) in enumerate(parts):
        r = 11 + k
        f += [cell(f"B{r}", n), cell(f"S{r}", f"=IF($S$7=0,0,{I(h)})", "0"), cell(f"T{r}", f"=IF(S{r}=0,0,ROUND({per},4))", "0.00"), cell(f"C{r}", f'=IF(S{r}=0,"-",INDEX({su("B")},MAX(1,S{r})))'), cell(f"D{r}", f'=IF(S{r}=0,"",ROUNDUP(ROUND(T{r}*$S$6,6),1))', '#,##0.0" oz"' if oz else "#,##0"), cell(f"E{r}", f'=IF(S{r}=0,"",ROUND(T{r}*$S$6*28.3495,0))' if oz else "", '#,##0" g"'),
              cell(f"F{r}", f'=IF(S{r}=0,"",MAX(0,N(INDEX({su("K")},MAX(1,S{r})))))', '#,##0.0" oz"' if oz else "#,##0"), cell(f"G{r}", f'=IF(S{r}=0,"",ROUND(F{r}-D{r},1))', '#,##0.0" oz";-#,##0.0" oz"' if oz else "#,##0;-#,##0"), cell(f"H{r}", f'=IF(S{r}=0,"",IF(G{r}<0,"Buy more","Enough"))'), cell(f"U{r}", f'=IF(T{r}=0,"",INT(ROUND(F{r}/T{r},6)))', "0")]
    f[:] = [x for x in f if x.get("formula", x.get("value", 1)) != ""]
    put(f, 18, "BC", ["This batch", "Amount"])
    rows = [("Wax in pounds", '=IF(S11=0,"",ROUND(D11/16,2))', '0.00" lb"'), ("Hands-on time (hours)", f'=IF(S7=0,"",ROUND(S6*MAX(0,N({I("K")}))/60,1))', "0.0"), ("What it costs", f'=IF(S7=0,"",ROUND(S6*{I("S")},2))', MONEY), ("What it sells for", f'=IF(S7=0,"",ROUND(S6*{I("AL")},2))', MONEY), ("Ready to sell on", f'=IF(S7=0,"",{V["TODAY"]}+{V["CURE"]})', DATE_FMT), ("Most you can make now", '=IF(COUNT(U11:U15)=0,"",MIN(U11:U15))', "#,##0")]
    for k, (n, x, fm) in enumerate(rows):
        f += [cell(f"B{19 + k}", n), cell(f"C{19 + k}", x, fm)]
    f.append(cell("B8", '=IF(S5=0,"Pick a candle from your list.",IF(S7=0,"Finish this candle on the Candles tab first.",IF(S6=0,"Add how many you want to make.",IF(COUNTIF(H11:H15,"Buy more")>0,"You need more supplies. You can make "&C24&" right now.","You have everything you need."))))'))
    put(f, 18, "EF", ["Cost of one candle", "Amount"])
    for k, (n, c) in enumerate([("Wax", "N"), ("Scent", "O"), ("Jar, wick, label", "P"), ("Your time", "Q"), ("Spoiled", "R"), ("Extras", "L")]):
        f += [cell(f"E{19 + k}", n), cell(f"F{19 + k}", f"=IF($S$7=0,0,MAX(0,N({I(c)})))", MONEY)]
    return {"name": BA_T, "columns": [], "hide_gridlines": True, "tab_color": HON, "grid_rows": 42, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 27, "C": 27, "D": 14, "E": 20, "F": 14, "G": 14, "H": 14, "I": 2.5, "S": 3, "T": 3, "U": 3}, "hidden_columns": ["S", "T", "U"], "section_bars": [title("B2:H2", "BATCH CALCULATOR"), sub("B26:H26", "WHERE THE COST GOES", "left", HON_L)], "formulas": f,
            "conditional_formats": [bad_input("C6:C7"), cf("C5", 'AND($C$5<>"",$S$5=0)', WARN), cf("B8:H8", 'LEFT($B$8,8)="You have"', GOOD), cf("B8:H8", '$B$8<>""', HON), eq("H11:H15", "Enough", GOOD), eq("H11:H15", "Buy more", WARN)],
            "fills": [{"range": "B10:H10", "color": PLU}, {"range": "B11:H15", "color": CALC}, {"range": "D11:E15", "color": HON_L}, {"range": "B18:C18", "color": AMB}, {"range": "B19:C24", "color": CALC}, {"range": "E18:F18", "color": AMB}, {"range": "E19:F24", "color": CALC}], "borders": [{"range": "B5:C7", "color": BORDER}, {"range": "B10:H15", "color": BORDER}, {"range": "B18:C24", "color": BORDER}, {"range": "E18:F24", "color": BORDER}],
            "validations": [{"range": "C5", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": [{"range": "C7", "format": "0%"}],
            "text_styles": [note("B3", 10), bold("B5:B7", 10), bold("C5:C7", 12, AMB, "center"), bold("B8", 11), head("B10:H10"), bold("B11:B15", 10), {"range": "C11:C15", "align": "center"}, bold("D11:E15", 12, None, "center"), {"range": "F11:G15", "align": "center"}, bold("H11:H15", 10, None, "center"), head("B18:C18"), head("E18:F18"), bold("B19:B24", 10), bold("C19:C24", 10, None, "center"), bold("E19:E24", 10), {"range": "F19:F24", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B27", "data": f"{BA_T}!F18:F24", "categories": f"{BA_T}!E19:E24", "width": 22, "height": 7.2, "colors": [AMB], "legend": False}]}


def wh_tab(data):
    w = data["w"]
    f, fm = [cell("B3", "Price an order for a store. Leave Discount blank to use the one on Setup.")], []
    for k, (n, kk, fmt) in enumerate([("Store", "who", None), ("Discount", "disc", "0%"), ("Shipping (what it costs)", "ship", MONEY), ("Smallest order you take", "min", MONEY)]):
        put(f, 5 + k, "BC", [n, w[kk]])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    f.append(cell("S6", f"=IF(ISNUMBER(C6),MIN(1,MAX(0,C6)),{V['WS']})", "0.00"))
    put(f, 12, "BCDEFGHI", ["Candle", "How many", "Normal price", "Store price", "Total", "Your cost", "Your profit", "Check"])
    for k in range(NW):
        r = W0 + k
        put(f, r, "BC", w["lines"][k])
        i = lambda c: f"INDEX({ca(c)},MAX(1,S{r}))"
        q = lambda x: f'=IF(T{r}=0,"",{x})'
        f += [cell(f"S{r}", f"={find(key(f'B{r}'), ca('AB'))}", "0"), cell(f"T{r}", f"=IF(S{r}=0,0,IF({i('AH')}=0,0,{pos(f'C{r}')}))", "0"), cell(f"D{r}", q(i("AL")), MONEY), cell(f"E{r}", q(f"ROUND(D{r}*(1-$S$6),2)"), MONEY), cell(f"F{r}", q(f"ROUND(T{r}*E{r},2)"), MONEY), cell(f"G{r}", q(f"ROUND(T{r}*{i('S')},2)"), MONEY), cell(f"H{r}", q(f"ROUND(F{r}-G{r},2)"), M2N),
              cell(f"I{r}", f'=IF({key(f"B{r}")}="","",IF(S{r}=0,"Check the name",IF(T{r}=0,"Add how many",IF(H{r}<0,"Losing money",IF(T{r}>{i("Y")},"Pour more","In stock")))))')]
    z = WZ + 1
    f += [cell(f"B{z}", "The whole order"), cell(f"C{z}", f"=SUM(T{W0}:T{WZ})", "#,##0"), cell(f"F{z}", f"=ROUND(SUM(F{W0}:F{WZ}),2)", MONEY), cell(f"G{z}", f"=ROUND(SUM(G{W0}:G{WZ})+IF(C{z}>0,{V['PACK']},0),2)", MONEY), cell(f"H{z}", f"=ROUND(F{z}-G{z},2)", M2N), cell(f"I{z}", f'=IF(F{z}=0,"",ROUND(H{z}/F{z},3))', "0%"),
          cell(f"B{z + 1}", "The total cost includes packaging once. Pour more means you don't have that many ready."),
          cell("B10", f'=IF(C{z}=0,"Add candles from your list below.",IF(H{z}<0,"You\'d lose money on this order.",IF(F{z}<{pos("C8")},"This is below your smallest order.","You\'d make "&TEXT(H{z},"$#,##0.00")&" on this order.")))'),
          cell(f"B{z + 3}", "Message to copy"), cell(f"B{z + 4}", f'=IF(C{z}=0,"","Hi"&IF({key("C5")}="",""," "&TRIM(C5))&"! "&C{z}&IF(C{z}=1," candle comes to "," candles come to ")&TEXT(F{z},"$#,##0.00")&IF({pos("C7")}>0,", plus "&TEXT({pos("C7")},"$#,##0.00")&" shipping","")&". Shall I go ahead?")')]
    s = f"I{W0}:I{WZ}"
    return {"name": WH_T, "columns": [], "hide_gridlines": True, "tab_color": AMB, "grid_rows": z + 6, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 22, "D": 14, "E": 14, "F": 14, "G": 14, "H": 14, "I": 18, "J": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:I2", "WHOLESALE ORDER")], "formulas": f,
            "conditional_formats": [bad_input("C6:C8"), bad_input(f"C{W0}:C{WZ}"), cf(f"B{W0}:B{WZ}", f'AND($B{W0}<>"",$S{W0}=0)', WARN), cf("B10:I10", 'AND(LEFT($B$10,4)="You\'",$H$' + str(z) + ">=0)", GOOD), cf("B10:I10", '$B$10<>""', HON), eq(s, "In stock", GOOD), eq(s, "Pour more", HON), cf(s, f'$I{W0}<>""', WARN)],
            "fills": [{"range": "B12:C12", "color": PLU}, {"range": "D12:I12", "color": AMB}, {"range": f"D{W0}:I{WZ}", "color": CALC}, {"range": f"B{z}:I{z}", "color": HON}, {"range": f"B{z + 3}:I{z + 3}", "color": PLU}, {"range": f"B{z + 4}:I{z + 4}", "color": HON_L}], "borders": [{"range": "B5:C8", "color": BORDER}, {"range": f"B12:I{z}", "color": BORDER}, {"range": f"B{z + 3}:I{z + 4}", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": f"B{W0}:B{WZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": fm,
            "text_styles": [note("B3", 10), bold("B5:B8", 10), bold("C5:C8", 11, AMB, "center"), bold("B10", 11), head("B12:I12"), bold(f"B{W0}:B{z}", 10), {"range": f"C{W0}:H{WZ}", "align": "center"}, bold(f"C{z}:I{z}", 10, None, "center"), bold(s, 10, None, "center"), note(f"B{z + 1}", 9), bold(f"B{z + 3}", 10, WHITE, "left"), bold(f"B{z + 4}", 11)]}


def po_tab(data):
    f = [cell("B3", "One row for each batch. Leave Cure days blank to use the number on Setup.")]
    put(f, 5, "BCDEFGHIJ", ["Date poured", "Candle", "Good candles", "Spoiled", "Cure days", "Ready on", "Status", "What it cost", "Lost to spoiled"])
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDEF", data["log"][k])
        c = f"N(INDEX({ca('S')},MAX(1,S{r})))"
        f += [cell(f"S{r}", f"={find(key(f'C{r}'), ca('AB'))}", "0"), cell(f"U{r}", f"=IF(S{r}=0,0,{pos(f'D{r}')})", "0"), cell(f"W{r}", f"=IF(S{r}=0,0,U{r}+{pos(f'E{r}')})", "0"), cell(f"T{r}", f"=IF(W{r}=0,0,IF({okd(f'B{r}')},YEAR(B{r})*100+MONTH(B{r}),1))", "0"),
              cell(f"G{r}", f'=IF(T{r}<=1,"",INT(B{r})+IF(ISNUMBER(F{r}),INT(MAX(0,F{r})),{V["CURE"]}))', DATE_FMT), cell(f"V{r}", f"=IF(N(G{r})>{V['TODAY']},0,1)", "0"), cell(f"H{r}", f'=IF(W{r}=0,"",IF(T{r}=1,"Add a date",IF(V{r}=0,"Curing","Ready")))'),
              cell(f"I{r}", f'=IF(W{r}=0,"",ROUND(W{r}*{c},2))', MONEY), cell(f"J{r}", f'=IF(W{r}=0,"",ROUND((W{r}-U{r})*{c},2))', MONEY), cell(f"X{r}", f'=IF(AND(V{r}=0,U{r}>0),G{r}*1000+{k + 1},"")', "0")]
    hid = list("STUVWX")
    s = f"H{F0}:H{LZ}"
    return {"name": PO_T, "columns": [], "hide_gridlines": True, "tab_color": HON, "grid_rows": LZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 26, "D": 14, "E": 11, "F": 12, "G": 15, "H": 14, "I": 14, "J": 16, "K": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:J2", "POUR LOG")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{LZ}"), cf(f"B{F0}:B{LZ}", f'AND($B{F0}="",$C{F0}<>"")', WARN), cf(f"C{F0}:C{LZ}", f'AND($C{F0}<>"",$S{F0}=0)', WARN), bad_input(f"D{F0}:F{LZ}"), cf(f"E{F0}:E{LZ}", f"N($E{F0})>0", HON), eq(s, "Ready", GOOD), eq(s, "Curing", HON), cf(s, f'$H{F0}<>""', WARN)], "fills": [{"range": "B5:F5", "color": PLU}, {"range": "G5:J5", "color": AMB}, {"range": f"G{F0}:J{LZ}", "color": CALC}], "borders": [{"range": f"B5:J{LZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{LZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{LZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:J5"), {"range": f"B{F0}:B{LZ}", "align": "center"}, bold(f"C{F0}:C{LZ}", 10), {"range": f"D{F0}:G{LZ}", "align": "center"}, bold(s, 10, None, "center"), {"range": f"I{F0}:J{LZ}", "align": "center"}]}


def sa_tab(data):
    f = [cell("B3", "One row per order. Packaging and the order fee count once on each row. Leave Price blank to use the one on Candles.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Date", "Order", "Candle", "How many", "Price each", "Shipping paid by customer", "Shipping you paid", "Where", "Sent", "Sales", "Fees", "Costs", "Profit"])
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["sales"][k])
        w = lambda x: f'=IF(S{r}*V{r}=0,"",{x})'
        f += [cell(f"S{r}", f"={find(key(f'D{r}'), ca('AB'))}", "0"), cell(f"T{r}", f'=IF({key(f"I{r}")}="",1,{find(key(f"I{r}"), CHK)})', "0"), cell(f"V{r}", f"=IF(S{r}=0,0,MAX(0,N(E{r})))", "0"), cell(f"X{r}", f"=IF(AND(V{r}>0,{okd(f'B{r}')}),IF(YEAR(B{r})={V['YR']},1,0),0)", "0"), cell(f"W{r}", f"=IF(X{r}=1,MONTH(B{r}),0)", "0"),
              cell(f"K{r}", w(f"ROUND(V{r}*IF(ISNUMBER(F{r}),MAX(0,F{r}),INDEX({ca('AL')},S{r}))+MAX(0,N(G{r})),2)"), MONEY), cell(f"L{r}", w(f"IF(T{r}=0,0,ROUND(K{r}*MAX(0,N(INDEX({SET}!$C${CH0}:$C${CHZ},T{r})))+MAX(0,N(INDEX({SET}!$D${CH0}:$D${CHZ},T{r}))),2))"), MONEY), cell(f"M{r}", w(f"ROUND(V{r}*N(INDEX({ca('S')},S{r}))+{V['PACK']}+MAX(0,N(H{r})),2)"), MONEY), cell(f"N{r}", w(f"ROUND(K{r}-L{r}-M{r},2)"), M2N),
              cell(f"Y{r}", f'=IF(AND(V{r}>0,NOT({tick(f"J{r}")})),IF({okd(f"B{r}")},INT(B{r}),99999)*1000+{k + 1},"")', "0")]
    hid = list("STVWXY")
    return {"name": SA_T, "columns": [], "hide_gridlines": True, "tab_color": AMB, "grid_rows": SZ + 1, "grid_cols": 25, "freeze": f"A{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 14, "C": 13, "D": 24, "E": 10, "F": 11, "G": 16, "H": 13, "I": 16, "J": 8, "K": 12, "L": 11, "M": 11, "N": 12, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:N2", "SALES")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{SZ}"), cf(f"B{F0}:B{SZ}", f'AND($B{F0}="",$D{F0}<>"")', WARN), cf(f"D{F0}:D{SZ}", f'AND($D{F0}<>"",$S{F0}=0)', WARN), cf(f"E{F0}:E{SZ}", f'AND($D{F0}<>"",N($E{F0})<=0)', WARN), bad_input(f"F{F0}:H{SZ}"), cf(f"I{F0}:I{SZ}", f"$T{F0}=0", WARN), cf(f"J{F0}:J{SZ}", f'$Y{F0}<>""', HON), cf(f"N{F0}:N{SZ}", f"N($N{F0})<0", WARN)],
            "fills": [{"range": "B5:J5", "color": PLU}, {"range": "K5:N5", "color": AMB}, {"range": f"K{F0}:N{SZ}", "color": CALC}], "borders": [{"range": f"B5:N{SZ}", "color": BORDER}], "validations": [{"range": f"D{F0}:D{SZ}", "type": "list_range", "source": f"{CA}!$B${F0}:$B${DZ}", "strict": False}, {"range": f"I{F0}:I{SZ}", "type": "list_range", "source": f"{SET}!$B${CH0}:$B${CHZ}", "strict": False}, {"range": f"J{F0}:J{SZ}", "type": "list", "values": [TICK], "strict": False}],
            "number_formats": [{"range": f"B{F0}:B{SZ}", "format": DATE_FMT}, {"range": f"F{F0}:H{SZ}", "format": MONEY}], "text_styles": [note("B3", 10), dict(head("B5:N5"), wrap=True), {"range": f"B{F0}:C{SZ}", "align": "center"}, bold(f"D{F0}:D{SZ}", 10), {"range": f"E{F0}:I{SZ}", "align": "center"}, bold(f"J{F0}:J{SZ}", 12, AMB, "center"), {"range": f"K{F0}:M{SZ}", "align": "center"}, bold(f"N{F0}:N{SZ}", 10, None, "center")]}


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Everything here is for "&{Y}&". Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Order rows", "Candles sold", "Sales", "Fees", "Costs", "Profit", "Profit %", "Good candles", "Spoiled", "Spoiled %"])
    S = lambda c, m: f"SUMIFS({sa(c)},{sa('W')},{m})"
    for m in range(1, 13):
        r = 5 + m
        L = lambda c: f"SUMIFS({po(c)},{po('T')},{Y}*100+{m})"
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", f"=COUNTIF({sa('W')},{m})", "0"), cell(f"D{r}", "=" + S("V", m), "0")] + [cell(f"{c}{r}", f"=ROUND({S(x, m)},2)", MN) for c, x in (("E", "K"), ("F", "L"), ("G", "M"), ("H", "N"))]
        f += [cell(f"I{r}", f'=IF(E{r}=0,"",ROUND(H{r}/E{r},3))', "0%"), cell(f"J{r}", "=" + L("U"), "#,##0"), cell(f"K{r}", f"={L('W')}-J{r}", "#,##0"), cell(f"L{r}", f'=IF(J{r}+K{r}=0,"",ROUND(K{r}/(J{r}+K{r}),3))', "0%"), cell(f"U{r}", f"=E{r}", MN), cell(f"V{r}", f"=H{r}", MN)]
    f += [cell("U5", "Sales"), cell("V5", "Profit"), cell("B18", "Year")] + [cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", fm) for c, fm in (("C", "0"), ("D", "0"), ("E", MN), ("F", MN), ("G", MN), ("H", MN), ("J", "#,##0"), ("K", "#,##0"))]
    f += [cell("I18", '=IF(E18=0,"",ROUND(H18/E18,3))', "0%"), cell("L18", '=IF(J18+K18=0,"",ROUND(K18/(J18+K18),3))', "0%")]
    put(f, 21, "BCDEF", ["Best candles", "Sold", "Profit", "Per candle", "Ready to sell"])
    for k in range(10):
        r = 22 + k
        i = lambda c: f"INDEX({ca(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({ca('AQ')})<{k + 1},0,MATCH(LARGE({ca('AQ')},{k + 1}),{ca('AQ')},0))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("AP")})', "0"), cell(f"D{r}", f'=IF($S{r}=0,"",{i("AO")})', MN), cell(f"E{r}", f'=IF($S{r}=0,"",ROUND(D{r}/C{r},2))', M2N), cell(f"F{r}", f'=IF($S{r}=0,"",{i("Y")})', "0;-0")]
    put(f, 21, "HIJK", ["Where you sell", "Sales", "Profit", "Profit %"])
    for k in range(NC):
        r = 22 + k
        q = lambda c: f"ROUND(SUMIFS({sa(c)},{sa('T')},{k + 1},{sa('X')},1),2)"
        kk = f"{SET}!S{CH0 + k}"
        f += [cell(f"H{r}", f'=TRIM({SET}!B{CH0 + k}&"")'), cell(f"I{r}", f'=IF({kk}="","",{q("K")})', MN), cell(f"J{r}", f'=IF({kk}="","",{q("N")})', MN), cell(f"K{r}", f'=IF(N(I{r})=0,"",ROUND(J{r}/I{r},3))', "0%")]
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": PLU, "grid_rows": 53, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 26, "C": 12, "D": 13, "E": 12, "F": 14, "G": 12, "H": 18, "I": 12, "J": 14, "K": 12, "L": 12, "M": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:F20", "WHAT EARNS THE MOST", "left", HON_L), sub("H20:K20", "BY SHOP", "left", AMB_L), sub("B33:F33", "SALES AND PROFIT", "left", PLU_L), sub("H33:L33", "CANDLES POURED", "left", HON_L)], "formulas": f,
            "conditional_formats": [cf("H6:H18", "N($H6)<0", WARN), cf("D22:F31", "N(D22)<0", WARN)], "fills": [{"range": "B5:L5", "color": PLU}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": HON}, {"range": "B21:F21", "color": AMB}, {"range": "B22:F31", "color": CALC}, {"range": "H21:K21", "color": AMB}, {"range": "H22:K27", "color": CALC}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:F31", "color": BORDER}, {"range": "H21:K27", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("B21:F21"), head("H21:K21"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), bold("B22:B31", 10), {"range": "C22:F31", "align": "center"}, bold("H22:H27", 10), {"range": "I22:K27", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B34", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 14, "height": 7.6, "colors": [HON, AMB]}, {"type": "bar", "anchor": "H34", "data": f"{MO_T}!J5:K17", "categories": f"{MO_T}!B6:B17", "width": 12.5, "height": 7.6, "colors": [PLU, HON]}]}


def dash_tab(data):
    ks = [kpi("B5", "SALES THIS YEAR", f"={MO}!E18", MN, AMB), kpi("D5", "PROFIT", f"={MO}!H18", MN, PLU), kpi("F5", "PROFIT %", f'=IF({MO}!I18="","-",{MO}!I18)', "0%", HON), kpi("H5", "ORDERS TO SEND", "=R5", "0", AMB),
          kpi("B9", "READY TO SELL", f"=SUM({ca('Y')})", "#,##0;-#,##0", PLU), kpi("D9", "CURING NOW", f"=SUM({ca('Z')})", "#,##0", HON), kpi("F9", "CANDLES POURED", f"={MO}!J18+{MO}!K18", "#,##0", AMB), kpi("H9", "SUPPLIES TO BUY", "=R6", "0", PLU)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&TEXT({V["TODAY"]},"mmmm d, yyyy")'), cell("R4", f'=COUNTIF({ca("X")},"Losing money")', "0"), cell("R5", f"=COUNT({sa('Y')})", "0"), cell("R6", f'=COUNTIF({su("M")},"Reorder")+COUNTIF({su("M")},"Out")', "0"), cell("R7", f'=SUMPRODUCT(({ca("AB")}<>"")*1)', "0"),
         cell("B13", f'=IF(R7=0,"Add your first candle on Candles.",IF(R4>0,{pl("R4", "candle is", "candles are")}&" losing money. See Candles.",IF(R5>0,{pl("R5", "order", "orders")}&" to send. See the list below.",IF(R6>0,{pl("R6", "supply is", "supplies are")}&" running low. See Supplies.","All sent and stocked. Nice work!"))))')]
    put(f, 16, "BCDE", ["Candle", "Order", "How many", "Ordered"])
    put(f, 16, "GHI", ["Supply", "Left", "Status"])
    put(f, 28, "BCDE", ["Candle", "How many", "Poured", "Ready on"])
    put(f, 28, "GHI", ["Candle", "Sold", "Profit"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({sa(c)},$S{r})"
        j = lambda c: f"INDEX({su(c)},$T{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({sa('Y')})<{k + 1},0,MOD(SMALL({sa('Y')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("D")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("E")})', "0"), cell(f"E{r}", f'=IF($S{r}=0,"",IF({okd(i("B"))},INT({i("B")}),"No date"))', "mmm d"),
              cell(f"T{r}", f"=IF(COUNT({su('T')})<{k + 1},0,MOD(SMALL({su('T')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{j("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{j("K")})', "#,##0.0;-#,##0.0"), cell(f"I{r}", f'=IF($T{r}=0,"",{j("M")})')]
    for k in range(7):
        r = 29 + k
        i = lambda c: f"INDEX({po(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({po('X')})<{k + 1},0,MOD(SMALL({po('X')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("U")})', "0"), cell(f"D{r}", f'=IF($S{r}=0,"",INT({i("B")}))', "mmm d"), cell(f"E{r}", f'=IF($S{r}=0,"",{i("G")})', "mmm d")]
        f += [cell(f"{a}{r}", f"={MO}!{b}{22 + k}", fm) for a, b, fm in (("G", "B", None), ("H", "C", "0"), ("I", "D", MN))]
    f = [{a: b for a, b in x.items() if b is not None} for x in f]
    y, s = 37, "I17:I25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": PLU, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 17, "D": 14, "E": 22, "F": 14, "G": 30, "H": 14, "I": 16, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY CANDLE SHOP"), sub("B15:E15", "ORDERS TO SEND"), sub("G15:I15", "SUPPLIES, LOWEST FIRST", "left", HON_L), sub("B27:E27", "CURING NOW", "left", HON_L), sub("G27:I27", "WHAT EARNS THE MOST", "left", AMB_L), sub(f"B{y}:E{y}", "SALES AND PROFIT", "left", AMB_L), sub(f"G{y}:I{y}", "CANDLES POURED", "left", PLU_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$7=0,$R$4>0)", WARN), cf("B13:I13", "$R$5+$R$6>0", HON_L), cf("B13:I13", '$B$13<>""', GOOD), eq(s, "Good", GOOD), eq(s, "Reorder", HON), cf(s, '$I17<>""', WARN)],
            "fills": [{"range": "B16:E16", "color": PLU}, {"range": "G16:I16", "color": AMB}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}, {"range": "B28:E28", "color": AMB}, {"range": "G28:I28", "color": PLU}, {"range": "B29:E35", "color": CALC}, {"range": "G29:I35", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("B16:E25", "G16:I25", "B28:E35", "G28:I35")],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), head("B28:E28"), head("G28:I28"), bold("B17:B25", 10), {"range": "C17:E25", "align": "center"}, bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center"), bold("B29:B35", 10), {"range": "C29:E35", "align": "center"}, bold("G29:G35", 10), {"range": "H29:I35", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 15.5, "height": 7.6, "colors": [HON, AMB]}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{MO_T}!J5:K17", "categories": f"{MO_T}!B6:B17", "width": 11.8, "height": 7.6, "colors": [PLU, HON]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, su_tab, ca_tab, ba_tab, wh_tab, po_tab, sa_tab, mo_tab)]
    return {"filename": "Candle Pricing & Profit", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": AMB, "section_colors": [PLU, HON_L, AMB_L], "chart_palette": [PLU, HON, AMB]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
