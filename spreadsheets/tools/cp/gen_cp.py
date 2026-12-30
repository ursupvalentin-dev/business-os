"""Sheetsmith spec generator: Camping Planner (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

PLM, FIRE, MOS, PLM_L, FIRE_L, MOS_L, WHITE = "4A3557", "C9582A", "C9CF8E", "ECE6F1", "FCE9DF", "F3F4DF", "FFFFFF"
C.configure(INK="2E2633", DARK=(PLM, FIRE), MAIN=PLM, SUBC=PLM_L, BORDER="DFD9E4", CALC="FAF8FB")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, SI_T, GE_T, ME_T, SH_T, JO_T, BU_T, LO_T = ("Start Here", "Dashboard", "Setup", "Campsites", "Gear", "Meals", "Shopping", "Camp Jobs", "Budget", "Trip Log")
SET, SI, GE, ME, SH, JO, BU, LO = (f"'{t}'" for t in (SET_T, SI_T, GE_T, ME_T, SH_T, JO_T, BU_T, LO_T))
F0, NS, NG, ND, NF, NJ, NE, NL, NC, NP, NY = 6, 15, 100, 10, 100, 60, 100, 40, 8, 8, 6
SZ, GZ, DZ, FZ, JZ, EZ, LZ, CZ, YZ = (F0 + n - 1 for n in (NS, NG, ND, NF, NJ, NE, NL, NC, NY))
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["TD", "NAME", "ARR", "NT", "NP", "WAT", "WOOD", "ICE", "YR"])}
TICK, M0, MN = "✓", "$#,##0", "$#,##0;-$#,##0"
TR0 = 18
TRZ = TR0 + NP - 1
CAMP = f"{SET}!$C${TR0}:$C${TRZ}"
KEEP = ["Cooler", "Dry box", "Drinks", "Supplies"]
WHEN = ["Before", "Arriving", "Every day", "Leaving"]
FEAT = ["Bathrooms", "Showers", "Water", "Fires", "Swimming"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z: (lambda c: f"{s}!${c}${F0}:${c}${z}")
ge, sh, jo, me = rng(GE, GZ), rng(SH, FZ), rng(JO, JZ), rng(ME, DZ)
arr = lambda l: "{" + ",".join(f'"{x.lower()}"' for x in l) + "}"


def default_data():
    X = TICK
    d = lambda m, a, y=2027: (y, m, a)
    camp = [("Dana", "Adult"), ("Alex", "Adult"), ("Milo", "Kid"), ("Ivy", "Kid")]
    sites = [("Pine Lake Campground", "Site 22, by the water", 68, 32, X, X, X, X, X, 5, X), ("Cedar Hollow", "Loop B", 41, 26, X, None, X, X, None, 4, None), ("Granite Creek", "Walk-in sites", 95, 18, X, None, None, X, X, 4, None), ("Meadow View RV and Tents", "Tent area", 35, 48, X, X, X, X, X, 3, None), ("Fern Ridge", "Site 7", 120, 0, None, None, None, X, None, 4, None)]
    g = lambda grp, l: [(n, grp, w, q, h, p, c) for n, w, q, h, p, c in l]
    gear = (g("Sleeping", [("Tent and stakes", "Alex", 1, X, X, None), ("Ground sheet", "Alex", 1, X, X, None), ("Sleeping bags", "Everyone", 4, X, X, None), ("Sleeping pads", "Everyone", 4, X, None, None), ("Pillows", "Everyone", 4, X, None, None), ("Extra blanket", "Dana", 1, X, None, None)])
            + g("Kitchen", [("Camp stove", "Dana", 1, X, X, None), ("Stove gas", "Dana", 2, None, None, 6.5), ("Pot and pan", "Dana", 1, X, X, None), ("Plates, cups and cutlery", "Dana", 4, X, X, None), ("Cooler", "Dana", 1, X, None, None), ("Lighter and matches", "Alex", 1, X, X, None), ("Dish soap and sponge", "Dana", 1, X, None, None), ("Trash bags", "Dana", 1, X, X, None), ("Water jug", "Alex", 2, X, None, None)])
            + g("Camp", [("Camp chairs", "Alex", 4, X, X, None), ("Folding table", "Alex", 1, X, None, None), ("Lantern", "Alex", 1, X, X, None), ("Headlamps", "Everyone", 4, X, None, None), ("Spare batteries", "Alex", 1, None, None, 12), ("Rope and tarp", "Alex", 1, X, X, None)])
            + g("Clothes", [("Warm layers", "Everyone", 4, X, None, None), ("Rain jackets", "Everyone", 4, X, None, None), ("Hiking shoes", "Everyone", 4, X, None, None), ("Swimsuits and towels", "Everyone", 4, X, None, None)])
            + g("Health", [("First aid kit", "Dana", 1, X, X, None), ("Sunscreen", "Dana", 1, X, X, None), ("Bug spray", "Dana", 1, None, None, 9.5), ("Medicines", "Dana", 1, X, None, None), ("Toothbrushes", "Everyone", 4, X, None, None)])
            + g("Fun", [("Fishing rods", "Milo", 2, X, None, None), ("Card games", "Ivy", 1, X, X, None), ("Star map", "Ivy", 1, None, None, 14)]))
    meals = [(None, "Sandwiches", "Foil pack chicken", "S'mores", "Dana"), ("Pancakes", "Wraps", "Chili", "Trail mix", "Alex"), ("Eggs and bacon", "Quesadillas", None, "Popcorn", "Dana"), ("Oatmeal", "Leftovers", None, "Fruit", "Alex")]
    shop = [("Chicken thighs", "Cooler", 1.5, None, "pieces", 11, None), ("Bacon", "Cooler", None, 1, "pack", 7.5, None), ("Eggs", "Cooler", 2, None, "eggs", 4, None), ("Cheese", "Cooler", None, 2, "bags", 8, None), ("Milk", "Cooler", None, 1, "half gallon", 3, None), ("Tortillas", "Dry box", 4, None, "tortillas", 7, X), ("Bread", "Dry box", None, 1, "loaf", 3.5, None), ("Pancake mix", "Dry box", None, 1, "box", 3.5, X), ("Beans and tomatoes for chili", "Dry box", None, 5, "cans", 7, X), ("Potatoes and carrots", "Dry box", None, 4, "lb", 5.5, None), ("Oatmeal packets", "Dry box", 1, None, "packets", 4, X), ("Marshmallows, chocolate, crackers", "Dry box", None, 1, "s'mores kit", 12, X), ("Trail mix", "Dry box", None, 2, "bags", 11, X), ("Apples and oranges", "Dry box", 3, None, "pieces", 9, None), ("Coffee", "Drinks", None, 1, "bag", 9, X), ("Hot chocolate", "Drinks", 2, None, "packets", 4, X), ("Foil", "Supplies", None, 1, "roll", 5, X), ("Paper towels", "Supplies", None, 2, "rolls", 4, X)]
    jobs = [("Before", "Book the site", "Dana", X), ("Before", "Check the weather and fire rules", "Alex", None), ("Before", "Set the tent up at home to test it", "Alex", X), ("Before", "Freeze water bottles for the cooler", "Dana", None), ("Before", "Tell someone where you're going", "Dana", None), ("Before", "Download offline maps", "Alex", X), ("Arriving", "Pick flat ground for the tent", "Alex", None), ("Arriving", "Put up the tent", "Alex", None), ("Arriving", "Roll out the sleeping bags", "Ivy", None), ("Arriving", "Set up the kitchen", "Dana", None), ("Arriving", "Fill the water jugs", "Milo", None), ("Every day", "Lock food away at night", "Dana", None), ("Every day", "Put the fire fully out", "Alex", None), ("Every day", "Wash the dishes", "Milo", None), ("Every day", "Tidy the tent", "Ivy", None), ("Leaving", "Dry and fold the tent", "Alex", None), ("Leaving", "Pick up every bit of trash", "Milo", None), ("Leaving", "Check under the table and in the trees", "Ivy", None), ("Leaving", "Check the fire is cold", "Alex", None)]
    cats = [("Campsite", 100), ("Food", 130), ("Gear", 60), ("Fuel", 45), ("Firewood and ice", 45), ("Fun", 40), ("Eating out", 40), ("Other", 20)]
    exp = [(d(5, 2), "Pine Lake, 3 nights", "Campsite", 96), (d(7, 3), "New lantern", "Gear", 24.5), (d(7, 10), "Dry food shop", "Food", 62.5), (d(7, 11), "Fishing license", "Fun", 18)]
    log = [(d(5, 28), "Cedar Hollow", "Oregon", 2, 4, 142, 4, "Owls at night"), (d(6, 18), "Granite Creek", "Oregon", 2, 2, 98, 5, "Swimming hole all to ourselves"), (d(8, 14, 2026), "Pine Lake Campground", "Washington", 3, 4, 231, 5, "Ivy caught her first fish"), (d(6, 26, 2026), "Fern Ridge", "Washington", 1, 4, 47, 3, "Rain, but great card games"), (d(9, 4, 2025), "Cedar Hollow", "Oregon", 2, 4, 138, 4, "Meteor shower"), (d(7, 11, 2025), "Dune Beach", "Oregon", 4, 4, 296, 4, "Sandcastle contest"), (d(8, 2, 2024), "Meadow View RV and Tents", "Oregon", 2, 3, 165, 3, "Our first family trip")]
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    return {"name": "Dana", "today": d(7, 12), "trip": "Pine Lake Weekend", "arr": d(7, 16), "nights": 3, "water": 1, "wood": 1.5, "ice": 1, "map": None, "phone": None, "camp": pad(camp, NP, 2), "sites": pad(sites, NS, 11), "gear": pad(gear, NG, 7), "groups": ["Sleeping", "Kitchen", "Camp", "Clothes", "Health", "Fun", None, None], "meals": pad(meals, ND, 5), "shop": pad(shop, NF, 7), "jobs": pad(jobs, NJ, 4), "cats": cats, "exp": pad(exp, NE, 4), "log": pad(log, NL, 8)}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your dates and who's coming. See how much water, wood and ice to bring.", "2. Campsites: compare places. Each one gets a score out of 100.", "3. Gear: tick what you have, then tick it again when it's packed.", "4. Meals and Shopping: plan each day. Amounts per person are worked out for you.", "5. Camp Jobs: who does what, from booking to packing up.", "6. Budget: set it, then log what you spend.", "7. Trip Log: keep a memory of every trip."]
    tips = [("Next trip?", "Make a copy, or clear the Packed, Got it and Done ticks. Your gear list stays."), ("Meals", "Breakfast on the first day and dinner on the last day aren't counted as missing."), ("Water", "A gallon a person each day is a common rule of thumb. Take more in the heat."), ("Safety", "Check the weather, fire rules and food storage rules with your campground."), ("The example", "Campgrounds and prices are made up."), ("Ticks", "Pick the tick from the list, or type an x."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: packed, bought or done."), (MOS_L, "Yellow: still to pack or buy."), (WARN, "Red: missing, late, or something to check.")]
    return C.start_tab(START, "CAMPING PLANNER", "Plan it, pack it and enjoy the campfire.", steps, tips, colors, "Thank you for your purchase! Happy camping.", PLM, FIRE, FIRE_L, FIRE)


def set_tab(data):
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jul 12, 2027."), ("Trip name", "trip", None, "Shown on the Dashboard."), ("Arrive", "arr", DATE_FMT, "The day you get to camp."), ("Nights", "nights", "0", f"Up to {ND - 1}."), ("Water per person each day (gallons)", "water", "0.0", "For drinking, cooking and washing."), ("Firewood bundles each night", "wood", "0.0", "Buy it near the campground."), ("Bags of ice each day", "ice", "0.0", "For your cooler."), ("Campground phone", "phone", None, "Handy if you're running late."), ("Address or map link", "map", None, "For the driver.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    put(f, TR0 - 1, "BCD", ["Who's coming", "Name", "Adult or kid"])
    for k in range(NP):
        r = TR0 + k
        put(f, r, "BCD", [f"Camper {k + 1}", *data["camp"][k]])
        f.append(cell(f"S{r}", f"={key(f'C{r}')}"))
    z = TRZ + 2
    put(f, z, "BCD", ["What to bring", "", ""])
    vals = [f"=IF({okd('C6')},INT(C6),TODAY())", '=TRIM(C5&"")', f"=IF({okd('C8')},INT(C8),0)", f"=MIN({ND - 1},MAX(0,INT(N(C9))))", f'=SUMPRODUCT((S{TR0}:S{TRZ}<>"")*1)', "=MAX(0,N(C10))", "=MAX(0,N(C11))", "=MAX(0,N(C12))", "=YEAR(R4)"]
    f += [cell(f"R{4 + i}", v, DATE_FMT if i == 0 else "0") for i, v in enumerate(vals)]
    kid = f'SUMPRODUCT((S{TR0}:S{TRZ}<>"")*(LEFT(LOWER(TRIM(D{TR0}:D{TRZ}&"")),1)="k"))'
    pl = lambda x, a: f'{x}&IF({x}=1," {a}"," {a}s")'
    f += [cell("R13", f"={kid}", "0"), cell(f"B{z + 1}", "Campers"), cell(f"C{z + 1}", "=R8", "0"), cell(f"D{z + 1}", f'=IF(R8=0,"Add names above.",{pl("(R8-R13)", "adult")}&" and "&{pl("R13", "kid")})'),
          cell(f"B{z + 2}", "Water (gallons)"), cell(f"C{z + 2}", '=IF(R7=0,"",ROUNDUP(ROUND(R9*R8*(R7+1),4),0))', "#,##0"), cell(f"D{z + 2}", "Fill it at camp if your site has drinking water."), cell(f"B{z + 3}", "Firewood bundles"), cell(f"C{z + 3}", '=IF(R7=0,"",ROUNDUP(ROUND(R10*R7,4),0))', "#,##0"), cell(f"D{z + 3}", "Check that fires are allowed first."),
          cell(f"B{z + 4}", "Bags of ice"), cell(f"C{z + 4}", '=IF(R7=0,"",ROUNDUP(ROUND(R11*(R7+1),4),0))', "#,##0"), cell(f"D{z + 4}", "Frozen water bottles work too."), cell(f"B{z + 5}", "Go home"), cell(f"C{z + 5}", '=IF(OR(R6=0,R7=0),"",R6+R7)', DATE_FMT), cell(f"D{z + 5}", "The day you pack up.")]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": PLM, "grid_rows": z + 7, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 38, "C": 26, "D": 56, "E": 2.5, "R": 10, "S": 10}, "hidden_columns": ["R", "S"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_date("C8"), cf("C8:C9", 'C8=""', WARN), cf("C9", f'AND($C$9<>"",OR(NOT(ISNUMBER($C$9)),N($C$9)<1,N($C$9)>{ND - 1}))', WARN), bad_input("C10:C12"), cf(f"C{TR0}:C{TRZ}", f'AND($S{TR0}<>"",SUMPRODUCT(($S${TR0}:$S${TRZ}=$S{TR0})*1)>1)', WARN)], "validations": [{"range": f"D{TR0}:D{TRZ}", "type": "list", "values": ["Adult", "Kid"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": MOS_L}, {"range": f"B{TR0 - 1}:D{TR0 - 1}", "color": MOS_L}, {"range": f"B{z}:D{z}", "color": PLM}, {"range": f"C{z + 1}:C{z + 5}", "color": CALC}], "borders": [{"range": "B4:D14", "color": BORDER}, {"range": f"B{TR0 - 1}:D{TRZ}", "color": BORDER}, {"range": f"B{z}:D{z + 5}", "color": BORDER, "inner_vertical": False}], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold(f"B{TR0 - 1}:D{TR0 - 1}", 10, None, "center"), bold("B5:B14", 10), bold("C5:C14", 11, FIRE, "center"), note("D5:D14", 9), bold(f"B{TR0}:B{TRZ}", 10), bold(f"C{TR0}:C{TRZ}", 11, FIRE, "center"), {"range": f"D{TR0}:D{TRZ}", "align": "center"}, bold(f"B{z}", 10, WHITE, "left"), bold(f"B{z + 1}:B{z + 5}", 10), bold(f"C{z + 1}:C{z + 5}", 12, None, "center"), note(f"D{z + 1}:D{z + 5}", 9)]}


def si_tab(data):
    f = [cell("B3", "Tick what each place has and rate how much you like it, from 1 to 5. Then tick your pick.")]
    put(f, 5, "BCDEFGHIJKLMNO", ["Campground", "Site", "Miles away", "Per night", *FEAT, "Rating (1-5)", "My pick", "Whole stay", "Score", "Result"])
    f += [cell("U4", f'=IF(COUNTIF(U{F0}:U{SZ},">0")=0,0,SMALL(U{F0}:U{SZ},COUNTIF(U{F0}:U{SZ},0)+1))', "0"), cell("V4", f"=IF(COUNT(N{F0}:N{SZ})=0,-1,MAX(N{F0}:N{SZ}))", "0"), cell("W4", f"=SUMPRODUCT(MAX(W{F0}:W{SZ}))", "0")]
    for k in range(NS):
        r = F0 + k
        put(f, r, "BCDEFGHIJKL", data["sites"][k])
        f += [cell(f"S{r}", f'=IF({key(f"B{r}")}="",0,1)', "0"), cell(f"T{r}", "=" + "+".join(f"IF({tick(f'{c}{r}')},1,0)" for c in "FGHIJ"), "0"), cell(f"U{r}", f'=IF(AND(S{r}=1,ISNUMBER(E{r})),MAX(0,E{r}),"")', "0"), cell(f"W{r}", f"=IF(AND(S{r}=1,{tick(f'L{r}')}),{NS - k},0)", "0"),
              cell(f"M{r}", f'=IF(U{r}="","",ROUND(U{r}*{V["NT"]},2))', M0), cell(f"N{r}", f'=IF(S{r}=0,"",ROUND(8*T{r}+8*MIN(5,MAX(0,N(K{r})))+IF(U{r}="",0,IF(U{r}=0,20,20*$U$4/U{r})),0))', "0"),
              cell(f"O{r}", f'=IF(S{r}=0,"",IF(W{r}>0,"My pick",IF(N{r}=$V$4,"Top score","")))')]
    z = SZ + 2
    f += [cell(f"B{z}", "How the score works"), cell(f"B{z + 1}", "8 points for each tick, 8 for each point of your rating, and up to 20 for a low price. The top is 100."), cell("S3", f"=IF(W4=0,0,{NS + 1}-W4)", "0")]
    s, hid = f"O{F0}:O{SZ}", list("STUVW")
    return {"name": SI_T, "columns": [], "hide_gridlines": True, "tab_color": FIRE, "grid_rows": z + 20, "grid_cols": 23, "freeze": f"C{F0}", "column_widths": dict({"A": 2.5, "B": 28, "C": 24, "D": 11, "E": 11, "F": 11, "G": 10, "H": 9, "I": 9, "J": 11, "K": 12, "L": 10, "M": 12, "N": 9, "O": 14, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:O2", "CAMPSITES"), sub(f"B{z + 3}:H{z + 3}", "SCORES", "left", FIRE_L)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:B{SZ}", f"$W{F0}>0", GOOD), bad_input(f"D{F0}:E{SZ}"), cf(f"K{F0}:K{SZ}", f'AND($K{F0}<>"",OR(NOT(ISNUMBER($K{F0})),N($K{F0})<1,N($K{F0})>5))', WARN), eq(s, "My pick", GOOD), eq(s, "Top score", MOS_L)], "fills": [{"range": "B5:L5", "color": PLM}, {"range": "M5:O5", "color": FIRE}, {"range": f"M{F0}:O{SZ}", "color": CALC}], "borders": [{"range": f"B5:O{SZ}", "color": BORDER}],
            "validations": [{"range": f"F{F0}:J{SZ}", "type": "list", "values": [TICK], "strict": False}, {"range": f"L{F0}:L{SZ}", "type": "list", "values": [TICK], "strict": False}, {"range": f"K{F0}:K{SZ}", "type": "list", "values": ["1", "2", "3", "4", "5"], "strict": False}], "number_formats": [{"range": f"E{F0}:E{SZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:O5"), bold(f"B{F0}:B{SZ}", 10), {"range": f"C{F0}:E{SZ}", "align": "center"}, bold(f"F{F0}:J{SZ}", 12, PLM, "center"), bold(f"K{F0}:K{SZ}", 10, FIRE, "center"), bold(f"L{F0}:L{SZ}", 12, FIRE, "center"), {"range": f"M{F0}:M{SZ}", "align": "center"}, bold(f"N{F0}:O{SZ}", 10, None, "center"), bold(f"B{z}", 10), note(f"B{z + 1}", 9)],
            "charts": [{"type": "bar", "anchor": f"B{z + 4}", "data": f"{SI_T}!N5:N{SZ}", "categories": f"{SI_T}!B{F0}:B{SZ}", "width": 19, "height": 7.5, "colors": [FIRE], "legend": False}]}


def ge_tab(data):
    f = []
    put(f, 5, "BCDEFGHI", ["Item", "Group", "Who packs it", "How many", "Have it", "Packed", "Price each", "Status"])
    for k in range(NG):
        r = F0 + k
        put(f, r, "BCDEFGH", data["gear"][k])
        f += [cell(f"S{r}", f'=IF({key(f"B{r}")}="",0,IF({tick(f"G{r}")},3,IF({tick(f"F{r}")},2,1)))', "0"), cell(f"T{r}", f"={key(f'C{r}')}"), cell(f"U{r}", f"=IF(S{r}=1,ROUND(MAX(0,N(H{r}))*IF(N(E{r})>0,E{r},1),2),0)", "0"), cell(f"V{r}", f'=IF(S{r}=1,{k + 1},"")', "0"), cell(f"I{r}", f'=IF(S{r}=0,"",CHOOSE(S{r},"Buy or borrow","To pack","Packed"))')]
    put(f, 5, "KLMNO", ["Group", "Items", "Packed", "To buy", "Progress"])
    for k in range(NC):
        r = F0 + k
        kk = key(f"K{r}")
        put(f, r, "K", [data["groups"][k]])
        n = lambda c: f'=IF({kk}="","",COUNTIFS($T${F0}:$T${GZ},{esc(kk)},$S${F0}:$S${GZ},"{c}"))'
        f += [cell(f"L{r}", n(">0"), "0"), cell(f"M{r}", n("=3"), "0"), cell(f"N{r}", n("=1"), "0"), cell(f"O{r}", f'=IF(N(L{r})=0,"",{bar10(f"M{r}/L{r}")})')]
    z = CZ + 1
    S = f"$S${F0}:$S${GZ}"
    f += [cell(f"K{z}", "All gear"), cell(f"L{z}", f'=COUNTIF({S},">0")', "0"), cell(f"M{z}", f"=COUNTIF({S},3)", "0"), cell(f"N{z}", f"=COUNTIF({S},1)", "0"), cell(f"O{z}", f'=IF(L{z}=0,"",{bar10(f"M{z}/L{z}")})'), cell(f"K{z + 1}", "Still to buy"), cell(f"L{z + 1}", f"=ROUND(SUM(U{F0}:U{GZ}),2)", M0),
          cell("B3", f'=M{z}&" of "&L{z}&" things packed. "&IF(N{z}=0,"You have everything.",N{z}&" still to buy or borrow.")')]
    s, hid = f"I{F0}:I{GZ}", list("STUV")
    return {"name": GE_T, "columns": [], "hide_gridlines": True, "tab_color": PLM, "grid_rows": GZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 30, "C": 14, "D": 15, "E": 11, "F": 9, "G": 9, "H": 12, "I": 15, "J": 3, "K": 18, "L": 9, "M": 9, "N": 9, "O": 18, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:I2", "GEAR"), sub("K2:O2", "BY GROUP", "center", MOS), sub(f"K{z + 3}:O{z + 3}", "PACKED BY GROUP", "left", PLM_L)], "formulas": f,
            "conditional_formats": [eq(s, "Packed", GOOD), eq(s, "To pack", MOS_L), eq(s, "Buy or borrow", FIRE_L), cf(f"C{F0}:C{GZ}", f'AND($T{F0}<>"",SUMPRODUCT((LOWER(TRIM($K${F0}:$K${CZ}&""))=$T{F0})*1)=0)', WARN), bad_input(f"E{F0}:E{GZ}"), bad_input(f"H{F0}:H{GZ}")], "fills": [{"range": "B5:H5", "color": PLM}, {"range": "I5", "color": FIRE}, {"range": f"I{F0}:I{GZ}", "color": CALC}, {"range": "K5:O5", "color": FIRE}, {"range": f"L{F0}:O{CZ}", "color": CALC}, {"range": f"K{z}:O{z}", "color": MOS}, {"range": f"K{z + 1}:L{z + 1}", "color": MOS_L}], "borders": [{"range": f"B5:I{GZ}", "color": BORDER}, {"range": f"K5:O{z}", "color": BORDER}, {"range": f"K{z + 1}:L{z + 1}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{GZ}", "type": "list_range", "source": f"{GE}!$K${F0}:$K${CZ}", "strict": False}, {"range": f"D{F0}:D{GZ}", "type": "list_range", "source": CAMP, "strict": False}, {"range": f"F{F0}:G{GZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"H{F0}:H{GZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:I5"), head("K5:O5"), bold(f"B{F0}:B{GZ}", 10), {"range": f"C{F0}:E{GZ}", "align": "center"}, bold(f"F{F0}:G{GZ}", 12, PLM, "center"), {"range": f"H{F0}:H{GZ}", "align": "center"}, bold(s, 10, None, "center"), bold(f"K{F0}:K{z + 1}", 10), {"range": f"L{F0}:N{CZ}", "align": "center"}, bold(f"L{z}:N{z}", 10, None, "center"), bold(f"L{z + 1}", 10, None, "center"), bold(f"O{F0}:O{z}", 10, PLM)],
            "charts": [{"type": "bar", "anchor": f"K{z + 4}", "data": f"{GE_T}!L5:M{CZ}", "categories": f"{GE_T}!K{F0}:K{CZ}", "width": 12, "height": 7.5, "colors": [MOS, PLM]}]}


def me_tab(data):
    A, N_ = V["ARR"], V["NT"]
    f = []
    put(f, 5, "BCDEFGHI", ["Day", "Date", "Breakfast", "Lunch", "Dinner", "Snack or treat", "Cook", "Check"])
    ex = lambda c, r: f'IF({key(f"{c}{r}")}="",1,0)'
    for k in range(ND):
        r = F0 + k
        put(f, r, "DEFGH", data["meals"][k])
        f += [cell(f"B{r}", f'=IF(AND({N_}>0,{k}<={N_}),{k + 1},"")', "0"), cell(f"C{r}", f'=IF(OR(B{r}="",{A}=0),"",{A}+{k})', "ddd, mmm d"), cell(f"S{r}", f'=IF(B{r}="",0,{"0" if k == 0 else ex("D", r)})', "0"), cell(f"T{r}", f'=IF(B{r}="",0,{ex("E", r)})', "0"), cell(f"U{r}", f'=IF(OR(B{r}="",B{r}={N_}+1),0,{ex("F", r)})', "0"),
              cell(f"I{r}", f'=IF(B{r}="","",IF(S{r}+T{r}+U{r}=0,"All planned","Add "&IF(S{r}=1,"breakfast",IF(T{r}=1,"lunch","dinner"))&IF(S{r}+T{r}+U{r}>1," and more","")))')]
    f += [cell("U4", f"=SUM(S{F0}:U{DZ})", "0"), cell("B3", f'=IF({N_}=0,"Add your nights on Setup to see each day.",IF(U4=0,"Every meal is planned.",U4&IF(U4=1," meal"," meals")&" still to plan."))')]
    s = f"I{F0}:I{DZ}"
    return {"name": ME_T, "columns": [], "hide_gridlines": True, "tab_color": MOS, "grid_rows": DZ + 10, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 7, "C": 15, "D": 26, "E": 26, "F": 26, "G": 24, "H": 14, "I": 24, "J": 2.5, "S": 3, "T": 3, "U": 3}, "hidden_columns": ["S", "T", "U"], "section_bars": [title("B2:I2", "MEALS"), sub(f"B{DZ + 2}:I{DZ + 2}", "EASY CAMP MEALS", "left", MOS_L)], "row_heights": {str(r): 28 for r in range(F0, DZ + 1)},
            "formulas": f + [x for i, (a, b) in enumerate([("One pan", "Breakfast hash, fried rice, sausage and peppers"), ("In foil", "Chicken and potatoes, fish and lemon, stuffed peppers"), ("No cooking", "Wraps, bagels, hummus and vegetables, cheese and crackers"), ("Make at home first", "Chili, pasta salad, pancake mix in a jar, marinated meat"), ("Over the fire", "Hot dogs, corn, skewers, s'mores")]) for x in (cell(f"B{DZ + 3 + i}", a), cell(f"D{DZ + 3 + i}", b))],
            "conditional_formats": [eq(s, "All planned", GOOD), cf(s, f'LEFT($I{F0},3)="Add"', MOS_L), cf(f"D{F0}:H{DZ}", f'AND($B{F0}="",D{F0}<>"")', WARN)], "fills": [{"range": "B5:I5", "color": PLM}, {"range": f"B{F0}:C{DZ}", "color": CALC}, {"range": f"I{F0}:I{DZ}", "color": CALC}], "borders": [{"range": f"B5:I{DZ}", "color": BORDER}], "validations": [{"range": f"H{F0}:H{DZ}", "type": "list_range", "source": CAMP, "strict": False}],
            "text_styles": [note("B3", 10), head("B5:I5"), bold(f"B{F0}:B{DZ}", 11, FIRE, "center"), {"range": f"C{F0}:C{DZ}", "align": "center"}, {"range": f"D{F0}:G{DZ}", "align": "center", "wrap": True}, bold(f"H{F0}:H{DZ}", 10, None, "center"), bold(s, 10, None, "center"), bold(f"B{DZ + 3}:B{DZ + 7}", 10, FIRE), {"range": f"D{DZ + 3}:D{DZ + 7}", "size": 10}]}


def sh_tab(data):
    P = V["NP"]
    f = [cell("B3", f'="Amounts per person are for "&{P}&IF({P}=1," camper."," campers.")')]
    put(f, 5, "BCDEFGHIJ", ["Item", "Kept in", "Each person", "Or one total", "Unit", "Price", "Got it", "Buy", "Status"])
    for k in range(NF):
        r = F0 + k
        put(f, r, "BCDEFGH", data["shop"][k])
        f += [cell(f"S{r}", f'=IF({key(f"B{r}")}="",0,IF({tick(f"H{r}")},2,1))', "0"), cell(f"T{r}", f'=IFERROR(MATCH({key(f"C{r}")},{arr(KEEP)},0),0)', "0"), cell(f"U{r}", f"=IF(S{r}=0,0,ROUND(MAX(0,N(G{r})),2))", "0"), cell(f"V{r}", f'=IF(S{r}=1,{k + 1},"")', "0"), cell(f"W{r}", f"=IF(S{r}=0,0,IF(N(E{r})>0,E{r},ROUNDUP(ROUND(MAX(0,N(D{r}))*{P},4),0)))", "0"),
              cell(f"I{r}", f'=IF(W{r}=0,"",W{r}&" "&TRIM(F{r}&""))'), cell(f"J{r}", f'=IF(S{r}=0,"",IF(S{r}=2,"Got it","To buy"))')]
    put(f, 5, "LMNO", ["Kept in", "Items", "Got", "Price"])
    for k, n in enumerate(KEEP):
        r = F0 + k
        f += [cell(f"L{r}", n), cell(f"M{r}", f'=COUNTIFS($T${F0}:$T${FZ},{k + 1},$S${F0}:$S${FZ},">0")', "0"), cell(f"N{r}", f"=COUNTIFS($T${F0}:$T${FZ},{k + 1},$S${F0}:$S${FZ},2)", "0"), cell(f"O{r}", f"=ROUND(SUMIFS($U${F0}:$U${FZ},$T${F0}:$T${FZ},{k + 1}),2)", M0)]
    f += [cell("L10", "Everything"), cell("M10", f'=COUNTIF($S${F0}:$S${FZ},">0")', "0"), cell("N10", f"=COUNTIF($S${F0}:$S${FZ},2)", "0"), cell("O10", f"=ROUND(SUM($U${F0}:$U${FZ}),2)", M0), cell("L11", "Per person"), cell("O11", f'=IF({P}=0,"",ROUND(O10/{P},2))', MONEY)]
    z = TRZ + 2
    f += [cell("L13", "Also bring"), cell("L14", "Water (gallons)"), cell("O14", f"={SET}!C{z + 2}", "0"), cell("L15", "Firewood bundles"), cell("O15", f"={SET}!C{z + 3}", "0"), cell("L16", "Bags of ice"), cell("O16", f"={SET}!C{z + 4}", "0")]
    s, hid = f"J{F0}:J{FZ}", list("STUVW")
    return {"name": SH_T, "columns": [], "hide_gridlines": True, "tab_color": FIRE, "grid_rows": FZ + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 34, "C": 13, "D": 13, "E": 13, "F": 15, "G": 11, "H": 9, "I": 18, "J": 12, "K": 3, "L": 20, "M": 10, "N": 10, "O": 12, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:J2", "SHOPPING LIST"), sub("L2:O2", "WHERE IT GOES", "center", MOS), sub("L18:O18", "ITEMS AND GOT", "left", FIRE_L)], "formulas": f,
            "conditional_formats": [eq(s, "Got it", GOOD), eq(s, "To buy", MOS_L), cf(f"C{F0}:C{FZ}", f'AND(TRIM($C{F0}&"")<>"",$T{F0}=0)', WARN), bad_input(f"D{F0}:E{FZ}"), bad_input(f"G{F0}:G{FZ}")], "fills": [{"range": "B5:H5", "color": PLM}, {"range": "I5:J5", "color": FIRE}, {"range": f"I{F0}:J{FZ}", "color": CALC}, {"range": "L5:O5", "color": FIRE}, {"range": "L6:O9", "color": CALC}, {"range": "L10:O10", "color": MOS}, {"range": "L11:O11", "color": MOS_L}, {"range": "L13:O13", "color": PLM}, {"range": "L14:O16", "color": CALC}],
            "borders": [{"range": f"B5:J{FZ}", "color": BORDER}, {"range": "L5:O11", "color": BORDER}, {"range": "L13:O16", "color": BORDER, "inner_vertical": False}], "validations": [{"range": f"C{F0}:C{FZ}", "type": "list", "values": KEEP, "strict": False}, {"range": f"H{F0}:H{FZ}", "type": "list", "values": [TICK], "strict": False}], "number_formats": [{"range": f"G{F0}:G{FZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:J5"), head("L5:O5"), bold(f"B{F0}:B{FZ}", 10), {"range": f"C{F0}:G{FZ}", "align": "center"}, bold(f"H{F0}:H{FZ}", 12, PLM, "center"), bold(f"I{F0}:I{FZ}", 10, FIRE, "center"), bold(s, 10, None, "center"), bold("L6:L11", 10), {"range": "M6:O9", "align": "center"}, bold("M10:O11", 10, None, "center"), bold("L13", 10, WHITE, "left"), bold("L14:L16", 10), bold("O14:O16", 11, None, "center")],
            "charts": [{"type": "bar", "anchor": "L19", "data": f"{SH_T}!M5:N9", "categories": f"{SH_T}!L6:L9", "width": 10, "height": 7, "colors": [MOS, FIRE]}]}


def jo_tab(data):
    f = []
    put(f, 5, "BCDE", ["When", "Job", "Who", "Done"])
    for k in range(NJ):
        r = F0 + k
        put(f, r, "BCDE", data["jobs"][k])
        f += [cell(f"S{r}", f'=IF({key(f"C{r}")}="",0,IF({tick(f"E{r}")},2,1))', "0"), cell(f"T{r}", f'=IFERROR(MATCH({key(f"B{r}")},{arr(WHEN)},0),5)', "0"), cell(f"U{r}", f"={key(f'D{r}')}"), cell(f"V{r}", f'=IF(S{r}=1,T{r}*1000+{k + 1},"")', "0")]
    put(f, 5, "GHIJ", ["When", "Jobs", "Done", "Progress"])
    q = lambda c, x, n: f'COUNTIFS(${c}${F0}:${c}${JZ},{x},$S${F0}:$S${JZ},"{n}")'
    for k, n in enumerate(WHEN):
        r = F0 + k
        f += [cell(f"G{r}", n), cell(f"H{r}", "=" + q("T", k + 1, ">0"), "0"), cell(f"I{r}", "=" + q("T", k + 1, "=2"), "0"), cell(f"J{r}", f'=IF(H{r}=0,"",{bar10(f"I{r}/H{r}")})')]
    f += [cell("G10", "All jobs"), cell("H10", f'=COUNTIF($S${F0}:$S${JZ},">0")', "0"), cell("I10", f"=COUNTIF($S${F0}:$S${JZ},2)", "0"), cell("J10", f'=IF(H10=0,"",{bar10("I10/H10")})'), cell("B3", '=I10&" of "&H10&" jobs done."')]
    put(f, 13, "GHIJ", ["Camper", "Jobs", "Done", "Progress"])
    for k in range(NP):
        r, kk = 14 + k, f"{SET}!S{TR0 + k}"
        f += [cell(f"G{r}", f'=TRIM({SET}!C{TR0 + k}&"")')] + [cell(f"{c}{r}", f'=IF({kk}="","",{q("U", esc(kk), n)})', "0") for c, n in (("H", ">0"), ("I", "=2"))] + [cell(f"J{r}", f'=IF(N(H{r})=0,"",{bar10(f"I{r}/H{r}")})')]
    hid = list("STUV")
    return {"name": JO_T, "columns": [], "hide_gridlines": True, "tab_color": PLM, "grid_rows": JZ + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 14, "C": 46, "D": 15, "E": 9, "F": 3, "G": 20, "H": 10, "I": 10, "J": 20, "K": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:E2", "CAMP JOBS"), sub("G2:J2", "HOW IT'S GOING", "center", MOS), sub("G12:J12", "WHO DOES WHAT", "left", FIRE_L), sub("G23:J23", "JOBS FOR EACH CAMPER", "left", PLM_L)], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:E{JZ}", f"$S{F0}=2", GOOD)] + [cf(f"B{F0}:B{JZ}", f"AND($S{F0}>0,$T{F0}={i + 1})", c) for i, c in enumerate([PLM_L, MOS_L, FIRE_L, "E3E8EE", WARN])] + [cf(f"D{F0}:D{JZ}", f'AND($U{F0}<>"",$U{F0}<>"everyone",SUMPRODUCT((LOWER(TRIM($G$14:$G$21&""))=$U{F0})*1)=0)', WARN)], "fills": [{"range": "B5:E5", "color": PLM}, {"range": "G5:J5", "color": FIRE}, {"range": "G6:J9", "color": CALC}, {"range": "G10:J10", "color": MOS}, {"range": "G13:J13", "color": PLM}, {"range": "G14:J21", "color": CALC}], "borders": [{"range": f"B5:E{JZ}", "color": BORDER}, {"range": "G5:J10", "color": BORDER}, {"range": "G13:J21", "color": BORDER}],
            "validations": [{"range": f"B{F0}:B{JZ}", "type": "list", "values": WHEN, "strict": False}, {"range": f"D{F0}:D{JZ}", "type": "list_range", "source": CAMP, "strict": False}, {"range": f"E{F0}:E{JZ}", "type": "list", "values": [TICK], "strict": False}],
            "text_styles": [note("B3", 10), head("B5:E5"), head("G5:J5"), head("G13:J13"), {"range": f"B{F0}:B{JZ}", "align": "center"}, bold(f"C{F0}:C{JZ}", 10), {"range": f"D{F0}:D{JZ}", "align": "center"}, bold(f"E{F0}:E{JZ}", 12, PLM, "center"), bold("G6:G10", 10), {"range": "H6:I9", "align": "center"}, bold("H10:I10", 10, None, "center"), bold("J6:J10", 10, PLM), bold("G14:G21", 10), {"range": "H14:I21", "align": "center"}, bold("J14:J21", 10, PLM)],
            "charts": [{"type": "bar", "anchor": "G24", "data": f"{JO_T}!H13:I21", "categories": f"{JO_T}!G14:G21", "width": 11.5, "height": 7, "colors": [MOS, PLM]}]}


def bu_tab(data):
    f = [cell("B3", "Log each cost once, as you pay it.")]
    put(f, 5, "BCDE", ["Date", "What", "Category", "Amount"])
    for k in range(NE):
        put(f, F0 + k, "BCDE", data["exp"][k])
        f.append(cell(f"S{F0 + k}", f"={key(f'D{F0 + k}')}"))
    put(f, 5, "GHIJK", ["Category", "Budget", "Spent", "Left", "Progress"])
    for k in range(NC):
        r = F0 + k
        put(f, r, "GH", data["cats"][k])
        w = lambda x: f'=IF({key(f"G{r}")}="","",{x})'
        f += [cell(f"I{r}", w(f"ROUND(SUMIFS($E${F0}:$E${EZ},$S${F0}:$S${EZ},{esc(key(f'G{r}'))}),2)"), M0), cell(f"J{r}", w(f"ROUND(MAX(0,N(H{r}))-I{r},2)"), MN), cell(f"K{r}", w(f'IF(N(H{r})<=0,"",{bar10(f"I{r}/H{r}")})'))]
    z = CZ + 1
    a = z + 2
    P, N_ = V["NP"], V["NT"]
    f += [cell(f"G{z}", "Whole trip"), cell(f"H{z}", f'=ROUND(SUMIF(H{F0}:H{CZ},">0"),2)', M0), cell(f"I{z}", f"=ROUND(SUM(E{F0}:E{EZ}),2)", M0), cell(f"J{z}", f"=ROUND(H{z}-I{z},2)", MN), cell(f"K{z}", f'=IF(H{z}=0,"",{bar10(f"I{z}/H{z}")})'),
          cell(f"G{a}", "What your plan costs"), cell(f"G{a + 1}", "Campsite you picked"), cell(f"H{a + 1}", f"=IF({SI}!S3=0,0,N(INDEX({SI}!M{F0}:M{SZ},{SI}!S3)))", M0), cell(f"G{a + 2}", "Food and supplies"), cell(f"H{a + 2}", f"={SH}!O10", M0), cell(f"G{a + 3}", "Gear still to buy"), cell(f"H{a + 3}", f"={GE}!L{CZ + 2}", M0), cell(f"G{a + 4}", "Planned so far"), cell(f"H{a + 4}", f"=ROUND(SUM(H{a + 1}:H{a + 3}),2)", M0),
          cell(f"I{a + 1}", "From Campsites"), cell(f"I{a + 2}", "From Shopping"), cell(f"I{a + 3}", "From Gear"), cell(f"I{a + 4}", "Add gas, firewood and fun to this"),
          cell(f"G{a + 6}", "Spent per person"), cell(f"H{a + 6}", f'=IF({P}=0,"",ROUND(I{z}/{P},2))', MONEY), cell(f"G{a + 7}", "Spent per night"), cell(f"H{a + 7}", f'=IF({N_}=0,"",ROUND(I{z}/{N_},2))', MONEY)]
    return {"name": BU_T, "columns": [], "hide_gridlines": True, "tab_color": FIRE, "grid_rows": EZ + 1, "grid_cols": 19, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 15, "C": 30, "D": 20, "E": 13, "F": 3, "G": 24, "H": 12, "I": 12, "J": 12, "K": 18, "L": 2.5, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:K2", "TRIP BUDGET"), sub(f"G{a + 9}:K{a + 9}", "BUDGET AND SPENT", "left", FIRE_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{EZ}"), cf(f"E{F0}:E{EZ}", f'OR(AND($E{F0}<>"",NOT(ISNUMBER($E{F0}))),AND($E{F0}="",$C{F0}<>""))', WARN), cf(f"D{F0}:D{EZ}", f'AND(ISNUMBER($E{F0}),SUMPRODUCT((LOWER(TRIM($G${F0}:$G${CZ}&""))=$S{F0})*($G${F0}:$G${CZ}<>""))=0)', WARN), bad_input(f"H{F0}:H{CZ}"), cf(f"J{F0}:J{z}", f"N($J{F0})<0", WARN)],
            "fills": [{"range": "B5:E5", "color": PLM}, {"range": "G5:K5", "color": FIRE}, {"range": f"I{F0}:K{CZ}", "color": CALC}, {"range": f"G{z}:K{z}", "color": MOS}, {"range": f"G{a}:H{a}", "color": PLM}, {"range": f"G{a + 1}:H{a + 3}", "color": CALC}, {"range": f"G{a + 4}:H{a + 4}", "color": MOS_L}, {"range": f"G{a + 6}:H{a + 7}", "color": CALC}], "borders": [{"range": f"B5:E{EZ}", "color": BORDER}, {"range": f"G5:K{z}", "color": BORDER}, {"range": f"G{a}:H{a + 4}", "color": BORDER, "inner_vertical": False}, {"range": f"G{a + 6}:H{a + 7}", "color": BORDER, "inner_vertical": False}],
            "validations": [{"range": f"D{F0}:D{EZ}", "type": "list_range", "source": f"{BU}!$G${F0}:$G${CZ}", "strict": False}], "number_formats": [{"range": f"B{F0}:B{EZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{EZ}", "format": MONEY}, {"range": f"H{F0}:H{CZ}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:E5"), head("G5:K5"), {"range": f"B{F0}:B{EZ}", "align": "center"}, bold(f"C{F0}:C{EZ}", 10), {"range": f"D{F0}:D{EZ}", "align": "center"}, bold(f"E{F0}:E{EZ}", 10, FIRE, "center"), bold(f"G{F0}:G{z}", 10), {"range": f"H{F0}:J{CZ}", "align": "center"}, bold(f"H{z}:J{z}", 10, None, "center"), bold(f"K{F0}:K{z}", 10, PLM), bold(f"G{a}", 10, WHITE, "left"), bold(f"G{a + 1}:G{a + 7}", 10), bold(f"H{a + 1}:H{a + 7}", 11, None, "center"), note(f"I{a + 1}:I{a + 4}", 9)],
            "charts": [{"type": "bar", "anchor": f"G{a + 10}", "data": f"{BU_T}!H5:I{CZ}", "categories": f"{BU_T}!G{F0}:G{CZ}", "width": 14.5, "height": 7.5, "colors": [MOS, FIRE]}]}


def lo_tab(data):
    f = [cell("B3", "One row for each trip. Look back on it next year.")]
    put(f, 5, "BCDEFGHI", ["Arrived", "Campground", "State", "Nights", "Campers", "Cost", "Rating (1-5)", "Best moment"])
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDEFGHI", data["log"][k])
        f += [cell(f"S{r}", f'=IF(AND({okd(f"B{r}")},{key(f"C{r}")}<>""),YEAR(B{r}),0)', "0"), cell(f"T{r}", f"=IF(S{r}=0,0,MAX(0,N(E{r})))", "0"), cell(f"U{r}", f"=IF(S{r}=0,0,MAX(0,N(G{r})))", "0"), cell(f"V{r}", f'=IF(OR(S{r}=0,N(H{r})<=0),"",MIN(5,H{r})*1000000+INT(T{r})*1000+{NL - k})', "0")]
    put(f, 5, "KLMN", ["Year", "Trips", "Nights", "Cost"])
    for k in range(NY):
        r = F0 + k
        f += [cell(f"K{r}", f"={V['YR']}-{NY - 1 - k}", "0"), cell(f"L{r}", f"=COUNTIF($S${F0}:$S${LZ},K{r})", "0"), cell(f"M{r}", f"=SUMIFS($T${F0}:$T${LZ},$S${F0}:$S${LZ},K{r})", "0"), cell(f"N{r}", f"=ROUND(SUMIFS($U${F0}:$U${LZ},$S${F0}:$S${LZ},K{r}),2)", M0)]
    f += [cell("K12", "All trips"), cell("L12", f'=COUNTIF($S${F0}:$S${LZ},">0")', "0"), cell("M12", f"=SUM($T${F0}:$T${LZ})", "0"), cell("N12", f"=ROUND(SUM($U${F0}:$U${LZ}),2)", M0), cell("K13", "Cost per night"), cell("N13", '=IF(M12=0,"",ROUND(N12/M12,2))', MONEY)]
    put(f, 16, "KLMN", ["Our favorites", "Year", "Nights", "Rating"])
    for k in range(5):
        r = 17 + k
        i = lambda c: f"INDEX(${c}${F0}:${c}${LZ},$W{r})"
        f += [cell(f"W{r}", f"=IF(COUNT($V${F0}:$V${LZ})<{k + 1},0,{NL + 1}-MOD(LARGE($V${F0}:$V${LZ},{k + 1}),1000))", "0"), cell(f"K{r}", f'=IF(W{r}=0,"",{i("C")})'), cell(f"L{r}", f'=IF(W{r}=0,"",{i("S")})', "0"), cell(f"M{r}", f'=IF(W{r}=0,"",{i("T")})', "0"), cell(f"N{r}", f'=IF(W{r}=0,"",REPT("★",MAX(1,ROUND(MIN(5,{i("H")}),0))))')]
    hid = list("STUVW")
    return {"name": LO_T, "columns": [], "hide_gridlines": True, "tab_color": MOS, "grid_rows": LZ + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 28, "D": 15, "E": 9, "F": 10, "G": 11, "H": 12, "I": 40, "J": 3, "K": 28, "L": 10, "M": 10, "N": 14, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:I2", "TRIP LOG"), sub("K2:N2", "YEAR BY YEAR", "center", MOS), sub("K15:N15", "FAVORITES", "left", FIRE_L), sub("K23:N23", "NIGHTS UNDER THE STARS", "left", PLM_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{LZ}"), cf(f"B{F0}:B{LZ}", f'AND($B{F0}="",$C{F0}<>"")', WARN), bad_input(f"E{F0}:G{LZ}"), cf(f"H{F0}:H{LZ}", f'AND($H{F0}<>"",OR(NOT(ISNUMBER($H{F0})),N($H{F0})<1,N($H{F0})>5))', WARN)], "fills": [{"range": "B5:I5", "color": PLM}, {"range": "K5:N5", "color": FIRE}, {"range": "K6:N11", "color": CALC}, {"range": "K12:N12", "color": MOS}, {"range": "K13:N13", "color": MOS_L}, {"range": "K16:N16", "color": PLM}, {"range": "K17:N21", "color": CALC}], "borders": [{"range": f"B5:I{LZ}", "color": BORDER}, {"range": "K5:N13", "color": BORDER}, {"range": "K16:N21", "color": BORDER}],
            "validations": [{"range": f"H{F0}:H{LZ}", "type": "list", "values": ["1", "2", "3", "4", "5"], "strict": False}], "number_formats": [{"range": f"B{F0}:B{LZ}", "format": DATE_FMT}, {"range": f"G{F0}:G{LZ}", "format": M0}],
            "text_styles": [note("B3", 10), head("B5:I5"), head("K5:N5"), head("K16:N16"), {"range": f"B{F0}:B{LZ}", "align": "center"}, bold(f"C{F0}:C{LZ}", 10), {"range": f"D{F0}:G{LZ}", "align": "center"}, bold(f"H{F0}:H{LZ}", 10, FIRE, "center"), note(f"I{F0}:I{LZ}", 9), bold("K6:K11", 10, None, "center"), bold("K12:K13", 10), {"range": "L6:N11", "align": "center"}, bold("L12:N13", 10, None, "center"), bold("K17:K21", 10), {"range": "L17:M21", "align": "center"}, bold("N17:N21", 10, FIRE, "center")],
            "charts": [{"type": "bar", "anchor": "K24", "data": f"{LO_T}!M5:M11", "categories": f"{LO_T}!K6:K11", "width": 11.5, "height": 7, "colors": [PLM], "legend": False}]}


def dash_tab(data):
    TD, A, N_ = V["TD"], V["ARR"], V["NT"]
    z = CZ + 1
    f = [cell("B3", f'=IF({V["NAME"]}="","Hello! ","Hello, "&{V["NAME"]}&"! ")&IF({key(f"{SET}!C7")}<>"",TRIM({SET}!C7)&", ","")&TEXT({TD},"mmmm d, yyyy")'), cell("R4", f"=IF(OR({A}=0,{N_}=0),0,{TD}-{A}+1)", "0"), cell("R5", f"={GE}!N{z}+{SH}!M10-{SH}!N10", "0"), cell("R6", f"=IF(OR({A}=0,{N_}=0),0,IF(R4<1,1,IF(R4>{N_}+1,3,2)))", "0"), cell("R7", f"={GE}!L{z}-{GE}!M{z}-{GE}!N{z}", "0")]
    dd = f"({A}-{TD})"
    ks = [kpi("B5", "THE TRIP", f'=IF(R6=0,"-",IF(R6=1,{dd}&IF({dd}=1," day to go"," days to go"),IF(R6=2,"Day "&R4&" of "&({N_}+1),"Home again")))', None, FIRE), kpi("D5", "GEAR PACKED", f'={GE}!M{z}&" of "&{GE}!L{z}', None, PLM), kpi("F5", "FOOD BOUGHT", f'={SH}!N10&" of "&{SH}!M10', None, MOS), kpi("H5", "MEALS TO PLAN", f"={ME}!U4", "0", FIRE),
          kpi("B9", "BUDGET", f"={BU}!H{z}", M0, PLM), kpi("D9", "SPENT", f"={BU}!I{z}", M0, MOS), kpi("F9", "LEFT TO SPEND", f"={BU}!J{z}", MN, FIRE), kpi("H9", "NIGHTS THIS YEAR", f"={LO}!M{YZ}", "0", PLM)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    din = f"INDEX({me('F')},R4)"
    f.append(cell("B13", f'=IF(R6=0,"Add your arrival day and nights on Setup.",IF(R6=3,"Welcome back! Add this trip to your Trip Log.",IF(R6=2,IF(R4={N_}+1,"Last day. Go through the Leaving jobs before you drive off.","Day "&R4&". "&IF({key(din)}="","Enjoy the campfire!","Dinner tonight: "&TRIM({din}&"")&".")),IF({BU}!J{z}<0,"You\'re over budget. Have a look at Budget.",IF(R5>0,{pl("R5", "thing", "things")}&" still to buy. See the list below.",IF({ME}!U4>0,{pl(f"{ME}!U4", "meal", "meals")}&" still to plan. See Meals.",IF(R7>0,{pl("R7", "thing", "things")}&" still to pack. See Gear.","All packed. Time to go!")))))))'))
    put(f, 16, "BDE", ["Job", "When", "Who"])
    for k in range(9):
        r = 17 + k
        i = lambda c: f"INDEX({jo(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({jo('V')})<{k + 1},0,MOD(SMALL({jo('V')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")})'), cell(f"D{r}", f'=IF($S{r}=0,"",{i("B")}&"")'), cell(f"E{r}", f'=IF($S{r}=0,"",{i("D")}&"")')]
    put(f, 16, "GHI", ["What", "Price", "From"])
    ng = f"COUNT({ge('V')})"
    for k in range(9):
        r = 17 + k
        f += [cell(f"T{r}", f"=IF({ng}<{k + 1},0,SMALL({ge('V')},{k + 1}))", "0"), cell(f"U{r}", f"=IF(OR(T{r}>0,COUNT({sh('V')})<{k + 1}-{ng}),0,SMALL({sh('V')},{k + 1}-{ng}))", "0"), cell(f"G{r}", f'=IF(T{r}>0,INDEX({ge("B")},T{r}),IF(U{r}>0,INDEX({sh("B")},U{r}),""))'), cell(f"H{r}", f'=IF(T{r}>0,INDEX({ge("U")},T{r}),IF(U{r}>0,INDEX({sh("U")},U{r}),""))', MONEY), cell(f"I{r}", f'=IF(T{r}>0,"Gear",IF(U{r}>0,"Shopping",""))')]
    y = 27
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": PLM, "grid_rows": y + 18, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 26, "C": 17, "D": 14, "E": 24, "F": 12, "G": 32, "H": 14, "I": 16, "J": 2.5, "R": 5, "S": 5, "T": 5, "U": 5}, "hidden_columns": ["R", "S", "T", "U"],
            "section_bars": [title("B2:I2", "MY CAMPING TRIP"), sub("B15:E15", "NEXT JOBS"), sub("G15:I15", "STILL TO BUY", "left", MOS_L), sub(f"B{y}:E{y}", "GEAR PACKED BY GROUP", "left", FIRE_L), sub(f"G{y}:I{y}", "BUDGET AND SPENT", "left", MOS_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", 'OR($R$6=0,LEFT($B$13,10)="You\'re over")', WARN), cf("B13:I13", 'ISNUMBER(SEARCH(" still to ",$B$13))', MOS_L), cf("B13:I13", '$B$13<>""', GOOD)],
            "fills": [{"range": "B16:E16", "color": PLM}, {"range": "G16:I16", "color": FIRE}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B16:E25", "color": BORDER, "inner_vertical": False}, {"range": "G16:I25", "color": BORDER}],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), bold("B17:B25", 10), {"range": "D17:E25", "align": "center"}, bold("G17:G25", 10), {"range": "H17:I25", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{GE_T}!L5:M{CZ}", "categories": f"{GE_T}!K{F0}:K{CZ}", "width": 15.5, "height": 7.6, "colors": [MOS, PLM]}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{BU_T}!H5:I{CZ}", "categories": f"{BU_T}!G{F0}:G{CZ}", "width": 12, "height": 7.6, "colors": [MOS, FIRE]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, si_tab, ge_tab, me_tab, sh_tab, jo_tab, bu_tab, lo_tab)]
    return {"filename": "Camping Planner", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": FIRE, "section_colors": [PLM, MOS_L, FIRE_L], "chart_palette": [PLM, MOS, FIRE]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
