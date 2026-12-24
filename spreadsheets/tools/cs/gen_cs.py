"""Sheetsmith spec generator: Cash Stuffing Budget (10 tabs)."""
import copy, json, os, random, sys
from datetime import date, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

FOREST, SAGE, BLUSH, HONEY, SAGE_L, BLUSH_L, HONEY_L, WHITE = "1F4D3A", "5E8C6A", "C9736B", "E3B04B", "E4EFE6", "FAE6E2", "FCF1D8", "FFFFFF"
C.configure(INK="21382D", DARK=(FOREST, SAGE, BLUSH), MAIN=FOREST, SUBC=SAGE_L, BORDER="D5E0D6", CALC="F8FAF6")
from common import cell, bold, note, bad_input, bad_date, date_of, kpi, card_border, title, sub, bar10, put, head, cf, eq, esc, key, okd, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, EN_T, PD_T, ST_T, BK_T, LG_T, SF_T, MO_T = ("Start Here", "Dashboard", "Setup", "Envelopes", "Paydays", "Stuffing", "Bank Slip", "Cash Log", "Sinking Funds", "Monthly")
q = lambda t: f"'{t}'"
SET, EN, PD, ST, LG, SF, MO = (q(t) for t in (SET_T, EN_T, PD_T, ST_T, LG_T, SF_T, MO_T))
TD, M0, NAME, LOW = (f"{SET}!$R${r}" for r in range(4, 8))
NE, NP, NL, NF, NM, NR = 20, 26, 300, 9, 12, 8
F0 = 6
EZ, PZ, LZ, FZ, MZ = (F0 + n - 1 for n in (NE, NP, NL, NF, NM))
DEN = [100, 50, 20, 10, 5, 1]
en = lambda c: f"{EN}!${c}${F0}:${c}${EZ}"
pd_ = lambda c: f"{PD}!${c}${F0}:${c}${PZ}"
lg = lambda c: f"{LG}!${c}${F0}:${c}${LZ}"
ic = lambda k: col(4 + k)              # Stuffing: input column of payday k
wc = lambda k: col(32 + k)             # Stuffing: hidden amount column of payday k
MON = "mmm yyyy"
D0 = '0;-0;""'


def default_data():
    r = random.Random(7)
    env = [("Groceries", "Spending", 220, 15), ("Gas", "Spending", 60, None), ("Eating out", "Spending", 60, None), ("Fun money", "Spending", 40, 10), ("Personal care", "Spending", 30, None), ("Household", "Spending", 30, None), ("Pets", "Spending", 25, None),
           ("Clothing", "Spending", 25, None), ("Kids", "Spending", 30, None), ("Car repairs", "Sinking fund", 40, 60), ("Christmas", "Sinking fund", 45, None), ("Vacation", "Sinking fund", 50, 100), ("Birthdays", "Sinking fund", 15, None), ("Medical", "Sinking fund", 20, None),
           ("Rainy day", "Savings", 10, 40)]
    pay, over = [], {}
    d = date(2027, 1, 8)
    for k in range(26):
        x = d + timedelta(days=14 * k)
        pay.append(((x.year, x.month, x.day), 1850 if k != 4 else 1925, 1150 if k != 4 else 1200, "✓" if k < 12 else None))
    over[(0, 6)], over[(11, 6)] = 180, 90            # payday 7: less for groceries, more for vacation
    over[(11, 4)] = 75
    bal = {n: s or 0 for n, _, _, s in env}
    where = {"Groceries": ["Weekly shop", "Farmers market", "Top-up shop"], "Gas": ["Fill-up"], "Eating out": ["Pizza night", "Lunch with Sam", "Tacos"], "Fun money": ["Movie tickets", "Book", "Mini golf"], "Personal care": ["Haircut", "Shampoo and soap"],
             "Household": ["Cleaning supplies", "Light bulbs"], "Pets": ["Dog food", "Cat litter"], "Clothing": ["Kids' shoes", "Work shirt"], "Kids": ["School trip", "Art supplies"]}
    log = []
    for k in range(12):
        p = date(*pay[k][0])
        for i, (n, g, a, _) in enumerate(env):
            bal[n] += over.get((i, k), a)
            if g != "Spending":
                continue
            for j in range(2 if n == "Groceries" else 1):
                if n in ("Clothing", "Personal care", "Household", "Kids", "Pets") and k % 2 == i % 2:
                    continue
                hi = bal[n] * (.55 if n == "Groceries" and j == 0 else .97 if n in ("Groceries", "Gas") else .85)
                amt = int(hi * r.uniform(.86, 1))
                x = p + timedelta(days=1 + 6 * j + r.randint(0, 4))
                if amt < 4 or x > date(2027, 6, 14):
                    continue
                bal[n] -= amt
                log.append((x, n, where[n][(k + j) % len(where[n])], amt, None))
        for kk, dd, n, w, amt in ((7, 3, "Car repairs", "New battery", 185), (3, 2, "Birthdays", "Mom's gift", 40), (9, 5, "Birthdays", "Leo's party", 55), (5, 4, "Medical", "Dentist copay", 60), (10, 1, "Medical", "Prescription", 25)):
            if kk == k:
                bal[n] -= amt
                log.append((p + timedelta(days=dd), n, w, amt, None))
        if k == 8:
            bal["Fun money"] -= 10
            bal["Eating out"] += 10
            log.append((p + timedelta(days=9), "Fun money", "Moved for date night", 10, "Eating out"))
    log.sort(key=lambda x: x[0])
    return {"name": "Morgan", "today": (2027, 6, 15), "start": (2027, 1, 1), "low": .25, "bills": ["Yes"] * 6, "env": [(n, g, a, s) for n, g, a, s in env] + [(None,) * 4] * 5, "pay": pay, "over": over, "slip": None,
            "log": [((x.year, x.month, x.day), n, w, a, m) for x, n, w, a, m in log], "month": None,
            "fund": [("Christmas", 900, (2027, 11, 26)), ("Vacation", 1500, (2027, 12, 18)), ("Car repairs", 600, (2027, 12, 1)), ("Birthdays", 150, None), ("Medical", 200, (2027, 9, 30)), ("Rainy day", 500, None)] + [(None,) * 3] * 3}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your name, your start month and the bills you like to use.", "2. Envelopes: name up to 20 envelopes and type what goes in each one every payday.", "3. Paydays: add each payday and paycheck. Stays in bank is the money for bills you pay by card or bank.",
             "4. Bank Slip: see exactly which bills to ask the bank for, then stuff your envelopes.", "5. Paydays: tick Stuffed when the cash is in. Your envelopes fill up.", "6. Cash Log: write down what you spend. Dashboard, Sinking Funds and Monthly update on their own."]
    tips = [("Give it all a job", "On Paydays, aim for $0 under Left over. Then every dollar has an envelope."), ("One payday differs?", "Type the amount for that payday on Stuffing. A blank cell uses your plan."), ("Changing your plan", "A new plan amount also changes past paydays that used it. To keep the past, type those amounts on Stuffing first."),
            ("Move money", "On Cash Log, fill in Moved to. The money goes to that envelope and isn't counted as spent."), ("Keep cash safe", "Large amounts are safer in a bank. You can keep an envelope there and still track it here."), ("Start fresh", "Clear the white cells on each tab, then clear Today on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these calculate for you."), (GOOD, "Green: stuffed, funded or on track."), (HONEY_L, "Honey: next up, or running low."), (WARN, "Red: overspent, or something to check.")]
    return C.start_tab(START, "CASH STUFFING BUDGET", "Stuff it, spend it, track it. Real cash, no guessing.", steps, tips, colors, "Thank you for your purchase! Happy stuffing.", FOREST, BLUSH, BLUSH_L, FOREST)


