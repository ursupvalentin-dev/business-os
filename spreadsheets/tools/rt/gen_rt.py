"""Sheetsmith spec generator: Road Trip Planner & Budget (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

NAV, ORG, GLD, NAV_L, GLD_L, ORG_L, WHITE = "2C3E5C", "C8502B", "F0B655", "E4EAF3", "FDF2DC", "FBE6DD", "FFFFFF"
C.configure(INK="262D38", DARK=(NAV, ORG), MAIN=NAV, SUBC=NAV_L, BORDER="D8DDE6", CALC="F8F9FC")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, RO_T, ST_T, TD_T, FU_T, BU_T, SP_T, PK_T = ("Start Here", "Dashboard", "Setup", "Route", "Stays", "Things to Do", "Fuel", "Budget", "Split Costs", "Packing")
SET, RO, ST, TH, FU, BU, SP, PK = (f"'{t}'" for t in (SET_T, RO_T, ST_T, TD_T, FU_T, BU_T, SP_T, PK_T))
F0, NL, ND, NS, NT, NF, NE, NC, NP, NK, NV, NG, NY = 6, 40, 21, 20, 60, 40, 200, 8, 8, 80, 20, 8, 6
LZ, DZ, SZ, TZ, FZ, EZ, CZ, PZ, KZ, VZ, GZ, YZ = (F0 + n - 1 for n in (NL, ND, NS, NT, NF, NE, NC, NP, NK, NV, NG, NY))
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["TD", "NAME", "ST", "ND", "MPG", "PR", "MAX", "ODO", "NP"])}
TICK, M0, MN = "✓", "$#,##0", "$#,##0;-$#,##0"
TR0 = 18
TRZ = TR0 + NP - 1
TRAV = f"{SET}!$C${TR0}:$C${TRZ}"
TKEY = f"{SET}!$S${TR0}:$S${TRZ}"
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
has = lambda x: f'TRIM({x}&"")<>""'
ro = lambda c: f"{RO}!${c}${F0}:${c}${LZ}"
dy = lambda c: f"{RO}!${c}${F0}:${c}${DZ}"
st = lambda c: f"{ST}!${c}${F0}:${c}${SZ}"
th = lambda c: f"{TH}!${c}${F0}:${c}${TZ}"
fu = lambda c: f"{FU}!${c}${F0}:${c}${FZ}"
bu = lambda c: f"{BU}!${c}${F0}:${c}${EZ}"


def default_data():
    X = TICK
    d = lambda a: (2027, 9, a)
    legs = [(1, "Las Vegas", "Springdale, UT", 160, 2.75, None, "Lunch in St. George"), (3, "Springdale, UT", "Bryce Canyon", 85, 2, None, "Drive through Zion's tunnel"), (4, "Bryce Canyon", "Moab, UT", 270, 4.75, None, "Fill up before you leave"), (5, "Moab, UT", "Arches loop", 40, 1, None, "Go early, it gets busy"), (6, "Moab, UT", "Monument Valley", 150, 2.75, None, None), (6, "Monument Valley", "Page, AZ", 125, 2.25, None, None), (7, "Page, AZ", "Grand Canyon", 135, 2.5, None, "Stop at the desert viewpoint"), (8, "Grand Canyon", "Las Vegas", 280, 4.5, 6, "Lunch on Route 66")]
    stays = [("Canyon Rest Motel", "Springdale, UT", d(11), 2, 148, X, "CR-2041", None), ("Pine Rim Campground", "Bryce Canyon", d(13), 1, 36, X, "Site 14", "Bring firewood"), ("Red Rock Cabins", "Moab, UT", d(14), 2, 132, X, "RR-7782", "Late check-in is fine"), ("Lakeview Inn", "Page, AZ", d(16), 1, 119, X, "LV-310", None), ("South Rim Lodge", "Grand Canyon", d(17), 1, 175, None, None, "Call to confirm")]
    things = [("Riverside walk", "Zion", 1, "Nature", None, None, X), ("Canyon hike", "Zion", 2, "Nature", None, X, X), ("Tacos in town", "Springdale, UT", 2, "Food", 62, None, X), ("Sunset at the rim", "Bryce Canyon", 3, "Photo stop", None, X, X), ("Stargazing", "Bryce Canyon", 3, "Nature", None, None, X), ("Scenic byway stop", "On the way to Moab", 4, "Photo stop", None, None, None), ("Dinner on Main Street", "Moab, UT", 4, "Food", 88, None, None), ("Arches at sunrise", "Moab, UT", 5, "Nature", None, X, None), ("Rafting half day", "Moab, UT", 5, "Fun", 340, X, None), ("Valley drive", "Monument Valley", 6, "Photo stop", 32, X, None), ("River bend viewpoint", "Page, AZ", 7, "Photo stop", 10, None, None), ("Sunset on the South Rim", "Grand Canyon", 7, "Nature", None, X, None), ("Old Route 66 diner", "On the way home", 8, "Food", 58, None, None), ("Dinosaur museum", "Moab, UT", None, "Museum", 48, None, None), ("Kayak rental", "Page, AZ", None, "Fun", 120, None, None)]
    fuel = [(d(11), "St. George, UT", 48318, 4.3, 3.49, "Sam"), (d(13), "Panguitch, UT", 48452, 4.6, 3.59, "Jordan"), (d(14), "Green River, UT", 48671, 7.4, 3.55, "Casey")]
    cats = [("Food", 640), ("Stays", 780), ("Things to do", 480), ("Tolls and parking", 60), ("Park passes", 80), ("Gifts", 100), ("Car", 80), ("Other", 80)]
    exp = [(d(1), "Canyon Rest Motel, 2 nights", "Stays", 296, "Sam", "Everyone"), (d(1), "Red Rock Cabins, 2 nights", "Stays", 264, "Sam", "Everyone"), (d(2), "Rafting deposit", "Things to do", 100, "Jordan", "Everyone"), (d(3), "Campsite", "Stays", 36, "Riley", "Everyone"), (d(9), "Oil change", "Car", 54, "Sam", "Everyone"), (d(10), "Snacks and drinks", "Food", 71.35, "Casey", "Everyone"), (d(11), "Lunch", "Food", 58.2, "Jordan", "Everyone"), (d(11), "Yearly park pass", "Park passes", 80, "Riley", "Everyone"), (d(12), "Tacos in town", "Food", 63.9, "Sam", "Everyone"), (d(12), "Hiking poles", "Other", 38.5, "Jordan", "Casey"), (d(13), "Firewood and dinner", "Food", 44.75, "Casey", "Everyone"), (d(13), "Postcards and mugs", "Gifts", 27, "Riley", "Riley"), (d(14), "Breakfast", "Food", 49.6, "Riley", "Everyone")]
    pack = [("Clothes for 5 days", "Everyone", "Clothes"), ("Warm layer for the desert at night", "Everyone", "Clothes"), ("Rain jacket", "Everyone", "Clothes"), ("Hiking shoes", "Everyone", "Clothes"), ("Hats", "Everyone", "Clothes"), ("Swimsuits", "Everyone", "Clothes"), ("Toothbrushes and toothpaste", "Everyone", "Bathroom"), ("Sunscreen", "Sam", "Bathroom"), ("Bug spray", "Sam", "Bathroom"), ("Medicines", "Everyone", "Bathroom"), ("Cooler and ice packs", "Casey", "Food and drink"), ("Water jugs", "Casey", "Food and drink"), ("Snack bin", "Casey", "Food and drink"), ("Reusable cups and cutlery", "Casey", "Food and drink"), ("Phone mount and chargers", "Jordan", "Tech"), ("Camera", "Jordan", "Tech"), ("Offline maps on your phone", "Jordan", "Tech"), ("Road trip playlist", "Riley", "Fun"), ("Card games", "Riley", "Fun"), ("Books", "Everyone", "Fun"), ("Tent and sleeping bags", "Riley", "Camping"), ("Headlamps", "Riley", "Camping"), ("Camp stove and gas", "Riley", "Camping"), ("Driver's licenses", "Everyone", "Papers"), ("Car insurance card", "Sam", "Papers"), ("Booking confirmations", "Sam", "Papers")]
    pack = [p + ((None if p[0] in ("Books", "Card games") else X),) for p in pack]
    car = [(a, X) for a in ("Oil", "Tire pressure", "Spare tire and jack", "Lights and turn signals", "Brakes", "Wiper blades and washer fluid", "Coolant", "Battery", "First aid kit", "Flashlight", "Jumper cables")] + [("Roadside help number saved", None)]
    groups = ["Clothes", "Bathroom", "Food and drink", "Tech", "Fun", "Camping", "Papers", None]
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Sam", "today": d(14), "trip": "Southwest Canyons", "start": d(11), "days": 8, "mpg": 30, "price": 3.55, "tank": 14, "max": 5, "odo": 48190, "trav": ["Sam", "Jordan", "Casey", "Riley"] + [None] * 4, "legs": pad(legs, NL, 7), "stays": pad(stays, NS, 8), "things": pad(things, NT, 7), "fuel": pad(fuel, NF, 6), "cats": cats, "fuelb": 160, "exp": pad(exp, NE, 6), "pack": pad(pack, NK, 4), "car": pad(car, NV, 2), "groups": groups}


DATA = default_data()
TYPES = ["Nature", "Food", "Photo stop", "Fun", "Museum", "Town"]


def start_tab(data):
    steps = ["1. Setup: your dates, your car and who's coming.", "2. Route: one row for each drive. Type the day, miles and hours. Each day adds up beside it.", "3. Stays: where you'll sleep. Route tells you if a night is missing.", "4. Things to Do: plan stops by day, or leave the day blank for ideas.", "5. Budget: set your budget, then log what you spend.", "6. Fuel: log each fill-up to see your real miles per gallon.", "7. Split Costs: see who owes who. Nothing to type there.", "8. Packing: your packing list and a car check before you go."]
    tips = [("Miles and hours", "Get them from your maps app and add time for stops."), ("Changed your dates?", "Change the start date on Setup. Update check-in dates on Stays too."), ("Splitting", "Pick who paid and who it was for. Everyone means it's shared equally."), ("Fuel costs", "Log fuel on the Fuel tab only. Budget adds it for you."), ("The example", "Places to stay, prices and distances are made up or rounded. Check your own."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: booked, done or on track."), (GLD_L, "Yellow: today, or still to book."), (WARN, "Red: over a limit, or something to check.")]
    return C.start_tab(START, "ROAD TRIP PLANNER & BUDGET", "Plan the drive, book the nights and split the bill.", steps, tips, colors, "Thank you for your purchase! Drive safe.", NAV, ORG, ORG_L, ORG)


def set_tab(data):
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Sep 14, 2027."), ("Trip name", "trip", None, "Shown on the Dashboard."), ("First day", "start", DATE_FMT, "The day you leave."), ("Number of days", "days", "0", "Up to 21, counting the day you leave and the day you get home."), ("Miles per gallon", "mpg", "0.0", "What your car gets on the highway."), ("Fuel price per gallon", "price", MONEY, "A rough average for your route."), ("Tank size (gallons)", "tank", "0.0", "It's in your car's manual."), ("Most driving hours in a day", "max", "0.0", "Longer days turn red on Route."), ("Odometer when you leave", "odo", "#,##0", "Start with a full tank to get a true miles per gallon.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    put(f, TR0 - 1, "BCD", ["Who's coming", "Name", "Note"])
    for k in range(NP):
        r = TR0 + k
        put(f, r, "BC", [f"Traveler {k + 1}", data["trav"][k]])
        f.append(cell(f"S{r}", f"={key(f'C{r}')}"))
    put(f, TR0, "D", ["Costs are split between everyone listed here."])
    z = TRZ + 2
    put(f, z, "BCD", ["Trip at a glance", "", ""])
    vals = [f"=IF({okd('C6')},INT(C6),TODAY())", '=TRIM(C5&"")', f"=IF({okd('C8')},INT(C8),0)", f"=MIN({ND},MAX(0,INT(N(C9))))", "=MAX(0,N(C10))", "=MAX(0,N(C11))", "=MAX(0,N(C13))", "=MAX(0,N(C14))", f'=SUMPRODUCT((S{TR0}:S{TRZ}<>"")*1)']
    f += [cell(f"R{4 + i}", v, DATE_FMT if i == 0 else "0") for i, v in enumerate(vals)]
    f += [cell(f"B{z + 1}", "Last day"), cell(f"C{z + 1}", '=IF(OR(R6=0,R7=0),"",R6+R7-1)', DATE_FMT), cell(f"D{z + 1}", "The day you get home."), cell(f"B{z + 2}", "Miles on a full tank"), cell(f"C{z + 2}", '=IF(R8*N(C12)<=0,"",ROUND(R8*C12,0))', "#,##0"), cell(f"D{z + 2}", "Plan fuel stops well before this."), cell(f"B{z + 3}", "Fuel cost for 100 miles"), cell(f"C{z + 3}", '=IF(OR(R8=0,R9=0),"",ROUND(100/R8*R9,2))', MONEY), cell(f"D{z + 3}", "Handy for deciding on a detour.")]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": z + 5, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 24, "D": 62, "E": 2.5, "R": 10, "S": 10}, "hidden_columns": ["R", "S"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_date("C8"), cf("C8:C9", 'C8=""', WARN), cf("C9", f'AND($C$9<>"",OR(NOT(ISNUMBER($C$9)),N($C$9)<1,N($C$9)>{ND}))', WARN), bad_input("C10:C14"), cf(f"C{TR0}:C{TRZ}", f'AND($S{TR0}<>"",SUMPRODUCT(($S${TR0}:$S${TRZ}=$S{TR0})*1)>1)', WARN)],
            "fills": [{"range": "B4:D4", "color": GLD_L}, {"range": f"B{TR0 - 1}:D{TR0 - 1}", "color": GLD_L}, {"range": f"B{z}:D{z}", "color": NAV}, {"range": f"C{z + 1}:C{z + 3}", "color": CALC}], "borders": [{"range": "B4:D14", "color": BORDER}, {"range": f"B{TR0 - 1}:D{TRZ}", "color": BORDER}, {"range": f"B{z}:D{z + 3}", "color": BORDER, "inner_vertical": False}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B{TR0 - 1}:D{TR0 - 1}", 10, None, "center"), bold("B5:B14", 10), bold("C5:C14", 11, ORG, "center"), note("D5:D14", 9), bold(f"B{TR0}:B{TRZ}", 10), bold(f"C{TR0}:C{TRZ}", 11, ORG, "center"), note(f"D{TR0}:D{TRZ}", 9), bold(f"B{z}", 10, WHITE, "left"), bold(f"B{z + 1}:B{z + 3}", 10), bold(f"C{z + 1}:C{z + 3}", 12, None, "center"), note(f"D{z + 1}:D{z + 3}", 9)]}


def ro_tab(data):
    S0, N_ = V["ST"], V["ND"]
    f = [cell("B3", "One row for each drive. Two drives on one day? Use two rows with the same day number.")]
    put(f, 5, "BCDEFGHIJ", ["Day", "From", "To", "Miles", "Hours", "Tolls", "Notes", "Date", "Fuel cost"])
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDEFGH", data["legs"][k])
        f += [cell(f"V{r}", f"=IF(AND(N(B{r})>=1,N(B{r})<{N_}+1),INT(B{r}),0)", "0"), cell(f"W{r}", f"=IF(V{r}=0,0,MAX(0,N(E{r})))", "0"), cell(f"X{r}", f"=IF(V{r}=0,0,MAX(0,N(F{r})))", "0"),
              cell(f"I{r}", f'=IF(OR(V{r}=0,{S0}=0),"",{S0}+V{r}-1)', "ddd, mmm d"), cell(f"J{r}", f'=IF(OR(W{r}=0,{V["MPG"]}=0),"",ROUND(W{r}/{V["MPG"]}*{V["PR"]},2))', MONEY), cell(f"Y{r}", f"=IF(V{r}=0,0,N(J{r})+MAX(0,N(G{r})))", "0")]
    put(f, 5, "LMNOPQRS", ["Day", "Date", "Ends in", "Miles", "Hours", "Fuel and tolls", "Sleeping at", "Check"])
    v = f"$V${F0}:$V${LZ}"
    for k in range(ND):
        r = F0 + k
        w = lambda x: f'=IF($L{r}="","",{x})'
        f += [cell(f"L{r}", f'=IF({k + 1}<={N_},{k + 1},"")', "0"), cell(f"M{r}", f'=IF(OR($L{r}="",{S0}=0),"",{S0}+{k})', "ddd, mmm d"), cell(f"AA{r}", f'=IF($L{r}="",0,SUMPRODUCT(MAX(({v}={k + 1})*(ROW({v})-{F0 - 1}))))', "0"),
              cell(f"N{r}", f'=IF(AA{r}=0,"",INDEX($D${F0}:$D${LZ},AA{r})&"")')]
        for c, s, fm in (("O", "W", "#,##0"), ("P", "X", "0.0"), ("Q", "Y", M0)):
            f.append(cell(f"{c}{r}", w(f"ROUND(SUMIFS(${s}${F0}:${s}${LZ},{v},{k + 1}),2)"), fm))
        f += [cell(f"AB{r}", f'=IF(M{r}="",0,SUMPRODUCT(MAX(({st("S")}>0)*({st("S")}<=M{r})*({st("T")}>M{r})*(100-ROW({st("S")})))))', "0"),
              cell(f"R{r}", f'=IF(M{r}="","",IF(L{r}={N_},"Home",IF(AB{r}=0,"No stay yet",INDEX({st("B")},{100 - F0 + 1}-AB{r})&"")))'),
              cell(f"S{r}", w(f'IF(AND({V["MAX"]}>0,P{r}>{V["MAX"]}),"Long drive",IF(R{r}="No stay yet","Find a stay",IF(AA{r}=0,"No driving","Good")))')),
              cell(f"AC{r}", f'=IF(AB{r}=0,0,IF(L{r}={N_},0,IF({tick(f"INDEX({st("G")},{100 - F0 + 1}-AB{r})")},1,0)))', "0")]
    z = DZ + 1
    f += [cell(f"L{z}", "All")] + [cell(f"{c}{z}", f"=ROUND(SUM({c}{F0}:{c}{DZ}),2)", fm) for c, fm in (("O", "#,##0"), ("P", "0.0"), ("Q", M0))]
    s, hid = f"S{F0}:S{DZ}", ["V", "W", "X", "Y", "AA", "AB", "AC"]
    return {"name": RO_T, "columns": [], "hide_gridlines": True, "tab_color": ORG, "grid_rows": z + 20, "grid_cols": 29, "column_widths": dict({"A": 2.5, "B": 7, "C": 20, "D": 20, "E": 9, "F": 9, "G": 9, "H": 30, "I": 13, "J": 11, "K": 3, "L": 7, "M": 13, "N": 20, "O": 9, "P": 9, "Q": 12, "R": 24, "S": 13, "T": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:J2", "ROUTE"), sub("L2:S2", "DAY BY DAY", "center", GLD), sub(f"L{z + 2}:S{z + 2}", "MILES EACH DAY", "left", ORG_L)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:B{LZ}", f'AND($V{F0}=0,OR($B{F0}<>"",$C{F0}<>"",$D{F0}<>""))', WARN), bad_input(f"E{F0}:G{LZ}"), eq(s, "Good", GOOD), eq(s, "No driving", NAV_L), eq(s, "Long drive", WARN), eq(s, "Find a stay", WARN), eq(f"R{F0}:R{DZ}", "No stay yet", WARN)],
            "fills": [{"range": "B5:J5", "color": NAV}, {"range": f"I{F0}:J{LZ}", "color": CALC}, {"range": "L5:S5", "color": ORG}, {"range": f"L{F0}:S{DZ}", "color": CALC}, {"range": f"L{z}:S{z}", "color": GLD}], "borders": [{"range": f"B5:J{LZ}", "color": BORDER}, {"range": f"L5:S{z}", "color": BORDER}], "number_formats": [{"range": f"G{F0}:G{LZ}", "format": MONEY}, {"range": f"F{F0}:F{LZ}", "format": "0.0#"}, {"range": f"E{F0}:E{LZ}", "format": "#,##0"}],
            "text_styles": [note("B3", 10), head("B5:J5"), head("L5:S5"), bold(f"B{F0}:B{LZ}", 10, ORG, "center"), bold(f"C{F0}:D{LZ}", 10), {"range": f"E{F0}:G{LZ}", "align": "center"}, note(f"H{F0}:H{LZ}", 9), {"range": f"I{F0}:J{LZ}", "align": "center"}, bold(f"L{F0}:L{z}", 10, None, "center"), {"range": f"M{F0}:M{DZ}", "align": "center"}, bold(f"N{F0}:N{DZ}", 10), {"range": f"O{F0}:Q{DZ}", "align": "center"}, bold(f"O{z}:Q{z}", 10, None, "center"), {"range": f"R{F0}:R{DZ}", "align": "center"}, bold(s, 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"L{z + 3}", "data": f"{RO_T}!O5:O{DZ}", "categories": f"{RO_T}!L{F0}:L{DZ}", "width": 20, "height": 7.5, "colors": [ORG], "legend": False}]}


def st_tab(data):
    TD = V["TD"]
    f = [cell("B3", f'={RO}!$AE$4&" of "&{RO}!$AE$5&" nights have a place to stay, and "&{RO}!$AE$6&" are booked."')]
    put(f, 5, "BCDEFGHIJKL", ["Place", "Town", "Check in", "Nights", "Per night", "Booked", "Booking number", "Notes", "Check out", "Total", "Status"])
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEFGHI", data["stays"][k])
        f += [cell(f"S{r}", f"=IF(AND({has(f'B{r}')},{okd(f'D{r}')},N(E{r})>=1),INT(D{r}),0)", "0"), cell(f"T{r}", f"=IF(S{r}=0,0,S{r}+INT(E{r}))", "0"), cell(f"J{r}", f'=IF(S{r}=0,"",T{r})', DATE_FMT), cell(f"K{r}", f'=IF(OR({key(f"B{r}")}="",N(E{r})<1),"",ROUND(INT(E{r})*MAX(0,N(F{r})),2))', MONEY),
              cell(f"L{r}", f'=IF({key(f"B{r}")}="","",IF(S{r}=0,"Add dates",IF(T{r}<={TD},"Stayed",IF({tick(f"G{r}")},IF(S{r}<={TD},"Tonight","Booked"),"Book it"))))')]
    z = SZ + 1
    f += [cell(f"B{z}", "All stays"), cell(f"E{z}", f'=SUMPRODUCT(({key(f"$B${F0}:$B${SZ}")}<>"")*({"$T$%d:$T$%d" % (F0, SZ)}-{"$S$%d:$S$%d" % (F0, SZ)}))', "0"), cell(f"K{z}", f"=ROUND(SUM(K{F0}:K{SZ}),2)", MONEY)]
    s = f"L{F0}:L{SZ}"
    return {"name": ST_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": z + 1, "grid_cols": 20, "freeze": f"C{F0}", "column_widths": {"A": 2.5, "B": 26, "C": 22, "D": 14, "E": 9, "F": 12, "G": 9, "H": 18, "I": 30, "J": 14, "K": 12, "L": 13, "M": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:L2", "STAYS")], "formulas": f,
            "conditional_formats": [bad_date(f"D{F0}:D{SZ}"), bad_input(f"E{F0}:F{SZ}"), eq(s, "Booked", GOOD), eq(s, "Tonight", GLD), eq(s, "Stayed", NAV_L), eq(s, "Book it", GLD_L), eq(s, "Add dates", WARN), cf(f"D{F0}:D{SZ}", f"AND($S{F0}>0,SUMPRODUCT(($S${F0}:$S${SZ}>0)*($S${F0}:$S${SZ}<$T{F0})*($T${F0}:$T${SZ}>$S{F0}))>1)", WARN)],
            "fills": [{"range": "B5:I5", "color": NAV}, {"range": "J5:L5", "color": ORG}, {"range": f"J{F0}:L{SZ}", "color": CALC}, {"range": f"B{z}:L{z}", "color": GLD}], "borders": [{"range": f"B5:L{z}", "color": BORDER}], "validations": [{"range": f"G{F0}:G{SZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"D{F0}:D{SZ}", "format": DATE_FMT}, {"range": f"F{F0}:F{SZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:L5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:F{SZ}", "align": "center"}, bold(f"G{F0}:G{SZ}", 12, NAV, "center"), {"range": f"H{F0}:H{SZ}", "align": "center"}, note(f"I{F0}:I{SZ}", 9), {"range": f"J{F0}:K{SZ}", "align": "center"}, bold(f"E{z}", 10, None, "center"), bold(f"K{z}", 10, None, "center"), bold(s, 10, None, "center")]}


def th_tab(data):
    TD, S0, N_ = V["TD"], V["ST"], V["ND"]
    f = [cell("B3", "Leave the day blank for ideas you haven't placed yet. Cost is for the whole group.")]
    put(f, 5, "BCDEFGHIJ", ["What", "Where", "Day", "Type", "Cost", "Must do", "Done", "Date", "Status"])
    for k in range(NT):
        r = F0 + k
        put(f, r, "BCDEFGH", data["things"][k])
        f += [cell(f"S{r}", f"=IF(AND({has(f'B{r}')},N(D{r})>=1,N(D{r})<{N_}+1),INT(D{r}),0)", "0"), cell(f"T{r}", f"={key(f'E{r}')}"), cell(f"U{r}", f'=IF({key(f"B{r}")}="",0,IF({tick(f"H{r}")},2,1))', "0"), cell(f"V{r}", f"=IF(U{r}=0,0,ROUND(MAX(0,N(F{r})),2))", "0"),
              cell(f"I{r}", f'=IF(OR(S{r}=0,{S0}=0),"",{S0}+S{r}-1)', "ddd, mmm d"), cell(f"W{r}", f'=IF(OR(U{r}<>1,S{r}=0),"",IF(I{r}="",S{r}*1000,IF(I{r}<{TD},"",S{r}*1000)))', "0"), cell(f"X{r}", f'=IF(W{r}="","",W{r}+{k + 1})', "0"),
              cell(f"J{r}", f'=IF(U{r}=0,"",IF(U{r}=2,"Done",IF(S{r}=0,IF(N(D{r})=0,"Idea","Check the day"),IF(I{r}="","Planned",IF(I{r}<{TD},"Missed",IF(I{r}={TD},"Today",IF(I{r}={TD}+1,"Tomorrow","In "&(I{r}-{TD})&" days")))))))')]
    put(f, 5, "LMNO", ["Type", "Planned", "Done", "Cost"])
    for k in range(NY):
        r = F0 + k
        t = f'"{TYPES[k].lower()}"'
        f += [cell(f"L{r}", TYPES[k]), cell(f"M{r}", f'=COUNTIFS($T${F0}:$T${TZ},{t},$U${F0}:$U${TZ},">0",$S${F0}:$S${TZ},">0")', "0"), cell(f"N{r}", f"=COUNTIFS($T${F0}:$T${TZ},{t},$U${F0}:$U${TZ},2)", "0"), cell(f"O{r}", f'=ROUND(SUMIFS($V${F0}:$V${TZ},$T${F0}:$T${TZ},{t},$S${F0}:$S${TZ},">0"),2)', M0)]
    z = YZ + 1
    f += [cell(f"L{z}", "Everything"), cell(f"M{z}", f'=COUNTIFS($U${F0}:$U${TZ},">0",$S${F0}:$S${TZ},">0")', "0"), cell(f"N{z}", f"=COUNTIF($U${F0}:$U${TZ},2)", "0"), cell(f"O{z}", f'=ROUND(SUMIF($S${F0}:$S${TZ},">0",$V${F0}:$V${TZ}),2)', M0), cell(f"L{z + 1}", "Ideas without a day don't count in the cost.")]
    s, hid = f"J{F0}:J{TZ}", list("STUVWX")
    return {"name": TD_T, "columns": [], "hide_gridlines": True, "tab_color": GLD, "grid_rows": TZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 28, "C": 24, "D": 7, "E": 13, "F": 11, "G": 9, "H": 8, "I": 13, "J": 15, "K": 3, "L": 18, "M": 11, "N": 11, "O": 11, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:J2", "THINGS TO DO"), sub("L2:O2", "BY TYPE", "center", GLD), sub(f"L{z + 3}:O{z + 3}", "STOPS BY TYPE", "left", GLD_L)], "formulas": f,
            "conditional_formats": [bad_input(f"D{F0}:D{TZ}"), bad_input(f"F{F0}:F{TZ}"), cf(f"E{F0}:E{TZ}", f'AND($T{F0}<>"",ISNA(MATCH($T{F0},{{{",".join(chr(34) + t.lower() + chr(34) for t in TYPES)}}},0)))', WARN), eq(s, "Done", GOOD), eq(s, "Today", GLD), eq(s, "Tomorrow", GLD_L), eq(s, "Idea", NAV_L), eq(s, "Missed", WARN), eq(s, "Check the day", WARN)],
            "fills": [{"range": "B5:J5", "color": NAV}, {"range": f"I{F0}:J{TZ}", "color": CALC}, {"range": "L5:O5", "color": ORG}, {"range": f"L{F0}:O{YZ}", "color": CALC}, {"range": f"L{z}:O{z}", "color": GLD}], "borders": [{"range": f"B5:J{TZ}", "color": BORDER}, {"range": f"L5:O{z}", "color": BORDER}],
            "validations": [{"range": f"E{F0}:E{TZ}", "type": "list", "values": TYPES, "strict": False}, {"range": f"G{F0}:H{TZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"F{F0}:F{TZ}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:J5"), head("L5:O5"), bold(f"B{F0}:B{TZ}", 10), {"range": f"C{F0}:C{TZ}", "align": "center"}, bold(f"D{F0}:D{TZ}", 10, ORG, "center"), {"range": f"E{F0}:F{TZ}", "align": "center"}, bold(f"G{F0}:H{TZ}", 12, NAV, "center"), {"range": f"I{F0}:I{TZ}", "align": "center"}, bold(s, 10, None, "center"), bold(f"L{F0}:L{z}", 10), {"range": f"M{F0}:O{YZ}", "align": "center"}, bold(f"M{z}:O{z}", 10, None, "center"), note(f"L{z + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"L{z + 4}", "data": f"{TD_T}!M5:N{YZ}", "categories": f"{TD_T}!L{F0}:L{YZ}", "width": 10, "height": 7, "colors": [GLD, NAV]}]}


def payer(c, r):
    return f'IF({key(f"{c}{r}")}="",0,IFERROR(MATCH({esc(key(f"{c}{r}"))},{TKEY},0),0))'


def fu_tab(data):
    f = [cell("B3", "Fill the tank each time, so miles per gallon comes out right.")]
    put(f, 5, "BCDEFGHIJ", ["Date", "Where", "Odometer", "Gallons", "Price per gallon", "Paid by", "Cost", "Miles since last", "Miles per gallon"])
    t = f"$S${F0}:$S${FZ}"
    for k in range(NF):
        r = F0 + k
        put(f, r, "BCDEFG", data["fuel"][k])
        f += [cell(f"S{r}", f"=IF(AND(N(D{r})>0,N(E{r})>0),D{r},0)", "0"), cell(f"T{r}", f"=IF(S{r}=0,0,MAX(SUMPRODUCT(MAX(({t}<S{r})*{t})),IF({V['ODO']}<S{r},{V['ODO']},0)))", "0"), cell(f"H{r}", f'=IF(OR(N(E{r})<=0,N(F{r})<=0),"",ROUND(E{r}*F{r},2))', MONEY),
              cell(f"I{r}", f'=IF(T{r}=0,"",S{r}-T{r})', "#,##0"), cell(f"J{r}", f'=IF(T{r}=0,"",ROUND(I{r}/E{r},1))', "0.0"), cell(f"U{r}", f"=IF(T{r}=0,0,E{r})", "0"), cell(f"V{r}", f"={payer('G', r)}", "0")]
    put(f, 5, "LMN", ["", "Planned", "So far"])
    g = f'SUMIF(E{F0}:E{FZ},">0")'
    f += [cell("L6", "Miles"), cell("M6", f"={RO}!O{DZ + 1}", "#,##0"), cell("N6", f"=SUM(I{F0}:I{FZ})", "#,##0"), cell("L7", "Gallons"), cell("M7", f'=IF({V["MPG"]}=0,0,ROUND(M6/{V["MPG"]},1))', "0.0"), cell("N7", f"=ROUND({g},1)", "0.0"),
          cell("L8", "Fuel cost"), cell("M8", f"=ROUND(SUM({ro('J')}),2)", M0), cell("N8", f"=ROUND(SUM(H{F0}:H{FZ}),2)", M0), cell("L9", "Price per gallon"), cell("M9", f"={V['PR']}", MONEY), cell("N9", f'=IF(SUMIFS(E{F0}:E{FZ},H{F0}:H{FZ},">0")=0,"",ROUND(N8/SUMIFS(E{F0}:E{FZ},H{F0}:H{FZ},">0"),2))', MONEY),
          cell("L10", "Miles per gallon"), cell("M10", f"={V['MPG']}", "0.0"), cell("N10", f'=IF(SUM(U{F0}:U{FZ})=0,"",ROUND(N6/SUM(U{F0}:U{FZ}),1))', "0.0"),
          cell("L12", '=IF(OR(N10="",M10=0),"Log a fill-up to compare with your plan.",IF(N10>=M10,"Your car is doing better than planned.","Your car is using a bit more fuel than planned."))')]
    hid = list("STUV")
    return {"name": FU_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": FZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 24, "D": 13, "E": 11, "F": 15, "G": 14, "H": 12, "I": 15, "J": 16, "K": 3, "L": 22, "M": 15, "N": 15, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:J2", "FUEL LOG"), sub("L2:N2", "PLANNED AND SO FAR", "center", GLD), sub("L14:N14", "MILES, PLANNED AND SO FAR", "left", NAV_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{FZ}"), bad_input(f"D{F0}:F{FZ}"), cf(f"G{F0}:G{FZ}", f'AND($G{F0}<>"",$V{F0}=0)', WARN), cf("N10", "AND(N($N$10)>0,N($N$10)>=$M$10)", GOOD), cf("N10", "AND(N($N$10)>0,N($N$10)<$M$10)", GLD_L)],
            "fills": [{"range": "B5:G5", "color": NAV}, {"range": "H5:J5", "color": ORG}, {"range": f"H{F0}:J{FZ}", "color": CALC}, {"range": "L5:N5", "color": ORG}, {"range": "L6:N10", "color": CALC}], "borders": [{"range": f"B5:J{FZ}", "color": BORDER}, {"range": "L5:N10", "color": BORDER}], "validations": [{"range": f"G{F0}:G{FZ}", "type": "list_range", "source": TRAV, "strict": False}],
            "number_formats": [{"range": f"B{F0}:B{FZ}", "format": DATE_FMT}, {"range": f"D{F0}:D{FZ}", "format": "#,##0"}, {"range": f"E{F0}:E{FZ}", "format": "0.0"}, {"range": f"F{F0}:F{FZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:J5"), head("L5:N5"), {"range": f"B{F0}:B{FZ}", "align": "center"}, bold(f"C{F0}:C{FZ}", 10), {"range": f"D{F0}:J{FZ}", "align": "center"}, bold("L6:L10", 10), bold("M6:N10", 11, None, "center"), bold("L12", 10, ORG)],
            "charts": [{"type": "bar", "anchor": "L15", "data": f"{FU_T}!M5:N6", "categories": f"{FU_T}!L6:L6", "width": 10, "height": 6.5, "colors": [GLD, NAV]}]}


def bu_tab(data):
    f = [cell("B3", "Log fuel on the Fuel tab. It's added to the budget for you.")]
    put(f, 5, "BCDEFG", ["Date", "What", "Category", "Amount", "Paid by", "For"])
    for k in range(NE):
        r = F0 + k
        put(f, r, "BCDEFG", data["exp"][k])
        kk = key(f"G{r}")
        f += [cell(f"S{r}", f"={key(f'D{r}')}"), cell(f"T{r}", f"={payer('F', r)}", "0"), cell(f"U{r}", f'=IF(OR({kk}="",{kk}="everyone"),0,IFERROR(MATCH({esc(kk)},{TKEY},0),-1))', "0"), cell(f"V{r}", f"=IF(AND(ISNUMBER(E{r}),T{r}>0,U{r}>=0),1,0)", "0")]
    put(f, 5, "IJKLM", ["Category", "Budget", "Spent", "Left", "Progress"])
    z = CZ + 2
    for k in range(NC + 1):
        r = F0 + k
        fuel = k == NC
        put(f, r, "IJ", ("Fuel", data["fuelb"]) if fuel else data["cats"][k])
        w = lambda x: f'=IF({key(f"I{r}")}="","",{x})'
        f += [cell(f"K{r}", f"={FU}!N8" if fuel else w(f"ROUND(SUMIFS($E${F0}:$E${EZ},$S${F0}:$S${EZ},{esc(key(f'I{r}'))}),2)"), M0), cell(f"L{r}", w(f"ROUND(MAX(0,N(J{r}))-K{r},2)"), MN), cell(f"M{r}", w(f'IF(N(J{r})<=0,"",{bar10(f"K{r}/J{r}")})'))]
    f += [cell(f"I{z}", "Whole trip"), cell(f"J{z}", f'=ROUND(SUMIF(J{F0}:J{CZ + 1},">0"),2)', M0), cell(f"K{z}", f"=ROUND(SUM(E{F0}:E{EZ})+K{CZ + 1},2)", M0), cell(f"L{z}", f"=ROUND(J{z}-K{z},2)", MN), cell(f"M{z}", f'=IF(J{z}=0,"",{bar10(f"K{z}/J{z}")})')]
    a = z + 2
    f += [cell(f"I{a}", "What your plan costs"), cell(f"I{a + 1}", "Fuel"), cell(f"J{a + 1}", f"={FU}!M8", M0), cell(f"I{a + 2}", "Tolls"), cell(f"J{a + 2}", f"=ROUND({RO}!Q{DZ + 1}-J{a + 1},2)", M0), cell(f"I{a + 3}", "Stays"), cell(f"J{a + 3}", f"={ST}!K{SZ + 1}", M0), cell(f"I{a + 4}", "Things to do"), cell(f"J{a + 4}", f"={TH}!O{YZ + 1}", M0), cell(f"I{a + 5}", "Planned so far"), cell(f"J{a + 5}", f"=ROUND(SUM(J{a + 1}:J{a + 4}),2)", M0),
          cell(f"K{a + 1}", "From Route"), cell(f"K{a + 2}", "From Route"), cell(f"K{a + 3}", "From Stays"), cell(f"K{a + 4}", "From Things to Do"), cell(f"K{a + 5}", "Add food, gifts and extras to this")]
    hid = list("STUV")
    return {"name": BU_T, "columns": [], "hide_gridlines": True, "tab_color": ORG, "grid_rows": EZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 14, "C": 30, "D": 18, "E": 12, "F": 13, "G": 13, "H": 3, "I": 22, "J": 12, "K": 12, "L": 12, "M": 18, "N": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:M2", "TRIP BUDGET"), sub(f"I{a + 7}:M{a + 7}", "BUDGET AND SPENT", "left", GLD_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{EZ}"), cf(f"E{F0}:E{EZ}", f'OR(AND($E{F0}<>"",NOT(ISNUMBER($E{F0}))),AND($E{F0}="",$C{F0}<>""))', WARN), cf(f"D{F0}:D{EZ}", f'AND(ISNUMBER($E{F0}),SUMPRODUCT((LOWER(TRIM($I${F0}:$I${CZ}&""))=$S{F0})*($I${F0}:$I${CZ}<>""))=0)', WARN), cf(f"F{F0}:F{EZ}", f"AND(ISNUMBER($E{F0}),$T{F0}=0)", WARN), cf(f"G{F0}:G{EZ}", f"$U{F0}<0", WARN), bad_input(f"J{F0}:J{CZ + 1}"), cf(f"L{F0}:L{z}", f"N($L{F0})<0", WARN)],
            "fills": [{"range": "B5:G5", "color": NAV}, {"range": "I5:M5", "color": ORG}, {"range": f"K{F0}:M{CZ + 1}", "color": CALC}, {"range": f"I{CZ + 1}", "color": CALC}, {"range": f"I{z}:M{z}", "color": GLD}, {"range": f"I{a}:J{a}", "color": NAV}, {"range": f"I{a + 1}:J{a + 4}", "color": CALC}, {"range": f"I{a + 5}:J{a + 5}", "color": GLD_L}], "borders": [{"range": f"B5:G{EZ}", "color": BORDER}, {"range": f"I5:M{z}", "color": BORDER}, {"range": f"I{a}:J{a + 5}", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": f"D{F0}:D{EZ}", "type": "list_range", "source": f"{BU}!$I${F0}:$I${CZ}", "strict": False}, {"range": f"F{F0}:F{EZ}", "type": "list_range", "source": TRAV, "strict": False}, {"range": f"G{F0}:G{EZ}", "type": "list_range", "source": f"{SP}!$B$5:$B${PZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{EZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{EZ}", "format": MONEY}, {"range": f"J{F0}:J{CZ + 1}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:G5"), head("I5:M5"), {"range": f"B{F0}:B{EZ}", "align": "center"}, bold(f"C{F0}:C{EZ}", 10), {"range": f"D{F0}:D{EZ}", "align": "center"}, bold(f"E{F0}:E{EZ}", 10, ORG, "center"), {"range": f"F{F0}:G{EZ}", "align": "center"}, bold(f"I{F0}:I{z}", 10), {"range": f"J{F0}:L{CZ + 1}", "align": "center"}, bold(f"J{z}:L{z}", 10, None, "center"), bold(f"M{F0}:M{z}", 10, NAV), bold(f"I{a}", 10, WHITE, "left"), bold(f"I{a + 1}:I{a + 5}", 10), bold(f"J{a + 1}:J{a + 5}", 11, None, "center"), note(f"K{a + 1}:K{a + 5}", 9)],
            "charts": [{"type": "bar", "anchor": f"I{a + 8}", "data": f"{BU_T}!J5:K{CZ + 1}", "categories": f"{BU_T}!I{F0}:I{CZ + 1}", "width": 14.5, "height": 7.5, "colors": [GLD, NAV]}]}


def sp_tab(data):
    f = []
    put(f, 5, "BCDEF", ["Everyone", "Paid", "Their share", "Difference", "What it means"])
    f.append(cell("B3", "This fills in from Budget and Fuel. Each cost needs a Paid by name to count here."))
    E, FA = bu("E"), fu("H")
    NPV = V["NP"]
    f.append(cell("U4", f"=ROUND(SUMIFS({E},{bu('V')},1,{bu('U')},0)+SUMIFS({FA},{fu('V')},\">0\"),2)", "0"))
    steps = [col(13 + i) for i in range(NP)]
    for k in range(NP):
        r, i = F0 + k, k + 1
        nm = f"{SET}!C{TR0 + k}"
        kk = f"{SET}!S{TR0 + k}"
        w = lambda x: f'=IF({kk}="","",{x})'
        f += [cell(f"B{r}", f'=TRIM({nm}&"")'), cell(f"C{r}", w(f"ROUND(SUMIFS({E},{bu('V')},1,{bu('T')},{i})+SUMIFS({FA},{fu('V')},{i}),2)"), MONEY), cell(f"D{r}", w(f"ROUND($U$4/{NPV}+SUMIFS({E},{bu('V')},1,{bu('U')},{i}),2)"), MONEY), cell(f"E{r}", w(f"ROUND(C{r}-D{r},2)"), "$#,##0.00;-$#,##0.00"),
              cell(f"F{r}", w(f'IF(E{r}>=0.05,"Gets back "&TEXT(E{r},"$#,##0.00"),IF(E{r}<=-0.05,"Owes "&TEXT(-E{r},"$#,##0.00"),"All square"))'))]
        f.append(cell(f"{steps[0]}{r}", f"=N(E{r})", "0"))
        for j in range(1, NP - 1):
            p, q = steps[j - 1], F0 + j - 1
            f.append(cell(f"{steps[j]}{r}", f"=ROUND({p}{r}+IF($V${q}={i},$U${q},0)-IF($W${q}={i},$U${q},0),2)", "0"))
    z = PZ + 1
    f += [cell(f"B{z}", "Total")] + [cell(f"{c}{z}", f"=ROUND(SUM({c}{F0}:{c}{PZ}),2)", MONEY) for c in "CD"]
    f += [cell(f"B{z + 2}", "Not in the split"), cell(f"C{z + 2}", f"=ROUND({BU}!K{CZ + 2}-C{z},2)", MONEY), cell(f"D{z + 2}", f'=IF(C{z + 2}=0,"Every cost is in the split.","Add a Paid by name to the red cells on Budget and Fuel.")')]
    put(f, 5, "HIJ", ["Who pays", "Who gets it", "Amount"])
    for j in range(NP - 1):
        r, c = F0 + j, f"{steps[j]}${F0}:{steps[j]}${PZ}"
        f += [cell(f"U{r}", f"=IF(AND(MAX({c})>=0.05,MIN({c})<=-0.05),ROUND(MIN(MAX({c}),-MIN({c})),2),0)", "0"), cell(f"V{r}", f"=IF(U{r}=0,0,MATCH(MIN({c}),{c},0))", "0"), cell(f"W{r}", f"=IF(U{r}=0,0,MATCH(MAX({c}),{c},0))", "0"),
              cell(f"H{r}", f'=IF(U{r}=0,"",INDEX($B${F0}:$B${PZ},V{r}))'), cell(f"I{r}", f'=IF(U{r}=0,"",INDEX($B${F0}:$B${PZ},W{r}))'), cell(f"J{r}", f'=IF(U{r}=0,"",U{r})', MONEY)]
    f.append(cell(f"H{PZ}", f'=IF(U{F0}>0,"Do these payments and you\'re all even.",IF(C{z}=0,"Log a cost to begin.","All square. Nobody owes anything."))'))
    hid = steps + ["U", "V", "W"]
    return {"name": SP_T, "columns": [], "hide_gridlines": True, "tab_color": GLD, "grid_rows": z + 22, "grid_cols": 23, "column_widths": dict({"A": 2.5, "B": 22, "C": 15, "D": 15, "E": 15, "F": 24, "G": 3, "H": 20, "I": 20, "J": 16, "K": 2.5, "L": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:F2", "WHO PAID WHAT"), sub("H2:J2", "HOW TO SETTLE UP", "center", GLD), sub(f"B{z + 4}:F{z + 4}", "PAID AND SHARE", "left", NAV_L)], "formulas": f,
            "conditional_formats": [cf(f"F{F0}:F{PZ}", f'LEFT($F{F0},4)="Gets"', GOOD), cf(f"F{F0}:F{PZ}", f'LEFT($F{F0},4)="Owes"', GLD_L), cf(f"C{z + 2}", f"N($C${z + 2})<>0", WARN)], "fills": [{"range": "B5:F5", "color": NAV}, {"range": f"B{F0}:F{PZ}", "color": CALC}, {"range": f"B{z}:F{z}", "color": GLD}, {"range": "H5:J5", "color": ORG}, {"range": f"H{F0}:J{PZ - 1}", "color": CALC}],
            "borders": [{"range": f"B5:F{z}", "color": BORDER}, {"range": f"H5:J{PZ - 1}", "color": BORDER}, {"range": f"B{z + 2}:C{z + 2}", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:F5"), head("H5:J5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:E{PZ}", "align": "center"}, bold(f"C{z}:D{z}", 10, None, "center"), bold(f"F{F0}:F{PZ}", 10, None, "center"), bold(f"H{F0}:I{PZ - 1}", 11, None, "center"), bold(f"J{F0}:J{PZ - 1}", 11, ORG, "center"), bold(f"H{PZ}", 10, ORG), bold(f"B{z + 2}", 10), bold(f"C{z + 2}", 10, None, "center"), note(f"D{z + 2}", 9)],
            "charts": [{"type": "bar", "anchor": f"B{z + 5}", "data": f"{SP_T}!C5:D{PZ}", "categories": f"{SP_T}!B{F0}:B{PZ}", "width": 16.5, "height": 7.5, "colors": [NAV, GLD]}]}


def pk_tab(data):
    f = []
    put(f, 5, "BCDE", ["Item", "Who", "Group", "Packed"])
    for k in range(NK):
        r = F0 + k
        put(f, r, "BCDE", data["pack"][k])
        f += [cell(f"S{r}", f'=IF({key(f"B{r}")}="",0,IF({tick(f"E{r}")},2,1))', "0"), cell(f"T{r}", f"={key(f'D{r}')}")]
    put(f, 5, "GH", ["Car check", "Done"])
    for k in range(NV):
        r = F0 + k
        put(f, r, "GH", data["car"][k])
        f.append(cell(f"U{r}", f'=IF({key(f"G{r}")}="",0,IF({tick(f"H{r}")},2,1))', "0"))
    put(f, 5, "JKL", ["Group", "Packed", "Progress"])
    for k in range(NG):
        r = F0 + k
        kk = key(f"J{r}")
        put(f, r, "J", [data["groups"][k]])
        n = lambda m: f'COUNTIFS($S${F0}:$S${KZ},"{m}",$T${F0}:$T${KZ},{esc(kk)})'
        f += [cell(f"V{r}", f'=IF({kk}="",0,{n(">0")})', "0"), cell(f"W{r}", f'=IF({kk}="",0,{n("=2")})', "0"), cell(f"K{r}", f'=IF({kk}="","",W{r}&" of "&V{r})'), cell(f"L{r}", f'=IF(V{r}=0,"",{bar10(f"W{r}/V{r}")})')]
    P, A = f'COUNTIF(S{F0}:S{KZ},2)', f'COUNTIF(S{F0}:S{KZ},">0")'
    f.append(cell("B3", f'={P}&" of "&{A}&" things packed. "&COUNTIF(U{F0}:U{VZ},2)&" of "&COUNTIF(U{F0}:U{VZ},">0")&" car checks done."'))
    hid = list("STUVW")
    return {"name": PK_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": KZ + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 36, "C": 15, "D": 18, "E": 9, "F": 3, "G": 34, "H": 9, "I": 3, "J": 20, "K": 12, "L": 18, "M": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:E2", "PACKING LIST"), sub("G2:H2", "BEFORE YOU DRIVE", "center", ORG_L), sub("J2:L2", "MY GROUPS", "center", GLD)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:E{KZ}", f"$S{F0}=2", GOOD), cf(f"G{F0}:H{VZ}", f"$U{F0}=2", GOOD), cf(f"D{F0}:D{KZ}", f'AND($T{F0}<>"",SUMPRODUCT((LOWER(TRIM($J${F0}:$J${GZ}&""))=$T{F0})*1)=0)', WARN)], "fills": [{"range": "B5:E5", "color": NAV}, {"range": "G5:H5", "color": ORG}, {"range": "J5:L5", "color": NAV}, {"range": f"K{F0}:L{GZ}", "color": CALC}], "borders": [{"range": f"B5:E{KZ}", "color": BORDER}, {"range": f"G5:H{VZ}", "color": BORDER}, {"range": f"J5:L{GZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{KZ}", "type": "list_range", "source": f"{SP}!$B$5:$B${PZ}", "strict": False}, {"range": f"D{F0}:D{KZ}", "type": "list_range", "source": f"{PK}!$J${F0}:$J${GZ}", "strict": False}, {"range": f"E{F0}:E{KZ}", "type": "list", "values": [TICK], "strict": False}, {"range": f"H{F0}:H{VZ}", "type": "list", "values": [TICK], "strict": False}],
            "text_styles": [note("B3", 10), head("B5:E5"), head("G5:H5"), head("J5:L5"), bold(f"B{F0}:B{KZ}", 10), {"range": f"C{F0}:D{KZ}", "align": "center"}, bold(f"E{F0}:E{KZ}", 12, NAV, "center"), bold(f"G{F0}:G{VZ}", 10), bold(f"H{F0}:H{VZ}", 12, NAV, "center"), bold(f"J{F0}:J{GZ}", 10), {"range": f"K{F0}:K{GZ}", "align": "center"}, bold(f"L{F0}:L{GZ}", 10, NAV)]}


def dash_tab(data):
    TD, S0, N_ = V["TD"], V["ST"], V["ND"]
    z = CZ + 2
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    f = [cell("B3", f'=IF({V["NAME"]}="","Hello! ","Hello, "&{V["NAME"]}&"! ")&IF({has(f"{SET}!C7")},TRIM({SET}!C7)&", ","")&TEXT({TD},"mmmm d, yyyy")'), cell("R4", f"=IF(OR({S0}=0,{N_}=0),0,{TD}-{S0}+1)", "0"), cell("R5", f'=COUNTIF({dy("S")},"Long drive")', "0"), cell("R6", f"=IF({S0}*{N_}=0,0,IF(R4<1,1,IF(R4>{N_},3,2)))", "0")]
    # R6: 0 no dates, 1 before, 2 during, 3 after
    ks = [kpi("B5", "THE TRIP", f'=IF(R6=0,"-",IF(R6=1,({S0}-{TD})&IF({S0}-{TD}=1," day to go"," days to go"),IF(R6=2,"Day "&R4&" of "&{N_},"Home again")))', None, ORG), kpi("D5", "MILES", f"={RO}!O{DZ + 1}", "#,##0", NAV), kpi("F5", "HOURS DRIVING", f"={RO}!P{DZ + 1}", "0.0", GLD), kpi("H5", "NIGHTS BOOKED", f'={RO}!AE6&" of "&{RO}!AE5', None, ORG),
          kpi("B9", "BUDGET", f"={BU}!J{z}", M0, NAV), kpi("D9", "SPENT", f"={BU}!K{z}", M0, GLD), kpi("F9", "LEFT TO SPEND", f"={BU}!L{z}", MN, ORG), kpi("H9", "FUEL SO FAR", f"={FU}!N8", M0, NAV)]
    miss = f"({RO}!AE5-{RO}!AE4)"
    f += [cell("R7", f"={miss}", "0"), cell("B13", f'=IF(R6=0,"Add your first day and number of days on Setup.",IF(R6=3,"Welcome home! "&TEXT({RO}!O{DZ + 1},"#,##0")&" miles of memories.",IF({BU}!L{z}<0,"You\'re over budget. Have a look at Budget.",IF(R7>0,{pl("R7", "night still needs", "nights still need")}&" a place to stay. See Stays.",IF(R5>0,{pl("R5", "day is", "days are")}&" longer than your driving limit. See Route.",IF(R6=1,"All planned. Enjoy the countdown!",IF(INDEX({dy("AA")},R4)=0,"No driving today. Enjoy it!","Next stop: "&INDEX({dy("N")},R4)&". Drive safe!")))))))')]
    put(f, 16, "BCDE", ["Ends in", "Day", "Miles", "Sleeping at"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({dy(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(OR(R$6=3,IF(R$6=2,R$4,1)+{k}>{N_}),0,IF(R$6=2,R$4,1)+{k})" if k else f"=IF(OR(R$6=3,{N_}=0),0,IF(R$6=2,R$4,1))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",IF({i("AA")}=0,"No driving",{i("N")}))'), cell(f"C{r}", f'=IF($S{r}=0,"","Day "&$S{r}&IF({S0}=0,"",", "&TEXT({i("M")},"mmm d")))'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("O")})', "#,##0"), cell(f"E{r}", f'=IF($S{r}=0,"",{i("R")})')]
    put(f, 16, "GHI", ["What", "Date", "When"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({th(c)},$T{r})"
        f += [cell(f"T{r}", f"=IF(COUNT({th('X')})<{k + 1},0,MOD(SMALL({th('X')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{i("B")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{i("I")})', "mmm d"), cell(f"I{r}", f'=IF($T{r}=0,"",{i("J")})')]
    y = 27
    s, e = "I17:I25", "E17:E25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": NAV, "grid_rows": y + 18, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 26, "C": 17, "D": 12, "E": 26, "F": 12, "G": 32, "H": 14, "I": 16, "J": 2.5, "R": 5, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"],
            "section_bars": [title("B2:I2", "MY ROAD TRIP"), sub("B15:E15", "THE ROAD AHEAD"), sub("G15:I15", "WHAT TO DO NEXT", "left", GLD_L), sub(f"B{y}:E{y}", "MILES EACH DAY", "left", ORG_L), sub(f"G{y}:I{y}", "BUDGET AND SPENT", "left", GLD_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", 'OR($R$6=0,LEFT($B$13,10)="You\'re over")', WARN), cf("B13:I13", 'LEFT($B$13,4)="Next"', GOOD), cf("B13:I13", "AND($R$6<3,$R$7+$R$5>0)", GLD_L), cf("B13:I13", '$B$13<>""', GOOD), eq(e, "No stay yet", WARN), eq(s, "Today", GLD), eq(s, "Tomorrow", GLD_L)],
            "fills": [{"range": "B16:E16", "color": NAV}, {"range": "G16:I16", "color": ORG}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B16:E25", "color": BORDER}, {"range": "G16:I25", "color": BORDER}],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), bold("B17:B25", 10), {"range": "C17:D25", "align": "center"}, bold(e, 10, None, "center"), bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{RO_T}!O5:O{DZ}", "categories": f"{RO_T}!L{F0}:L{DZ}", "width": 15.5, "height": 7.6, "colors": [ORG], "legend": False}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{BU_T}!J5:K{CZ + 1}", "categories": f"{BU_T}!I{F0}:I{CZ + 1}", "width": 12, "height": 7.6, "colors": [GLD, NAV]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, ro_tab, st_tab, th_tab, fu_tab, bu_tab, sp_tab, pk_tab)]
    ro_ = tabs[3]
    # night counts: with a stay, all nights, booked
    ro_["formulas"] += [cell("AE4", f"=SUMPRODUCT((AB{F0}:AB{DZ}>0)*(L{F0}:L{DZ}<>{V['ND']}))", "0"), cell("AE5", f"=IF({V['ST']}=0,0,MAX(0,{V['ND']}-1))", "0"), cell("AE6", f"=SUM(AC{F0}:AC{DZ})", "0")]
    ro_["grid_cols"] = 31
    ro_["hidden_columns"].append("AE")
    ro_["column_widths"]["AE"] = 3
    return {"filename": "Road Trip Planner & Budget", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": ORG, "section_colors": [NAV, GLD_L, ORG_L], "chart_palette": [NAV, GLD, ORG]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
