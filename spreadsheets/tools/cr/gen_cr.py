"""Sheetsmith spec generator: Cruise Planner & Budget (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

SEA, COR, SND, SEA_L, COR_L, SND_L, WHITE = "0E6E7C", "D9534A", "F4CF8F", "DFF1F2", "FCE6E3", "FDF4E1", "FFFFFF"
C.configure(INK="1F3338", DARK=(SEA, COR), MAIN=SEA, SUBC=SEA_L, BORDER="D3E2E4", CALC="F6FBFB")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, IT_T, EX_T, DI_T, PA_T, BU_T, PY_T, PK_T = ("Start Here", "Dashboard", "Setup", "Itinerary", "Excursions", "Dining & Shows", "Packages", "Budget", "Payments", "Packing")
SET, IT, EX, DI, PA, BU, PY, PK = (f"'{t}'" for t in (SET_T, IT_T, EX_T, DI_T, PA_T, BU_T, PY_T, PK_T))
F0, ND, NX, NS, NR, NO, NE, NC, NY, NK, NT_, NG, NP = 6, 15, 40, 60, 10, 8, 100, 8, 20, 80, 40, 8, 8
DZ, XZ, SZ, RZ, EZ, CZ, YZ, KZ, TZ, GZ = (F0 + n - 1 for n in (ND, NX, NS, NR, NE, NC, NY, NK, NT_, NG))
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["TD", "NAME", "SAIL", "NT", "NP", "CRED", "TIPS", "BADP"])}
TICK, M0, MN, TM = "✓", "$#,##0", "$#,##0;-$#,##0", "h:mm AM/PM"
TR0 = 18
TRZ = TR0 + NP - 1
KINDS = ["Dinner", "Show", "Activity", "Spa", "Drinks"]
WITH = ["Cruise line", "Local company", "On our own"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z: (lambda c: f"{s}!${c}${F0}:${c}${z}")
it, ex, di, py, pk = rng(IT, DZ), rng(EX, XZ), rng(DI, SZ), rng(PY, YZ), rng(PK, F0 + NT_ + NY - 1)
arr = lambda l: "{" + ",".join(f'"{x.lower()}"' for x in l) + "}"
soon = lambda d: f'IF({d}={V["TD"]},"Today",IF({d}={V["TD"]}+1,"Tomorrow","In "&({d}-{V["TD"]})&" days"))'


def default_data():
    X = TICK
    d = lambda m, a, y=2027: (y, m, a)
    t = lambda h, m=0: (h * 60 + m) / 1440
    trav = [("Kim", d(5, 14, 2031)), ("Lee", d(9, 2, 2029)), ("Nia", d(1, 20, 2030)), ("Theo", d(1, 20, 2030))]
    ports = [("Miami", t(12), t(15, 30), "Casual", "Bags dropped by noon, lunch on deck"), ("At sea", None, None, "Smart", "Pool, then dress up for dinner"), ("Cozumel, Mexico", t(8), t(16, 30), "Casual", None), ("Belize City, Belize", t(9), t(17), "Casual", "Small boats take you to shore"), ("Roatan, Honduras", t(8), t(17), "Tropical", None), ("At sea", None, None, "Formal", "Family photo night"), ("Private island", t(9), t(17), "White", "Bring beach towels from the cabin"), ("Miami", t(7), None, None, "Off the ship by 9:30")]
    exc = [(3, "Reef snorkel trip", "Cruise line", t(9), t(12, 30), 79, None, X), (3, "Tacos and market walk", "On our own", t(13, 15), t(15), 22, None, None), (4, "Cave tubing", "Local company", t(9, 45), t(15), 85, None, X), (5, "Sloth and monkey park", "Local company", t(9), t(12), 45, None, X), (5, "Zip line", "Cruise line", t(13), t(15, 45), 89, 2, None), (7, "Beach hut for the day", "Cruise line", t(9, 30), t(16), 35, None, None), (None, "Glass bottom boat", "Local company", None, None, 38, None, None)]
    din = [(1, "Main dining room", "Dinner", t(18), "Deck 4", None, None, X), (1, "Sail away party", "Activity", t(16), "Pool deck", None, None, X), (2, "Italian restaurant", "Dinner", t(19, 30), "Deck 11", 42, None, X), (2, "Broadway show", "Show", t(21), "Theater", None, None, X), (3, "Taco night", "Dinner", t(18, 30), "Deck 12", None, None, None), (4, "Comedy club", "Show", t(20, 30), "Deck 5", None, None, None), (5, "Ice show", "Show", t(20), "Deck 3", None, None, X), (6, "Spa morning", "Spa", t(10), "Deck 14", 149, 1, X), (6, "Steakhouse", "Dinner", t(19), "Deck 8", 58, 2, X), (6, "Trivia", "Activity", t(14), "Lounge", None, None, None), (7, "Farewell drinks", "Drinks", t(20), "Sky bar", 14, 2, None)]
    dr = [("Cocktail", 14, 1.5), ("Glass of wine", 12, 1), ("Beer", 9, 0.5), ("Coffee drink", 5.5, 1.5), ("Soda", 4, 1.5), ("Bottled water", 4, 1), ("Mocktail", 8, 0.5), ("Fresh juice", 5, 0.5)]
    ot = [("Wi-Fi, one device", 18, "Day", 1, X), ("Soda package for the kids", 13, "Day", 2, X), ("Photo package", 179, "Trip", 1, None), ("Dining package, 3 meals", 115, "Trip", 2, None), ("Laundry bag", 35, "Trip", 1, None)]
    cats = [("Excursions", 1150), ("Dining and shows", 480), ("Packages", 1450), ("Tips", 520), ("Shopping", 200), ("Clothes and gear", 180), ("Parking and rides", 170), ("Other", 150)]
    exp = [(d(12, 12, 2026), "Reef snorkel trip", "Excursions", 316), (d(1, 8), "Cave tubing", "Excursions", 340), (d(1, 9), "Italian restaurant", "Dining and shows", 168), (d(1, 16), "Swimsuits", "Clothes and gear", 96.4), (d(1, 22), "Spa morning", "Dining and shows", 149), (d(2, 2), "Sloth park deposit", "Excursions", 60), (d(2, 6), "Port parking", "Parking and rides", 135)]
    pays = [("Cruise deposit", d(8, 15, 2026), 500, X), ("Cruise, second payment", d(10, 15, 2026), 1200, X), ("Flights", d(11, 20, 2026), 880, X), ("Cruise, final payment", d(12, 6, 2026), 2140, X), ("Travel insurance", d(12, 6, 2026), 212, X), ("Hotel the night before", d(2, 20), 189, None), ("Pet sitter", d(3, 5), 240, None)]
    todo = [("Check passports", 120, X), ("Book excursions", 75, X), ("Check in online", 30, X), ("Book dinners and shows", 28, None), ("Order seasick tablets", 21, None), ("Print luggage tags", 10, None), ("Tell your bank you're traveling", 7, None), ("Fill prescriptions", 7, None), ("Hold the mail", 5, None), ("Download the ship's app", 3, None), ("Copy your passports", 2, None), ("Pack a carry-on for day one", 1, None)]
    g = lambda grp, l: [(n, w, grp, X if i < p else None) for l_, p in [l] for i, (n, w) in enumerate(l_)]
    pack = (g("Papers", ([("Passports", "Kim"), ("Boarding passes", "Kim"), ("Credit card and some cash", "Kim"), ("Insurance papers", "Lee")], 2)) + g("Clothes", ([("Swimsuits", "Everyone"), ("Cover-ups", "Everyone"), ("Formal night outfit", "Everyone"), ("Dinner outfits", "Everyone"), ("Walking shoes", "Everyone"), ("Light jacket", "Everyone")], 1))
            + g("Beach", ([("Reef-safe sunscreen", "Lee"), ("Sun hats and sunglasses", "Everyone"), ("Water shoes", "Everyone"), ("Snorkel masks", "Theo"), ("Waterproof phone pouch", "Nia")], 2)) + g("Cabin", ([("Magnetic hooks", "Lee"), ("Over-the-door organizer", "Lee"), ("Night light", "Nia"), ("Reusable water bottles", "Everyone")], 2)) + g("Health", ([("Seasick tablets", "Kim"), ("Medicines", "Kim"), ("After-sun lotion", "Lee"), ("Toothbrushes", "Everyone")], 0)) + g("Tech", ([("Chargers", "Lee"), ("Camera", "Theo"), ("Headphones", "Everyone")], 1)))
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Kim", "today": d(2, 10), "trip": "Western Caribbean", "ship": "Coral Star", "cabin": "9218, balcony", "sail": d(3, 6), "nights": 7, "book": "CS-48210", "cred": 100, "tips": 18, "trav": pad(trav, NP, 2), "ports": pad(ports, ND, 5), "exc": pad(exc, NX, 8), "din": pad(din, NS, 8), "drinks": pad(dr, NR, 3), "pkg": 58, "svc": 0.18, "ppl": 2, "other": pad(ot, NO, 5), "cats": cats, "payb": 5500, "exp": pad(exp, NE, 4), "pays": pad(pays, NY, 4), "todo": pad(todo, NT_, 3), "pack": pad(pack, NK, 4), "groups": ["Papers", "Clothes", "Beach", "Cabin", "Health", "Tech", None, None]}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your sail date, nights and who's coming. Passport dates are checked for you.", "2. Itinerary: type each port, when you arrive and when to be back on board.", "3. Excursions: plan each port. See how long you have to get back to the ship.", "4. Dining & Shows: every dinner, show and spa visit by day.", "5. Packages: find out if the drink package is worth it for you.", "6. Payments: due dates for the cruise, flights and hotel.", "7. Budget: set it, then log what you spend.", "8. Packing: a packing list, plus jobs with due dates."]
    tips = [("Ship time", "Use ship time for ports. It can be different from local time."), ("Back on board", "Less than 1.5 hours to spare turns red. The ship won't wait for private tours."), ("Payments", "Cruise fare, flights and hotels go on Payments. Budget adds the paid ones for you."), ("Passports", "Many places ask for 6 months left after you get home. Check the rules for your trip."), ("The example", "The ship, prices and times are made up."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: booked, paid or packed."), (SND_L, "Yellow: coming up, or still to book."), (WARN, "Red: late, too tight, or something to check.")]
    return C.start_tab(START, "CRUISE PLANNER & BUDGET", "Every port, payment and packed bag in one place.", steps, tips, colors, "Thank you for your purchase! Bon voyage.", SEA, COR, COR_L, COR)


def set_tab(data):
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Feb 10, 2027."), ("Cruise name", "trip", None, "Shown on the Dashboard."), ("Ship", "ship", None, "For your notes."), ("Cabin", "cabin", None, "For your notes."), ("Sail date", "sail", DATE_FMT, "The day you get on the ship."), ("Nights", "nights", "0", f"Up to {ND - 1}."), ("Booking number", "book", None, "For your notes."), ("Onboard credit", "cred", MONEY, "Money the cruise line gives you to spend on the ship."), ("Tips per person each day", "tips", MONEY, "Your cruise line lists this. Leave blank if it's already paid.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    put(f, TR0 - 1, "BCDE", ["Who's coming", "Name", "Passport ends", "Passport check"])
    for k in range(NP):
        r = TR0 + k
        put(f, r, "BCD", [f"Traveler {k + 1}", *data["trav"][k]])
        f += [cell(f"S{r}", f"=IF({key(f'C{r}')}=\"\",0,1)", "0"), cell(f"T{r}", f'=IF(OR(S{r}=0,$R$6=0,NOT({okd(f"D{r}")})),0,IF(INT(D{r})<$R$6+$R$7,3,IF(INT(D{r})<EDATE($R$6+$R$7,6),2,1)))', "0"), cell(f"E{r}", f'=IF(OR(S{r}=0,D{r}=""),"",IF(T{r}=0,"Check the dates",CHOOSE(T{r},"Good","Under 6 months left","Ends before you\'re home")))')]
    fm.append({"range": f"D{TR0}:D{TRZ}", "format": DATE_FMT})
    z = TRZ + 2
    put(f, z, "BCD", ["Your cruise", "", ""])
    vals = [f"=IF({okd('C6')},INT(C6),TODAY())", '=TRIM(C5&"")', f"=IF({okd('C10')},INT(C10),0)", f"=MIN({ND - 1},MAX(0,INT(N(C11))))", f"=SUM(S{TR0}:S{TRZ})", "=ROUND(MAX(0,N(C13)),2)", "=MAX(0,N(C14))", f'=COUNTIF(T{TR0}:T{TRZ},">1")']
    f += [cell(f"R{4 + i}", v, DATE_FMT if i == 0 else "0") for i, v in enumerate(vals)]
    f += [cell(f"B{z + 1}", "Home again"), cell(f"C{z + 1}", '=IF(OR(R6=0,R7=0),"",R6+R7)', DATE_FMT), cell(f"D{z + 1}", "The day you get off the ship."), cell(f"B{z + 2}", "Travelers"), cell(f"C{z + 2}", "=R8", "0"), cell(f"D{z + 2}", "Counted from the names above."), cell(f"B{z + 3}", "Tips for the whole cruise"), cell(f"C{z + 3}", "=ROUND(R10*R8*R7,2)", M0), cell(f"D{z + 3}", "Tips x travelers x nights.")]
    e = f"E{TR0}:E{TRZ}"
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": SEA, "grid_rows": z + 5, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 32, "C": 26, "D": 52, "E": 26, "F": 2.5, "R": 10, "S": 5, "T": 5}, "hidden_columns": ["R", "S", "T"], "section_bars": [title("B2:E2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_date("C10"), cf("C10:C11", 'C10=""', WARN), cf("C11", f'AND($C$11<>"",OR(NOT(ISNUMBER($C$11)),N($C$11)<1,N($C$11)>{ND - 1}))', WARN), bad_input("C13:C14"), bad_date(f"D{TR0}:D{TRZ}"), eq(e, "Good", GOOD), eq(e, "Under 6 months left", SND_L), cf(e, f'$E{TR0}<>""', WARN)],
            "fills": [{"range": "B4:D4", "color": SND_L}, {"range": f"B{TR0 - 1}:E{TR0 - 1}", "color": SND_L}, {"range": e, "color": CALC}, {"range": f"B{z}:D{z}", "color": SEA}, {"range": f"C{z + 1}:C{z + 3}", "color": CALC}], "borders": [{"range": "B4:D14", "color": BORDER}, {"range": f"B{TR0 - 1}:E{TRZ}", "color": BORDER}, {"range": f"B{z}:D{z + 3}", "color": BORDER, "inner_vertical": False}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B{TR0 - 1}:E{TR0 - 1}", 10, None, "center"), bold("B5:B14", 10), bold("C5:C14", 11, COR, "center"), note("D5:D14", 9), bold(f"B{TR0}:B{TRZ}", 10), bold(f"C{TR0}:C{TRZ}", 11, COR, "center"), {"range": f"D{TR0}:D{TRZ}", "align": "center"}, bold(e, 10, None, "center"), bold(f"B{z}", 10, WHITE, "left"), bold(f"B{z + 1}:B{z + 3}", 10), bold(f"C{z + 1}:C{z + 3}", 12, None, "center"), note(f"D{z + 1}:D{z + 3}", 9)]}


def it_tab(data):
    S0, N_ = V["SAIL"], V["NT"]
    f = [cell("B3", 'One row for each day. Type "At sea" for sea days, and use ship time.')]
    put(f, 5, "BCDEFGHIJK", ["Day", "Date", "Port", "Arrive", "Back on board", "What to wear", "Notes", "Hours in port", "Plans", "Kind of day"])
    for k in range(ND):
        r = F0 + k
        put(f, r, "DEFGH", data["ports"][k])
        kk = key(f"D{r}")
        f += [cell(f"B{r}", f'=IF(AND({N_}>0,{k}<={N_}),{k + 1},"")', "0"), cell(f"C{r}", f'=IF(OR(B{r}="",{S0}=0),"",{S0}+{k})', "ddd, mmm d"),
              cell(f"S{r}", f'=IF(B{r}="",0,IF({kk}="",1,IF(B{r}=1,2,IF(B{r}={N_}+1,3,IF({kk}="at sea",4,5)))))', "0"), cell(f"I{r}", f'=IF(AND(B{r}<>"",ISNUMBER(E{r}),ISNUMBER(F{r})),IF(F{r}>E{r},ROUND(ROUND((F{r}-E{r})*24,4),1),""),"")', "0.0"),
              cell(f"J{r}", f'=IF(B{r}="","",COUNTIFS({ex("S")},B{r},{ex("T")},">0")+COUNTIFS({di("S")},B{r},{di("T")},">0"))', "0"), cell(f"K{r}", f'=IF(S{r}=0,"",CHOOSE(S{r},"Add a port","Sail away","Home","Sea day","Port day"))')]
    z = DZ + 2
    f += [cell(f"B{z}", f'=COUNTIF(S{F0}:S{DZ},5)&IF(COUNTIF(S{F0}:S{DZ},5)=1," port day and "," port days and ")&COUNTIF(S{F0}:S{DZ},4)&IF(COUNTIF(S{F0}:S{DZ},4)=1," sea day."," sea days.")')]
    s = f"K{F0}:K{DZ}"
    return {"name": IT_T, "columns": [], "hide_gridlines": True, "tab_color": COR, "grid_rows": z + 19, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 7, "C": 15, "D": 26, "E": 13, "F": 15, "G": 16, "H": 40, "I": 14, "J": 9, "K": 14, "L": 2.5, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:K2", "ITINERARY"), sub(f"B{z + 1}:H{z + 1}", "HOURS IN EACH PORT", "left", SND_L)], "formulas": f, "row_heights": {str(r): 25 for r in range(F0, DZ + 1)},
            "conditional_formats": [eq(s, "Port day", SND), eq(s, "Sea day", SEA_L), eq(s, "Sail away", GOOD), eq(s, "Home", GOOD), eq(s, "Add a port", WARN), cf(f"D{F0}:H{DZ}", f'AND($B{F0}="",D{F0}<>"")', WARN), cf(f"E{F0}:F{DZ}", f'AND(E{F0}<>"",NOT(ISNUMBER(E{F0})))', WARN), cf(f"F{F0}:F{DZ}", f"AND(ISNUMBER($E{F0}),ISNUMBER($F{F0}),N($F{F0})<=N($E{F0}))", WARN)],
            "fills": [{"range": "B5:H5", "color": SEA}, {"range": "I5:K5", "color": COR}, {"range": f"B{F0}:C{DZ}", "color": CALC}, {"range": f"I{F0}:K{DZ}", "color": CALC}], "borders": [{"range": f"B5:K{DZ}", "color": BORDER}], "number_formats": [{"range": f"E{F0}:F{DZ}", "format": TM}],
            "text_styles": [note("B3", 10), head("B5:K5"), bold(f"B{F0}:B{DZ}", 11, COR, "center"), {"range": f"C{F0}:C{DZ}", "align": "center"}, bold(f"D{F0}:D{DZ}", 11), {"range": f"E{F0}:G{DZ}", "align": "center"}, note(f"H{F0}:H{DZ}", 9), {"range": f"I{F0}:J{DZ}", "align": "center"}, bold(s, 10, None, "center"), bold(f"B{z}", 11, COR)],
            "charts": [{"type": "bar", "anchor": f"B{z + 2}", "data": f"{IT_T}!I5:I{DZ}", "categories": f"{IT_T}!D{F0}:D{DZ}", "width": 21, "height": 7.5, "colors": [SEA], "legend": False}]}


def plan_rows(f, r, k, day, nm, price, ppl, booked):
    """Shared logic: S valid day, T 0 none/1 to book/2 booked, U total, W date."""
    S0, N_ = V["SAIL"], V["NT"]
    f += [cell(f"T{r}", f'=IF({key(f"{nm}{r}")}="",0,IF({tick(f"{booked}{r}")},2,1))', "0"), cell(f"S{r}", f"=IF(AND(T{r}>0,{N_}>0,N({day}{r})>=1,N({day}{r})<{N_}+2),INT({day}{r}),0)", "0"),
          cell(f"U{r}", f"=IF(T{r}=0,0,ROUND(MAX(0,N({price}{r}))*IF(ISNUMBER({ppl}{r}),MAX(0,{ppl}{r}),{V['NP']}),2))", "0"), cell(f"W{r}", f"=IF(OR(S{r}=0,{S0}=0),0,{S0}+S{r}-1)", "0")]


def status(r, day):
    return f'=IF(T{r}=0,"",IF(S{r}=0,IF(N({day}{r})=0,"Idea","Check the day"),IF(AND(W{r}>0,W{r}<{V["TD"]}),"Past",IF(T{r}=2,"Booked","Book it"))))'


def side(f, c0, labels, r0, keycol, z):
    """count / booked / cost for each label"""
    a, b, c, d = c0
    for k, n in enumerate(labels):
        r = r0 + k
        t = f'"{n.lower()}"'
        f += [cell(f"{a}{r}", n), cell(f"{b}{r}", f'=COUNTIFS($V${F0}:$V${z},{t},$S${F0}:$S${z},">0")', "0"), cell(f"{c}{r}", f'=COUNTIFS($V${F0}:$V${z},{t},$S${F0}:$S${z},">0",$T${F0}:$T${z},2)', "0"), cell(f"{d}{r}", f'=ROUND(SUMIFS($U${F0}:$U${z},$V${F0}:$V${z},{t},$S${F0}:$S${z},">0"),2)', M0)]
    r = r0 + len(labels)
    f += [cell(f"{a}{r}", "Everything"), cell(f"{b}{r}", f'=COUNTIF($S${F0}:$S${z},">0")', "0"), cell(f"{c}{r}", f'=COUNTIFS($S${F0}:$S${z},">0",$T${F0}:$T${z},2)', "0"), cell(f"{d}{r}", f'=ROUND(SUMIF($S${F0}:$S${z},">0",$U${F0}:$U${z}),2)', M0)]
    return r


ST_CF = lambda s: [eq(s, "Booked", GOOD), eq(s, "Book it", SND_L), eq(s, "Idea", SEA_L), eq(s, "Past", "E7ECEC"), eq(s, "Check the day", WARN)]


def ex_tab(data):
    f = [cell("B3", "Leave the day blank for ideas. Leave People blank if everyone is going.")]
    put(f, 5, "BCDEFGHIJKLM", ["Day", "What", "Booked with", "Starts", "Ends", "Price each", "People", "Booked", "Port", "Total", "Hours to spare", "Status"])
    for k in range(NX):
        r = F0 + k
        put(f, r, "BCDEFGHI", data["exc"][k])
        plan_rows(f, r, k, "B", "C", "G", "H", "I")
        f += [cell(f"V{r}", f"={key(f'D{r}')}"), cell(f"J{r}", f'=IF(S{r}=0,"",TRIM(INDEX({it("D")},S{r})&""))'), cell(f"K{r}", f'=IF(T{r}=0,"",U{r})', M0), cell(f"L{r}", f'=IF(S{r}=0,"",IF(AND(ISNUMBER(F{r}),ISNUMBER(INDEX({it("F")},S{r}))),ROUND(ROUND((INDEX({it("F")},S{r})-F{r})*24,4),1),""))', "0.0"), cell(f"M{r}", status(r, "B"))]
    put(f, 5, "OPQR", ["Booked with", "Plans", "Booked", "Cost"])
    z = side(f, "OPQR", WITH, F0, "V", XZ)
    f.append(cell(f"O{z + 1}", "Ideas without a day don't count in the cost."))
    s, hid = f"M{F0}:M{XZ}", list("STUVW")
    return {"name": EX_T, "columns": [], "hide_gridlines": True, "tab_color": SEA, "grid_rows": XZ + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 7, "C": 28, "D": 16, "E": 11, "F": 11, "G": 11, "H": 9, "I": 9, "J": 22, "K": 11, "L": 14, "M": 14, "N": 3, "O": 18, "P": 10, "Q": 10, "R": 12}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:M2", "EXCURSIONS"), sub("O2:R2", "AT A GLANCE", "center", SND), sub(f"O{z + 3}:R{z + 3}", "COST BY WHO YOU BOOK WITH", "left", SEA_L)], "formulas": f,
            "conditional_formats": ST_CF(s) + [bad_input(f"B{F0}:B{XZ}"), bad_input(f"G{F0}:H{XZ}"), cf(f"E{F0}:F{XZ}", f'AND(E{F0}<>"",NOT(ISNUMBER(E{F0})))', WARN), cf(f"L{F0}:L{XZ}", f'AND($L{F0}<>"",N($L{F0})<1.5)', WARN), cf(f"L{F0}:L{XZ}", f'$L{F0}<>""', GOOD), cf(f"D{F0}:D{XZ}", f'AND($V{F0}<>"",ISNA(MATCH($V{F0},{arr(WITH)},0)))', WARN)],
            "fills": [{"range": "B5:I5", "color": SEA}, {"range": "J5:M5", "color": COR}, {"range": f"J{F0}:M{XZ}", "color": CALC}, {"range": "O5:R5", "color": COR}, {"range": f"O{F0}:R{z - 1}", "color": CALC}, {"range": f"O{z}:R{z}", "color": SND}], "borders": [{"range": f"B5:M{XZ}", "color": BORDER}, {"range": f"O5:R{z}", "color": BORDER}],
            "validations": [{"range": f"D{F0}:D{XZ}", "type": "list", "values": WITH, "strict": False}, {"range": f"I{F0}:I{XZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"E{F0}:F{XZ}", "format": TM}, {"range": f"G{F0}:G{XZ}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:M5"), head("O5:R5"), bold(f"B{F0}:B{XZ}", 10, COR, "center"), bold(f"C{F0}:C{XZ}", 10), {"range": f"D{F0}:H{XZ}", "align": "center"}, bold(f"I{F0}:I{XZ}", 12, SEA, "center"), {"range": f"J{F0}:K{XZ}", "align": "center"}, bold(f"L{F0}:M{XZ}", 10, None, "center"), bold(f"O{F0}:O{z}", 10), {"range": f"P{F0}:R{z - 1}", "align": "center"}, bold(f"P{z}:R{z}", 10, None, "center"), note(f"O{z + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"O{z + 4}", "data": f"{EX_T}!R5:R{z - 1}", "categories": f"{EX_T}!O{F0}:O{z - 1}", "width": 9.5, "height": 7, "colors": [COR], "legend": False}]}


def di_tab(data):
    f = [cell("B3", "Dinners, shows and anything else on the ship. Leave Price blank if it's included.")]
    put(f, 5, "BCDEFGHIJKL", ["Day", "What", "Type", "Time", "Where", "Price each", "People", "Booked", "Date", "Total", "Status"])
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEFGHI", data["din"][k])
        plan_rows(f, r, k, "B", "C", "G", "H", "I")
        f += [cell(f"V{r}", f"={key(f'D{r}')}"), cell(f"J{r}", f'=IF(W{r}=0,"",W{r})', "ddd, mmm d"), cell(f"K{r}", f'=IF(T{r}=0,"",IF(U{r}=0,"Included",U{r}))', M0), cell(f"L{r}", status(r, "B"))]
    put(f, 5, "NOPQ", ["Type", "Plans", "Booked", "Cost"])
    z = side(f, "NOPQ", KINDS, F0, "V", SZ)
    f.append(cell(f"N{z + 1}", "Ideas without a day don't count in the cost."))
    s, hid = f"L{F0}:L{SZ}", list("STUVW")
    return {"name": DI_T, "columns": [], "hide_gridlines": True, "tab_color": SND, "grid_rows": SZ + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 7, "C": 28, "D": 13, "E": 12, "F": 18, "G": 11, "H": 9, "I": 9, "J": 14, "K": 12, "L": 14, "M": 3, "N": 18, "O": 10, "P": 10, "Q": 12, "R": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:L2", "DINING & SHOWS"), sub("N2:Q2", "AT A GLANCE", "center", SND), sub(f"N{z + 3}:Q{z + 3}", "PLANS AND BOOKED", "left", COR_L)], "formulas": f,
            "conditional_formats": ST_CF(s) + [bad_input(f"B{F0}:B{SZ}"), bad_input(f"G{F0}:H{SZ}"), cf(f"E{F0}:E{SZ}", f'AND($E{F0}<>"",NOT(ISNUMBER($E{F0})))', WARN), cf(f"D{F0}:D{SZ}", f'AND($V{F0}<>"",ISNA(MATCH($V{F0},{arr(KINDS)},0)))', WARN)],
            "fills": [{"range": "B5:I5", "color": SEA}, {"range": "J5:L5", "color": COR}, {"range": f"J{F0}:L{SZ}", "color": CALC}, {"range": "N5:Q5", "color": COR}, {"range": f"N{F0}:Q{z - 1}", "color": CALC}, {"range": f"N{z}:Q{z}", "color": SND}], "borders": [{"range": f"B5:L{SZ}", "color": BORDER}, {"range": f"N5:Q{z}", "color": BORDER}],
            "validations": [{"range": f"D{F0}:D{SZ}", "type": "list", "values": KINDS, "strict": False}, {"range": f"I{F0}:I{SZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"E{F0}:E{SZ}", "format": TM}, {"range": f"G{F0}:G{SZ}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("N5:Q5"), bold(f"B{F0}:B{SZ}", 10, COR, "center"), bold(f"C{F0}:C{SZ}", 10), {"range": f"D{F0}:H{SZ}", "align": "center"}, bold(f"I{F0}:I{SZ}", 12, SEA, "center"), {"range": f"J{F0}:K{SZ}", "align": "center"}, bold(s, 10, None, "center"), bold(f"N{F0}:N{z}", 10), {"range": f"O{F0}:Q{z - 1}", "align": "center"}, bold(f"O{z}:Q{z}", 10, None, "center"), note(f"N{z + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"N{z + 4}", "data": f"{DI_T}!O5:P{z - 1}", "categories": f"{DI_T}!N{F0}:N{z - 1}", "width": 9.5, "height": 7, "colors": [SND, SEA]}]}


def pa_tab(data):
    N_ = V["NT"]
    f = [cell("B3", "Type the ship's prices and what one person would really drink in a day.")]
    put(f, 5, "BCDE", ["Drink", "Price", "How many a day", "Cost a day"])
    for k in range(NR):
        r = F0 + k
        put(f, r, "BCD", data["drinks"][k])
        f.append(cell(f"E{r}", f'=IF(OR(N(C{r})<=0,N(D{r})<=0),"",ROUND(C{r}*D{r},2))', MONEY))
    z = RZ + 1
    f += [cell(f"B{z}", "One person, one day"), cell(f"D{z}", f'=ROUND(SUMIFS(D{F0}:D{RZ},D{F0}:D{RZ},">0",C{F0}:C{RZ},">0"),2)', "0.0"), cell(f"E{z}", f"=ROUND(SUM(E{F0}:E{RZ}),2)", MONEY)]
    put(f, 5, "GH", ["Drink package", "Yours"])
    put(f, 6, "GH", ["Package price per person, per day", data["pkg"]])
    put(f, 7, "GH", ["Service charge", data["svc"]])
    put(f, 8, "GH", ["People buying it", data["ppl"]])
    for r, lab in zip(range(9, 14), ["Package, with service charge", "Paying by the drink, with service charge", "Difference per person, per day", "Difference for the whole cruise", "Drinks a day to break even"]):
        f.append(cell(f"G{r}", lab))
    sv = "(1+MAX(0,N(H7)))"
    f += [cell("H9", f"=ROUND(MAX(0,N(H6))*{sv},2)", MONEY), cell("H10", f"=ROUND(E{z}*{sv},2)", MONEY), cell("H11", "=ROUND(H10-H9,2)", "$#,##0.00;-$#,##0.00"), cell("H12", f"=ROUND(H11*MAX(0,N(H8))*{N_},2)", MN), cell("H13", f'=IF(OR(E{z}=0,H9=0),"",ROUNDUP(ROUND(N(H6)/(E{z}/D{z}),4),0))', "0"),
          cell("G15", f'=IF(OR(E{z}=0,H9=0),"Add your drinks and the package price to see the answer.",IF(H11>0,"The package is worth it. You\'d save about "&TEXT(H11,"$#,##0")&" a person each day.",IF(H11=0,"It costs the same either way.","Pay by the drink. The package costs about "&TEXT(-H11,"$#,##0")&" more a person each day.")))'), cell("G16", "Rules differ. Some lines need every adult in a cabin to buy it.")]
    a = z + 3
    put(f, a + 1, "BCDEFGH", ["Other extras", "Price", "Per day or trip", "People", None, "Buying it", "Total"])
    for k in range(NO):
        r = a + 2 + k
        n, p, per, q, b = data["other"][k]
        put(f, r, "BCDEG", [n, p, per, q, b])
        f += [cell(f"S{r}", f'=IF({key(f"B{r}")}="",0,ROUND(MAX(0,N(C{r}))*IF(LEFT({key(f"D{r}")},1)="d",{N_},1)*IF(ISNUMBER(E{r}),MAX(0,E{r}),1),2))', "0"), cell(f"H{r}", f'=IF({key(f"B{r}")}="","",S{r})', M0), cell(f"T{r}", f"=IF({tick(f'G{r}')},S{r},0)", "0")]
    y = a + 2 + NO
    f += [cell(f"B{y}", "Extras you're buying"), cell(f"H{y}", f"=ROUND(SUM(T{a + 2}:T{y - 1}),2)", M0), cell(f"B{y + 1}", "Drink package for everyone buying it"), cell(f"H{y + 1}", f"=ROUND(H9*MAX(0,N(H8))*{N_},2)", M0), cell(f"B{y + 2}", "All packages"), cell(f"H{y + 2}", f"=ROUND(H{y}+H{y + 1},2)", M0), cell(f"B{y + 3}", "Not buying the drink package? Set People buying it to 0.")]
    data["_y"] = y
    return {"name": PA_T, "columns": [], "hide_gridlines": True, "tab_color": COR, "grid_rows": y + 5, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 34, "C": 12, "D": 17, "E": 13, "F": 3, "G": 42, "H": 15, "I": 3, "J": 14, "K": 14, "L": 14, "M": 14, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:E2", "WHAT YOU'D DRINK"), sub("G2:H2", "IS THE PACKAGE WORTH IT?", "center", SND), sub(f"B{a}:H{a}", "OTHER PACKAGES", "left", COR_L), sub("J2:M2", "WHAT EACH DRINK COSTS YOU A DAY", "center", SEA_L)], "formulas": f,
            "conditional_formats": [bad_input(f"C{F0}:D{RZ}"), bad_input("H6:H8"), cf("H11:H12", "N($H$11)>0", GOOD), cf("H11:H12", "N($H$11)<0", SND_L), bad_input(f"C{a + 2}:C{y - 1}"), bad_input(f"E{a + 2}:E{y - 1}"), cf(f"B{a + 2}:H{y - 1}", f'AND($G{a + 2}<>"",$G{a + 2}<>FALSE)', GOOD)],
            "fills": [{"range": "B5:E5", "color": SEA}, {"range": f"E{F0}:E{RZ}", "color": CALC}, {"range": f"B{z}:E{z}", "color": SND}, {"range": "G5:H5", "color": COR}, {"range": "G9:H13", "color": CALC}, {"range": f"B{a + 1}:H{a + 1}", "color": SEA}, {"range": f"H{a + 2}:H{y - 1}", "color": CALC}, {"range": f"B{y}:H{y + 1}", "color": CALC}, {"range": f"B{y + 2}:H{y + 2}", "color": SND}],
            "borders": [{"range": f"B5:E{z}", "color": BORDER}, {"range": "G5:H13", "color": BORDER}, {"range": f"B{a + 1}:H{y - 1}", "color": BORDER}, {"range": f"B{y}:H{y + 2}", "color": BORDER, "inner_vertical": False}], "validations": [{"range": f"D{a + 2}:D{y - 1}", "type": "list", "values": ["Day", "Trip"], "strict": False}, {"range": f"G{a + 2}:G{y - 1}", "type": "list", "values": [TICK], "strict": False}],
            "number_formats": [{"range": f"C{F0}:C{RZ}", "format": MONEY}, {"range": "H6", "format": MONEY}, {"range": "H7", "format": "0%"}, {"range": f"C{a + 2}:C{y - 1}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:E5"), head("G5:H5"), bold(f"B{F0}:B{z}", 10), {"range": f"C{F0}:E{RZ}", "align": "center"}, bold(f"D{z}:E{z}", 10, None, "center"), bold("G6:G13", 10), bold("H6:H8", 11, COR, "center"), bold("H9:H13", 11, None, "center"), bold("G15", 11, COR), note("G16", 9), head(f"B{a + 1}:H{a + 1}"), bold(f"B{a + 2}:B{y + 2}", 10), {"range": f"C{a + 2}:E{y - 1}", "align": "center"}, bold(f"G{a + 2}:G{y - 1}", 12, SEA, "center"), bold(f"H{a + 2}:H{y + 2}", 10, None, "center"), note(f"B{y + 3}", 9)],
            "charts": [{"type": "bar", "anchor": "J4", "data": f"{PA_T}!E5:E{RZ}", "categories": f"{PA_T}!B{F0}:B{RZ}", "width": 10.5, "height": 7.5, "colors": [SEA], "legend": False}]}


def py_tab(data):
    TD = V["TD"]
    f = [cell("B3", "The big payments you make before you sail. Tick each one when it's paid.")]
    put(f, 5, "BCDEFG", ["What", "Due", "Amount", "Paid", "Still to pay", "Status"])
    for k in range(NY):
        r = F0 + k
        put(f, r, "BCDE", data["pays"][k])
        f += [cell(f"S{r}", f'=IF({key(f"B{r}")}="",0,IF({tick(f"E{r}")},2,1))', "0"), cell(f"T{r}", f"=IF({okd(f'C{r}')},INT(C{r}),0)", "0"), cell(f"U{r}", f"=IF(S{r}=0,0,ROUND(MAX(0,N(D{r})),2))", "0"), cell(f"F{r}", f'=IF(S{r}=0,"",IF(S{r}=2,0,U{r}))', MONEY), cell(f"G{r}", f'=IF(S{r}=0,"",IF(S{r}=2,"Paid",IF(T{r}=0,"Add a date",IF(T{r}<{TD},"Late",{soon(f"T{r}")}))))'), cell(f"V{r}", f"=IF(AND(S{r}=1,T{r}>0,T{r}<{TD}),1,0)", "0")]
    put(f, 5, "IJ", ["So far", "Amount"])
    f += [cell("I6", "Paid"), cell("J6", f"=ROUND(SUMIFS(U{F0}:U{YZ},S{F0}:S{YZ},2),2)", M0), cell("I7", "Still to pay"), cell("J7", f"=ROUND(SUMIFS(U{F0}:U{YZ},S{F0}:S{YZ},1),2)", M0), cell("I8", "All payments"), cell("J8", "=ROUND(J6+J7,2)", M0), cell("I9", "Progress"), cell("J9", f'=IF(J8=0,"",TEXT(J6/J8,"0%"))'), cell("V4", f"=SUM(V{F0}:V{YZ})", "0")]
    s = f"G{F0}:G{YZ}"
    return {"name": PY_T, "columns": [], "hide_gridlines": True, "tab_color": SEA, "grid_rows": YZ + 1, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 32, "C": 15, "D": 14, "E": 9, "F": 14, "G": 15, "H": 3, "I": 22, "J": 16, "K": 14, "L": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": list("STUV"), "section_bars": [title("B2:G2", "PAYMENTS"), sub("I2:K2", "SO FAR", "center", SND), sub("I11:K11", "PAID AND STILL TO PAY", "left", SEA_L)], "formulas": f,
            "conditional_formats": [bad_date(f"C{F0}:C{YZ}"), bad_input(f"D{F0}:D{YZ}"), eq(s, "Paid", GOOD), eq(s, "Late", WARN), eq(s, "Add a date", WARN), eq(s, "Today", SND), cf(s, f'LEFT($G{F0},2)="In"', SND_L), eq(s, "Tomorrow", SND)],
            "fills": [{"range": "B5:E5", "color": SEA}, {"range": "F5:G5", "color": COR}, {"range": f"F{F0}:G{YZ}", "color": CALC}, {"range": "I5:J5", "color": COR}, {"range": "I6:J7", "color": CALC}, {"range": "I8:J8", "color": SND}, {"range": "I9:J9", "color": SND_L}], "borders": [{"range": f"B5:G{YZ}", "color": BORDER}, {"range": "I5:J9", "color": BORDER}], "validations": [{"range": f"E{F0}:E{YZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"C{F0}:C{YZ}", "format": DATE_FMT}, {"range": f"D{F0}:D{YZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:G5"), head("I5:J5"), bold(f"B{F0}:B{YZ}", 10), {"range": f"C{F0}:D{YZ}", "align": "center"}, bold(f"E{F0}:E{YZ}", 12, SEA, "center"), {"range": f"F{F0}:F{YZ}", "align": "center"}, bold(s, 10, None, "center"), bold("I6:I9", 10), bold("J6:J9", 11, None, "center")],
            "charts": [{"type": "bar", "anchor": "I12", "data": f"{PY_T}!J5:J7", "categories": f"{PY_T}!I6:I7", "width": 10, "height": 7, "colors": [SEA], "legend": False}]}


def bu_tab(data):
    f = [cell("B3", "Cruise fare, flights and hotels go on Payments. Paid ones are added here for you.")]
    put(f, 5, "BCDE", ["Date", "What", "Category", "Amount"])
    for k in range(NE):
        put(f, F0 + k, "BCDE", data["exp"][k])
        f.append(cell(f"S{F0 + k}", f"={key(f'D{F0 + k}')}"))
    put(f, 5, "GHIJK", ["Category", "Budget", "Spent", "Left", "Progress"])
    for k in range(NC + 1):
        r, p = F0 + k, k == NC
        put(f, r, "GH", ("Payments", data["payb"]) if p else data["cats"][k])
        w = lambda x: f'=IF({key(f"G{r}")}="","",{x})'
        f += [cell(f"I{r}", f"={PY}!J6" if p else w(f"ROUND(SUMIFS($E${F0}:$E${EZ},$S${F0}:$S${EZ},{esc(key(f'G{r}'))}),2)"), M0), cell(f"J{r}", w(f"ROUND(MAX(0,N(H{r}))-I{r},2)"), MN), cell(f"K{r}", w(f'IF(N(H{r})<=0,"",{bar10(f"I{r}/H{r}")})'))]
    z = CZ + 2
    a = z + 2
    P, N_ = V["NP"], V["NT"]
    f += [cell(f"G{z}", "Whole cruise"), cell(f"H{z}", f'=ROUND(SUMIF(H{F0}:H{CZ + 1},">0"),2)', M0), cell(f"I{z}", f"=ROUND(SUM(E{F0}:E{EZ})+I{CZ + 1},2)", M0), cell(f"J{z}", f"=ROUND(H{z}-I{z},2)", MN), cell(f"K{z}", f'=IF(H{z}=0,"",{bar10(f"I{z}/H{z}")})')]
    src = [("Payments", f"={PY}!J8", "From Payments"), ("Excursions", f"={EX}!R{F0 + len(WITH)}", "From Excursions"), ("Dining and shows", f"={DI}!Q{F0 + len(KINDS)}", "From Dining & Shows"), ("Packages", f"={PA}!H{data['_y'] + 2}", "From Packages"), ("Tips", f"={SET}!C{TRZ + 5}", "From Setup")]
    put(f, a, "GH", ["What your plan costs", "Amount"])
    for k, (n, x, w) in enumerate(src):
        f += [cell(f"G{a + 1 + k}", n), cell(f"H{a + 1 + k}", x, M0), cell(f"I{a + 1 + k}", w)]
    b = a + 6
    f += [cell(f"G{b}", "Onboard credit"), cell(f"H{b}", f"=-{V['CRED']}", MN), cell(f"I{b}", "From Setup"), cell(f"G{b + 1}", "Planned so far"), cell(f"H{b + 1}", f"=ROUND(SUM(H{a + 1}:H{b}),2)", MN), cell(f"I{b + 1}", "Add shopping and extras to this"),
          cell(f"G{b + 2}", "Per person"), cell(f"H{b + 2}", f'=IF({P}=0,"",ROUND(H{b + 1}/{P},2))', MN), cell(f"G{b + 3}", "Per person, per night"), cell(f"H{b + 3}", f'=IF({P}*{N_}=0,"",ROUND(H{b + 1}/{P}/{N_},2))', MN), cell(f"G{b + 4}", "Paid for something twice in the plan? Take it off Payments or Packages.")]
    return {"name": BU_T, "columns": [], "hide_gridlines": True, "tab_color": SND, "grid_rows": EZ + 1, "grid_cols": 19, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 15, "C": 30, "D": 20, "E": 13, "F": 3, "G": 24, "H": 12, "I": 12, "J": 12, "K": 18, "L": 2.5, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:K2", "CRUISE BUDGET"), sub(f"G{b + 6}:K{b + 6}", "BUDGET AND SPENT", "left", COR_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{EZ}"), cf(f"E{F0}:E{EZ}", f'OR(AND($E{F0}<>"",NOT(ISNUMBER($E{F0}))),AND($E{F0}="",$C{F0}<>""))', WARN), cf(f"D{F0}:D{EZ}", f'AND(ISNUMBER($E{F0}),SUMPRODUCT((LOWER(TRIM($G${F0}:$G${CZ}&""))=$S{F0})*($G${F0}:$G${CZ}<>""))=0)', WARN), bad_input(f"H{F0}:H{CZ + 1}"), cf(f"J{F0}:J{z}", f"N($J{F0})<0", WARN)],
            "fills": [{"range": "B5:E5", "color": SEA}, {"range": "G5:K5", "color": COR}, {"range": f"I{F0}:K{CZ + 1}", "color": CALC}, {"range": f"G{CZ + 1}", "color": CALC}, {"range": f"G{z}:K{z}", "color": SND}, {"range": f"G{a}:H{a}", "color": SEA}, {"range": f"G{a + 1}:H{b}", "color": CALC}, {"range": f"G{b + 1}:H{b + 1}", "color": SND}, {"range": f"G{b + 2}:H{b + 3}", "color": SND_L}], "borders": [{"range": f"B5:E{EZ}", "color": BORDER}, {"range": f"G5:K{z}", "color": BORDER}, {"range": f"G{a}:H{b + 3}", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": f"D{F0}:D{EZ}", "type": "list_range", "source": f"{BU}!$G${F0}:$G${CZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{EZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{EZ}", "format": MONEY}, {"range": f"H{F0}:H{CZ + 1}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:E5"), head("G5:K5"), {"range": f"B{F0}:B{EZ}", "align": "center"}, bold(f"C{F0}:C{EZ}", 10), {"range": f"D{F0}:D{EZ}", "align": "center"}, bold(f"E{F0}:E{EZ}", 10, COR, "center"), bold(f"G{F0}:G{z}", 10), {"range": f"H{F0}:J{CZ + 1}", "align": "center"}, bold(f"H{z}:J{z}", 10, None, "center"), bold(f"K{F0}:K{z}", 10, SEA), head(f"G{a}:H{a}"), bold(f"G{a + 1}:G{b + 3}", 10), bold(f"H{a + 1}:H{b + 3}", 11, None, "center"), note(f"I{a + 1}:I{b + 1}", 9), note(f"G{b + 4}", 9)],
            "charts": [{"type": "bar", "anchor": f"G{b + 7}", "data": f"{BU_T}!H5:I{CZ}", "categories": f"{BU_T}!G{F0}:G{CZ}", "width": 14.5, "height": 7.5, "colors": [SND, SEA]}]}


def pk_tab(data):
    TD, S0 = V["TD"], V["SAIL"]
    f = []
    put(f, 5, "BCDE", ["Item", "Who", "Group", "Packed"])
    for k in range(NK):
        r = F0 + k
        put(f, r, "BCDE", data["pack"][k])
        f += [cell(f"S{r}", f'=IF({key(f"B{r}")}="",0,IF({tick(f"E{r}")},2,1))', "0"), cell(f"T{r}", f"={key(f'D{r}')}")]
    put(f, 5, "GHIJK", ["Before you sail", "Days before", "Done", "Due", "Status"])
    for k in range(NT_):
        r = F0 + k
        put(f, r, "GHI", data["todo"][k])
        f += [cell(f"U{r}", f'=IF({key(f"G{r}")}="",0,IF({tick(f"I{r}")},2,1))', "0"), cell(f"V{r}", f"=IF(OR(U{r}=0,{S0}=0,NOT(ISNUMBER(H{r}))),0,{S0}-INT(H{r}))", "0"), cell(f"J{r}", f'=IF(V{r}=0,"",V{r})', "mmm d"), cell(f"K{r}", f'=IF(U{r}=0,"",IF(U{r}=2,"Done",IF(V{r}=0,"Any time",IF(V{r}<{TD},"Late",{soon(f"V{r}")}))))'), cell(f"W{r}", f'=IF(U{r}=1,IF(V{r}=0,99999,V{r})*1000+{k + 1},"")', "0")]
    for k in range(NY):
        r, p = F0 + NT_ + k, F0 + k
        f.append(cell(f"W{r}", f'=IF({PY}!S{p}=1,IF({PY}!T{p}=0,99999,{PY}!T{p})*1000+{NT_ + k + 1},"")', "0"))
    put(f, 5, "MNO", ["Group", "Packed", "Progress"])
    for k in range(NG):
        r = F0 + k
        kk = key(f"M{r}")
        put(f, r, "M", [data["groups"][k]])
        n = lambda m: f'COUNTIFS($S${F0}:$S${KZ},"{m}",$T${F0}:$T${KZ},{esc(kk)})'
        f += [cell(f"X{r}", f'=IF({kk}="",0,{n(">0")})', "0"), cell(f"Y{r}", f'=IF({kk}="",0,{n("=2")})', "0"), cell(f"N{r}", f'=IF({kk}="","",Y{r}&" of "&X{r})'), cell(f"O{r}", f'=IF(X{r}=0,"",{bar10(f"Y{r}/X{r}")})')]
    f += [cell("X4", f'=COUNTIF(S{F0}:S{KZ},">0")', "0"), cell("Y4", f"=COUNTIF(S{F0}:S{KZ},2)", "0"), cell("V4", f'=COUNTIFS(U{F0}:U{TZ},1,V{F0}:V{TZ},">0",V{F0}:V{TZ},"<"&{TD})', "0"), cell("B3", '=Y4&" of "&X4&" things packed."'), cell("G3", f'=COUNTIF(U{F0}:U{TZ},2)&" of "&COUNTIF(U{F0}:U{TZ},">0")&" jobs done."')]
    hid, s = list("STUVWXY"), f"K{F0}:K{TZ}"
    return {"name": PK_T, "columns": [], "hide_gridlines": True, "tab_color": COR, "grid_rows": KZ + 1, "grid_cols": 25, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 30, "C": 13, "D": 13, "E": 9, "F": 3, "G": 34, "H": 13, "I": 9, "J": 11, "K": 13, "L": 3, "M": 16, "N": 11, "O": 18, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:E2", "PACKING LIST"), sub("G2:K2", "BEFORE YOU SAIL", "center", COR_L), sub("M2:O2", "MY GROUPS", "center", SND)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:E{KZ}", f"$S{F0}=2", GOOD), cf(f"D{F0}:D{KZ}", f'AND($T{F0}<>"",SUMPRODUCT((LOWER(TRIM($M${F0}:$M${GZ}&""))=$T{F0})*1)=0)', WARN), eq(s, "Done", GOOD), eq(s, "Late", WARN), eq(s, "Today", SND), eq(s, "Tomorrow", SND), bad_input(f"H{F0}:H{TZ}")], "fills": [{"range": "B5:E5", "color": SEA}, {"range": "G5:I5", "color": COR}, {"range": "J5:K5", "color": SEA}, {"range": f"J{F0}:K{TZ}", "color": CALC}, {"range": "M5:O5", "color": SEA}, {"range": f"N{F0}:O{GZ}", "color": CALC}], "borders": [{"range": f"B5:E{KZ}", "color": BORDER}, {"range": f"G5:K{TZ}", "color": BORDER}, {"range": f"M5:O{GZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{KZ}", "type": "list_range", "source": f"{SET}!$C${TR0}:$C${TRZ}", "strict": False}, {"range": f"D{F0}:D{KZ}", "type": "list_range", "source": f"{PK}!$M${F0}:$M${GZ}", "strict": False}, {"range": f"E{F0}:E{KZ}", "type": "list", "values": [TICK], "strict": False}, {"range": f"I{F0}:I{TZ}", "type": "list", "values": [TICK], "strict": False}],
            "text_styles": [note("B3", 10), note("G3", 10), head("B5:E5"), head("G5:K5"), head("M5:O5"), bold(f"B{F0}:B{KZ}", 10), {"range": f"C{F0}:D{KZ}", "align": "center"}, bold(f"E{F0}:E{KZ}", 12, SEA, "center"), bold(f"G{F0}:G{TZ}", 10), {"range": f"H{F0}:H{TZ}", "align": "center"}, bold(f"I{F0}:I{TZ}", 12, SEA, "center"), {"range": f"J{F0}:J{TZ}", "align": "center"}, bold(s, 10, None, "center"), bold(f"M{F0}:M{GZ}", 10), {"range": f"N{F0}:N{GZ}", "align": "center"}, bold(f"O{F0}:O{GZ}", 10, SEA)]}


def dash_tab(data):
    TD, S0, N_ = V["TD"], V["SAIL"], V["NT"]
    z, a = CZ + 2, CZ + 4
    xt = F0 + len(WITH)
    dd = f"({S0}-{TD})"
    f = [cell("B3", f'=IF({V["NAME"]}="","Hello! ","Hello, "&{V["NAME"]}&"! ")&IF({key(f"{SET}!C7")}<>"",TRIM({SET}!C7)&", ","")&TEXT({TD},"mmmm d, yyyy")'), cell("R4", f"=IF({S0}*{N_}=0,0,{TD}-{S0}+1)", "0"), cell("R5", f"={PY}!V4", "0"), cell("R6", f"=IF({S0}*{N_}=0,0,IF(R4<1,1,IF(R4>{N_}+1,3,2)))", "0"), cell("R7", f"={PK}!V4", "0")]
    ks = [kpi("B5", "THE CRUISE", f'=IF(R6=0,"-",IF(R6=1,{dd}&IF({dd}=1," day to go"," days to go"),IF(R6=2,"Day "&R4&" of "&({N_}+1),"Home again")))', None, COR), kpi("D5", "PORT DAYS", f"=COUNTIF({it('S')},5)", "0", SEA), kpi("F5", "EXCURSIONS BOOKED", f'={EX}!Q{xt}&" of "&{EX}!P{xt}', None, SND), kpi("H5", "PACKED", f'={PK}!Y4&" of "&{PK}!X4', None, COR),
          kpi("B9", "BUDGET", f"={BU}!H{z}", M0, SEA), kpi("D9", "SPENT", f"={BU}!I{z}", M0, SND), kpi("F9", "LEFT TO SPEND", f"={BU}!J{z}", MN, COR), kpi("H9", "PAYMENTS LEFT", f"={PY}!J7", M0, SEA)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    pt = f'TRIM(INDEX({it("D")},R4)&"")'
    f.append(cell("B13", f'=IF(R6=0,"Add your sail date and nights on Setup.",IF(R6=3,"Welcome home! Hope it was a great cruise.",IF(R6=2,IF({pt}="","Day "&R4&". Enjoy the ship!",IF({key(pt)}="at sea","At sea today. Relax!",{pt}&" today."&IF(ISNUMBER(INDEX({it("F")},R4))," Back on board by "&TEXT(INDEX({it("F")},R4),"h:mm AM/PM")&".",""))),IF(R5>0,{pl("R5", "payment is", "payments are")}&" late. See Payments.",IF({V["BADP"]}>0,"Check your passports. See Setup.",IF({BU}!J{z}<0,"You\'re over budget. Have a look at Budget.",IF(R7>0,{pl("R7", "job is", "jobs are")}&" late. See Packing.",{dd}&IF({dd}=1," day"," days")&" until you sail!")))))))'))
    put(f, 16, "BCDE", ["Port", "Day", "Plans", "Back on board"])
    for k in range(9):
        r = 17 + k
        b = "IF(R$6=2,R$4,1)" + (f"+{k}" if k else "")
        i = lambda c: f"INDEX({it(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(OR(R$6=3,{N_}=0,{b}>{N_}+1),0,{b})", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",IF(TRIM({i("D")}&"")="","Add a port",TRIM({i("D")}&"")))'), cell(f"C{r}", f'=IF($S{r}=0,"","Day "&$S{r}&IF({S0}=0,"",", "&TEXT({i("C")},"mmm d")))'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("J")})', "0"), cell(f"E{r}", f'=IF($S{r}=0,"",IF(ISNUMBER({i("F")}),{i("F")},"-"))', TM)]
    put(f, 16, "GHI", ["What", "Due", "From"])
    for k in range(9):
        r = 17 + k
        f += [cell(f"T{r}", f"=IF(COUNT({pk('W')})<{k + 1},0,SMALL({pk('W')},{k + 1}))", "0"), cell(f"U{r}", f"=MOD(T{r},1000)", "0"), cell(f"G{r}", f'=IF(U{r}=0,"",IF(U{r}<={NT_},INDEX({PK}!$G${F0}:$G${TZ},MIN({NT_},U{r})),INDEX({py("B")},MAX(1,U{r}-{NT_}))))'), cell(f"H{r}", f'=IF(U{r}=0,"",IF(INT(T{r}/1000)=99999,"Any time",INT(T{r}/1000)))', "mmm d"), cell(f"I{r}", f'=IF(U{r}=0,"",IF(U{r}<={NT_},"Jobs","Payments"))')]
    y = 27
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": SEA, "grid_rows": y + 18, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 26, "C": 17, "D": 14, "E": 24, "F": 12, "G": 32, "H": 14, "I": 16, "J": 2.5, "R": 5, "S": 5, "T": 5, "U": 5}, "hidden_columns": ["R", "S", "T", "U"],
            "section_bars": [title("B2:I2", "MY CRUISE"), sub("B15:E15", "YOUR ROUTE"), sub("G15:I15", "NEXT TO DO AND PAY", "left", SND_L), sub(f"B{y}:E{y}", "WHAT YOUR PLAN COSTS", "left", COR_L), sub(f"G{y}:I{y}", "BUDGET AND SPENT", "left", SND_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", 'OR($R$6=0,AND($R$6=1,OR($R$5>0,ISNUMBER(SEARCH("over budget",$B$13)),ISNUMBER(SEARCH("passports",$B$13)))))', WARN), cf("B13:I13", "AND($R$6=1,$R$7>0)", SND_L), cf("B13:I13", '$B$13<>""', GOOD), eq("B17:B25", "Add a port", WARN)],
            "fills": [{"range": "B16:E16", "color": SEA}, {"range": "G16:I16", "color": COR}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B16:E25", "color": BORDER}, {"range": "G16:I25", "color": BORDER}],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), bold("B17:B25", 10), {"range": "C17:E25", "align": "center"}, bold("G17:G25", 10), {"range": "H17:I25", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{BU_T}!H{a}:H{a + 5}", "categories": f"{BU_T}!G{a + 1}:G{a + 5}", "width": 15.5, "height": 7.6, "colors": [COR], "legend": False}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{BU_T}!H5:I{CZ}", "categories": f"{BU_T}!G{F0}:G{CZ}", "width": 12, "height": 7.6, "colors": [SND, SEA]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, set_tab, it_tab, ex_tab, di_tab, pa_tab, bu_tab, py_tab, pk_tab, dash_tab)]
    tabs = [tabs[0], tabs[-1]] + tabs[1:-1]
    return {"filename": "Cruise Planner & Budget", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": COR, "section_colors": [SEA, SND_L, COR_L], "chart_palette": [SEA, SND, COR]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