def set_tab(data):
    f = [cell("B4", "Setting"), cell("C4", "Yours"), cell("D4", "Note")]
    rows = [(5, "Your name", data["name"], "Shown on the Dashboard."), (6, "Today", data["today"], "Leave blank to use today. The example uses Jun 15, 2027."), (7, "First month", data["start"], "Any date in the first month you want on Monthly."),
            (8, "Running low at", data["low"], "Warns you when an envelope has less than this share of its payday amount.")]
    for r, a, v, n in rows:
        put(f, r, "BCD", [a, v, n])
    put(f, 10, "BCD", ["Bills to use", "Use it?", "Note"])
    for k, d in enumerate(DEN):
        put(f, 11 + k, "BCD", [f"${d} bills", data["bills"][k], {0: "Choose No for a bill you'd rather not carry.", 5: "Without $1 bills, small amounts show under Left over on Bank Slip."}.get(k)])
        f.append(cell(f"R{11 + k}", f'=IF({key(f"C{11 + k}")}="no",0,1)'))
    f += [cell("R4", f"=IF({okd('C6')},INT(C6),TODAY())", DATE_FMT), cell("R5", f"=IF({okd('C7')},DATE(YEAR(C7),MONTH(C7),1),DATE(YEAR(R4),1,1))", DATE_FMT), cell("R6", '=TRIM(C5&"")'), cell("R7", f'=IF(ISNUMBER(C8),MIN(1,{C.pct_in("C8")}),0.25)', "0%")]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": FOREST, "grid_rows": 18, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 26, "C": 20, "D": 66, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date("C6:C7"), bad_input("C8")], "fills": [{"range": "B4:D4", "color": SAGE_L}, {"range": "B10:D10", "color": HONEY_L}], "borders": [{"range": "B4:D8", "color": BORDER}, {"range": "B10:D16", "color": BORDER}],
            "validations": [{"range": "C11:C16", "type": "list", "values": ["Yes", "No"], "strict": False}], "number_formats": [{"range": "C6:C7", "format": DATE_FMT}, {"range": "C8", "format": "0%"}],
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B10:D10", 10, None, "center"), bold("B5:B8", 10), bold("B11:B16", 10), bold("C5:C8", 11, BLUSH, "center"), bold("C11:C16", 11, SAGE, "center"), note("D5:D8", 9), note("D11:D16", 9)]}


