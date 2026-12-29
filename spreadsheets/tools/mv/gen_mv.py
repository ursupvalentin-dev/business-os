"""Sheetsmith spec generator: Moving Planner & Budget (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

TEAL, BRN, KRAFT, TEAL_L, SAND, WHITE = "1F4E5F", "8A5A2B", "E3B778", "E1EEF1", "F8EEDF", "FFFFFF"
C.configure(INK="263238", DARK=(TEAL, BRN), MAIN=TEAL, SUBC=TEAL_L, BORDER="DDD5CA", CALC="FBF9F5")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, CH_T, BU_T, QU_T, BX_T, WH_T, NH_T, DY_T = ("Start Here", "Dashboard", "Setup", "Checklist", "Budget", "Mover Quotes", "Boxes", "Who to Tell", "New Home", "Moving Day")
SET, CH, BU, QU, BX, WH, NH, DY = (f"'{t}'" for t in (SET_T, CH_T, BU_T, QU_T, BX_T, WH_T, NH_T, DY_T))
F0, NT, NE, NC, NQ, NB, NR, NW, NU, NI, ND, NG = 6, 80, 150, 14, 5, 150, 12, 45, 12, 60, 20, 24
TZ, EZ, CZ, BZ, WZ, UZ, IZ = (F0 + n - 1 for n in (NT, NE, NC, NB, NW, NU, NI))
R0 = 14                           # Setup: first room row
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["TD", "NAME", "MOVE", "LEFT"])}
TICK, M0 = "✓", "$#,##0"
MN = "$#,##0;-$#,##0"
ROOMS = f"{SET}!$B${R0}:$B${R0 + NR - 1}"
ch = lambda c: f"{CH}!${c}${F0}:${c}${TZ}"
bu = lambda c: f"{BU}!${c}${F0}:${c}${EZ}"
bx = lambda c: f"{BX}!${c}${F0}:${c}${BZ}"
nh = lambda c: f"{NH}!${c}${F0}:${c}${IZ}"
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
has = lambda x: f'TRIM({x}&"")<>""'
pay = lambda x: f"ROUND(MAX(0,N({x})),2)"


def default_data():
    A, B, X = "Alex", "Sam", TICK
    T = [("Set a budget and a moving date", 56, A, X), ("Decide: movers or do it yourself", 56, B, X), ("Get 3 quotes from movers", 52, A, X), ("Sort each room: keep, donate, sell, toss", 49, "Both", X), ("Start a folder for moving papers", 49, B, X), ("Tell your landlord, or check your lease", 45, A, X), ("Book the movers or a truck", 42, A, X), ("Ask for time off work", 42, "Both", X), ("Measure furniture and new doorways", 40, B, X), ("Order boxes, tape and paper", 35, B, X),
         ("Ask schools to send records", 35, A, X), ("Hold a yard sale or donate extras", 30, "Both", X), ("Pack things you rarely use", 28, "Both", X), ("Book cleaning for the old home", 28, B, X), ("Set up utilities at the new home", 24, A, None), ("File a change of address with the post office", 21, A, None), ("Move your home or renters insurance", 21, B, None), ("Tell your bank, work and doctor", 18, "Both", None), ("Use up food in the freezer", 16, "Both", None), ("Pack one room at a time and number each box", 14, "Both", None),
         ("Get copies of medical and pet records", 14, B, None), ("Confirm the time with the movers", 7, A, None), ("Return library books and borrowed things", 7, B, None), ("Refill medicine", 7, A, None), ("Pack an essentials bag", 3, "Both", None), ("Take photos of the old home", 2, B, None), ("Empty and defrost the fridge", 2, A, None), ("Charge phones and get cash for tips", 1, A, None), ("Do a last walk through every room", 0, "Both", None), ("Hand over the old keys", 0, A, None), ("Check each box as it comes off the truck", 0, B, None), ("Make the beds first", 0, "Both", None),
         ("Test smoke alarms and change the locks", -1, B, None), ("Unpack the kitchen", -2, "Both", None), ("Update your driver's license and car registration", -10, "Both", None), ("Register to vote at your new address", -14, "Both", None), ("Get your deposit back", -21, A, None)]
    E = [((2027, 5, 18), "Boxes, tape and paper", "Packing supplies", 148.6, X, None), ((2027, 5, 29), "Movers deposit", "Movers or truck", 300, X, "Harbor Movers"), ((2027, 6, 2), "Storage bins", "Packing supplies", 64.35, X, None), ((2027, 6, 5), "Deposit for new home", "Deposits and fees", 1450, X, "Refundable"), ((2027, 6, 9), "Mattress bags", "Packing supplies", 32, X, None), ((2027, 6, 12), "Pet sitter for moving day", "Kids and pets", 60, X, None),
         ((2027, 6, 24), "Old home cleaning", "Cleaning and repairs", 180, None, "Booked for Jul 9"), ((2027, 7, 10), "Movers, rest of the bill", "Movers or truck", 1180, None, "Pay on the day"), ((2027, 7, 10), "Tip for movers", "Movers or truck", 100, None, None), ((2027, 7, 10), "Internet setup", "Utility setup", 75, None, None)]
    cats = [("Movers or truck", 1700), ("Packing supplies", 250), ("Deposits and fees", 1500), ("Utility setup", 150), ("Cleaning and repairs", 250), ("Travel and gas", 120), ("Food on moving week", 150), ("Storage", 0), ("Insurance", 60), ("Kids and pets", 100), ("Extra 10%", 400)]
    rooms = ["Kitchen", "Living room", "Main bedroom", "Kids' room", "Bathroom", "Home office", "Garage", "Dining room"]
    B_ = [("Garage", "Camping gear", None, None, X), ("Garage", "Holiday lights", X, None, X), ("Garage", "Tools and hardware", None, None, X), ("Garage", "Paint supplies", None, None, X), ("Living room", "Books A to M", None, None, X), ("Living room", "Books N to Z", None, None, X), ("Living room", "Picture frames", X, None, X), ("Living room", "Board games", None, None, X), ("Living room", "Lamps and cables", X, None, None), ("Dining room", "Good dishes", X, None, X), ("Dining room", "Vases and candles", X, None, X), ("Dining room", "Table linens", None, None, X),
          ("Home office", "Papers and files", None, None, X), ("Home office", "Monitor and keyboard", X, X, None), ("Main bedroom", "Winter clothes", None, None, X), ("Main bedroom", "Shoes", None, None, X), ("Main bedroom", "Bedding", None, X, None), ("Main bedroom", "Everyday clothes", None, X, None), ("Kids' room", "Baby clothes to keep", None, None, X), ("Kids' room", "Toys", None, None, None), ("Kids' room", "Favorite books and night light", None, X, None), ("Kitchen", "Baking pans", None, None, X), ("Kitchen", "Glasses", X, None, None), ("Kitchen", "Plates and bowls", X, None, None),
          ("Kitchen", "Pots and coffee maker", None, X, None), ("Kitchen", "Pantry", None, None, None), ("Bathroom", "Towels and shower curtain", None, X, None), ("Bathroom", "Cabinet things", None, None, None)]
    W = [("Post office", "Online form", X), ("Employer", "HR portal", X), ("Bank", "App", None), ("Credit cards", "App", None), ("Car insurance", "Phone call", None), ("Health insurance", "Online account", None), ("Doctor and dentist", "Phone call", None), ("Pharmacy", "Phone call", None), ("Schools", "Office visit", X), ("Vet and pet microchip", "Online account", None), ("Driver's license", "State website", None), ("Car registration", "State website", None), ("Voter registration", "State website", None), ("Tax office", "Form by mail or online", None), ("Phone company", "App", None), ("Streaming and subscriptions", "Online account", None), ("Online stores", "Online account", None), ("Family and friends", "Group message", X)]
    U = [("Electricity", "City Power", (2027, 7, 11), (2027, 7, 9), "555-0110", X), ("Gas", "Valley Gas", (2027, 7, 11), (2027, 7, 9), "555-0114", None), ("Water", "Town Water", (2027, 7, 11), (2027, 7, 9), "555-0121", None), ("Internet", "FastLine", (2027, 7, 9), (2027, 7, 12), "555-0137", X), ("Trash", "Town Services", (2027, 7, 11), (2027, 7, 10), "555-0142", None)]
    H = [("Shower curtain", "Bathroom", "Need now", 25, 22.5, X), ("Door locks", "Garage", "Need now", 90, None, None), ("Trash cans", "Kitchen", "Need now", 45, 41.99, X), ("Light bulbs", "Living room", "Need now", 30, None, None), ("Curtains", "Main bedroom", "Need now", 80, None, None), ("Entry rug", "Living room", "Later", 70, None, None), ("Bookshelf", "Home office", "Later", 140, None, None), ("Bar stools", "Kitchen", "Later", 160, None, None), ("Bunk bed", "Kids' room", "Later", 320, None, None)]
    Q = {"name": ["Harbor Movers", "Two Trucks Co.", "Blue Van Moving", None, None], "phone": ["555-0163", "555-0178", "555-0185", None, None], "lic": ["Yes", "Yes", "Not yet", None, None], "type": ["Flat", "Hourly", "Hourly", None, None], "flat": [1350, None, None, None, None], "rate": [None, 145, 120, None, None], "hours": [None, 9, 11, None, None], "fees": [60, 150, 210, None, None], "ins": [70, 90, 0, None, None], "dep": [300, 200, 0, None, None], "stars": [4.8, 4.6, 3.9, None, None], "pick": [X, None, None, None, None]}
    D = [((7.5) / 24, "Breakfast and strip the beds", "Both", None), (8 / 24, "Kids to Grandma's", B, None), (8.5 / 24, "Movers arrive, show them around", A, None), (12 / 24, "Lunch and water for everyone", B, None), (13 / 24, "Last walk through, photos, meters", A, None), (13.5 / 24, "Lock up and hand over keys", A, None), (14.25 / 24, "Truck arrives, check off boxes", "Both", None), (17 / 24, "Pay and tip the movers", A, None), (17.5 / 24, "Make the beds, set up the bathroom", "Both", None), (18.5 / 24, "Pizza on the floor", "Both", None)]
    G_ = [("IDs, passports and moving papers", X), ("Keys to both homes", None), ("Phone chargers", None), ("Medicine", None), ("Change of clothes for 2 days", None), ("Toothbrushes and soap", X), ("Toilet paper and paper towels", X), ("Snacks and water", None), ("Coffee and mugs", None), ("Scissors, tape and markers", None), ("Basic tools", X), ("Flashlight", None), ("Pet food and bowls", None), ("Favorite toy or blanket", None), ("Cash for tips", None)]
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Alex and Sam", "today": (2027, 6, 15), "move": (2027, 7, 10), "old": "Maple Street apartment", "new": "Cedar Lane house", "rooms": rooms + [None] * 4, "tasks": pad(T, NT, 4), "exp": pad(E, NE, 6), "cats": pad(cats, NC, 2), "q": Q, "diy": [("Truck rental, per day", 89, 2), ("Miles", .99, 45), ("Gas", 60, 1), ("Moving blankets and dolly", 40, 1), ("Damage cover, per day", 28, 2), ("Food for helpers", 80, 1)], "boxes": pad([(a, b, c, d, e, None) for a, b, c, d, e in B_], NB, 6), "tell": pad(W, NW, 3), "util": pad(U, NU, 6), "home": pad(H, NI, 6),
            "size": [(14, 12), (18, 14), (15, 13), (12, 11), (9, 6), (11, 10), (20, 20), (12, 11)] + [(None, None)] * 4, "day": pad(D, ND, 4), "bag": pad(G_, NG, 2), "phone": [("Harbor Movers", "555-0163"), ("New landlord", "555-0190"), ("Old landlord", "555-0192"), ("Grandma", "555-0199"), (None, None), (None, None)]}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your moving date, both homes and your rooms.", "2. Checklist: 37 tasks with due dates worked out from your moving date. Change anything you like.", "3. Mover Quotes: compare up to 5 movers, or price a do-it-yourself move.", "4. Budget: set a budget for each category and log what you pay.", "5. Boxes: give each box a number and a room, then tick it when it's packed.", "6. Who to Tell and New Home: address changes, utilities and your shopping list.", "7. Moving Day: your plan for the day, an essentials bag and phone numbers."]
    tips = [("Change of plans?", "Change the date on Setup and every due date moves with it."), ("Days before", "On Checklist, 14 means two weeks before the move. Use a minus for after it, like -7."), ("Box numbers", "Write the number from column B on two sides of the box, with the room name."), ("Check movers", "Look up their license and reviews, and get the price in writing before you pay a deposit."), ("Ticks", "Pick the tick from the list, or type an x."), ("Share it", "Use Share in Google Sheets so everyone who's helping can tick things off."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: done, packed or the best price."), (SAND, "Sand: coming up soon."), (WARN, "Red: late, over budget, or something to check.")]
    return C.start_tab(START, "MOVING PLANNER & BUDGET", "Every task, box and dollar for your move in one place.", steps, tips, colors, "Thank you for your purchase! Enjoy your new home.", TEAL, BRN, SAND, BRN)


def set_tab(data):
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."), ("Moving date", "move", DATE_FMT, "All your due dates come from this."), ("Moving from", "old", None, "A short name is enough."), ("Moving to", "new", None, "Shown on the Dashboard.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    put(f, R0 - 1, "BCD", ["Rooms", "Boxes", "Use your new home's rooms, so boxes land in the right place"])
    for k in range(NR):
        r = R0 + k
        put(f, r, "B", [data["rooms"][k]])
        f.append(cell(f"C{r}", f'=IF({key(f"B{r}")}="","",SUMPRODUCT(({bx("S")}>0)*({bx("T")}={key(f"B{r}")})))', "0"))
    f += [cell("R4", f"=IF({okd('C6')},INT(C6),TODAY())", DATE_FMT), cell("R5", '=TRIM(C5&"")'), cell("R6", f"=IF({okd('C7')},INT(C7),0)", "0"), cell("R7", '=IF(R6=0,"",R6-R4)', "0")]
    z = R0 + NR - 1
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": z + 2, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 30, "C": 28, "D": 60, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_date("C7"), cf("C7", '$C$7=""', WARN)], "fills": [{"range": "B4:D4", "color": SAND}, {"range": f"B{R0 - 1}:D{R0 - 1}", "color": BRN}, {"range": f"C{R0}:C{z}", "color": CALC}], "borders": [{"range": "B4:D9", "color": BORDER}, {"range": f"B{R0 - 1}:C{z}", "color": BORDER}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B9", 10), bold("C5:C9", 11, BRN, "center"), note("D5:D9", 9), head(f"B{R0 - 1}:C{R0 - 1}"), bold(f"D{R0 - 1}", 9, WHITE, "left"), bold(f"B{R0}:B{z}", 10), {"range": f"C{R0}:C{z}", "align": "center"}]}


def when(S):
    td = V["TD"]
    return f'IF({S}={td},"Today",IF({S}={td}+1,"Tomorrow","In "&({S}-{td})&" days"))'


def ch_tab(data):
    f = [cell("B3", f'=IF({V["MOVE"]}=0,"Add your moving date on Setup to see due dates.","Moving on "&TEXT({V["MOVE"]},"dddd, mmmm d, yyyy")&". Due dates move with it.")')]
    put(f, 5, "BCDEFGH", ["Task", "Days before", "Who", "Done", "When", "Due", "Status"])
    for k in range(NT):
        r = F0 + k
        put(f, r, "BCDE", data["tasks"][k])
        f += [cell(f"S{r}", f"=IF(OR(T{r}=0,NOT(ISNUMBER(C{r})),{V['MOVE']}=0),0,{V['MOVE']}-INT(C{r}))", "0"), cell(f"T{r}", f'=IF({has(f"B{r}")},IF({tick(f"E{r}")},2,1),0)', "0"), cell(f"U{r}", f'=IF(T{r}=1,IF(S{r}=0,99999,S{r})*1000+{k + 1},"")', "0"),
              cell(f"F{r}", f'=IF(OR(T{r}=0,NOT(ISNUMBER(C{r}))),"",IF(C{r}<0,"After the move",IF(C{r}<1,"Moving day",IF(C{r}<2,"Day before",IF(C{r}<=7,"Last week",ROUNDUP(C{r}/7,0)&" weeks before")))))'), cell(f"G{r}", f'=IF(S{r}=0,"",S{r})', DATE_FMT),
              cell(f"H{r}", f'=IF(T{r}=0,"",IF(T{r}=2,"Done",IF(S{r}=0,"Any time",IF(S{r}<{V["TD"]},"Late",{when(f"S{r}")}))))')]
    s = f"H{F0}:H{TZ}"
    return {"name": CH_T, "columns": [], "hide_gridlines": True, "tab_color": BRN, "grid_rows": TZ + 1, "grid_cols": 21, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 52, "C": 12, "D": 13, "E": 9, "F": 17, "G": 16, "H": 15, "I": 2.5, "S": 3, "T": 3, "U": 3}, "hidden_columns": ["S", "T", "U"], "section_bars": [title("B2:H2", "MOVING CHECKLIST")], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:H{TZ}", f"$T{F0}=2", GOOD), cf(f"C{F0}:C{TZ}", f'AND($C{F0}<>"",NOT(ISNUMBER($C{F0})))', WARN), eq(s, "Late", WARN), eq(s, "Today", SAND), eq(s, "Tomorrow", SAND)],
            "fills": [{"range": "B5:H5", "color": TEAL}, {"range": f"F{F0}:H{TZ}", "color": CALC}], "borders": [{"range": f"B5:H{TZ}", "color": BORDER}], "validations": [{"range": f"E{F0}:E{TZ}", "type": "list", "values": [TICK], "strict": False}],
            "text_styles": [note("B3", 11), head("B5:H5"), bold(f"B{F0}:B{TZ}", 10), {"range": f"C{F0}:D{TZ}", "align": "center"}, bold(f"E{F0}:E{TZ}", 12, TEAL, "center"), {"range": f"F{F0}:G{TZ}", "align": "center"}, bold(s, 10, None, "center")]}


def bu_tab(data):
    f = [cell("B3", "Log each cost. Tick Paid once the money is gone. Unticked costs count as still to pay.")]
    put(f, 5, "BCDEFG", ["Date", "What", "Category", "Amount", "Paid", "Note"])
    for k in range(NE):
        r = F0 + k
        put(f, r, "BCDEFG", data["exp"][k])
        f += [cell(f"S{r}", f"={key(f'D{r}')}"), cell(f"T{r}", f"=IF({tick(f'F{r}')},1,0)", "0"), cell(f"U{r}", f'=IF(OR(ISNUMBER(E{r})=FALSE,S{r}=""),0,IFERROR(MATCH({esc(f"S{r}")},$X${F0}:$X${CZ},0),0))', "0")]
    put(f, 5, "IJKLMN", ["Category", "Budget", "Paid", "To pay", "Left", "Progress"])
    for k in range(NC):
        r = F0 + k
        put(f, r, "IJ", data["cats"][k])
        w = lambda x: f'=IF(X{r}="","",{x})'
        sm = lambda t: f"ROUND(SUMIFS($E${F0}:$E${EZ},$U${F0}:$U${EZ},{k + 1},$T${F0}:$T${EZ},{t}),2)"
        f += [cell(f"X{r}", f"={key(f'I{r}')}"), cell(f"K{r}", w(sm(1)), M0), cell(f"L{r}", w(sm(0)), M0), cell(f"M{r}", w(f"ROUND({pay(f'J{r}')}-K{r}-L{r},2)"), MN), cell(f"N{r}", w(f'IF({pay(f"J{r}")}=0,"",{bar10(f"(K{r}+L{r})/J{r}")})'))]
    z = CZ + 1
    f += [cell(f"I{z}", "New Home list"), cell(f"J{z}", f"=SUM({nh('T')})", M0), cell(f"K{z}", f"=SUM({nh('U')})", M0), cell(f"L{z}", f"=SUMIFS({nh('T')},{nh('S')},1)", M0), cell(f"M{z}", f"=ROUND(J{z}-K{z}-L{z},2)", MN), cell(f"N{z}", f'=IF(J{z}=0,"",{bar10(f"K{z}/J{z}")})')]
    f += [cell(f"I{z + 1}", "Everything"), cell(f"J{z + 1}", f'=ROUND(SUMIF(J{F0}:J{CZ},">0")-SUMIFS(J{F0}:J{CZ},X{F0}:X{CZ},"",J{F0}:J{CZ},">0")+J{z},2)', M0)] + [cell(f"{c}{z + 1}", f"=ROUND(SUM({c}{F0}:{c}{z}),2)", M0) for c in "KL"] + [cell(f"M{z + 1}", f"=ROUND(J{z + 1}-K{z + 1}-L{z + 1},2)", MN), cell(f"N{z + 1}", f'=IF(J{z + 1}=0,"",{bar10(f"(K{z + 1}+L{z + 1})/J{z + 1}")})')]
    f += [cell(f"I{z + 2}", "No category match"), cell(f"K{z + 2}", f"=ROUND(SUMIFS(E{F0}:E{EZ},U{F0}:U{EZ},0),2)", M0)]
    return {"name": BU_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": EZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 15, "C": 28, "D": 23, "E": 13, "F": 8, "G": 22, "H": 3, "I": 24, "J": 11, "K": 11, "L": 11, "M": 11, "N": 17, "O": 2.5, "S": 3, "T": 3, "U": 3, "X": 3}, "hidden_columns": ["S", "T", "U", "X"], "section_bars": [title("B2:N2", "MOVING BUDGET"), sub(f"I{z + 4}:N{z + 4}", "BUDGET AND COSTS SO FAR", "left", SAND)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{EZ}"), cf(f"D{F0}:D{EZ}", f"AND(ISNUMBER($E{F0}),$U{F0}=0)", WARN), cf(f"E{F0}:E{EZ}", f'OR(AND($E{F0}<>"",NOT(ISNUMBER($E{F0}))),AND($E{F0}="",$C{F0}<>""))', WARN), bad_input(f"J{F0}:J{CZ}"), cf(f"M{F0}:M{z + 1}", f"N($M{F0})<0", WARN), cf(f"K{z + 2}", f"N($K${z + 2})<>0", WARN)],
            "fills": [{"range": "B5:G5", "color": TEAL}, {"range": "I5:N5", "color": BRN}, {"range": f"K{F0}:N{CZ}", "color": CALC}, {"range": f"I{z}:N{z}", "color": TEAL_L}, {"range": f"I{z + 1}:N{z + 1}", "color": KRAFT}], "borders": [{"range": f"B5:G{EZ}", "color": BORDER}, {"range": f"I5:N{z + 1}", "color": BORDER}],
            "validations": [{"range": f"D{F0}:D{EZ}", "type": "list_range", "source": f"{BU}!$I${F0}:$I${CZ}", "strict": False}, {"range": f"F{F0}:F{EZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"B{F0}:B{EZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{EZ}", "format": MONEY}, {"range": f"J{F0}:J{CZ}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:G5"), head("I5:N5"), {"range": f"B{F0}:B{EZ}", "align": "center"}, bold(f"C{F0}:C{EZ}", 10), {"range": f"D{F0}:D{EZ}", "align": "center"}, bold(f"E{F0}:E{EZ}", 10, BRN, "center"), bold(f"F{F0}:F{EZ}", 12, TEAL, "center"), bold(f"I{F0}:I{z + 1}", 10), {"range": f"J{F0}:M{z}", "align": "center"}, bold(f"J{z + 1}:M{z + 1}", 10, None, "center"), bold(f"N{F0}:N{z + 1}", 9, BRN), note(f"I{z + 2}:K{z + 2}", 9)],
            "charts": [{"type": "bar", "anchor": f"I{z + 5}", "data": f"{BU_T}!J5:K{CZ}", "categories": f"{BU_T}!I{F0}:I{CZ}", "width": 16.5, "height": 8, "colors": [KRAFT, TEAL]}]}


QROWS = [("Company", "name", None), ("Phone", "phone", None), ("License checked", "lic", None), ("Flat or hourly", "type", None), ("Flat price", "flat", M0), ("Hourly rate", "rate", M0), ("Hours they expect", "hours", "0.0"), ("Extra fees (stairs, gas, heavy items)", "fees", M0), ("Extra insurance", "ins", M0), ("Deposit", "dep", M0), ("Review stars", "stars", "0.0"), ("My pick", "pick", None)]


def qu_tab(data):
    f = [cell("B3", "Fill in one column for each mover. Ask for the price in writing.")]
    fm = []
    put(f, 5, "BCDEFG", [""] + [f"Quote {i + 1}" for i in range(NQ)])
    qc = "CDEFG"
    for k, (lab, kk, fmt) in enumerate(QROWS):
        r = 6 + k
        f.append(cell(f"B{r}", lab))
        put(f, r, qc, data["q"][kk])
        if fmt:
            fm.append({"range": f"C{r}:G{r}", "format": fmt})
    put(f, 19, "B", ["Total price"]), put(f, 20, "B", ["Pay on moving day"]), put(f, 21, "B", ["More than the cheapest"]), put(f, 22, "B", ["Verdict"])
    for c in qc:
        f += [cell(f"{c}19", f'=IF({c}25=0,"",{c}25)', M0), cell(f"{c}20", f'=IF({c}25=0,"",ROUND({c}25-{pay(f"{c}15")},2))', MN), cell(f"{c}21", f'=IF({c}25=0,"",ROUND({c}25-$R$4,2))', M0), cell(f"{c}22", f'=IF({c}25=0,"",IF({c}25=$R$4,"Best price",IF({c}25<=$R$4*1.1,"Close","Costs more")))'),
              cell(f"{c}25", f'=ROUND(IF(LEFT({key(f"{c}9")},1)="h",MAX(0,N({c}11))*MAX(0,N({c}12)),MAX(0,N({c}10)))+IF(IF(LEFT({key(f"{c}9")},1)="h",MAX(0,N({c}11))*MAX(0,N({c}12)),MAX(0,N({c}10)))=0,0,MAX(0,N({c}13))+MAX(0,N({c}14))),2)', M0)]
    f += [cell("R4", '=IF(COUNTIF(C25:G25,">0")=0,0,MIN(C19:G19))', M0), cell("B25", "helper")]
    put(f, 28, "BCDE", ["Do it yourself", "Price each", "How many", "Cost"])
    for k in range(6):
        r = 29 + k
        put(f, r, "BCD", data["diy"][k])
        f.append(cell(f"E{r}", f'=IF(OR(N(C{r})<=0,N(D{r})<=0),"",ROUND(C{r}*D{r},2))', MONEY))
    f += [cell("B35", "Do-it-yourself total"), cell("E35", "=ROUND(SUM(E29:E34),2)", MONEY), cell("B37", '=IF(OR(R4=0,E35=0),"Add a quote and your own costs to compare them.",IF(E35<R4,"Doing it yourself saves about "&TEXT(R4-E35,"$#,##0")&" compared with the cheapest movers.","The cheapest movers cost about "&TEXT(E35-R4,"$#,##0")&" less than doing it yourself."))')]
    return {"name": QU_T, "columns": [], "hide_gridlines": True, "tab_color": BRN, "grid_rows": 39, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 38, "C": 19, "D": 19, "E": 19, "F": 19, "G": 19, "H": 2.5, "R": 5}, "hidden_columns": ["R"], "hidden_rows": [25], "section_bars": [title("B2:G2", "MOVER QUOTES"), sub("B27:G27", "WHAT IF WE MOVE OURSELVES?", "left", SAND)], "formulas": f,
            "conditional_formats": [bad_input("C10:G16"), cf("C16:G16", "N(C$16)>5", WARN), cf("C22:G22", 'C$22="Best price"', GOOD), cf("C22:G22", 'C$22="Close"', SAND), cf("C6:G17", f'AND(C$17<>"",C$17<>FALSE)', TEAL_L), bad_input("C29:D34")],
            "fills": [{"range": "B5:G5", "color": TEAL}, {"range": "B6:B17", "color": SAND}, {"range": "B19:G22", "color": CALC}, {"range": "B28:E28", "color": BRN}, {"range": "E29:E34", "color": CALC}, {"range": "B35:E35", "color": KRAFT}], "borders": [{"range": "B5:G17", "color": BORDER}, {"range": "B19:G22", "color": BORDER}, {"range": "B28:E35", "color": BORDER}],
            "validations": [{"range": "C8:G8", "type": "list", "values": ["Yes", "Not yet"], "strict": False}, {"range": "C9:G9", "type": "list", "values": ["Flat", "Hourly"], "strict": False}, {"range": "C17:G17", "type": "list", "values": [TICK], "strict": False}], "number_formats": fm + [{"range": "C29:C34", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:G5"), bold("B6:B17", 10), bold("C6:G6", 10, None, "center"), {"range": "C7:G16", "align": "center"}, bold("C17:G17", 13, TEAL, "center"), bold("B19:B22", 10), bold("C19:G19", 12, BRN, "center"), {"range": "C20:G21", "align": "center"}, bold("C22:G22", 10, None, "center"), head("B28:E28"), bold("B29:B34", 10), {"range": "C29:E34", "align": "center"}, bold("B35", 10), bold("E35", 11, None, "center"), bold("B37", 11, BRN)]}


def bx_tab(data):
    f = [cell("B3", "Write the box number and the room on two sides of each box.")]
    put(f, 5, "BCDEFGHI", ["Box", "Room", "What's inside", "Fragile", "Open first", "Packed", "Unpacked", "Status"])
    for k in range(NB):
        r = F0 + k
        put(f, r, "CDEFGH", data["boxes"][k])
        f += [cell(f"S{r}", f'=IF({has(f"C{r}&D{r}")},IF({tick(f"H{r}")},3,IF({tick(f"G{r}")},2,1)),0)', "0"), cell(f"T{r}", f"={key(f'C{r}')}"), cell(f"B{r}", f'=IF(S{r}=0,"",{k + 1})', "0"), cell(f"I{r}", f'=IF(S{r}=0,"",CHOOSE(S{r},"To pack","Packed","Unpacked"))')]
    put(f, 5, "KLMNO", ["Room", "Boxes", "Packed", "Unpacked", "Packing progress"])
    S, T = f"$S${F0}:$S${BZ}", f"$T${F0}:$T${BZ}"
    for k in range(NR):
        r = F0 + k
        q = f"{SET}!B{R0 + k}"
        w = lambda x: f'=IF(K{r}="","",{x})'
        f += [cell(f"K{r}", f'=TRIM({q}&"")')] + [cell(f"{c}{r}", w(f"SUMPRODUCT(({S}>={n})*({T}={key(q)}))"), "0") for c, n in (("L", 1), ("M", 2), ("N", 3))] + [cell(f"O{r}", w(f'IF(L{r}=0,"",{bar10(f"M{r}/L{r}")})'))]
    z = F0 + NR
    f += [cell(f"K{z}", "All boxes")] + [cell(f"{c}{z}", f'=COUNTIF({S},">={n}")', "0") for c, n in (("L", 1), ("M", 2), ("N", 3))] + [cell(f"O{z}", f'=IF(L{z}=0,"",{bar10(f"M{z}/L{z}")})')]
    f += [cell(f"K{z + 1}", "Fragile boxes"), cell(f"L{z + 1}", f'=SUMPRODUCT(({S}>0)*(E{F0}:E{BZ}<>"")*(E{F0}:E{BZ}<>FALSE))', "0"), cell(f"K{z + 2}", "Open first"), cell(f"L{z + 2}", f'=SUMPRODUCT(({S}>0)*(F{F0}:F{BZ}<>"")*(F{F0}:F{BZ}<>FALSE))', "0")]
    s = f"I{F0}:I{BZ}"
    return {"name": BX_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": BZ + 1, "grid_cols": 20, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 8, "C": 18, "D": 36, "E": 10, "F": 11, "G": 10, "H": 11, "I": 13, "J": 3, "K": 20, "L": 10, "M": 10, "N": 11, "O": 19, "P": 2.5, "S": 3, "T": 3}, "hidden_columns": ["S", "T"], "section_bars": [title("B2:I2", "BOXES"), sub("K2:O2", "ROOM BY ROOM", "center", KRAFT), sub(f"K{z + 4}:O{z + 4}", "BOXES BY ROOM", "left", TEAL_L)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:I{BZ}", f"$S{F0}=3", TEAL_L), eq(s, "Packed", GOOD), eq(s, "To pack", SAND), cf(f"C{F0}:C{BZ}", f'AND($S{F0}>0,$T{F0}="")', WARN), cf(f"C{F0}:C{BZ}", f'AND($T{F0}<>"",COUNTIF($K${F0}:$K${z - 1},SUBSTITUTE(SUBSTITUTE(SUBSTITUTE($T{F0},"~","~~"),"*","~*"),"?","~?"))=0)', WARN)],
            "fills": [{"range": "B5:I5", "color": TEAL}, {"range": "K5:O5", "color": BRN}, {"range": f"B{F0}:B{BZ}", "color": CALC}, {"range": f"I{F0}:I{BZ}", "color": CALC}, {"range": f"K{F0}:O{z - 1}", "color": CALC}, {"range": f"K{z}:O{z}", "color": KRAFT}, {"range": f"K{z + 1}:L{z + 2}", "color": SAND}], "borders": [{"range": f"B5:I{BZ}", "color": BORDER}, {"range": f"K5:O{z}", "color": BORDER}, {"range": f"K{z + 1}:L{z + 2}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{BZ}", "type": "list_range", "source": ROOMS, "strict": False}, {"range": f"E{F0}:H{BZ}", "type": "list", "values": [TICK], "strict": False}],
            "text_styles": [note("B3", 10), head("B5:I5"), head("K5:O5"), bold(f"B{F0}:B{BZ}", 12, BRN, "center"), {"range": f"C{F0}:C{BZ}", "align": "center"}, bold(f"D{F0}:D{BZ}", 10), bold(f"E{F0}:H{BZ}", 12, TEAL, "center"), bold(s, 10, None, "center"), bold(f"K{F0}:K{z + 2}", 10), {"range": f"L{F0}:N{z + 2}", "align": "center"}, bold(f"O{F0}:O{z}", 10, BRN)],
            "charts": [{"type": "bar", "anchor": f"K{z + 5}", "data": f"{BX_T}!L5:M{z - 1}", "categories": f"{BX_T}!K{F0}:K{z - 1}", "width": 13.5, "height": 7.5, "colors": [KRAFT, TEAL]}]}


def wh_tab(data):
    f = [cell("B3", f'=SUMPRODUCT((S{F0}:S{WZ}=2)*1)&" of "&COUNTIF(S{F0}:S{WZ},">0")&" told. "&COUNTIF(T{F0}:T{UZ},2)&" of "&COUNTIF(T{F0}:T{UZ},">0")&" utilities set up."')]
    put(f, 5, "BCD", ["Who", "How", "Told"])
    for k in range(NW):
        r = F0 + k
        put(f, r, "BCD", data["tell"][k])
        f.append(cell(f"S{r}", f'=IF({has(f"B{r}")},IF({tick(f"D{r}")},2,1),0)', "0"))
    put(f, 5, "FGHIJKL", ["Service", "Company", "Stop old home", "Start new home", "Phone", "Set up", "Status"])
    for k in range(NU):
        r = F0 + k
        put(f, r, "FGHIJK", data["util"][k])
        f += [cell(f"T{r}", f'=IF({has(f"F{r}")},IF({tick(f"K{r}")},2,1),0)', "0"), cell(f"U{r}", f"=IF({okd(f'H{r}')},IF({okd(f'I{r}')},MIN(INT(H{r}),INT(I{r})),INT(H{r})),IF({okd(f'I{r}')},INT(I{r}),0))", "0"), cell(f"L{r}", f'=IF(T{r}=0,"",IF(T{r}=2,"Done",IF(U{r}=0,"Add dates",IF(U{r}<{V["TD"]},"Late",{when(f"U{r}")}))))')]
    s = f"L{F0}:L{UZ}"
    f += [cell(f"F{UZ + 2}", "Tip: keep power and water on at the old home until the day after you leave, for the last clean."), cell(f"F{UZ + 3}", "Tip: start them at the new home a day early, so the lights work when you arrive.")]
    return {"name": WH_T, "columns": [], "hide_gridlines": True, "tab_color": BRN, "grid_rows": WZ + 1, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 32, "C": 26, "D": 9, "E": 3, "F": 17, "G": 19, "H": 16, "I": 16, "J": 14, "K": 9, "L": 14, "M": 2.5, "S": 3, "T": 3, "U": 3}, "hidden_columns": ["S", "T", "U"], "section_bars": [title("B2:D2", "WHO TO TELL"), sub("F2:L2", "UTILITIES", "center", KRAFT)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:D{WZ}", f"$S{F0}=2", GOOD), cf(f"F{F0}:L{UZ}", f"$T{F0}=2", GOOD), bad_date(f"H{F0}:I{UZ}"), eq(s, "Late", WARN), eq(s, "Add dates", SAND)], "fills": [{"range": "B5:D5", "color": TEAL}, {"range": "F5:L5", "color": BRN}, {"range": s, "color": CALC}], "borders": [{"range": f"B5:D{WZ}", "color": BORDER}, {"range": f"F5:L{UZ}", "color": BORDER}],
            "validations": [{"range": f"D{F0}:D{WZ}", "type": "list", "values": [TICK], "strict": False}, {"range": f"K{F0}:K{UZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"H{F0}:I{UZ}", "format": DATE_FMT}],
            "text_styles": [bold("B3", 11, BRN), head("B5:D5"), head("F5:L5"), bold(f"B{F0}:B{WZ}", 10), {"range": f"C{F0}:C{WZ}", "align": "center"}, bold(f"D{F0}:D{WZ}", 12, TEAL, "center"), bold(f"F{F0}:F{UZ}", 10), {"range": f"G{F0}:J{UZ}", "align": "center"}, bold(f"K{F0}:K{UZ}", 12, TEAL, "center"), bold(s, 10, None, "center"), note(f"F{UZ + 2}:F{UZ + 3}", 10)]}


def nh_tab(data):
    f = [cell("B3", "Things to buy for the new home. They count in your Budget by themselves.")]
    put(f, 5, "BCDEFG", ["Item", "Room", "Need it", "Estimate", "Paid", "Bought"])
    for k in range(NI):
        r = F0 + k
        put(f, r, "BCDEFG", data["home"][k])
        f += [cell(f"S{r}", f'=IF({has(f"B{r}")},IF({tick(f"G{r}")},2,1),0)', "0"), cell(f"T{r}", f"=IF(S{r}=0,0,{pay(f'E{r}')})", "0"), cell(f"U{r}", f"=IF(S{r}=2,IF(ISNUMBER(F{r}),{pay(f'F{r}')},T{r}),0)", "0")]
        f.append(cell(f"V{r}", f'=IF(LEFT({key(f"D{r}")},1)="l",2,1)', "0"))
    put(f, 5, "IJKLM", ["My list", "Items", "Bought", "Estimate", "Paid"])
    for i, n in enumerate(["Need now", "Later"]):
        r = F0 + i
        q = f"$V${F0}:$V${IZ},{i + 1}"
        f += [cell(f"I{r}", n), cell(f"J{r}", f'=COUNTIFS({q},$S${F0}:$S${IZ},">0")', "0"), cell(f"K{r}", f"=COUNTIFS({q},$S${F0}:$S${IZ},2)", "0"), cell(f"L{r}", f"=ROUND(SUMIFS($T${F0}:$T${IZ},{q}),2)", M0), cell(f"M{r}", f"=ROUND(SUMIFS($U${F0}:$U${IZ},{q}),2)", M0)]
    f += [cell("I8", "Everything")] + [cell(f"{c}8", f"={c}6+{c}7", "0" if c in "JK" else M0) for c in "JKLM"]
    put(f, 12, "IJKLM", ["Room", "Length (ft)", "Width (ft)", "Area (sq ft)", ""])
    for k in range(NR):
        r = 13 + k
        put(f, r, "JK", data["size"][k])
        f += [cell(f"I{r}", f'=TRIM({SET}!B{R0 + k}&"")'), cell(f"L{r}", f'=IF(OR(N(J{r})<=0,N(K{r})<=0),"",ROUND(J{r}*K{r},0))', "#,##0")]
    f += [cell("I25", "Total"), cell("L25", "=SUM(L13:L24)", "#,##0")]
    return {"name": NH_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": IZ + 1, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 30, "C": 18, "D": 13, "E": 12, "F": 12, "G": 9, "H": 3, "I": 20, "J": 12, "K": 12, "L": 13, "M": 12, "N": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:G2", "NEW HOME SHOPPING LIST"), sub("I2:M2", "TOTALS", "center", KRAFT), sub("I11:M11", "ROOM SIZES: WILL IT FIT?", "left", TEAL_L)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:G{IZ}", f"$S{F0}=2", GOOD), bad_input(f"E{F0}:F{IZ}"), eq(f"D{F0}:D{IZ}", "Need now", SAND), bad_input("J13:K24")], "fills": [{"range": "B5:G5", "color": TEAL}, {"range": "I5:M5", "color": BRN}, {"range": "I6:M7", "color": CALC}, {"range": "I8:M8", "color": KRAFT}, {"range": "I12:L12", "color": TEAL}, {"range": "I13:I24", "color": CALC}, {"range": "L13:L24", "color": CALC}, {"range": "I25:L25", "color": KRAFT}],
            "borders": [{"range": f"B5:G{IZ}", "color": BORDER}, {"range": "I5:M8", "color": BORDER}, {"range": "I12:L25", "color": BORDER}], "validations": [{"range": f"C{F0}:C{IZ}", "type": "list_range", "source": ROOMS, "strict": False}, {"range": f"D{F0}:D{IZ}", "type": "list", "values": ["Need now", "Later"], "strict": False}, {"range": f"G{F0}:G{IZ}", "type": "list", "values": [TICK], "strict": False}],
            "number_formats": [{"range": f"E{F0}:F{IZ}", "format": MONEY}], "text_styles": [note("B3", 10), head("B5:G5"), head("I5:M5"), head("I12:L12"), bold(f"B{F0}:B{IZ}", 10), {"range": f"C{F0}:F{IZ}", "align": "center"}, bold(f"G{F0}:G{IZ}", 12, TEAL, "center"), bold("I6:I8", 10), {"range": "J6:M7", "align": "center"}, bold("J8:M8", 10, None, "center"), bold("I13:I25", 10), {"range": "J13:L24", "align": "center"}, bold("L25", 10, None, "center")]}


def dy_tab(data):
    f = [cell("B3", f'=IF({V["MOVE"]}=0,"Add your moving date on Setup.",TEXT({V["MOVE"]},"dddd, mmmm d, yyyy")&IF({V["LEFT"]}>1,": "&{V["LEFT"]}&" days to go.",IF({V["LEFT"]}=1,": that\'s tomorrow!",IF({V["LEFT"]}=0,": that\'s today!",": all done!"))))')]
    put(f, 5, "BCDE", ["Time", "What", "Who", "Done"])
    for k in range(ND):
        put(f, F0 + k, "BCDE", data["day"][k])
    z, g, a = F0 + ND - 1, F0 + NG - 1, F0 + ND + 3
    put(f, 5, "GH", ["Keep these with you", "In the bag"])
    for k in range(NG):
        put(f, F0 + k, "GH", data["bag"][k])
    f.append(cell(f"G{g + 1}", f'=SUMPRODUCT((TRIM(G{F0}:G{g}&"")<>"")*(H{F0}:H{g}<>"")*(H{F0}:H{g}<>FALSE))&" of "&SUMPRODUCT((TRIM(G{F0}:G{g}&"")<>"")*1)&" in the bag"'))
    put(f, a, "CD", ["Name", "Phone"])
    for k in range(6):
        put(f, a + 1 + k, "CD", data["phone"][k])
    return {"name": DY_T, "columns": [], "hide_gridlines": True, "tab_color": BRN, "grid_rows": a + 8, "grid_cols": 10, "column_widths": {"A": 2.5, "B": 13, "C": 42, "D": 18, "E": 10, "F": 3, "G": 40, "H": 12, "I": 2.5}, "section_bars": [title("B2:E2", "MOVING DAY"), sub("G2:H2", "ESSENTIALS BAG", "center", KRAFT), sub(f"C{a - 1}:D{a - 1}", "PHONE NUMBERS", "left", TEAL_L)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:E{z}", f'AND($C{F0}<>"",$E{F0}<>"",$E{F0}<>FALSE)', GOOD), cf(f"G{F0}:H{g}", f'AND($G{F0}<>"",$H{F0}<>"",$H{F0}<>FALSE)', GOOD)], "fills": [{"range": "B5:E5", "color": TEAL}, {"range": "G5:H5", "color": BRN}, {"range": f"C{a}:D{a}", "color": TEAL}], "borders": [{"range": f"B5:E{z}", "color": BORDER}, {"range": f"G5:H{g}", "color": BORDER}, {"range": f"C{a}:D{a + 6}", "color": BORDER}],
            "validations": [{"range": f"E{F0}:E{z}", "type": "list", "values": [TICK], "strict": False}, {"range": f"H{F0}:H{g}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"B{F0}:B{z}", "format": "h:mm AM/PM"}],
            "text_styles": [bold("B3", 12, BRN), head("B5:E5"), head("G5:H5"), head(f"C{a}:D{a}"), bold(f"B{F0}:B{z}", 10, BRN, "center"), bold(f"C{F0}:C{z}", 10), {"range": f"D{F0}:D{z}", "align": "center"}, bold(f"E{F0}:E{z}", 12, TEAL, "center"), bold(f"G{F0}:G{g}", 10), bold(f"H{F0}:H{g}", 12, TEAL, "center"), note(f"G{g + 1}", 10), bold(f"C{a + 1}:C{a + 6}", 10), {"range": f"D{a + 1}:D{a + 6}", "align": "center"}]}


def dash_tab(data):
    e, b = CZ + 2, F0 + NR
    L = V["LEFT"]
    f = [cell("B3", f'=IF({V["NAME"]}="","Hello! ","Hello, "&{V["NAME"]}&"! ")&IF({has(f"{SET}!C9")},"Next stop: "&TRIM({SET}!C9)&".","")'),
         cell("R4", f"=COUNTIF({ch('T')},2)", "0"), cell("R5", f'=COUNTIF({ch("T")},">0")', "0"), cell("R6", f'=COUNTIF({ch("H")},"Late")', "0"), cell("R7", f"={BX}!L{b}-{BX}!N{b}", "0")]
    ks = [kpi("B5", "DAYS TO GO", f'=IF({V["MOVE"]}=0,"-",IF({L}=0,"Today!",IF({L}<0,"Moved!",{L})))', "0", BRN), kpi("D5", "TASKS DONE", '=R4&" of "&R5', None, TEAL), kpi("F5", "BOXES PACKED", f'={BX}!M{b}&" of "&{BX}!L{b}', None, KRAFT), kpi("H5", "LEFT IN BUDGET", f"={BU}!M{e}", MN, BRN),
          kpi("B9", "TOTAL BUDGET", f"={BU}!J{e}", M0, TEAL), kpi("D9", "PAID SO FAR", f"={BU}!K{e}", M0, KRAFT), kpi("F9", "STILL TO PAY", f"={BU}!L{e}", M0, BRN), kpi("H9", "PEOPLE TOLD", f'=COUNTIF({WH}!S{F0}:S{WZ},2)&" of "&COUNTIF({WH}!S{F0}:S{WZ},">0")', None, TEAL)]
    f.append(cell("B13", f'=IF({V["MOVE"]}=0,"Add your moving date on Setup to start the countdown.",IF({L}<0,"Welcome home! "&IF(R7=1,"1 box","" &R7&" boxes")&" left to unpack.",IF({L}=0,"It\'s moving day! Open the Moving Day tab.",IF(R6>0,R6&IF(R6=1," task is"," tasks are")&" late. Start with the first one below.",IF({BU}!M{e}<0,"You\'re over budget. Have a look at Budget.",IF({L}=1,"1 day to go!",{L}&" days to go. You\'re on track!"))))))'))
    put(f, 16, "BCDE", ["Task", "Who", "Due", "Status"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({ch(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({ch('U')})<{k + 1},0,MOD(SMALL({ch('U')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("D")}&"")'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("G")})', "ddd, mmm d"), cell(f"E{r}", f'=IF($S{r}=0,"",{i("H")})')]
    put(f, 16, "GHI", ["Room", "Boxes packed", "Progress"])
    for k in range(9):
        r, x = 17 + k, F0 + k
        f += [cell(f"G{r}", f"={BX}!K{x}"), cell(f"H{r}", f'=IF(G{r}="","",{BX}!M{x}&" of "&{BX}!L{x})'), cell(f"I{r}", f"={BX}!O{x}")]
    y = 27
    s = "E17:E25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": TEAL, "grid_rows": y + 19, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 44, "C": 12, "D": 15, "E": 15, "F": 12, "G": 18, "H": 16, "I": 20, "J": 2.5, "R": 5, "S": 5}, "hidden_columns": ["R", "S"],
            "section_bars": [title("B2:I2", "OUR MOVE"), sub("B15:E15", "DO THESE NEXT", "left", SAND), sub("G15:I15", "PACKING BY ROOM"), sub(f"B{y}:E{y}", "BUDGET AND PAID SO FAR", "left", SAND), sub(f"G{y}:I{y}", "BOXES BY ROOM")], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", f'OR(LEFT($B$13,3)="Add",ISNUMBER(SEARCH(" late. ",$B$13)),ISNUMBER(SEARCH("over budget",$B$13)))', WARN), cf("B13:I13", '$B$13<>""', GOOD), eq(s, "Late", WARN), eq(s, "Today", SAND), eq(s, "Tomorrow", SAND)],
            "fills": [{"range": "B16:E16", "color": TEAL}, {"range": "G16:I16", "color": BRN}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B16:E25", "color": BORDER}, {"range": "G16:I25", "color": BORDER}],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), bold("B17:B25", 10), {"range": "C17:D25", "align": "center"}, bold(s, 10, None, "center"), bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold("I17:I25", 10, BRN)],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{BU_T}!J5:K{CZ}", "categories": f"{BU_T}!I{F0}:I{CZ}", "width": 16.5, "height": 8, "colors": [KRAFT, TEAL]}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{BX_T}!L5:M{b - 1}", "categories": f"{BX_T}!K{F0}:K{b - 1}", "width": 10.4, "height": 8, "colors": [KRAFT, TEAL]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, ch_tab, bu_tab, qu_tab, bx_tab, wh_tab, nh_tab, dy_tab)]
    return {"filename": "Moving Planner & Budget", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": BRN, "section_colors": [TEAL, SAND, TEAL_L], "chart_palette": [KRAFT, TEAL, BRN]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
