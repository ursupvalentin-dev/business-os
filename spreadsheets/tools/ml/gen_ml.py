"""Sheetsmith spec generator: Mileage Log (10 tabs). Rates are looked up by each trip's date."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

IND, COR, MIN, IND_L, COR_L, MIN_L, WHITE = "2F3B73", "B8432F", "CBE7DC", "E9EBF4", "FBEAE6", "EFF8F4", "FFFFFF"
C.configure(INK="262A3B", DARK=(IND, COR), MAIN=IND, SUBC=IND_L, BORDER="DDDFE8", CALC="F9FAFC")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, put, head, cf, eq, key, esc, okd, bad_date, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK, AMB = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK, "FBE7B8"
TABS = START, DASH_T, SET_T, PL_T, TR_T, CA_T, CO_T, PB_T, TX_T, MO_T = ("Start Here", "Dashboard", "Setup", "Places", "Trips", "Cars", "Car Costs", "Paid Back", "Tax Time", "Monthly")
SET, PL, TR, CA, CO, PB, TX, MO = (f"'{t}'" for t in TABS[2:])
F0, NP, NT, NC, NK, NW, NY, NR = 6, 40, 600, 5, 300, 15, 80, 10
PZ, TZ, CZ, KZ, WZ = (F0 + n - 1 for n in (NP, NT, NC, NK, NW))
Y0, R0 = 26, 16
YZ, RZ = Y0 + NY - 1, R0 + NR - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "TODAY", "YR", "TAX", "QUIET", "SOON"])}
TICK, MN, MI = "✓", "$#,##0;-$#,##0", "#,##0.0"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
TYPES, KINDS = ["Business", "Medical", "Charity", "Personal"], ["Gas", "Insurance", "Repairs", "Registration", "Lease", "Depreciation", "Other"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z, a=F0: (lambda c: f"{s}!${c}${a}:${c}${z}")
pl, tr, ca, co, pb, py, rt = rng(PL, PZ), rng(TR, TZ), rng(CA, CZ), rng(CO, KZ), rng(PB, WZ), rng(PB, YZ, Y0), rng(SET, RZ, R0)
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'
carx = lambda k: f'IF({k}="",IF({CA}!$S${F0}="",0,1),IFERROR(MATCH({esc(k)},{ca("S")},0),0))'
pos = lambda x: f"MAX(0,N({x}))"
arr = lambda l: "{" + ",".join(f'"{x.lower()}"' for x in l) + "}"
code = lambda k: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{arr(TYPES)},0),9))'
dd = lambda r, s: {"range": r, "type": "list_range", "source": s, "strict": False}
lst = lambda r, v: {"range": r, "type": "list", "values": v, "strict": False}


def default_data():
    import datetime as T
    d = lambda m, a, y=2027: (y, m, a)
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    places = [("Kinetic Labs", 14.2, "Business", "Client meeting"), ("Maple & Co", 22.8, "Business", "Project visit"), ("Harbor Studio", 9.6, "Business", "Photo shoot"), ("Office supply store", 4.1, "Business", "Supplies"), ("Post office", 2.3, "Business", "Ship orders"), ("Airport", 31.5, "Business", "Client trip"), ("Dr. Lin", 7.4, "Medical", "Check-up"), ("Food bank", 5.2, "Charity", "Volunteer shift"), ("Gym", 3.4, "Personal", None)]
    trips = []
    for name, (m, a), step, n, car, park, who in [("Kinetic Labs", (1, 6), 14, 12, None, 6, "Kinetic Labs"), ("Maple & Co", (1, 13), 14, 11, None, None, None), ("Harbor Studio", (1, 8), 21, 8, "Ford Transit", None, None), ("Office supply store", (1, 11), 28, 6, None, None, None), ("Post office", (1, 5), 14, 12, None, None, None), ("Airport", (2, 9), 61, 3, None, 24, "Maple & Co"), ("Dr. Lin", (1, 21), 49, 3, None, 4, None), ("Food bank", (1, 16), 28, 6, None, None, None), ("Gym", (1, 9), 35, 5, None, None, None)]:
        for i in range(n):
            t = T.date(2027, m, a) + T.timedelta(days=step * i)
            if t <= T.date(2027, 6, 14):
                trips.append(((t.year, t.month, t.day), car, name, None, None, None, TICK, park, who))
    trips += [(d(3, 18), "Ford Transit", "Trade show, Riverton", "Business", "Set up our booth", 86, TICK, 15, None), (d(4, 22), None, "Sunrise Cafe", "Business", "Met a new client", 6.5, TICK, None, None)]
    trips.sort(key=lambda x: x[0])
    costs = [(d(1, 3), None, "Insurance", "6 months", None, 640), (d(1, 3), "Ford Transit", "Insurance", "6 months", None, 780), (d(1, 25), None, "Registration", "Yearly fee", None, 118), (d(3, 4), None, "Repairs", "Oil change", None, 72), (d(4, 12), "Ford Transit", "Repairs", "Front tires", None, 365), (d(5, 19), None, "Repairs", "Wiper blades", None, 34)]
    gas = [((1, 9), 11.2, 3.19), ((1, 30), 10.8, 3.24), ((2, 18), 11.5, 3.29), ((3, 9), 11.1, 3.35), ((3, 28), 10.9, 3.42), ((4, 17), 11.6, 3.49), ((5, 6), 11.3, 3.55), ((5, 26), 11.0, 3.52), ((6, 11), 10.7, 3.48)]
    costs += [(d(*a), None, "Gas", "Fill-up", g, round(g * p, 2)) for a, g, p in gas] + [(d(m, 15), "Ford Transit", "Gas", "Fill-up", 16.4, round(16.4 * p, 2)) for m, p in ((1, 3.2), (3, 3.36), (5, 3.54))]
    costs.sort(key=lambda x: x[0])
    return {"name": "Rosa Bell Design", "today": d(6, 14), "year": 2027, "tax": .25, "quiet": 7, "soon": 500, "rates": pad([(d(1, 1, 2026), .725, .205, .14), (d(7, 1, 2026), .76, .235, .14), (d(1, 1), .765, .225, .14)], NR, 4), "places": pad(places, NP, 4), "trips": pad(trips, NT, 9),
            "cars": pad([("Honda CR-V", 48210, 51685, 5000, 47100), ("Ford Transit", 61340, 62130, 7500, 58200)], NC, 5), "costs": pad(costs, NK, 6), "who": pad([("Kinetic Labs", .7), ("Maple & Co", None)], NW, 2), "paid": pad([(d(2, 5), "Kinetic Labs", 77.64, "January"), (d(3, 5), "Kinetic Labs", 51.76, "February"), (d(4, 6), "Kinetic Labs", 77.64, "March"), (d(3, 12), "Maple & Co", 72.2, "Airport, Feb 9")], NY, 4)}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your name, the year and the IRS rates. The 2026 and 2027 rates are filled in.", "2. Cars: each car's odometer on January 1 and now.", "3. Places: where you drive often, with the miles one way.", "4. Trips: pick a date and a place. The miles, type and reason fill in from Places.", "5. Car Costs: gas, insurance and repairs. You need these to compare the two tax methods.", "6. Paid Back: clients or an employer who pay you for miles, and what they still owe.", "7. Tax Time: your totals for the year, and which method gives you more.", "8. Monthly: every month and quarter at a glance."]
    tips = [("Two rates in 2026", "The IRS raised the rate on July 1, 2026. Each trip uses the rate for its own date."), ("Next year", "When the IRS announces a new rate, add a row on Setup with the date it starts."), ("Going to work", "Driving from home to your regular workplace is personal, not business."), ("Paid back miles", "If someone pays you for the miles, they're left out of your tax totals."), ("Medical and charity", "These usually only help if you itemize. Ask a tax pro."), ("The example", "The trips, places and costs are made up."), ("Start fresh", "Clear the white cells on each tab, then type your own. Keep the rates on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: all good."), (AMB, "Amber: worth a look."), (WARN, "Red: something is missing or needs a check.")]
    return C.start_tab(START, "MILEAGE LOG", "Log a trip in seconds. Know what every mile is worth.", steps, tips, colors, "Thank you for your purchase! Safe travels.", IND, COR, COR_L, COR)


def set_tab(data):
    rows = [("Your name or business", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Clear this to use today's date."), ("Year to show", "year", "0", "Used on every tab with totals."), ("Your tax rate", "tax", "0%", "A rough guess is fine. Used to estimate the tax you save on business miles."), ("Remind me after (days)", "quiet", "0", "The Dashboard asks about missing trips when you haven't logged one for this long."), ("Service warning (miles)", "soon", "#,##0", "How many miles before a service you want to know.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    vals = ['=TRIM(C5&"")', f"=IF({okd('C6')},INT(C6),TODAY())", "=IF(N(C7)>=1900,INT(C7),YEAR(R5))", "=MIN(1,MAX(0,N(C8)))", "=INT(MAX(0,N(C9)))", "=MAX(0,N(C10))"]
    f += [cell(f"R{4 + i}", v, "0") for i, v in enumerate(vals)]
    put(f, R0 - 1, "BCDE", ["Starts on", "Business, per mile", "Medical, per mile", "Charity, per mile"])
    for k in range(NR):
        r = R0 + k
        put(f, r, "BCDE", data["rates"][k])
        f += [cell(f"S{r}", f'=IF({okd(f"B{r}")},INT(B{r}),"")', "0"), cell(f"T{r}", f"=IFERROR(SMALL($S${R0}:$S${RZ},{k + 1}),9999999)", "0"), cell(f"U{r}", f"=IFERROR(MATCH(T{r},$S${R0}:$S${RZ},0),0)", "0")]
        f += [cell(f"{a}{r}", f"=IF($U{r}=0,0,MAX(0,N(INDEX(${b}${R0}:${b}${RZ},$U{r}))))", "0.000") for a, b in zip("VWX", "CDE")]
    f.append(cell(f"B{RZ + 1}", "IRS rates as announced through December 2026. Check irs.gov before you file."))
    hid = list("RSTUVWX")
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": IND, "grid_rows": RZ + 3, "grid_cols": 24, "column_widths": dict({"A": 2.5, "B": 30, "C": 26, "D": 74, "E": 22, "F": 2.5}, **{c: 5 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:E2", "SETUP"), sub(f"B{R0 - 2}:E{R0 - 2}", "IRS MILEAGE RATES")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C10"), bad_date(f"B{R0}:B{RZ}"), bad_input(f"C{R0}:E{RZ}"), cf(f"C{R0}:E{RZ}", f"N(C{R0})>=2", WARN), cf(f"B{R0}:B{RZ}", f'AND($S{R0}<>"",COUNTIF($S${R0}:$S${RZ},$S{R0})>1)', WARN)], "fills": [{"range": "B4:D4", "color": MIN}, {"range": f"B{R0 - 1}:E{R0 - 1}", "color": COR}], "borders": [{"range": "B4:D10", "color": BORDER}, {"range": f"B{R0 - 1}:E{RZ}", "color": BORDER}], "number_formats": fm + [{"range": f"B{R0}:B{RZ}", "format": DATE_FMT}, {"range": f"C{R0}:E{RZ}", "format": "$0.000"}],
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B10", 10), bold("C5:C10", 11, COR, "center"), note("D5:D10", 9), head(f"B{R0 - 1}:E{R0 - 1}"), bold(f"B{R0}:B{RZ}", 10, None, "center"), {"range": f"C{R0}:E{RZ}", "align": "center"}, note(f"B{RZ + 1}", 9)]}


def pl_tab(data):
    f = [cell("B3", "Save the places you drive to often. On Trips, pick the place and the rest fills in.")]
    put(f, 5, "BCDEFG", ["Place", "Miles, one way", "Type", "Why you go", "Trips this year", "Miles this year"])
    for k in range(NP):
        r = F0 + k
        put(f, r, "BCDE", data["places"][k])
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"T{r}", f"={code(key(f'D{r}'))}", "0"), cell(f"F{r}", f'=IF(S{r}="","",COUNTIFS({tr("S")},{k + 1},{tr("AA")},1))', "0"), cell(f"G{r}", f'=IF(S{r}="","",ROUND(SUMIFS({tr("V")},{tr("S")},{k + 1},{tr("AA")},1),1))', MI), cell(f"U{r}", f'=IF(N(F{r})>0,G{r}+{NP - k}/1000000,"")', "0.000000")]
    return {"name": PL_T, "columns": [], "hide_gridlines": True, "tab_color": COR, "grid_rows": PZ + 1, "grid_cols": 21, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 32, "C": 16, "D": 16, "E": 34, "F": 16, "G": 16, "H": 2.5, "S": 3, "T": 3, "U": 3}, "hidden_columns": ["S", "T", "U"], "section_bars": [title("B2:G2", "PLACES")], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:B{PZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${PZ}=$S{F0})*1)>1)', WARN), bad_input(f"C{F0}:C{PZ}"), cf(f"D{F0}:D{PZ}", f"$T{F0}=9", WARN)], "fills": [{"range": "B5:E5", "color": IND}, {"range": "F5:G5", "color": COR}, {"range": f"F{F0}:G{PZ}", "color": CALC}], "borders": [{"range": f"B5:G{PZ}", "color": BORDER}], "validations": [lst(f"D{F0}:D{PZ}", TYPES)], "number_formats": [{"range": f"C{F0}:C{PZ}", "format": MI}], "text_styles": [note("B3", 10), head("B5:G5"), bold(f"B{F0}:B{PZ}", 10), {"range": f"C{F0}:D{PZ}", "align": "center"}, {"range": f"F{F0}:G{PZ}", "align": "center"}]}


def tr_tab(data):
    f = [cell("B3", "Saved place? Just the date, the place and Round trip. Somewhere new? Type the type, the reason and the miles too.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Date", "Car", "Where to", "Type", "Why", "Miles, one way", "Round trip", "Parking and tolls", "Who pays you back", "Total miles", "Rate", "Worth", "Check"])
    sr = lambda c: f"{SET}!${c}${R0}:${c}${RZ}"
    for k in range(NT):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data["trips"][k])
        P = lambda c: f"INDEX({pl(c)},S{r})"
        kj = key(f"J{r}")
        ok = f"AND({okd(f'B{r}')},T{r}>0,U{r}>0,U{r}<9)"
        f += [cell(f"S{r}", f"={find(key(f'D{r}'), pl('S'))}", "0"), cell(f"T{r}", f"={carx(key(f'C{r}'))}", "0"), cell(f"U{r}", f'=IF({key(f"E{r}")}="",IF(S{r}=0,0,{P("T")}),{code(key(f"E{r}"))})', "0"),
              cell(f"V{r}", f"=IF({ok},ROUND(IF(N(G{r})>0,G{r},IF(S{r}=0,0,{pos(P('C'))}))*IF({tick(f'H{r}')},2,1),1),0)", "0.0"), cell(f"W{r}", f"=IF(V{r}>0,YEAR(B{r})*100+MONTH(B{r}),0)", "0"), cell(f"X{r}", f'=IF({kj}="",0,IFERROR(MATCH({esc(kj)},{pb("S")},0),-1))', "0"),
              cell(f"AB{r}", f"=IF(OR(V{r}=0,U{r}=4),0,IFERROR(INDEX({SET}!$V${R0}:$X${RZ},MATCH(INT(B{r}),{sr('T')},1),U{r}),0))", "0.000"), cell(f"AA{r}", f"=IF(INT(W{r}/100)={V['YR']},1,0)", "0"),
              cell(f"K{r}", f'=IF(V{r}=0,"",V{r})', MI), cell(f"L{r}", f'=IF(V{r}=0,"",IF(X{r}>0,IF(ISNUMBER(INDEX({pb("C")},X{r})),MAX(0,INDEX({pb("C")},X{r})),AB{r}),IF(U{r}=4,"",AB{r})))', "$0.000"),
              cell(f"M{r}", f'=IF(L{r}="","",ROUND(ROUND(V{r}*L{r},2)+{pos(f"I{r}")},2))', MONEY), cell(f"Y{r}", f"=IF(AND(X{r}=0,N(L{r})>0),ROUND(V{r}*L{r},2),0)", "0.00"), cell(f"Z{r}", f"=IF(AND(X{r}=0,V{r}>0,U{r}<4),{pos(f'I{r}')},0)", "0.00"), cell(f"AC{r}", f'=IF(V{r}>0,INT(B{r})*1000+{k + 1},"")', "0"),
              cell(f"N{r}", f'=IF(AND(B{r}="",{key(f"D{r}")}="",N(G{r})=0),"",IF(NOT({okd(f"B{r}")}),"Add a date",IF(T{r}=0,"Check the car",IF(U{r}=0,"Add the type",IF(U{r}=9,"Check the type",IF(V{r}=0,"Add the miles",IF(X{r}<0,"Check who pays",IF(AND(U{r}<4,X{r}=0,AB{r}=0),"Add a rate",IF(AND(U{r}=1,{key(f"F{r}")}="",IF(S{r}=0,TRUE,{key(P("E"))}="")),"Add the reason","Good")))))))))')]
    n = f"N{F0}:N{TZ}"
    hid = ["S", "T", "U", "V", "W", "X", "Y", "Z", "AA", "AB", "AC"]
    return {"name": TR_T, "columns": [], "hide_gridlines": True, "tab_color": IND, "grid_rows": TZ + 1, "grid_cols": 29, "freeze": f"A{F0}", "row_heights": {"5": 30}, "column_widths": dict({"A": 2.5, "B": 15, "C": 16, "D": 27, "E": 12, "F": 27, "G": 11, "H": 10, "I": 12, "J": 18, "K": 11, "L": 10, "M": 12, "N": 17, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:N2", "TRIPS")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{TZ}"), bad_input(f"G{F0}:G{TZ}"), bad_input(f"I{F0}:I{TZ}"), eq(n, "Good", GOOD), eq(n, "Add the reason", AMB), cf(n, f'$N{F0}<>""', WARN)], "fills": [{"range": "B5:J5", "color": IND}, {"range": "K5:N5", "color": COR}, {"range": f"K{F0}:N{TZ}", "color": CALC}], "borders": [{"range": f"B5:N{TZ}", "color": BORDER}],
            "validations": [dd(f"C{F0}:C{TZ}", f"{CA}!$B${F0}:$B${CZ}"), dd(f"D{F0}:D{TZ}", f"{PL}!$B${F0}:$B${PZ}"), lst(f"E{F0}:E{TZ}", TYPES), lst(f"H{F0}:H{TZ}", [TICK]), dd(f"J{F0}:J{TZ}", f"{PB}!$B${F0}:$B${WZ}")], "number_formats": [{"range": f"B{F0}:B{TZ}", "format": DATE_FMT}, {"range": f"G{F0}:G{TZ}", "format": MI}, {"range": f"I{F0}:I{TZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:N5"), {"range": f"B{F0}:C{TZ}", "align": "center"}, bold(f"D{F0}:D{TZ}", 10), {"range": f"E{F0}:E{TZ}", "align": "center"}, {"range": f"G{F0}:G{TZ}", "align": "center"}, bold(f"H{F0}:H{TZ}", 12, COR, "center"), {"range": f"I{F0}:L{TZ}", "align": "center"}, bold(f"M{F0}:N{TZ}", 10, None, "center")]}


def ca_tab(data):
    f = [cell("B3", "The IRS asks for your odometer at the start and end of the year. Update Odometer now each month.")]
    put(f, 5, "BCDEFGHIJKLMN", ["Car", "Odometer on Jan 1", "Odometer now", "Service every (miles)", "Last service at", "Miles this year", "Miles logged", "Business miles", "Business use", "Costs this year", "Cost per mile", "Next service", "Check"])
    for k in range(NC):
        r = F0 + k
        put(f, r, "BCDEF", data["cars"][k])
        q = lambda *z: f"SUMIFS({tr('V')},{tr('T')},{k + 1},{tr('AA')},1" + "".join(f",{tr(c)},{v}" for c, v in z) + ")"
        left = f"(F{r}+E{r}-D{r})"
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"G{r}", f'=IF(OR(S{r}="",NOT(ISNUMBER(C{r})),NOT(ISNUMBER(D{r}))),"",IF(D{r}<C{r},"",ROUND(D{r}-C{r},1)))', MI), cell(f"H{r}", f'=IF(S{r}="","",ROUND({q()},1))', MI), cell(f"I{r}", f'=IF(S{r}="","",ROUND({q(("U", 1))},1))', MI), cell(f"J{r}", f'=IF(N(G{r})<=0,"",ROUND(MIN(1,I{r}/G{r}),3))', "0%"),
              cell(f"K{r}", f'=IF(S{r}="","",ROUND(SUMIFS({co("G")},{co("S")},{k + 1},{co("U")},1),2))', MONEY), cell(f"L{r}", f'=IF(N(G{r})<=0,"",ROUND(K{r}/G{r},3))', "$0.00"), cell(f"T{r}", f'=IF(OR(S{r}="",N(D{r})<=0,N(E{r})<=0,NOT(ISNUMBER(F{r}))),"",ROUND({left},0))', "0"),
              cell(f"M{r}", f'=IF(T{r}="","",IF(T{r}<0,"Late by "&TEXT(-T{r},"#,##0")&" miles",IF(T{r}=0,"Due now","In "&TEXT(T{r},"#,##0")&" miles")))'), cell(f"N{r}", f'=IF(S{r}="","",IF(OR(NOT(ISNUMBER(C{r})),NOT(ISNUMBER(D{r}))),"Add the odometer",IF(D{r}<C{r},"Check the odometer",IF(H{r}>G{r},"Too many logged","Good"))))')]
    f += [cell("B13", "Too many logged? You've logged more miles than the car drove. Update Odometer now, or look for a trip you typed twice."), cell("B14", "Fewer miles logged than driven is fine. The rest counts as personal driving."), cell("U5", "Business"), cell("V5", "Everything else")]
    f += [cell(f"U{F0 + k}", f"=N(I{F0 + k})", "0") for k in range(NC)] + [cell(f"V{F0 + k}", f"=MAX(0,N(G{F0 + k})-N(I{F0 + k}))", "0") for k in range(NC)]
    hid = list("STUV")
    m, n = f"M{F0}:M{CZ}", f"N{F0}:N{CZ}"
    return {"name": CA_T, "columns": [], "hide_gridlines": True, "tab_color": COR, "grid_rows": 34, "grid_cols": 22, "row_heights": {"5": 30}, "column_widths": dict({"A": 2.5, "B": 22, "C": 14, "D": 14, "E": 14, "F": 14, "G": 13, "H": 13, "I": 13, "J": 12, "K": 14, "L": 12, "M": 20, "N": 21, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:N2", "CARS"), sub("B16:H16", "BUSINESS MILES AND EVERYTHING ELSE")], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:B{CZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${CZ}=$S{F0})*1)>1)', WARN), bad_input(f"C{F0}:F{CZ}"), cf(m, f'AND($T{F0}<>"",N($T{F0})<=0)', WARN), cf(m, f'AND($T{F0}<>"",N($T{F0})<=N($T$11))', AMB), eq(n, "Good", GOOD), eq(n, "Add the odometer", AMB), cf(n, f'$N{F0}<>""', WARN)],
            "fills": [{"range": "B5:F5", "color": IND}, {"range": "G5:N5", "color": COR}, {"range": f"G{F0}:N{CZ}", "color": CALC}], "borders": [{"range": f"B5:N{CZ}", "color": BORDER}], "number_formats": [{"range": f"C{F0}:F{CZ}", "format": "#,##0"}], "text_styles": [note("B3", 10), head("B5:N5"), bold(f"B{F0}:B{CZ}", 10), {"range": f"C{F0}:L{CZ}", "align": "center"}, bold(f"M{F0}:N{CZ}", 10, None, "center"), note("B13:B14", 9)],
            "charts": [{"type": "bar", "anchor": "B17", "data": f"{CA_T}!U5:V{CZ}", "plot_hidden": True, "categories": f"{CA_T}!B{F0}:B{CZ}", "width": 18.8, "height": 7.6, "colors": [IND, MIN]}]}


def ca_fix(t):
    t["formulas"].append(cell("T11", f"={V['SOON']}", "0"))
    return t


def co_tab(data):
    f = [cell("B3", "Gas, insurance, repairs and fees. Parking and tolls go on Trips instead.")]
    put(f, 5, "BCDEFGHI", ["Date", "Car", "Type", "What", "Gallons", "Amount", "Price per gallon", "Check"])
    for k in range(NK):
        r = F0 + k
        put(f, r, "BCDEFG", data["costs"][k])
        f += [cell(f"S{r}", f"=IF(N(G{r})=0,0,{carx(key(f'C{r}'))})", "0"), cell(f"T{r}", f"=IF(AND(S{r}>0,{okd(f'B{r}')}),YEAR(B{r})*100+MONTH(B{r}),0)", "0"), cell(f"U{r}", f"=IF(INT(T{r}/100)={V['YR']},1,0)", "0"), cell(f"H{r}", f'=IF(OR(T{r}=0,N(F{r})<=0),"",ROUND(G{r}/F{r},3))', "$0.000"),
              cell(f"I{r}", f'=IF(AND(B{r}="",{key(f"C{r}")}="",{key(f"D{r}")}="",N(G{r})=0),"",IF(NOT({okd(f"B{r}")}),"Add a date",IF(N(G{r})=0,"Add the amount",IF(S{r}=0,"Check the car","Good"))))')]
    return {"name": CO_T, "columns": [], "hide_gridlines": True, "tab_color": IND, "grid_rows": KZ + 1, "grid_cols": 21, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 15, "C": 19, "D": 16, "E": 30, "F": 12, "G": 14, "H": 17, "I": 18, "J": 2.5, "S": 3, "T": 3, "U": 3}, "hidden_columns": ["S", "T", "U"], "section_bars": [title("B2:I2", "CAR COSTS")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{KZ}"), bad_input(f"F{F0}:F{KZ}"), eq(f"I{F0}:I{KZ}", "Good", GOOD), cf(f"I{F0}:I{KZ}", f'$I{F0}<>""', WARN)], "fills": [{"range": "B5:G5", "color": IND}, {"range": "H5:I5", "color": COR}, {"range": f"H{F0}:I{KZ}", "color": CALC}], "borders": [{"range": f"B5:I{KZ}", "color": BORDER}],
            "validations": [dd(f"C{F0}:C{KZ}", f"{CA}!$B${F0}:$B${CZ}"), lst(f"D{F0}:D{KZ}", KINDS)], "number_formats": [{"range": f"B{F0}:B{KZ}", "format": DATE_FMT}, {"range": f"F{F0}:F{KZ}", "format": MI}, {"range": f"G{F0}:G{KZ}", "format": "$#,##0.00;-$#,##0.00"}], "text_styles": [note("B3", 10), head("B5:I5"), {"range": f"B{F0}:D{KZ}", "align": "center"}, {"range": f"F{F0}:F{KZ}", "align": "center"}, bold(f"G{F0}:G{KZ}", 10, None, "center"), {"range": f"H{F0}:H{KZ}", "align": "center"}, bold(f"I{F0}:I{KZ}", 10, None, "center")]}


def pb_tab(data):
    f = [cell("B3", "Does a client or your employer pay for your miles? Add them here, then pick their name on Trips. All years count here.")]
    put(f, 5, "BCDEFGHI", ["Who pays you", "They pay per mile", "Trips", "Miles", "They owe in all", "Paid so far", "Still owed", "Status"])
    for k in range(NW):
        r = F0 + k
        put(f, r, "BC", data["who"][k])
        w = lambda x: f'=IF(S{r}="","",{x})'
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"D{r}", w(f'COUNTIFS({tr("X")},{k + 1},{tr("V")},">0")'), "0"), cell(f"E{r}", w(f'ROUND(SUMIFS({tr("V")},{tr("X")},{k + 1}),1)'), MI), cell(f"F{r}", w(f'ROUND(SUMIFS({tr("M")},{tr("X")},{k + 1}),2)'), MONEY), cell(f"G{r}", w(f'ROUND(SUMIFS({py("D")},{py("S")},{k + 1}),2)'), MONEY), cell(f"H{r}", w(f"ROUND(F{r}-G{r},2)"), "$#,##0.00;-$#,##0.00"),
              cell(f"I{r}", w(f'IF(H{r}>0,"Ask for "&TEXT(H{r},"$#,##0.00"),IF(H{r}<0,"Paid extra",IF(D{r}=0,"No trips yet","Paid up")))')), cell(f"T{r}", f'=IF(N(H{r})>0,ROUND(H{r}*100,0)*100+{NW - k},"")', "0")]
    f += [cell(f"B{WZ + 1}", "Leave They pay per mile blank to use the IRS rate."), cell("B22", "Everyone"), cell("D22", f"=SUM(D{F0}:D{WZ})", "0"), cell("E22", f"=SUM(E{F0}:E{WZ})", MI)] + [cell(f"{c}22", f"=ROUND(SUM({c}{F0}:{c}{WZ}),2)", "$#,##0.00;-$#,##0.00") for c in "FGH"]
    put(f, Y0 - 1, "BCDEF", ["Date", "Who paid", "Amount", "What for", "Check"])
    for k in range(NY):
        r = Y0 + k
        put(f, r, "BCDE", data["paid"][k])
        f += [cell(f"S{r}", f"={find(key(f'C{r}'), f'$S${F0}:$S${WZ}')}", "0"), cell(f"F{r}", f'=IF(AND({key(f"C{r}")}="",N(D{r})=0),"",IF(S{r}=0,"Check the name",IF(N(D{r})=0,"Add the amount","Good")))')]
    s = f"I{F0}:I{WZ}"
    return {"name": PB_T, "columns": [], "hide_gridlines": True, "tab_color": COR, "grid_rows": YZ + 1, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 28, "C": 22, "D": 14, "E": 26, "F": 20, "G": 16, "H": 16, "I": 22, "J": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:I2", "PAID BACK"), sub(f"B{Y0 - 2}:F{Y0 - 2}", "MONEY YOU GOT FOR MILES")], "formulas": f,
            "conditional_formats": [bad_input(f"C{F0}:C{WZ}"), cf(f"B{F0}:B{WZ}", f'AND($S{F0}<>"",SUMPRODUCT(($S${F0}:$S${WZ}=$S{F0})*1)>1)', WARN), cf(s, f'LEFT($I{F0},3)="Ask"', AMB), eq(s, "Paid up", GOOD), eq(s, "Paid extra", WARN), bad_date(f"B{Y0}:B{YZ}"), eq(f"F{Y0}:F{YZ}", "Good", GOOD), cf(f"F{Y0}:F{YZ}", f'$F{Y0}<>""', WARN)],
            "fills": [{"range": "B5:C5", "color": IND}, {"range": "D5:I5", "color": COR}, {"range": f"D{F0}:I{WZ}", "color": CALC}, {"range": "B22:I22", "color": MIN}, {"range": f"B{Y0 - 1}:E{Y0 - 1}", "color": IND}, {"range": f"F{Y0 - 1}", "color": COR}, {"range": f"F{Y0}:F{YZ}", "color": CALC}], "borders": [{"range": f"B5:I{WZ}", "color": BORDER}, {"range": "B22:I22", "color": BORDER}, {"range": f"B{Y0 - 1}:F{YZ}", "color": BORDER}],
            "validations": [dd(f"C{Y0}:C{YZ}", f"{PB}!$B${F0}:$B${WZ}")], "number_formats": [{"range": f"C{F0}:C{WZ}", "format": "$0.000"}, {"range": f"B{Y0}:B{YZ}", "format": DATE_FMT}, {"range": f"D{Y0}:D{YZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:I5"), bold(f"B{F0}:B{WZ}", 10), {"range": f"C{F0}:G{WZ}", "align": "center"}, bold(f"H{F0}:I{WZ}", 10, None, "center"), note(f"B{WZ + 1}", 9), bold("B22", 10), bold("C22:I22", 10, None, "center"), head(f"B{Y0 - 1}:F{Y0 - 1}"), {"range": f"B{Y0}:B{YZ}", "align": "center"}, bold(f"C{Y0}:C{YZ}", 10), bold(f"D{Y0}:D{YZ}", 10, None, "center"), bold(f"F{Y0}:F{YZ}", 10, None, "center")]}


def tx_tab(data):
    f = [cell("B3", f'="Totals for "&{V["YR"]}&". Miles someone paid you for are left out."')]
    put(f, 5, "BCDEFGHI", ["Car", "Business miles", "Mileage rate way", "All car costs", "Business use", "Real cost way", "Better for you", "By how much"])
    for k in range(NC):
        r = F0 + k
        q = lambda c: f"ROUND(SUMIFS({tr(c)},{tr('T')},{k + 1},{tr('U')},1,{tr('X')},0,{tr('AA')},1),{1 if c == 'V' else 2})"
        c = lambda x: f"{CA}!{x}{r}"
        w = lambda x: f'=IF({c("S")}="","",{x})'
        f += [cell(f"B{r}", w(c("B"))), cell(f"C{r}", w(q("V")), MI), cell(f"D{r}", w(q("Y")), MONEY), cell(f"E{r}", w(c("K")), MONEY), cell(f"F{r}", f'=IF(N({c("G")})<=0,"",ROUND(MIN(1,C{r}/{c("G")}),3))', "0%"), cell(f"G{r}", f'=IF(F{r}="","",ROUND(E{r}*F{r},2))', MONEY),
              cell(f"H{r}", w(f'IF(F{r}="","Add the odometer",IF(E{r}<=0,"Add your car costs",IF(D{r}=G{r},"Same",IF(D{r}>G{r},"Mileage rate","Real costs"))))')), cell(f"I{r}", f'=IF(OR(G{r}="",N(E{r})<=0),"",ROUND(ABS(D{r}-G{r}),2))', MONEY)]
    f += [cell("B11", "All cars")] + [cell(f"{c}11", f"=ROUND(SUM({c}{F0}:{c}{CZ}),2)", MI if c == "C" else MONEY) for c in "CDEG"]
    put(f, 15, "BCDEF", ["Kind of driving", "Miles", "Miles are worth", "Parking and tolls", "Total"])
    for k, n in enumerate(TYPES[:3]):
        r = 16 + k
        q = lambda c: f"ROUND(SUMIFS({tr(c)},{tr('U')},{k + 1},{tr('X')},0,{tr('AA')},1),{1 if c == 'V' else 2})"
        f += [cell(f"B{r}", n), cell(f"C{r}", "=" + q("V"), MI), cell(f"D{r}", "=" + q("Y"), MONEY), cell(f"E{r}", "=" + q("Z"), MONEY), cell(f"F{r}", f"=ROUND(D{r}+E{r},2)", MONEY)]
    f += [cell("B19", "All three")] + [cell(f"{c}19", f"=ROUND(SUM({c}16:{c}18),2)", MI if c == "C" else MONEY) for c in "CDEF"]
    f += [cell("B20", "Paid back, not counted"), cell("C20", f'=ROUND(SUMIFS({tr("V")},{tr("X")},"<>0",{tr("AA")},1),1)', MI), cell("B21", "Personal"), cell("C21", f"=ROUND(SUMIFS({tr('V')},{tr('U')},4,{tr('X')},0,{tr('AA')},1),1)", MI)]
    f += [cell("H15", "Tax you could save"), cell("H16", f"=ROUND(F16*{V['TAX']},0)", MN), cell("H17", f'="Business total times your "&TEXT({V["TAX"]},"0%")&" tax rate."'), cell("H18", "A rough estimate, not tax advice.")]
    put(f, 25, "BCD", ["What a good log needs", None, "Yours"])
    N = lambda t: f'COUNTIF({tr("N")},"{t}")'
    it = lambda n, one, many: f'=IF({n}=0,"Ready",{n}&IF({n}=1," {one}"," {many}"))'
    need = [("A date for every trip", N("Add a date"), "trip has no date", "trips have no date"), ("The miles for every trip", N("Add the miles"), "trip has no miles", "trips have no miles"), ("A reason for business trips", N("Add the reason"), "trip has no reason", "trips have no reason"), ("A car and a type", f'({N("Check the car")}+{N("Add the type")}+{N("Check the type")})', "trip needs a look", "trips need a look"), ("Odometer on Jan 1 and now", f'({COUNT("Add the odometer")}+{COUNT("Check the odometer")}+{COUNT("Too many logged")})', "car needs a look", "cars need a look")]
    for k, (n, x, a, b) in enumerate(need):
        r = 26 + k
        f += [cell(f"S{r}", "=" + x, "0"), cell(f"B{r}", n), cell(f"D{r}", it(f"S{r}", a, b))]
    tips = ["Mileage rate way: the IRS rate covers gas, insurance, repairs and wear. You can't add those on top.", "Real cost way: your real car costs, times the share you drove for business.", "Parking and tolls for business count with both.", "The method you use in a car's first year can limit your choice later. Ask a tax pro before you switch."]
    f += [cell(f"B{33 + k}", t) for k, t in enumerate(tips)]
    s = f"H{F0}:H{CZ}"
    return {"name": TX_T, "columns": [], "hide_gridlines": True, "tab_color": IND, "grid_rows": 38, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 28, "C": 17, "D": 26, "E": 18, "F": 16, "G": 16, "H": 30, "I": 16, "J": 2.5, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:I2", "TAX TIME"), sub("B13:F13", "WHAT YOUR MILES ARE WORTH"), sub("B23:D23", "IS YOUR LOG READY?", "left", COR_L), sub("B32:I32", "GOOD TO KNOW", "left", MIN)], "formulas": f,
            "conditional_formats": [eq(s, "Mileage rate", GOOD), eq(s, "Real costs", GOOD), eq(s, "Same", GOOD), cf(s, f'$H{F0}<>""', AMB), cf("D26:D30", '$D26="Ready"', GOOD), cf("D26:D30", '$D26<>""', WARN)], "fills": [{"range": "B5:I5", "color": IND}, {"range": f"B{F0}:I{CZ}", "color": CALC}, {"range": "B11:I11", "color": MIN}, {"range": "B15:F15", "color": COR}, {"range": "B16:F18", "color": CALC}, {"range": "B19:F19", "color": MIN}, {"range": "H15", "color": COR}, {"range": "H16", "color": MIN}, {"range": "B25:D25", "color": IND}],
            "borders": [{"range": "B5:I11", "color": BORDER}, {"range": "B15:F21", "color": BORDER}, {"range": "B25:D30", "color": BORDER, "inner_vertical": False}], "text_styles": [note("B3", 10), head("B5:I5"), bold(f"B{F0}:B11", 10), {"range": f"C{F0}:G{CZ}", "align": "center"}, bold(f"H{F0}:I{CZ}", 10, None, "center"), bold("C11:I11", 10, None, "center"), head("B15:F15"), bold("B16:B21", 10), {"range": "C16:E18", "align": "center"}, bold("F16:F18", 10, None, "center"), bold("C19:F19", 10, None, "center"), {"range": "C20:C21", "align": "center"}, head("H15"), bold("H16", 18, None, "center"), note("H17:H18", 9), bold("B25", 9, WHITE, "left"), head("D25"), {"range": "B26:B30", "size": 10}, bold("D26:D30", 10, None, "center"), {"range": "B33:B36", "size": 10}]}


def COUNT(t):
    return f'COUNTIF({ca("N")},"{t}")'


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Everything here is for "&{Y}&". Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Trips", "Business miles", "Medical miles", "Charity miles", "Personal miles", "All miles", "For your taxes", "To be paid back", "Car costs", "Gas, per gallon"])
    for m in range(1, 13):
        r, c = 5 + m, f"{Y}*100+{m}"
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", f"=COUNTIFS({tr('W')},{c})", "0")] + [cell(f"{a}{r}", f"=ROUND(SUMIFS({tr('V')},{tr('W')},{c},{tr('U')},{i + 1}),1)", MI) for i, a in enumerate("DEFG")] + [cell(f"H{r}", f"=ROUND(SUM(D{r}:G{r}),1)", MI)]
        f += [cell(f"I{r}", f"=ROUND(SUMIFS({tr('Y')},{tr('W')},{c})+SUMIFS({tr('Z')},{tr('W')},{c}),2)", MONEY), cell(f"J{r}", f'=ROUND(SUMIFS({tr("M")},{tr("W")},{c},{tr("X")},">0"),2)', MONEY), cell(f"K{r}", f"=ROUND(SUMIFS({co('G')},{co('T')},{c}),2)", "$#,##0.00;-$#,##0.00"), cell(f"S{r}", f'=ROUND(SUMIFS({co("F")},{co("T")},{c},{co("H")},">0"),3)', "0"), cell(f"T{r}", f'=ROUND(SUMIFS({co("G")},{co("T")},{c},{co("H")},">0"),2)', "0"), cell(f"L{r}", f'=IF(S{r}<=0,"",ROUND(T{r}/S{r},3))', "$0.00")]
    f += [cell("B18", "Year")] + [cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", "0" if c == "C" else MI if c in "DEFGH" else "$#,##0.00;-$#,##0.00") for c in "CDEFGHIJKST"] + [cell("L18", '=IF(S18<=0,"",ROUND(T18/S18,3))', "$0.00")]
    put(f, 21, "BCDEF", ["Quarter", "Trips", "Business miles", "For your taxes", "Car costs"])
    for q in range(4):
        r, a = 22 + q, 6 + 3 * q
        f += [cell(f"B{r}", ["Jan to Mar", "Apr to Jun", "Jul to Sep", "Oct to Dec"][q])] + [cell(f"{x}{r}", f"=ROUND(SUM({y}{a}:{y}{a + 2}),2)", fm) for x, y, fm in (("C", "C", "0"), ("D", "D", MI), ("E", "I", MONEY), ("F", "K", "$#,##0.00;-$#,##0.00"))]
    put(f, 21, "HIJK", ["Places you drive to most", None, "Trips", "Miles"])
    for k in range(7):
        r = 22 + k
        i = lambda c: f"INDEX({pl(c)},$U{r})"
        f += [cell(f"U{r}", f"=IF(COUNT({pl('U')})<{k + 1},0,MATCH(LARGE({pl('U')},{k + 1}),{pl('U')},0))", "0"), cell(f"H{r}", f'=IF($U{r}=0,"",{i("B")})'), cell(f"J{r}", f'=IF($U{r}=0,"",{i("F")})', "0"), cell(f"K{r}", f'=IF($U{r}=0,"",{i("G")})', MI)]
    hid = ["S", "T", "U"]
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": COR, "grid_rows": 48, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 18, "C": 10, "D": 15, "E": 15, "F": 15, "G": 15, "H": 15, "I": 16, "J": 16, "K": 15, "L": 15, "M": 2.5, "S": 3, "T": 3, "U": 3}, "hidden_columns": hid, "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:F20", "BY QUARTER", "left", MIN), sub("H20:K20", "WHERE YOU GO", "left", COR_L), sub("B30:F30", "BUSINESS MILES"), sub("H30:L30", "CAR COSTS", "left", COR_L)], "formulas": f,
            "conditional_formats": [], "fills": [{"range": "B5:L5", "color": IND}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": MIN}, {"range": "B21:F21", "color": COR}, {"range": "B22:F25", "color": CALC}, {"range": "H21:K21", "color": COR}, {"range": "H22:K28", "color": CALC}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:F25", "color": BORDER}, {"range": "H21:K28", "color": BORDER, "inner_vertical": False}],
            "text_styles": [note("B3", 10), head("B5:L5"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), head("B21:F21"), bold("B22:B25", 10), {"range": "C22:F25", "align": "center"}, bold("H21", 9, WHITE, "left"), head("J21:K21"), bold("H22:H28", 10), {"range": "J22:K28", "align": "center"}],
            "charts": [{"type": "bar", "anchor": "B31", "data": f"{MO_T}!D5:D17", "categories": f"{MO_T}!B6:B17", "width": 13.6, "height": 7.6, "colors": [IND], "legend": False}, {"type": "bar", "anchor": "H31", "data": f"{MO_T}!K5:K17", "categories": f"{MO_T}!B6:B17", "width": 14, "height": 7.6, "colors": [COR], "legend": False}]}


def dash_tab(data):
    TD = V["TODAY"]
    ks = [kpi("B5", "BUSINESS MILES", f"={MO}!D18", "#,##0", IND), kpi("D5", "WORTH FOR TAXES", f"={TX}!F16", MN, COR), kpi("F5", "TAX YOU COULD SAVE", f"={TX}!H16", MN, MIN), kpi("H5", "OWED TO YOU", "=R7", MN, IND),
          kpi("B9", "TRIPS THIS YEAR", f"={MO}!C18", "0", COR), kpi("D9", "ALL MILES LOGGED", f"={MO}!H18", "#,##0", MIN), kpi("F9", "CAR COSTS", f"={MO}!K18", MN, IND), kpi("H9", "DAYS SINCE LAST TRIP", '=IF(R4=0,"-",R8)', "0", COR)]
    P = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&TEXT({TD},"mmmm d, yyyy")'), cell("R4", f"=COUNT({tr('AC')})", "0"), cell("R5", f'=COUNTIF({tr("N")},"?*")-COUNTIF({tr("N")},"Good")', "0"), cell("R6", f'=COUNTIFS({ca("T")},"<="&{V["SOON"]})', "0"), cell("R7", f'=ROUND(SUMIFS({pb("H")},{pb("H")},">0"),2)', "0"), cell("R8", f"=IF(R4=0,0,MAX(0,{TD}-INT(MAX({tr('AC')})/1000)))", "0"),
         cell("B13", f'=IF(R5>0,{P("R5", "trip needs", "trips need")}&" a fix. Look at Check on Trips.",IF(R4=0,"Add your first trip on Trips.",IF(R6>0,{P("R6", "car is", "cars are")}&" due for a service soon. See your cars below.",IF(AND({V["QUIET"]}>0,R8>={V["QUIET"]}),"No trips for "&{P("R8", "day", "days")}&". Anything to add?",IF(R7>0,"You\'re owed "&TEXT(R7,"$#,##0.00")&" for miles. See the list below.","Your log is up to date. Nice work!")))))')]
    put(f, 16, "BCDE", ["Date", "Where", "Miles", "Worth"])
    put(f, 16, "GHI", ["Car", "Business use", "Next service"])
    put(f, 28, "BCDE", ["Place", None, "Trips", "Miles"])
    put(f, 28, "GHI", ["Who", "Paid so far", "Still owed"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({tr(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF($R$4<{k + 1},0,MOD(LARGE({tr('AC')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",INT({i("B")}))', "mmm d"), cell(f"C{r}", f'=IF($S{r}=0,"",{i("D")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("K")})', MI), cell(f"E{r}", f'=IF($S{r}=0,"",{i("M")})', MONEY)]
    for k in range(NC):
        r, q = 17 + k, F0 + k
        f += [cell(f"G{r}", f'={CA}!B{q}&""'), cell(f"H{r}", f"={CA}!J{q}", "0%"), cell(f"I{r}", f"={CA}!M{q}"), cell(f"T{r}", f"={CA}!T{q}", "0")]
    f += [cell("G23", "Mileage rate way"), cell("I23", f"={TX}!D11", MONEY), cell("G24", "Real cost way"), cell("I24", f"={TX}!G11", MONEY), cell("G25", "See each car on Tax Time.")]
    for k in range(7):
        r = 29 + k
        i = lambda c: f"INDEX({pb(c)},$T{r})"
        f += [cell(f"{a}{r}", f"={MO}!{b}{22 + k}", fm) for a, b, fm in (("B", "H", None), ("D", "J", "0"), ("E", "K", MI))]
        f += [cell(f"T{r}", f"=IF(COUNT({pb('T')})<{k + 1},0,{NW + 1}-MOD(LARGE({pb('T')},{k + 1}),100))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{i("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{i("G")})', MONEY), cell(f"I{r}", f'=IF($T{r}=0,"",{i("H")})', MONEY)]
    f = [{a: b for a, b in x.items() if b is not None} for x in f]
    y = 37
    f += [cell("U16", "Miles")] + [cell(f"V{17 + k}", n) for k, n in enumerate(TYPES)] + [cell(f"U{17 + k}", f"={MO}!{c}18", "0") for k, c in enumerate("DEFG")]
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": IND, "grid_rows": y + 18, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 18, "C": 28, "D": 15, "E": 17, "F": 14, "G": 25, "H": 15, "I": 22, "J": 2.5, "R": 5, "S": 5, "T": 5, "U": 5, "V": 5}, "hidden_columns": ["R", "S", "T", "U", "V"],
            "section_bars": [title("B2:I2", "MY MILES"), sub("B15:E15", "LATEST TRIPS"), sub("G15:I15", "YOUR CARS", "left", COR_L), sub("B27:E27", "WHERE YOU GO MOST", "left", COR_L), sub("G27:I27", "WHO OWES YOU", "left", MIN), sub(f"B{y}:E{y}", "BUSINESS MILES BY MONTH", "left", MIN), sub(f"G{y}:I{y}", "KINDS OF DRIVING")], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$5>0,$R$4=0)", WARN), cf("B13:I13", 'LEFT($B$13,8)="Your log"', GOOD), cf("B13:I13", '$B$13<>""', AMB), cf("I17:I21", 'AND($T17<>"",N($T17)<=0)', WARN), cf("I17:I21", f'AND($T17<>"",N($T17)<=N($S$26))', AMB), cf("G23:I23", "$I$23>$I$24", GOOD), cf("G24:I24", "$I$24>$I$23", GOOD)],
            "fills": [{"range": "B16:E16", "color": IND}, {"range": "G16:I16", "color": COR}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I21", "color": CALC}, {"range": "B28:E28", "color": COR}, {"range": "G28:I28", "color": IND}, {"range": "B29:E35", "color": CALC}, {"range": "G29:I35", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B28:E35", "color": BORDER, "inner_vertical": False}, {"range": "G23:I24", "color": BORDER, "inner_vertical": False}] + [{"range": x, "color": BORDER} for x in ("B16:E25", "G16:I21", "G28:I35")],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), bold("B28", 9, WHITE, "left"), head("D28:E28"), head("G28:I28"), {"range": "B17:B25", "align": "center"}, bold("C17:C25", 10), {"range": "D17:E25", "align": "center"}, bold("G17:G24", 10), {"range": "H17:H21", "align": "center"}, bold("I17:I24", 10, None, "center"), note("G25", 9), bold("B29:B35", 10), {"range": "D29:E35", "align": "center"}, bold("G29:G35", 10), {"range": "H29:H35", "align": "center"}, bold("I29:I35", 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!D5:D17", "categories": f"{MO_T}!B6:B17", "width": 15, "height": 7.6, "colors": [IND], "legend": False}, {"type": "barh", "anchor": f"G{y + 1}", "data": f"{DASH_T}!U16:U20", "plot_hidden": True, "categories": f"{DASH_T}!V17:V20", "width": 12, "height": 7.6, "colors": [COR], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, pl_tab, tr_tab, ca_tab, co_tab, pb_tab, tx_tab, mo_tab)]
    ca_fix(tabs[5])
    tabs[1]["formulas"].append(cell("S26", f"={V['SOON']}", "0"))
    return {"filename": "Mileage Log", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": COR, "section_colors": [IND, MIN, COR_L], "chart_palette": [IND, MIN, COR]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