def en_tab(data):
    f = [cell("B3", '="In your envelopes: "&TEXT(I27,"$#,##0.00")&"   |   Each payday: "&TEXT(D27,"$#,##0.00")')]
    put(f, 5, "BCDEFGHIJ", ["Envelope", "Type", "Each payday", "Cash at start", "Stuffed", "Spent", "Moved in / out", "In it now", "Status"])
    for k in range(NE):
        r = F0 + k
        put(f, r, "BCDE", data["env"][k])
        y = lambda x: f'=IF(S{r}<>1,"",{x})'
        f += [cell(f"R{r}", f"={key(f'B{r}')}"), cell(f"S{r}", f'=IF(R{r}="",0,IF(MATCH({esc(f"R{r}")},R${F0}:R${EZ},0)={k + 1},1,2))'), cell(f"T{r}", f"=IF(S{r}=1,ROUND(MAX(0,N(D{r})),2),0)"),
              cell(f"F{r}", y(f"ROUND(SUMPRODUCT({ST}!${wc(0)}{r}:${wc(NP - 1)}{r}*{ST}!${wc(0)}$4:${wc(NP - 1)}$4),2)"), MONEY), cell(f"G{r}", y(f"ROUND(SUMIFS({lg('U')},{lg('S')},{k + 1},{lg('T')},0),2)"), MONEY),
              cell(f"H{r}", y(f'ROUND(SUMIFS({lg("U")},{lg("T")},{k + 1})-SUMIFS({lg("U")},{lg("S")},{k + 1},{lg("T")},">0"),2)'), MONEY), cell(f"I{r}", y(f"ROUND(MAX(0,N(E{r}))+F{r}-G{r}+H{r},2)"), MONEY), cell(f"U{r}", f'=IF(S{r}=1,{k + 1},"")'),
              cell(f"J{r}", f'=IF(S{r}=0,"",IF(S{r}=2,"Same name twice",IF(I{r}<0,"Overspent",IF(I{r}=0,"Empty",IF(I{r}<{LOW}*T{r},"Running low","OK")))))')]
    t = EZ + 2
    f += [cell(f"B{t}", "All envelopes"), cell(f"D{t}", f"=SUM(T{F0}:T{EZ})", MONEY), cell(f"E{t}", f"=ROUND(SUMIFS(E{F0}:E{EZ},S{F0}:S{EZ},1,E{F0}:E{EZ},\">0\"),2)", MONEY)] + [cell(f"{c}{t}", f"=ROUND(SUM({c}{F0}:{c}{EZ}),2)", MONEY) for c in "FGHI"]
    s = f"J{F0}:J{EZ}"
    return {"name": EN_T, "columns": [], "hide_gridlines": True, "tab_color": SAGE, "grid_rows": t + 21, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 24, "C": 15, "K": 2.5, "J": 17}, **{c: 14 for c in "DEFGHI"}, **{c: 3 for c in "RSTU"}), "hidden_columns": list("RSTU"),
            "section_bars": [title("B2:J2", "MY ENVELOPES"), sub(f"B{t + 2}:J{t + 2}", "IN EACH ENVELOPE NOW")], "formulas": f, "conditional_formats": [bad_input(f"D{F0}:E{EZ}"), eq(s, "OK", GOOD), eq(s, "Running low", HONEY_L), eq(s, "Overspent", WARN), eq(s, "Same name twice", WARN), eq(s, "Empty", BLUSH_L)],
            "fills": [{"range": "B5:J5", "color": FOREST}, {"range": f"F{F0}:J{EZ}", "color": CALC}, {"range": f"B{t}:J{t}", "color": SAGE_L}], "borders": [{"range": f"B5:J{EZ}", "color": BORDER}, {"range": f"B{t}:J{t}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{EZ}", "type": "list", "values": ["Spending", "Sinking fund", "Savings"], "strict": False}], "number_formats": [{"range": f"D{F0}:E{EZ}", "format": MONEY}],
            "text_styles": [bold("B3", 12, BLUSH), head("B5:J5"), bold(f"B{F0}:B{EZ}", 10), {"range": f"C{F0}:J{EZ}", "align": "center"}, bold(f"D{F0}:D{EZ}", 10, SAGE, "center"), bold(f"I{F0}:I{EZ}", 11, BLUSH, "center"), bold(f"B{t}", 10), bold(f"C{t}:J{t}", 10, None, "center")], "row_heights": {"5": 28},
            "charts": [{"type": "bar", "anchor": f"B{t + 3}", "data": f"{EN_T}!I5:I{EZ}", "categories": f"{EN_T}!B{F0}:B{EZ}", "width": 27, "height": 8, "colors": [SAGE], "legend": False}]}


def pd_tab(data):
    f = [cell("B3", "Tick Stuffed once the cash is in your envelopes.")]
    put(f, 5, "BCDEFGHI", ["#", "Payday", "Paycheck", "Stays in bank", "To stuff", "Left over", "Stuffed", "Status"])
    for k in range(NP):
        r = F0 + k
        f.append(cell(f"B{r}", k + 1))
        put(f, r, "CDEH", data["pay"][k])
        f += [cell(f"S{r}", f'=IF({okd(f"C{r}")},INT(C{r}),"")'), cell(f"T{r}", f'=IF(AND(S{r}<>"",H{r}<>"",H{r}<>FALSE),1,0)'), cell(f"U{r}", f'=IF(OR(S{r}="",T{r}=1),"",S{r}+{k + 1}/1000)'), cell(f"F{r}", f'=IF(S{r}="","",ROUND(SUM({ST}!{wc(k)}{F0}:{wc(k)}{EZ}),2))', MONEY),
              cell(f"G{r}", f'=IF(OR(S{r}="",N(D{r})<=0),"",ROUND(D{r}-MAX(0,N(E{r}))-F{r},2))', MONEY), cell(f"I{r}", f'=IF(S{r}="","",IF(T{r}=1,"Stuffed",IF(S{r}<{TD},"Late",IF($R$4={k + 1},"Next","Planned"))))')]
    f += [cell("R4", f"=IF(COUNT(U{F0}:U{PZ})=0,0,MATCH(SMALL(U{F0}:U{PZ},1),U{F0}:U{PZ},0))")]
    t = PZ + 1
    f += [cell(f"B{t}", "All")] + [cell(f"{c}{t}", f"=ROUND(SUMIFS({c}{F0}:{c}{PZ},S{F0}:S{PZ},\">0\",{c}{F0}:{c}{PZ},\">0\"),2)", MONEY) for c in "DEF"]
    f += [cell(f"G{t}", f"=ROUND(SUM(G{F0}:G{PZ}),2)", MONEY), cell(f"H{t}", f"=SUM(T{F0}:T{PZ})", "0")]
    s = f"I{F0}:I{PZ}"
    return {"name": PD_T, "columns": [], "hide_gridlines": True, "tab_color": HONEY, "grid_rows": t + 1, "grid_cols": 22, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 7, "C": 16, "D": 15, "E": 15, "F": 15, "G": 15, "H": 11, "I": 15, "J": 2.5, "R": 5}, **{c: 3 for c in "STU"}), "hidden_columns": list("RSTU"),
            "section_bars": [title("B2:I2", "PAYDAYS")], "formulas": f, "conditional_formats": [bad_date(f"C{F0}:C{PZ}"), bad_input(f"D{F0}:E{PZ}"), eq(s, "Stuffed", GOOD), eq(s, "Next", HONEY_L), eq(s, "Late", WARN), cf(f"G{F0}:G{PZ}", f"N($G{F0})<0", WARN), cf(f"G{F0}:G{PZ}", f"AND(ISNUMBER($G{F0}),N($G{F0})=0)", GOOD), cf(f"G{F0}:G{PZ}", f"N($G{F0})>0", HONEY_L)],
            "fills": [{"range": "B5:I5", "color": FOREST}, {"range": f"B{F0}:B{PZ}", "color": CALC}, {"range": f"F{F0}:G{PZ}", "color": CALC}, {"range": f"I{F0}:I{PZ}", "color": CALC}, {"range": f"B{t}:I{t}", "color": SAGE_L}], "borders": [{"range": f"B5:I{t}", "color": BORDER}],
            "validations": [{"range": f"H{F0}:H{PZ}", "type": "list", "values": ["✓"], "strict": False}], "number_formats": [{"range": f"C{F0}:C{PZ}", "format": "ddd, mmm d, yyyy"}, {"range": f"D{F0}:E{PZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:I5"), {"range": f"B{F0}:I{PZ}", "align": "center"}, bold(f"D{F0}:D{PZ}", 10, SAGE, "center"), bold(f"F{F0}:F{PZ}", 10, BLUSH, "center"), bold(f"H{F0}:H{PZ}", 12, SAGE, "center"), bold(f"B{t}:I{t}", 10, None, "center")]}


def st_tab(data):
    f = [cell("B3", "Blank cells use your plan. Type an amount only when a payday is different."), cell("B5", "Envelope"), cell("C5", "Plan")]
    lc, lw = ic(NP - 1), wc(NP - 1)
    for k in range(NP):
        c, w, p = ic(k), wc(k), F0 + k
        f += [cell(f"{c}4", f'={PD}!I{p}'), cell(f"{c}5", f"={PD}!S{p}", "mmm d"), cell(f"{w}4", f"={PD}!T{p}"), cell(f"{w}5", f"={PD}!S{p}", "mmm d"), cell(f"{c}{EZ + 1}", f"={PD}!F{p}", "$#,##0")]
        for i in range(NE):
            r = F0 + i
            if (i, k) in data["over"]:
                f.append(cell(f"{c}{r}", data["over"][(i, k)]))
            f.append(cell(f"{w}{r}", f'=IF(OR({w}$5="",{EN}!$S{r}<>1),0,IF(ISNUMBER({c}{r}),ROUND(MAX(0,{c}{r}),2),{EN}!$T{r}))'))
    for i in range(NE):
        r = F0 + i
        f += [cell(f"B{r}", f'=IF({EN}!S{r}=1,TRIM({EN}!B{r}&""),"")'), cell(f"C{r}", f'=IF({EN}!S{r}=1,{EN}!T{r},"")', "$#,##0.00")]
    f.append(cell(f"B{EZ + 1}", "Goes in each payday"))
    hid = [wc(k) for k in range(NP)]
    a = f"D{F0}:{lc}{EZ}"
    return {"name": ST_T, "columns": [], "hide_gridlines": True, "tab_color": BLUSH, "grid_rows": EZ + 2, "grid_cols": 32 + NP, "freeze": f"D{F0}", "column_widths": dict({"A": 2.5, "B": 22, "C": 11, col(4 + NP): 2.5}, **{ic(k): 9 for k in range(NP)}, **{c: 3 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:Q2", "STUFFING BY PAYDAY")], "formulas": f, "conditional_formats": [bad_input(a), cf(a, f'D{F0}<>""', HONEY_L), cf(a, 'D$4="Stuffed"', GOOD), cf(a, 'D$4="Next"', BLUSH_L)],
            "fills": [{"range": f"B4:{lc}4", "color": SAGE_L}, {"range": f"B5:{lc}5", "color": FOREST}, {"range": f"B{F0}:C{EZ}", "color": CALC}, {"range": f"B{EZ + 1}:{lc}{EZ + 1}", "color": SAGE_L}], "borders": [{"range": f"B4:{lc}{EZ + 1}", "color": BORDER}], "number_formats": [{"range": a, "format": MONEY}],
            "text_styles": [note("B3", 10), bold(f"D4:{lc}4", 9, None, "center"), head(f"B5:{lc}5", 10), bold(f"B{F0}:B{EZ + 1}", 10), bold(f"C{F0}:C{EZ}", 10, SAGE, "center"), {"range": a, "align": "center"}, bold(f"D{EZ + 1}:{lc}{EZ + 1}", 10, None, "center")]}


def bk_tab(data):
    f = [cell("B4", "Payday number"), cell("D4", "Blank = your next payday."), cell("R4", f"=IF(AND(ISNUMBER(C4),N(C4)>=1,N(C4)<={NP}),IF(INDEX({pd_('S')},INT(C4))=\"\",0,INT(C4)),{PD}!R4)"),
         cell("B5", f'=IF(R4=0,"Add a payday on the Paydays tab.","Payday "&R4&": "&TEXT(INDEX({pd_("S")},R4),"dddd, mmmm d, yyyy"))')]
    if data["slip"] is not None:
        f.append(cell("C4", data["slip"]))
    H = 7
    put(f, H, "BC", ["Envelope", "Amount"])
    for j, d in enumerate(DEN):
        f.append(cell(f"{col(4 + j)}{H}", f"${d}"))
    f.append(cell(f"J{H}", "Left over"))
    for i in range(NE):
        r, s = 8 + i, F0 + i
        f += [cell(f"S{r}", f"=IF($R$4=0,0,INDEX({ST}!${wc(0)}{s}:${wc(NP - 1)}{s},1,$R$4))"), cell(f"T{r}", f"=ROUND(S{r}*100,0)"), cell(f"B{r}", f"={ST}!B{s}"), cell(f"C{r}", f'=IF(S{r}=0,"",S{r})', MONEY)]
        used = ""
        for j, d in enumerate(DEN):
            c = col(4 + j)
            f.append(cell(f"{c}{r}", f"=IF({SET}!$R${11 + j}=0,0,INT(($T{r}{used})/{d * 100}))", D0))
            used += f"-{d * 100}*${c}{r}"
        f.append(cell(f"J{r}", f"=($T{r}{used})/100", '$0.00;-$0.00;""'))
    a, z = 8, 7 + NE
    t = z + 1
    f += [cell(f"B{t}", "How many bills"), cell(f"C{t}", f"=SUM(D{t}:I{t})", '0" bills"'), cell(f"B{t + 1}", "Adds up to"), cell(f"C{t + 1}", f"=ROUND(SUM(S{a}:S{z}),2)", MONEY)]
    for j, d in enumerate(DEN):
        c = col(4 + j)
        f += [cell(f"{c}{t}", f"=SUM({c}{a}:{c}{z})", "0"), cell(f"{c}{t + 1}", f"={d}*{c}{t}", "$#,##0")]
    f += [cell(f"J{t + 1}", f"=ROUND(SUM(J{a}:J{z}),2)", MONEY)]
    f.append(cell(f"B{t + 3}", f'=IF(C{t + 1}=0,"Nothing to stuff for this payday yet.","Ask the bank for "&TEXT(C{t + 1}-J{t + 1},"$#,##0")&" in "&C{t}&" bills"&IF(J{t + 1}>0,", plus "&TEXT(J{t + 1},"$#,##0.00")&" in coins or small change.","."))'))
    return {"name": BK_T, "columns": [], "hide_gridlines": True, "tab_color": HONEY, "grid_rows": t + 4, "grid_cols": 21, "column_widths": dict({"A": 2.5, "B": 24, "C": 15, "J": 12, "K": 2.5}, **{col(4 + j): 9.5 for j in range(6)}, **{c: 3 for c in "RST"}), "hidden_columns": list("RST"),
            "section_bars": [title("B2:J2", "BANK SLIP")], "formulas": f, "conditional_formats": [cf("C4", f'AND(C4<>"",OR(NOT(ISNUMBER(C4)),N(C4)<1,N(C4)>{NP}))', WARN), cf(f"D{a}:I{z}", f"D{a}>0", HONEY_L)],
            "fills": [{"range": f"B{H}:J{H}", "color": FOREST}, {"range": f"B{a}:J{z}", "color": CALC}, {"range": f"B{t}:J{t}", "color": HONEY_L}, {"range": f"B{t + 1}:J{t + 1}", "color": SAGE_L}, {"range": f"B{t + 3}:J{t + 3}", "color": BLUSH_L}],
            "borders": [{"range": "C4", "color": FOREST}, {"range": f"B{H}:J{t + 1}", "color": BORDER}], "text_styles": [bold("B4", 10), bold("C4", 12, BLUSH, "center"), note("D4", 9), bold("B5", 12, SAGE), head(f"B{H}:J{H}", 10), bold(f"B{a}:B{t + 1}", 10), bold(f"C{a}:C{z}", 10, BLUSH, "center"), {"range": f"D{a}:J{z}", "align": "center"},
                            bold(f"C{t}:J{t + 1}", 11, None, "center"), bold(f"B{t + 3}", 12)]}


def lg_tab(data):
    f = [cell("B3", "One line each time you spend. To move cash to another envelope, fill in Moved to.")]
    put(f, 5, "BCDEFG", ["Date", "Envelope", "What for", "Amount", "Moved to", "Check"])
    R_ = f"{EN}!$R${F0}:$R${EZ}"
    for i in range(NL):
        r = F0 + i
        if i < len(data["log"]):
            put(f, r, "BCDEF", data["log"][i])
        fnd = lambda c: f"IFERROR(MATCH({esc(key(f'{c}{r}'))},{R_},0),0)"
        any_ = f'B{r}&C{r}&E{r}&F{r}=""'
        f += [cell(f"G{r}", f'=IF({any_},"",IF(NOT({okd(f"B{r}")}),"Add the date",IF({key(f"C{r}")}="","Pick an envelope",IF({fnd("C")}=0,"Envelope not found",IF(N(E{r})<=0,"Add the amount",IF({key(f"F{r}")}="","",IF({fnd("F")}=0,"Moved to not found",IF({key(f"F{r}")}={key(f"C{r}")},"Same envelope",""))))))))'),
              cell(f"S{r}", f'=IF(OR({any_},G{r}<>""),0,{fnd("C")})'), cell(f"T{r}", f'=IF(OR(S{r}=0,{key(f"F{r}")}=""),0,{fnd("F")})'), cell(f"U{r}", f"=IF(S{r}=0,0,ROUND(E{r},2))"), cell(f"V{r}", f'=IF(S{r}=0,"",INT(B{r}))'), cell(f"W{r}", f'=IF(OR(S{r}=0,T{r}>0),"",V{r}+{i + 1}/1000)')]
    src = f"{EN}!$B${F0}:$B${EZ}"
    return {"name": LG_T, "columns": [], "hide_gridlines": True, "tab_color": BLUSH, "grid_rows": LZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 16, "C": 20, "D": 34, "E": 13, "F": 18, "G": 22, "H": 2.5}, **{c: 3 for c in "STUVW"}), "hidden_columns": list("STUVW"),
            "section_bars": [title("B2:G2", "CASH LOG")], "formulas": f, "conditional_formats": [cf(f"G{F0}:G{LZ}", f'$G{F0}<>""', WARN), bad_input(f"E{F0}:E{LZ}"), cf(f"B{F0}:F{LZ}", f"$T{F0}>0", HONEY_L)], "fills": [{"range": "B5:G5", "color": FOREST}, {"range": f"G{F0}:G{LZ}", "color": CALC}], "borders": [{"range": f"B5:G{LZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{LZ}", "type": "list_range", "source": src, "strict": False}, {"range": f"F{F0}:F{LZ}", "type": "list_range", "source": src, "strict": False}], "number_formats": [{"range": f"B{F0}:B{LZ}", "format": DATE_FMT}, {"range": f"E{F0}:E{LZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B5:G5"), {"range": f"B{F0}:C{LZ}", "align": "center"}, bold(f"E{F0}:E{LZ}", 10, BLUSH, "center"), {"range": f"F{F0}:G{LZ}", "align": "center"}]}


def sf_tab(data):
    f = [cell("B3", "Pick an envelope, then set how much you need and when.")]
    put(f, 5, "BCDEFGHIJK", ["Envelope", "Goal", "Need it by", "In it now", "Still to go", "Paydays left", "Needed each payday", "Your plan", "Progress", "Status"])
    for k in range(NF):
        r = F0 + k
        put(f, r, "BCD", data["fund"][k])
        y = lambda x: f'=IF(S{r}=0,"",{x})'
        dl = okd(f"D{r}")
        f += [cell(f"S{r}", f'=IF(OR({key(f"B{r}")}="",N(C{r})<=0),0,IFERROR(MATCH({esc(key(f"B{r}"))},{en("R")},0),0))'), cell(f"E{r}", y(f"INDEX({en('I')},S{r})"), MONEY), cell(f"F{r}", y(f"MAX(0,ROUND(C{r}-E{r},2))"), MONEY),
              cell(f"G{r}", y(f'IF({dl},COUNTIFS({pd_("U")},">="&{TD},{pd_("U")},"<"&(INT(N(D{r}))+1)),"")'), "0"), cell(f"H{r}", y(f'IF(OR(F{r}=0,G{r}="",N(G{r})=0),"",ROUNDUP(ROUND(F{r}/G{r},6),2))'), MONEY), cell(f"I{r}", y(f"INDEX({en('T')},S{r})"), MONEY),
              cell(f"J{r}", y(f'{bar10(f"E{r}/C{r}")}&" "&TEXT(MIN(1,MAX(0,E{r}/C{r})),"0%")')),
              cell(f"K{r}", f'=IF(S{r}=0,IF({key(f"B{r}")}="","",IF(N(C{r})<=0,"Add a goal","Envelope not found")),IF(F{r}=0,"Fully funded",IF(G{r}="","Saving",IF(G{r}=0,"No paydays left",IF(I{r}>=H{r},"On track","Add "&TEXT(H{r}-I{r},"$#,##0.00"))))))')]
    t = FZ + 1
    f += [cell(f"B{t}", "All funds"), cell(f"C{t}", f'=ROUND(SUMIFS(C{F0}:C{FZ},S{F0}:S{FZ},">0"),2)', MONEY), cell(f"E{t}", f"=ROUND(SUM(E{F0}:E{FZ}),2)", MONEY), cell(f"F{t}", f"=ROUND(SUM(F{F0}:F{FZ}),2)", MONEY), cell(f"H{t}", f"=ROUND(SUM(H{F0}:H{FZ}),2)", MONEY)]
    s = f"K{F0}:K{FZ}"
    g = lambda x, c: cf(s, x, c)
    return {"name": SF_T, "columns": [], "hide_gridlines": True, "tab_color": SAGE, "grid_rows": t + 20, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 20, "C": 13, "D": 15, "E": 13, "F": 13, "G": 10, "H": 14, "I": 13, "J": 22, "K": 19, "L": 2.5, "S": 3}, "hidden_columns": ["S"],
            "section_bars": [title("B2:K2", "SINKING FUNDS"), sub(f"B{t + 2}:K{t + 2}", "SAVED IN EACH FUND")], "formulas": f, "conditional_formats": [bad_input(f"C{F0}:C{FZ}"), bad_date(f"D{F0}:D{FZ}"), eq(s, "Fully funded", GOOD), eq(s, "On track", GOOD), g(f'LEFT($K{F0},5)="Add $"', HONEY_L), g(f'OR($K{F0}="No paydays left",$K{F0}="Envelope not found",$K{F0}="Add a goal")', WARN)],
            "validations": [{"range": f"B{F0}:B{FZ}", "type": "list_range", "source": f"{EN}!$B${F0}:$B${EZ}", "strict": False}], "fills": [{"range": "B5:K5", "color": FOREST}, {"range": f"E{F0}:K{FZ}", "color": CALC}, {"range": f"B{t}:K{t}", "color": SAGE_L}], "borders": [{"range": f"B5:K{t}", "color": BORDER}],
            "number_formats": [{"range": f"C{F0}:C{FZ}", "format": MONEY}, {"range": f"D{F0}:D{FZ}", "format": DATE_FMT}], "row_heights": {"5": 28}, "text_styles": [note("B3", 10), head("B5:K5"), bold(f"B{F0}:B{t}", 10), {"range": f"C{F0}:K{FZ}", "align": "center"}, bold(f"E{F0}:E{FZ}", 10, BLUSH, "center"), bold(f"J{F0}:J{FZ}", 10, SAGE), bold(f"C{t}:K{t}", 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"B{t + 3}", "data": f"{SF_T}!E5:E{FZ}", "categories": f"{SF_T}!B{F0}:B{FZ}", "width": 28, "height": 7.5, "colors": [BLUSH], "legend": False}]}


P0 = 24                                # Monthly: first envelope row of the month picker


def mo_tab(data):
    f = [cell("B3", "Cash in, cash out, month by month.")]
    put(f, 5, "BCDEF", ["Month", "Stuffed", "Spent", "Difference", "In envelopes at month end"])
    f.append(cell("S5", f"={EN}!E{EZ + 2}"))
    for k in range(NM):
        r = F0 + k
        hi = f"EDATE(B{r},1)"
        f += [cell(f"B{r}", f"=EDATE({M0},{k})", MON), cell(f"C{r}", f'=ROUND(SUMIFS({pd_("F")},{pd_("T")},1,{pd_("S")},">="&B{r},{pd_("S")},"<"&{hi}),2)', MONEY), cell(f"D{r}", f'=ROUND(SUMIFS({lg("U")},{lg("T")},0,{lg("V")},">="&B{r},{lg("V")},"<"&{hi}),2)', MONEY), cell(f"E{r}", f"=ROUND(C{r}-D{r},2)", MONEY),
              cell(f"F{r}", f'=IF(B{r}>{TD},"",ROUND($S$5+SUMIFS({pd_("F")},{pd_("T")},1,{pd_("S")},"<"&{hi})-SUMIFS({lg("U")},{lg("T")},0,{lg("V")},"<"&{hi}),2))', MONEY)]
    t = MZ + 1
    f += [cell(f"B{t}", "All 12 months")] + [cell(f"{c}{t}", f"=ROUND(SUM({c}{F0}:{c}{MZ}),2)", MONEY) for c in "CDE"]
    f += [cell("B21", "Month to show"), cell("D21", "Type any date in the month. Blank = this month."), cell("R21", f"=IF({okd('C21')},DATE(YEAR(C21),MONTH(C21),1),DATE(YEAR({TD}),MONTH({TD}),1))", MON)]
    f.append(cell("R22", f"=DATE(YEAR({TD}),MONTH({TD}),1)", MON))
    if data["month"] is not None:
        f.append(cell("C21", date_of(data["month"])))
    put(f, P0 - 1, "BCDEF", ["Envelope", "Stuffed", "Spent", "Moved in / out", "Share of spending"])
    f.append(cell(f"B{P0 - 2}", '="Showing "&TEXT(R21,"mmmm yyyy")'))
    lo, hi = "$R$21", "EDATE($R$21,1)"
    rng = lambda r: f"{ST}!${wc(0)}{r}:${wc(NP - 1)}{r}"
    z = P0 + NE - 1
    for i in range(NE):
        r, s = P0 + i, F0 + i
        y = lambda x: f'=IF({EN}!S{s}<>1,"",{x})'
        dt = f'{lg("V")},">="&{lo},{lg("V")},"<"&{hi}'
        f += [cell(f"B{r}", f"={ST}!B{s}"), cell(f"C{r}", y(f"ROUND(SUMPRODUCT({ST}!${wc(0)}$4:${wc(NP - 1)}$4*({ST}!${wc(0)}$5:${wc(NP - 1)}$5>={lo})*({ST}!${wc(0)}$5:${wc(NP - 1)}$5<{hi})*{rng(s)}),2)"), MONEY), cell(f"D{r}", y(f"ROUND(SUMIFS({lg('U')},{lg('S')},{i + 1},{lg('T')},0,{dt}),2)"), MONEY),
              cell(f"E{r}", y(f'ROUND(SUMIFS({lg("U")},{lg("T")},{i + 1},{dt})-SUMIFS({lg("U")},{lg("S")},{i + 1},{lg("T")},">0",{dt}),2)'), MONEY), cell(f"F{r}", y(f'IF(D${z + 1}=0,0,D{r}/D${z + 1})'), "0%")]
    f += [cell(f"B{z + 1}", "Total")] + [cell(f"{c}{z + 1}", f"=ROUND(SUM({c}{P0}:{c}{z}),2)", MONEY) for c in "CDE"]
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": FOREST, "grid_rows": z + 20, "grid_cols": 20, "column_widths": {"A": 2.5, "B": 24, "C": 17, "D": 17, "E": 17, "F": 24, "G": 2.5, "R": 5, "S": 5}, "hidden_columns": ["R", "S"],
            "section_bars": [title("B2:F2", "MONTHLY"), sub("B20:F20", "LOOK AT ONE MONTH", "left", HONEY_L), sub(f"B{z + 3}:F{z + 3}", "WHERE THE CASH WENT")], "formulas": f, "conditional_formats": [bad_date("C21"), cf(f"B{F0}:F{MZ}", f"$B{F0}=$R$22", HONEY_L), cf(f"E{F0}:E{MZ}", f"N($E{F0})<0", BLUSH_L)],
            "fills": [{"range": "B5:F5", "color": FOREST}, {"range": f"B{F0}:F{MZ}", "color": CALC}, {"range": f"B{t}:F{t}", "color": SAGE_L}, {"range": f"B{P0 - 1}:F{P0 - 1}", "color": SAGE}, {"range": f"B{P0}:F{z}", "color": CALC}, {"range": f"B{z + 1}:F{z + 1}", "color": SAGE_L}],
            "borders": [{"range": f"B5:F{t}", "color": BORDER}, {"range": f"B{P0 - 1}:F{z + 1}", "color": BORDER}, {"range": "C21", "color": FOREST}], "number_formats": [{"range": "C21", "format": MON}],
            "text_styles": [note("B3", 10), head("B5:F5"), bold(f"B{F0}:B{MZ}", 10, None, "center"), {"range": f"C{F0}:F{MZ}", "align": "center"}, bold(f"B{t}:F{t}", 10, None, "center"), bold("B21", 10), bold("C21", 11, BLUSH, "center"), note("D21", 9), bold(f"B{P0 - 2}", 12, SAGE), head(f"B{P0 - 1}:F{P0 - 1}"), bold(f"B{P0}:B{z + 1}", 10),
                            {"range": f"C{P0}:F{z}", "align": "center"}, bold(f"D{P0}:D{z}", 10, BLUSH, "center"), bold(f"C{z + 1}:F{z + 1}", 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"B{z + 4}", "data": f"{MO_T}!D{P0 - 1}:D{z}", "categories": f"{MO_T}!B{P0}:B{z}", "width": 19.5, "height": 7.5, "colors": [BLUSH], "legend": False}]}


def dash_tab(data):
    m = f"DATE(YEAR({TD}),MONTH({TD}),1)"
    f = [cell("B3", f'=IF({NAME}="","",{NAME}&"  |  ")&TEXT({TD},"mmmm d, yyyy")'), cell("R4", f"={EN}!I{EZ + 2}"), cell("R5", f'=ROUND(SUMIFS({pd_("F")},{pd_("T")},1,{pd_("S")},">="&{m},{pd_("S")},"<"&EDATE({m},1)),2)'), cell("R6", f'=ROUND(SUMIFS({lg("U")},{lg("T")},0,{lg("V")},">="&{m},{lg("V")},"<"&EDATE({m},1)),2)'),
         cell("R7", f"={PD}!R4"), cell("R8", f'=IF(R7=0,"",INDEX({pd_("S")},R7))', DATE_FMT), cell("R9", f'=IF(R7=0,0,INDEX({pd_("F")},R7))'), cell("R10", f'=COUNTIFS({en("J")},"Running low")+COUNTIFS({en("J")},"Empty")+COUNTIFS({en("J")},"Overspent")'), cell("R11", f'=COUNTIFS({en("J")},"Overspent")'),
         cell("R12", f'=IF(R7=0,"",INDEX({pd_("G")},R7))'), cell("R13", f'=COUNTIFS({lg("G")},"?*")')]
    ks = [kpi("B5", "IN MY ENVELOPES", "=R4", MONEY, FOREST), kpi("D5", "STUFFED THIS MONTH", "=R5", MONEY, SAGE), kpi("G5", "SPENT THIS MONTH", "=R6", MONEY, BLUSH), kpi("I5", "NEXT PAYDAY", '=IF(R8="","-",TEXT(R8,"mmm d"))', None, HONEY),
          kpi("B9", "TO STUFF NEXT", "=R9", MONEY, HONEY), kpi("D9", "LEFT OVER NEXT", '=IF(R12="","-",TEXT(R12,"$#,##0.00;-$#,##0.00"))', None, BLUSH), kpi("G9", "SINKING FUNDS", f"={SF}!E{FZ + 1}", MONEY, SAGE), kpi("I9", "LOW OR EMPTY", "=R10", "0", FOREST)]
    f.append(cell("B13", f'=IF(R13>0,"Check your Cash Log: "&R13&IF(R13=1," line needs"," lines need")&" fixing.",IF(R11>0,R11&IF(R11=1," envelope is"," envelopes are")&" overspent. Move cash in on the Cash Log.",IF(COUNT({en("U")})=0,"Start on the Envelopes tab: name your first envelope.",IF(AND(R7>0,N(R8)<={TD}),"It\'s time to stuff! See Bank Slip for the bills you need.",IF(N(R12)<0,"Your next paycheck is "&TEXT(-R12,"$#,##0.00")&" short. Trim a plan amount on Envelopes.",IF(N(R12)>0,"You have "&TEXT(R12,"$#,##0.00")&" left over next payday. Give it an envelope.","Every dollar has a job. Nice work!"))))))'))
    put(f, 16, "BCDE", ["Envelope", "In it now", "How full", "Status"])
    for k in range(NE):
        r = 17 + k
        g = lambda c: f"INDEX({en(c)},S{r})"
        f += [cell(f"S{r}", f'=IF({k + 1}>COUNT({en("U")}),0,SMALL({en("U")},{k + 1}))'), cell(f"B{r}", f'=IF(S{r}=0,"",TRIM({g("B")}&""))'), cell(f"C{r}", f'=IF(S{r}=0,"",{g("I")})', MONEY), cell(f"T{r}", f"=IF(S{r}=0,0,IF({g('T')}=0,IF({g('I')}>0,1,0),MIN(1,MAX(0,{g('I')}/{g('T')}))))"),
              cell(f"D{r}", f'=IF(S{r}=0,"",{bar10(f"T{r}")}&" "&TEXT(T{r},"0%"))'), cell(f"E{r}", f'=IF(S{r}=0,"",{g("J")})')]
    put(f, 16, "GHIJ", ["Date", "Envelope", "Amount", "What for"])
    for k in range(NR):
        r = 17 + k
        g = lambda c: f"INDEX({lg(c)},U{r})"
        f += [cell(f"U{r}", f'=IF({k + 1}>COUNT({lg("W")}),0,MATCH(LARGE({lg("W")},{k + 1}),{lg("W")},0))'), cell(f"G{r}", f'=IF(U{r}=0,"",{g("V")})', "mmm d"), cell(f"H{r}", f'=IF(U{r}=0,"",TRIM({g("C")}&""))'), cell(f"I{r}", f'=IF(U{r}=0,"",{g("U")})', MONEY), cell(f"J{r}", f'=IF(U{r}=0,"",{g("D")}&"")')]
    put(f, 27, "GHIJ", ["Fund", "Progress", "In it now", "Status"])
    for k in range(NF):
        r, s = 28 + k, F0 + k
        f += [cell(f"G{r}", f'=IF({SF}!S{s}=0,"",TRIM({SF}!B{s}&""))'), cell(f"H{r}", f"={SF}!J{s}"), cell(f"I{r}", f"={SF}!E{s}", MONEY), cell(f"J{r}", f'=IF({SF}!S{s}=0,"",{SF}!K{s})')]
    z = 16 + NE
    s, u = f"E17:E{z}", f"J28:J{z}"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": FOREST, "grid_rows": z + 21, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 20, "C": 14, "D": 20, "E": 16, "F": 2.5, "G": 15, "H": 21, "I": 13, "J": 22, "K": 2.5, "R": 10, "S": 3, "T": 3, "U": 3}, "hidden_columns": list("RSTU"),
            "section_bars": [title("B2:J2", "MY CASH ENVELOPES"), sub("B15:E15", "MY ENVELOPES"), sub("G15:J15", "LATEST SPENDING", "left", BLUSH_L), sub("G26:J26", "SINKING FUNDS", "left", HONEY_L), sub(f"B{z + 2}:J{z + 2}", "STUFFED AND SPENT EACH MONTH")], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:J13", 'OR($R$13>0,$R$11>0)', WARN), cf("B13:J13", f'LEFT($B$13,5)="Every"', GOOD), cf("B13:J13", '$B$13<>""', HONEY_L), eq(s, "OK", GOOD), eq(s, "Running low", HONEY_L), eq(s, "Overspent", WARN), eq(s, "Empty", BLUSH_L), eq(u, "Fully funded", GOOD), eq(u, "On track", GOOD), cf(u, 'LEFT($J28,5)="Add $"', HONEY_L), eq(u, "No paydays left", WARN)],
            "fills": [{"range": "B16:E16", "color": FOREST}, {"range": "G16:J16", "color": BLUSH}, {"range": "G27:J27", "color": SAGE}, {"range": f"B17:E{z}", "color": CALC}, {"range": f"G17:J{16 + NR}", "color": CALC}, {"range": f"G28:J{z}", "color": CALC}],
            "borders": [card_border(k) for k in ks] + [{"range": f"B16:E{z}", "color": BORDER}, {"range": f"G16:J{16 + NR}", "color": BORDER}, {"range": f"G27:J{z}", "color": BORDER}],
            "text_styles": [note("B3", 11), bold("B13", 11), head("B16:E16"), head("G16:J16"), head("G27:J27"), bold(f"B17:B{z}", 10), bold(f"C17:C{z}", 10, BLUSH, "center"), bold(f"D17:D{z}", 10, SAGE), {"range": f"E17:E{z}", "align": "center"}, {"range": f"G17:H{16 + NR}", "align": "center"}, bold(f"I17:I{16 + NR}", 10, BLUSH, "center"), {"range": f"J17:J{16 + NR}"},
                            bold(f"G28:G{z}", 10), bold(f"H28:H{z}", 10, SAGE), {"range": f"I28:J{z}", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{z + 3}", "data": f"{MO_T}!C5:D{MZ}", "categories": f"{MO_T}!B{F0}:B{MZ}", "width": 27, "height": 8, "colors": [SAGE, BLUSH]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, en_tab, pd_tab, st_tab, bk_tab, lg_tab, sf_tab, mo_tab)]
    return {"filename": "Cash Stuffing Budget", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": SAGE, "section_colors": [FOREST, SAGE_L, HONEY_L], "chart_palette": [SAGE, BLUSH, HONEY, FOREST]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
