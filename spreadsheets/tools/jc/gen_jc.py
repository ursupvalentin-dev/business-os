"""Sheetsmith spec generator: Contractor Job Costing (10 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

STL, ORG, AMB, STL_L, ORG_L, AMB_L, WHITE = "33414E", "B4560F", "F6D89A", "E8ECEF", "FAECDF", "FDF6E5", "FFFFFF"
C.configure(INK="262D33", DARK=(STL, ORG), MAIN=STL, SUBC=STL_L, BORDER="DEE1E4", CALC="F9FAFA")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, put, head, cf, eq, key, esc, okd, bad_date, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
TABS = START, DASH_T, SET_T, ES_T, JB_T, TM_T, CO_T, CH_T, IV_T, MO_T = ("Start Here", "Dashboard", "Setup", "Estimate", "Jobs", "Time", "Costs", "Change Orders", "Invoices", "Monthly")
SET, ES, JB, TM, CO, CH, IV, MO = (f"'{t}'" for t in TABS[2:])
F0, NJ, NT, NC, NH, NI, NW, NE = 6, 60, 400, 400, 100, 200, 15, 25
JZ, TZ, CZ, HZ, IZ = (F0 + n - 1 for n in (NJ, NT, NC, NH, NI))
W0, E0 = 17, 16
WZ, EZ = W0 + NW - 1, E0 + NE - 1
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(["NAME", "TODAY", "YR", "OVH", "MAR", "TAX", "DUE", "WATCH"])}
TICK, MN, M2N = "✓", "$#,##0;-$#,##0", "$#,##0.00;-$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
STAT, KINDS, LT = ["Estimate", "Won", "In progress", "Done", "Lost"], ["Materials", "Subs", "Permits", "Equipment", "Other"], ["Labor", "Materials", "Subs", "Other"]
tick = lambda x: f'AND({x}<>"",{x}<>FALSE)'
rng = lambda s, z, a=F0: (lambda c: f"{s}!${c}${a}:${c}${z}")
jb, tm, co, ch, iv, cw = rng(JB, JZ), rng(TM, TZ), rng(CO, CZ), rng(CH, HZ), rng(IV, IZ), rng(SET, WZ, W0)
find = lambda k, r: f'IF({k}="",0,IFERROR(MATCH({esc(k)},{r},0),0))'
pos = lambda x: f"MAX(0,N({x}))"
arr = lambda l: "{" + ",".join(f'"{x.lower()}"' for x in l) + "}"
mcode = lambda x: f"IF({okd(x)},YEAR({x})*100+MONTH({x}),0)"
jobs_dd = lambda r: {"range": r, "type": "list_range", "source": f"{JB}!$B${F0}:$B${JZ}", "strict": False}


def default_data():
    d = lambda m, a, y=2027: (y, m, a)
    pad = lambda l, n, w: l + [(None,) * w] * (n - len(l))
    crew = [("Mike (owner)", 45), ("Luis", 32), ("Dana", 28), ("Theo", 24)]
    rate = {n: r * 1.18 for n, r in crew}
    jobs = [("Baker deck", "Amy Baker", "Done", d(1, 11), d(2, 12), 14800, 4200, 4600, None, 500, 1), ("Nguyen bathroom", "Kim Nguyen", "Done", d(2, 1), d(3, 12), 23500, 6400, 6200, 3600, 600, 1), ("Ortiz fence", "Carlos Ortiz", "Done", d(3, 8), d(3, 26), 8900, 2500, 3300, None, 250, 1), ("Patel kitchen", "Nisha Patel", "In progress", d(3, 29), d(7, 2), 52000, 13500, 15500, 8500, 1500, .7), ("Grant basement", "Tom Grant", "In progress", d(5, 3), d(7, 30), 38500, 11000, 9800, 5200, 1200, .4), ("Hill porch", "Joan Hill", "In progress", d(5, 24), d(6, 25), 16400, 5200, 4700, None, 600, .6), ("Cole siding", "Pete Cole", "Won", d(7, 12), d(8, 6), 21800, 6800, 7400, None, 900, None), ("Reyes garage", "Maria Reyes", "Estimate", None, None, 31500, 8800, 9500, 4200, 1100, None), ("Moss bathroom", "Ed Moss", "Estimate", None, None, 19800, 5400, 5600, 2900, 500, None), ("Foster windows", "Lee Foster", "Lost", None, None, 12900, 2800, 6400, None, 300, None)]
    plan = [("Baker deck", (1, 15), 4, 4050, ("Mike (owner)", "Luis"), "Framing and decking"), ("Nguyen bathroom", (2, 5), 6, 6900, ("Mike (owner)", "Dana"), "Demo, tile and trim"), ("Ortiz fence", (3, 12), 3, 2350, ("Luis", "Theo"), "Posts and panels"), ("Patel kitchen", (4, 2), 11, 9200, ("Mike (owner)", "Luis"), "Cabinets and install"), ("Grant basement", (5, 7), 6, 5600, ("Luis", "Dana", "Theo"), "Framing and drywall"), ("Hill porch", (5, 28), 3, 2900, ("Dana", "Theo"), "Footings and framing")]
    import datetime as T
    time = []
    for job, (m, a), n, target, who, what in plan:
        for w in range(n):
            t = T.date(2027, m, a) + T.timedelta(days=7 * w)
            for i, p in enumerate(who):
                h = round((target / n / sum(rate[x] for x in who) + (w % 3 - 1) * (1 if i else -1)) * 2) / 2
                time.append(((t.year, t.month, t.day), p, job, h, what))
    time.sort(key=lambda x: x[0])
    costs = [(d(1, 11), "Baker deck", "Permits", "City office", "Deck permit", 180), (d(1, 12), "Baker deck", "Materials", "Lumber yard", "Framing lumber", 2350), (d(1, 20), "Baker deck", "Materials", "Lumber yard", "Deck boards", 2080), (d(1, 28), "Baker deck", "Equipment", "Tool rental", "Post hole digger", 240), (d(2, 2), "Nguyen bathroom", "Permits", "City office", "Permit", 210), (d(2, 5), "Nguyen bathroom", "Materials", "Tile shop", "Tile and grout", 2480), (d(2, 11), "Nguyen bathroom", "Subs", "Ace Plumbing", "Rough plumbing", 2300), (d(2, 19), "Nguyen bathroom", "Materials", "Home store", "Vanity and fixtures", 3390), (d(3, 2), "Nguyen bathroom", "Subs", "Bright Electric", "Lights and fan", 1450), (d(3, 9), "Ortiz fence", "Materials", "Lumber yard", "Posts and panels", 3180), (d(3, 11), "Ortiz fence", "Equipment", "Tool rental", "Auger", 190), (d(3, 30), "Patel kitchen", "Permits", "City office", "Kitchen permit", 420), (d(4, 6), "Patel kitchen", "Materials", "Cabinet shop", "Cabinet deposit", 5200), (d(4, 15), "Patel kitchen", "Subs", "Ace Plumbing", "Move sink line", 2700), (d(4, 27), "Patel kitchen", "Subs", "Bright Electric", "New circuits", 2900), (d(5, 5), "Patel kitchen", "Materials", "Cabinet shop", "Cabinet balance", 5100), (d(5, 6), "Grant basement", "Permits", "City office", "Basement permit", 310), (d(5, 7), "Grant basement", "Materials", "Lumber yard", "Studs and insulation", 2950), (d(5, 19), "Patel kitchen", "Equipment", "Dump service", "Dumpster", 480), (d(5, 20), "Grant basement", "Subs", "Bright Electric", "Rough wiring", 2100), (d(5, 25), "Hill porch", "Permits", "City office", "Porch permit", 150), (d(5, 27), "Hill porch", "Materials", "Lumber yard", "Framing lumber", 2820), (d(6, 1), "Grant basement", "Materials", "Home store", "Drywall and mud", 2450), (d(6, 3), "Hill porch", "Materials", "Lumber yard", "Returned joists", -170), (d(6, 8), "Grant basement", "Equipment", "Tool rental", "Drywall lift", 190), (d(6, 9), "Patel kitchen", "Materials", "Tile shop", "Backsplash tile", 1000)]
    chg = [(d(2, 9), "Nguyen bathroom", "Heated floor", 1100, 700, TICK), (d(4, 20), "Patel kitchen", "Six extra outlets", 1450, 900, TICK), (d(5, 18), "Grant basement", "Bigger exit window", 3200, 2300, TICK), (d(6, 7), "Grant basement", "Wet bar", 2600, 1900, None), (d(6, 10), "Hill porch", "Porch lights", 650, 380, None)]
    inv = [(d(1, 11), "Baker deck", "1001", "Deposit", 4400, d(1, 13)), (d(2, 12), "Baker deck", "1002", "Final", 10400, d(2, 20)), (d(2, 1), "Nguyen bathroom", "1003", "Deposit", 7000, d(2, 3)), (d(2, 22), "Nguyen bathroom", "1004", "Halfway", 8500, d(3, 5)), (d(3, 12), "Nguyen bathroom", "1005", "Final", 9100, d(3, 24)), (d(3, 8), "Ortiz fence", "1006", "Deposit", 2700, d(3, 9)), (d(3, 26), "Ortiz fence", "1007", "Final", 6200, d(4, 6)), (d(3, 29), "Patel kitchen", "1008", "Deposit", 15600, d(4, 1)), (d(5, 3), "Grant basement", "1009", "Deposit", 11500, d(5, 6)), (d(5, 14), "Patel kitchen", "1010", "Cabinets in", 13000, None), (d(5, 24), "Hill porch", "1011", "Deposit", 4900, d(5, 28)), (d(6, 4), "Grant basement", "1012", "Framing done", 9600, None), (d(6, 11), "Patel kitchen", "1013", "Electric done", 10000, None)]
    es = {"job": "Garage conversion", "who": "Maria", "ovh": None, "mar": None, "days": 30, "lines": pad([("Demo and clean out", "Labor", 24, "hours", 38), ("Framing", "Labor", 60, "hours", 45), ("Drywall and paint", "Labor", 70, "hours", 40), ("Trim and doors", "Labor", 40, "hours", 45), ("Lumber and insulation", "Materials", 1, "lot", 3900), ("Drywall, mud and paint", "Materials", 620, "sq ft", 2.6), ("Flooring", "Materials", 400, "sq ft", 6.5), ("Electrician", "Subs", 1, "quote", 3100), ("Heating and cooling", "Subs", 1, "quote", 1900), ("Permit", "Other", 1, "fee", 450), ("Dumpster", "Other", 1, "week", 480)], NE, 5)}
    return {"name": "Summit Home Builds", "today": d(6, 14), "year": 2027, "ovh": .1, "mar": .15, "tax": .18, "due": 14, "watch": .85, "crew": pad(crew, NW, 2), "jobs": pad(jobs, NJ, 11), "time": pad(time, NT, 5), "costs": pad(costs, NC, 6), "chg": pad(chg, NH, 6), "inv": pad(inv, NI, 6), "es": es}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: your overhead, the profit you want and what each crew member earns.", "2. Estimate: list the work and get the price to ask for.", "3. Jobs: one row per job, with the price and your budget for labor, materials, subs and the rest.", "4. Time: who worked where, and for how long.", "5. Costs: materials, subs, permits and rentals.", "6. Change Orders: extra work. It counts once the client says yes.", "7. Invoices: what you billed and who still owes you.", "8. Monthly: money in, money out, and which jobs paid best."]
    tips = [("Likely final cost", "Once a job is 20% done, it's what you've spent divided by how much is done. Before that, it's your budget."), ("Likely profit", "The price, minus the likely final cost and your overhead."), ("Overhead", "Truck, insurance, phone, tools and office, as a share of your job costs."), ("Returned something?", "Type it on Costs with a minus, like -170."), ("Part payments", "Use one invoice row for each payment you ask for."), ("The example", "Jobs, prices and names are made up."), ("Start fresh", "Clear the white cells on each tab, then type your own.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: on track, paid or made money."), (AMB, "Amber: keep an eye on it, or money still to come."), (WARN, "Red: over budget, late, or something to check.")]
    return C.start_tab(START, "CONTRACTOR JOB COSTING", "See which jobs make money while there's still time to fix them.", steps, tips, colors, "Thank you for your purchase! Build something great.", STL, ORG, ORG_L, ORG)


def set_tab(data):
    rows = [("Business name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Clear this to use today's date."), ("Year to show", "year", "0", "Used on Dashboard and Monthly."), ("Overhead", "ovh", "0%", "Truck, insurance, tools and office, as a share of job costs."), ("Profit you want", "mar", "0%", "The share of the price you keep after costs and overhead."), ("Added cost of wages", "tax", "0%", "Payroll taxes and workers' insurance, on top of pay."), ("Days to pay", "due", "0", "How long clients have to pay an invoice."), ("Warn me at", "watch", "0%", "How much of a job's budget can be spent before you want to know.")]
    f, fm = [], []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        put(f, 5 + k, "BCD", [lab, data[kk], n])
        if fmt:
            fm.append({"range": f"C{5 + k}", "format": fmt})
    vals = ['=TRIM(C5&"")', f"=IF({okd('C6')},INT(C6),TODAY())", "=IF(N(C7)>=1900,INT(C7),YEAR(R5))", "=MAX(0,N(C8))", "=MIN(0.9,MAX(0,N(C9)))", "=MAX(0,N(C10))", "=INT(MAX(0,N(C11)))", "=IF(N(C12)>0,C12,1)"]
    f += [cell(f"R{4 + i}", v, "0") for i, v in enumerate(vals)]
    put(f, W0 - 1, "BCD", ["Crew", "Pay per hour", "What an hour really costs you"])
    for k in range(NW):
        r = W0 + k
        put(f, r, "BC", data["crew"][k])
        f += [cell(f"S{r}", f"={key(f'B{r}')}"), cell(f"D{r}", f'=IF(S{r}="","",ROUND({pos(f"C{r}")}*(1+$R$9),2))', MONEY)]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": STL, "grid_rows": WZ + 2, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 26, "D": 66, "E": 2.5, "R": 10, "S": 3}, "hidden_columns": ["R", "S"], "section_bars": [title("B2:D2", "SETUP"), sub(f"B{W0 - 2}:D{W0 - 2}", "YOUR CREW")], "formulas": f,
            "conditional_formats": [bad_date("C6"), bad_input("C7:C12"), bad_input(f"C{W0}:C{WZ}"), cf(f"C{W0}:C{WZ}", f'AND($S{W0}<>"",N($C{W0})<=0)', WARN), cf(f"B{W0}:B{WZ}", f'AND($S{W0}<>"",SUMPRODUCT(($S${W0}:$S${WZ}=$S{W0})*1)>1)', WARN)], "fills": [{"range": "B4:D4", "color": AMB_L}, {"range": f"B{W0 - 1}:C{W0 - 1}", "color": STL}, {"range": f"D{W0 - 1}", "color": ORG}, {"range": f"D{W0}:D{WZ}", "color": CALC}], "borders": [{"range": "B4:D12", "color": BORDER}, {"range": f"B{W0 - 1}:D{WZ}", "color": BORDER}], "number_formats": fm + [{"range": f"C{W0}:C{WZ}", "format": MONEY}],
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B12", 10), bold("C5:C12", 11, ORG, "center"), note("D5:D12", 9), head(f"B{W0 - 1}:D{W0 - 1}"), bold(f"B{W0}:B{WZ}", 10), {"range": f"C{W0}:C{WZ}", "align": "center"}, bold(f"D{W0}:D{WZ}", 10, None, "center")]}


def es_tab(data):
    b = data["es"]
    f = [cell("B3", "List the work and what it costs you. You get the price to ask for.")]
    put(f, 4, "BC", ["About the job", "Yours"])
    for k, (n, kk) in enumerate([("Job", "job"), ("Client", "who"), ("Overhead for this job", "ovh"), ("Profit for this job", "mar"), ("Price is good for (days)", "days")]):
        put(f, 5 + k, "BC", [n, b[kk]])
    f.append(cell("B10", "Leave overhead and profit blank to use the ones on Setup."))
    f += [cell("S5", f"=IF(ISNUMBER(C7),MAX(0,C7),{V['OVH']})", "0.00"), cell("S6", f"=IF(ISNUMBER(C8),MIN(0.9,MAX(0,C8)),{V['MAR']})", "0.00")]
    put(f, 4, "EFG", ["Your price", None, "Amount"])
    x = lambda c: f"{c}{E0}:{c}{EZ}"
    for k, (n, a, fm) in enumerate([(t, f"=ROUND(SUMIFS({x('G')},{x('S')},{i + 1}),2)", MONEY) for i, t in enumerate(LT)] + [("Total cost", "=ROUND(SUM(G5:G8),2)", MONEY), ("Overhead", "=ROUND(G9*S5,2)", MONEY), ("Profit", "=ROUND(G12-G9-G10,2)", MONEY), ("Price to ask for", "=ROUNDUP(ROUND((G9+G10)/(1-S6),2),0)", MONEY)]):
        f += [cell(f"E{5 + k}", n), cell(f"G{5 + k}", a, fm)]
    put(f, E0 - 1, "BCDEFGH", ["What needs doing", "Type", "How many", "Counted in", "Cost each", "Total", "Check"])
    for k in range(NE):
        r = E0 + k
        put(f, r, "BCDEF", b["lines"][k])
        kk = key(f"C{r}")
        f += [cell(f"S{r}", f'=IF({kk}="",4,IFERROR(MATCH({esc(kk)},{arr(LT)},0),0))', "0"), cell(f"G{r}", f'=IF(OR(S{r}=0,N(D{r})<=0,N(F{r})<=0),"",ROUND(D{r}*F{r},2))', MONEY), cell(f"H{r}", f'=IF(AND({key(f"B{r}")}="",{kk}="",N(D{r})=0,N(F{r})=0),"",IF(S{r}=0,"Check the type",IF(N(D{r})<=0,"Add how many",IF(N(F{r})<=0,"Add the cost","Good"))))')]
    h = x("H")
    f.append(cell("B12", f'=IF(COUNTIF({h},"?*")-COUNTIF({h},"Good")>0,"Fix the rows in red below.",IF(G9=0,"Add your first line below.","Ask for "&TEXT(G12,"$#,##0")&". You\'d keep "&TEXT(G11,"$#,##0")&"."))'))
    m = EZ + 3
    f += [cell(f"B{m}", f'=IF(G9=0,"","Hi"&IF(TRIM(C6&"")="",""," "&TRIM(C6&""))&"! My price for "&IF(TRIM(C5&"")="","your job",TRIM(C5&""))&" is "&TEXT(G12,"$#,##0")&".")'), cell(f"B{m + 1}", f'=IF(G9=0,"",IF(INT({pos("C9")})>0,"That price is good until "&TEXT({V["TODAY"]}+INT({pos("C9")}),"mmmm d, yyyy")&". ","")&"Shall I put you on the schedule?")'), cell(f"B{m + 2}", "Got the job? Copy the price and the four costs to a new row on Jobs.")]
    return {"name": ES_T, "columns": [], "hide_gridlines": True, "tab_color": ORG, "grid_rows": m + 4, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 32, "C": 24, "D": 12, "E": 14, "F": 13, "G": 16, "H": 18, "I": 3, "J": 14, "K": 14, "L": 14, "M": 14, "S": 3}, "hidden_columns": ["S"], "section_bars": [title("B2:H2", "ESTIMATE"), sub("J2:M2", "WHERE THE MONEY GOES", "center", AMB), sub(f"B{E0 - 2}:H{E0 - 2}", "THE WORK"), sub(f"B{m - 1}:H{m - 1}", "MESSAGE TO COPY", "left", ORG_L)], "formulas": f,
            "conditional_formats": [bad_input("C7:C9"), cf("B12:H12", 'LEFT($B$12,3)="Ask"', GOOD), cf("B12:H12", 'LEFT($B$12,3)="Add"', AMB), cf("B12:H12", '$B$12<>""', WARN), eq(h, "Good", GOOD), cf(h, f'$H{E0}<>""', WARN)],
            "fills": [{"range": "B4:C4", "color": STL}, {"range": "E4:G4", "color": ORG}, {"range": "E5:G11", "color": CALC}, {"range": "E9:G9", "color": ORG_L}, {"range": "E12:G12", "color": AMB}, {"range": f"B{E0 - 1}:F{E0 - 1}", "color": STL}, {"range": f"G{E0 - 1}:H{E0 - 1}", "color": ORG}, {"range": f"G{E0}:H{EZ}", "color": CALC}], "borders": [{"range": "B4:C9", "color": BORDER}, {"range": "E4:G12", "color": BORDER, "inner_vertical": False}, {"range": f"B{E0 - 1}:H{EZ}", "color": BORDER}],
            "validations": [{"range": f"C{E0}:C{EZ}", "type": "list", "values": LT, "strict": False}, {"range": f"E{E0}:E{EZ}", "type": "list", "values": ["hours", "days", "sq ft", "each", "lot", "quote", "fee"], "strict": False}], "number_formats": [{"range": "C7:C8", "format": "0%"}, {"range": f"F{E0}:F{EZ}", "format": MONEY}],
            "text_styles": [note("B3", 10), head("B4:C4"), bold("E4", 9, WHITE, "left"), head("G4"), bold("B5:B9", 10), bold("C5:C9", 11, ORG, "center"), note("B10", 9), bold("E5:E12", 10), bold("G5:G11", 11, None, "center"), bold("G12", 14, None, "center"), bold("B12", 11), head(f"B{E0 - 1}:H{E0 - 1}"), bold(f"B{E0}:B{EZ}", 10), {"range": f"C{E0}:F{EZ}", "align": "center"}, bold(f"G{E0}:H{EZ}", 10, None, "center"), {"range": f"B{m}:B{m + 1}", "size": 11}, note(f"B{m + 2}", 9)],
            "charts": [{"type": "barh", "anchor": "J4", "data": f"{ES_T}!G4:G8", "categories": f"{ES_T}!E5:E8", "width": 10.5, "height": 7.5, "colors": [ORG], "legend": False}]}


def jb_tab(data):
    TD, OV = V["TODAY"], V["OVH"]
    f = [cell("B3", "Type the price and your four budgets. Update % done each week. Time, costs and changes add up by themselves.")]
    put(f, 5, "BCDEFGHIJKL", ["Job", "Client", "Status", "Start", "Finish by", "Price", "Labor budget", "Materials budget", "Subs budget", "Other budget", "% done"])
    put(f, 5, "MNOPQRSTU", ["Changes", "Price now", "Budget now", "Spent so far", "Budget used", "Likely final cost", "Likely profit", "Profit %", "How it's going"])
    for k in range(NJ):
        r = F0 + k
        put(f, r, "BCDEFGHIJKL", data["jobs"][k])
        ks, dn = key(f"D{r}"), f"MIN(1,{pos(f'L{r}')})"
        q = lambda s, a, b, *z: f"ROUND(SUMIFS({s(a)},{s(b)},{k + 1}" + "".join(f",{s(c)},{v}" for c, v in z) + "),2)"
        w, o = (lambda x: f'=IF(X{r}="","",{x})'), (lambda x: f'=IF(OR(Y{r}=0,Y{r}=5,Y{r}=9),"",{x})')
        f += [cell(f"X{r}", f"={key(f'B{r}')}"), cell(f"Y{r}", f'=IF(X{r}="",0,IF({ks}="",1,IFERROR(MATCH({esc(ks)},{arr(STAT)},0),9)))', "0"), cell(f"Z{r}", "=" + q(tm, "G", "T"), "0")] + [cell(f"{c}{r}", "=" + q(co, "U", "S", ("T", i + 1)), "0") for i, c in enumerate(("AA", "AB", "AC"))]
        f += [cell(f"M{r}", w(q(ch, "E", "T")), MN), cell(f"N{r}", w(f"ROUND({pos(f'G{r}')}+M{r},2)"), MN), cell(f"O{r}", w(f"ROUND({'+'.join(pos(f'{c}{r}') for c in 'HIJK')}+{q(ch, 'F', 'T')},2)"), MN), cell(f"P{r}", w(f"ROUND(Z{r}+AA{r}+AB{r}+AC{r},2)"), MN), cell(f"Q{r}", o(f'IF(O{r}<=0,"",ROUND(P{r}/O{r},3))'), "0%"),
              cell(f"R{r}", o(f"IF(Y{r}=4,P{r},IF(AND(Y{r}=3,{dn}>=0.2),ROUND(P{r}/{dn},2),MAX(O{r},P{r})))"), MN), cell(f"S{r}", o(f'IF(N{r}<=0,"",ROUND(N{r}-R{r}*(1+{OV}),2))'), MN), cell(f"T{r}", f'=IF(S{r}="","",ROUND(S{r}/N{r},3))', "0%;-0%"),
              cell(f"U{r}", f'=IF(Y{r}=0,"",IF(Y{r}=9,"Check the status",IF(Y{r}=5,"Lost",IF(N{r}<=0,"Add a price",IF(O{r}<=0,"Add a budget",IF(Y{r}=1,"Waiting to hear",IF(Y{r}=4,IF(S{r}<0,"Lost money","Made money"),IF(S{r}<0,"Losing money",IF(R{r}>O{r},"Over budget",IF(IF({okd(f"F{r}")},INT(F{r})<{TD},FALSE),"Running late",IF(AND(Q{r}>={V["WATCH"]},{dn}<Q{r}),"Watch it",IF(Y{r}=2,"Ready to start","On track"))))))))))))'),
              cell(f"AD{r}", f'=IF(OR(Y{r}=2,Y{r}=3),IF({okd(f"F{r}")},INT(F{r}),99999)*1000+{k + 1},"")', "0"), cell(f"AE{r}", f'=IF(AND(Y{r}=4,N(N{r})>0),T{r}+{NJ - k}/1000000,"")', "0"), cell(f"AF{r}", f"=IF(Y{r}=4,{mcode(f'F{r}')},0)", "0")]
    hid = ["X", "Y", "Z", "AA", "AB", "AC", "AD", "AE", "AF"]
    s = f"U{F0}:U{JZ}"
    bad = ["Check the status", "Add a price", "Add a budget", "Lost money", "Losing money", "Over budget", "Running late"]
    return {"name": JB_T, "columns": [], "hide_gridlines": True, "tab_color": STL, "grid_rows": JZ + 1, "grid_cols": 32, "freeze": f"C{F0}", "row_heights": {"5": 32}, "column_widths": dict({"A": 2.5, "B": 24, "C": 18, "D": 13, "E": 13, "F": 13, "G": 11, "H": 10, "I": 11, "J": 10, "K": 10, "L": 9, "M": 11, "N": 11, "O": 11, "P": 11, "Q": 11, "R": 12, "S": 11, "T": 9, "U": 17, "V": 2.5, "W": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:U2", "JOBS")], "formulas": f,
            "conditional_formats": [bad_date(f"E{F0}:F{JZ}"), bad_input(f"G{F0}:L{JZ}"), cf(f"B{F0}:B{JZ}", f'AND($X{F0}<>"",SUMPRODUCT(($X${F0}:$X${JZ}=$X{F0})*1)>1)', WARN), cf(f"S{F0}:T{JZ}", f"N(S{F0})<0", WARN)] + [eq(s, x, WARN) for x in bad] + [eq(s, "Watch it", AMB), eq(s, "Waiting to hear", AMB_L), eq(s, "Ready to start", AMB_L), eq(s, "Lost", STL_L), cf(s, f'$U{F0}<>""', GOOD)],
            "fills": [{"range": "B5:L5", "color": STL}, {"range": "M5:U5", "color": ORG}, {"range": f"M{F0}:U{JZ}", "color": CALC}], "borders": [{"range": f"B5:U{JZ}", "color": BORDER}],
            "validations": [{"range": f"D{F0}:D{JZ}", "type": "list", "values": STAT, "strict": False}], "number_formats": [{"range": f"E{F0}:F{JZ}", "format": DATE_FMT}, {"range": f"G{F0}:K{JZ}", "format": "$#,##0"}, {"range": f"L{F0}:L{JZ}", "format": "0%"}],
            "text_styles": [note("B3", 10), dict(head("B5:U5"), wrap=True), bold(f"B{F0}:B{JZ}", 10), {"range": f"D{F0}:Q{JZ}", "align": "center"}, bold(f"R{F0}:U{JZ}", 10, None, "center")]}


def log_tab(name, ttl, tip, cols, dkey, n, widths, calc, vals, extra_cf, fmts, styles, color, data, ncalc, dd):
    """A log sheet: typed columns, then calculated ones. calc(r) returns the formula cells for a row."""
    f = [cell("B3", tip)]
    put(f, 5, "BCDEFGHIJK", cols)
    for k in range(n):
        r = F0 + k
        put(f, r, "BCDEFGHIJ", data[dkey][k])
        f += calc(r, k)
    last, z = "ABCDEFGHIJK"[len(cols)], F0 + n - 1
    ci = "ABCDEFGHIJK"[len(cols) - ncalc]
    c0 = "ABCDEFGHIJK"[len(cols) - ncalc + 1]
    hid = list("STUVW")
    return {"name": name, "columns": [], "hide_gridlines": True, "tab_color": color, "grid_rows": z + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5}, **widths, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title(f"B2:{last}2", ttl)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{z}")] + extra_cf(last, z), "fills": [{"range": f"B5:{ci}5", "color": STL}, {"range": f"{c0}5:{last}5", "color": ORG}, {"range": f"{c0}{F0}:{last}{z}", "color": CALC}], "borders": [{"range": f"B5:{last}{z}", "color": BORDER}],
            "validations": [jobs_dd(f"{dd}{F0}:{dd}{z}")] + vals(z), "number_formats": [{"range": f"B{F0}:B{z}", "format": DATE_FMT}] + fmts(z), "text_styles": [note("B3", 10), head(f"B5:{last}5"), {"range": f"B{F0}:B{z}", "align": "center"}] + styles(z) + [bold(f"{last}{F0}:{last}{z}", 10, None, "center")]}


def tm_tab(data):
    def calc(r, k):
        return [cell(f"S{r}", f"={find(key(f'C{r}'), cw('S'))}", "0"), cell(f"T{r}", f"={find(key(f'D{r}'), jb('X'))}", "0"), cell(f"U{r}", f"=IF(OR(S{r}=0,T{r}=0),0,{pos(f'E{r}')})", "0"), cell(f"V{r}", f"=IF(U{r}=0,0,{mcode(f'B{r}')})", "0"), cell(f"G{r}", f'=IF(U{r}=0,"",ROUND(U{r}*INDEX({cw("D")},S{r}),2))', MONEY),
                cell(f"H{r}", f'=IF(AND({key(f"C{r}")}="",{key(f"D{r}")}="",N(E{r})=0),"",IF(S{r}=0,"Check the crew",IF(T{r}=0,"Check the job",IF(U{r}=0,"Add the hours",IF(V{r}=0,"Add a date","Good")))))')]
    return log_tab(TM_T, "TIME", "One row per person, per job. A row a day or a row a week both work.", ["Date", "Who", "Job", "Hours", "What they did", "Labor cost", "Check"], "time", NT, {"B": 15, "C": 22, "D": 26, "E": 10, "F": 32, "G": 14, "H": 18, "I": 2.5}, calc,
                   lambda z: [{"range": f"C{F0}:C{z}", "type": "list_range", "source": f"{SET}!$B${W0}:$B${WZ}", "strict": False}], lambda l, z: [bad_input(f"E{F0}:E{z}"), eq(f"H{F0}:H{z}", "Good", GOOD), cf(f"H{F0}:H{z}", f'$H{F0}<>""', WARN)], lambda z: [], lambda z: [bold(f"C{F0}:D{z}", 10), {"range": f"E{F0}:E{z}", "align": "center"}, {"range": f"G{F0}:G{z}", "align": "center"}], ORG, data, 2, "D")


def co_tab(data):
    def calc(r, k):
        kk = key(f"D{r}")
        return [cell(f"S{r}", f"={find(key(f'C{r}'), jb('X'))}", "0"), cell(f"T{r}", f'=IF({kk}="",3,IFERROR(MATCH({esc(kk)},{{"materials","subs"}},0),3))', "0"), cell(f"U{r}", f"=IF(S{r}=0,0,N(G{r}))", "0"), cell(f"V{r}", f"=IF(U{r}=0,0,{mcode(f'B{r}')})", "0"), cell(f"H{r}", f'=IF(S{r}=0,"",ROUND(INDEX({jb("O")},S{r})-INDEX({jb("P")},S{r}),2))', MN),
                cell(f"I{r}", f'=IF(AND({key(f"C{r}")}="",N(G{r})=0),"",IF(S{r}=0,"Check the job",IF(U{r}=0,"Add the amount",IF(V{r}=0,"Add a date","Good"))))')]
    return log_tab(CO_T, "COSTS", "Everything you buy or hire for a job. Your crew's hours go on Time, not here.", ["Date", "Job", "Type", "From", "What", "Amount", "Left in the job's budget", "Check"], "costs", NC, {"B": 15, "C": 26, "D": 14, "E": 21, "F": 27, "G": 14, "H": 23, "I": 18, "J": 2.5}, calc,
                   lambda z: [{"range": f"D{F0}:D{z}", "type": "list", "values": KINDS, "strict": False}], lambda l, z: [cf(f"H{F0}:H{z}", f"N($H{F0})<0", WARN), eq(f"I{F0}:I{z}", "Good", GOOD), cf(f"I{F0}:I{z}", f'$I{F0}<>""', WARN)], lambda z: [{"range": f"G{F0}:G{z}", "format": M2N}], lambda z: [bold(f"C{F0}:C{z}", 10), {"range": f"D{F0}:D{z}", "align": "center"}, bold(f"G{F0}:G{z}", 10, None, "center"), {"range": f"H{F0}:H{z}", "align": "center"}], STL, data, 2, "C")


def ch_tab(data):
    def calc(r, k):
        return [cell(f"S{r}", f"={find(key(f'C{r}'), jb('X'))}", "0"), cell(f"T{r}", f"=IF({tick(f'G{r}')},S{r},0)", "0"), cell(f"H{r}", f'=IF(OR(S{r}=0,N(E{r})=0),"",ROUND(E{r}-N(F{r}),2))', M2N), cell(f"I{r}", f'=IF(AND({key(f"C{r}")}="",{key(f"D{r}")}="",N(E{r})=0),"",IF(S{r}=0,"Check the job",IF(N(E{r})=0,"Add the price",IF(T{r}>0,"Approved","Waiting for a yes"))))'), cell(f"U{r}", f'=IF(I{r}="Waiting for a yes",{k + 1},"")', "0")]
    return log_tab(CH_T, "CHANGE ORDERS", "Extra work the client asked for. Tick it when they say yes, and the job's price and budget go up.", ["Date", "Job", "What changed", "Added price", "Added cost", "Approved", "Added profit", "Status"], "chg", NH, {"B": 15, "C": 26, "D": 34, "E": 14, "F": 14, "G": 12, "H": 15, "I": 20, "J": 2.5}, calc,
                   lambda z: [{"range": f"G{F0}:G{z}", "type": "list", "values": [TICK], "strict": False}], lambda l, z: [cf(f"H{F0}:H{z}", f"N($H{F0})<0", WARN), eq(f"I{F0}:I{z}", "Approved", GOOD), eq(f"I{F0}:I{z}", "Waiting for a yes", AMB), cf(f"I{F0}:I{z}", f'$I{F0}<>""', WARN)], lambda z: [{"range": f"E{F0}:F{z}", "format": M2N}], lambda z: [bold(f"C{F0}:C{z}", 10), {"range": f"E{F0}:F{z}", "align": "center"}, bold(f"G{F0}:G{z}", 12, ORG, "center"), {"range": f"H{F0}:H{z}", "align": "center"}], ORG, data, 2, "C")


def iv_tab(data):
    TD = V["TODAY"]
    def calc(r, k):
        n = f"(H{r}-{TD})"
        return [cell(f"S{r}", f"=IF(N(F{r})<=0,0,{find(key(f'C{r}'), jb('X'))})", "0"), cell(f"H{r}", f'=IF({okd(f"B{r}")},INT(B{r})+{V["DUE"]},"")', DATE_FMT), cell(f"T{r}", f"=IF(OR(S{r}=0,{okd(f'G{r}')}),0,F{r})", "0"), cell(f"U{r}", f'=IF(T{r}>0,IF(H{r}="",99999,H{r})*1000+{k + 1},"")', "0"), cell(f"V{r}", f"=IF(S{r}=0,0,{mcode(f'G{r}')})", "0"), cell(f"W{r}", f"=IF(S{r}=0,0,{mcode(f'B{r}')})", "0"),
                cell(f"I{r}", f'=IF(AND({key(f"C{r}")}="",N(F{r})=0),"",IF(N(F{r})<=0,"Add the amount",IF(S{r}=0,"Check the job",IF(T{r}=0,"Paid",IF(H{r}="","Add a date",IF({n}<0,"Late by "&(-{n})&IF({n}=-1," day"," days"),IF({n}=0,"Due today","Due in "&{n}&IF({n}=1," day"," days"))))))))')]
    return log_tab(IV_T, "INVOICES", "Type the date they paid in Paid on. Leave it blank until the money is in.", ["Date sent", "Job", "Invoice", "What for", "Amount", "Paid on", "Due", "Status"], "inv", NI, {"B": 15, "C": 26, "D": 12, "E": 25, "F": 15, "G": 15, "H": 15, "I": 19, "J": 2.5}, calc,
                   lambda z: [], lambda l, z: [bad_date(f"G{F0}:G{z}"), bad_input(f"F{F0}:F{z}"), eq(f"I{F0}:I{z}", "Paid", GOOD), cf(f"I{F0}:I{z}", f'LEFT($I{F0},3)="Due"', AMB), cf(f"I{F0}:I{z}", f'$I{F0}<>""', WARN)], lambda z: [{"range": f"F{F0}:F{z}", "format": MONEY}, {"range": f"G{F0}:G{z}", "format": DATE_FMT}], lambda z: [bold(f"C{F0}:C{z}", 10), {"range": f"D{F0}:D{z}", "align": "center"}, bold(f"F{F0}:F{z}", 10, None, "center"), {"range": f"G{F0}:H{z}", "align": "center"}], STL, data, 2, "C")


def mo_tab(data):
    Y = V["YR"]
    f = [cell("B3", f'="Everything here is for "&{Y}&". Change the year on Setup."')]
    put(f, 5, "BCDEFGHIJKL", ["Month", "Hours", "Labor", "Materials", "Subs", "Other", "All job costs", "Billed", "Money in", "In minus out", "Jobs finished"])
    for m in range(1, 13):
        r = 5 + m
        c = f"{Y}*100+{m}"
        f += [cell(f"B{r}", MON[m - 1]), cell(f"C{r}", f"=ROUND(SUMIFS({tm('U')},{tm('V')},{c}),1)", "#,##0.0"), cell(f"D{r}", f"=ROUND(SUMIFS({tm('G')},{tm('V')},{c}),2)", MN)] + [cell(f"{a}{r}", f"=ROUND(SUMIFS({co('U')},{co('V')},{c},{co('T')},{i + 1}),2)", MN) for i, a in enumerate("EFG")]
        f += [cell(f"H{r}", f"=ROUND(SUM(D{r}:G{r}),2)", MN), cell(f"I{r}", f"=ROUND(SUMIFS({iv('F')},{iv('W')},{c}),2)", MN), cell(f"J{r}", f"=ROUND(SUMIFS({iv('F')},{iv('V')},{c}),2)", MN), cell(f"K{r}", f"=ROUND(J{r}-H{r},2)", MN), cell(f"L{r}", f"=COUNTIF({jb('AF')},{c})", "0"), cell(f"U{r}", f"=J{r}", MN), cell(f"V{r}", f"=H{r}", MN)]
    f += [cell("U5", "Money in"), cell("V5", "Job costs"), cell("B18", "Year")] + [cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", "#,##0.0" if c == "C" else "0" if c == "L" else MN) for c in "CDEFGHIJKL"]
    put(f, 21, "BCDEFG", ["Finished jobs, all years", "Client", None, "Price", "Profit", "Profit %"])
    for k in range(10):
        r = 22 + k
        i = lambda c: f"INDEX({jb(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({jb('AE')})<{k + 1},0,MATCH(LARGE({jb('AE')},{k + 1}),{jb('AE')},0))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("C")}&"")'), cell(f"E{r}", f'=IF($S{r}=0,"",{i("N")})', MN), cell(f"F{r}", f'=IF($S{r}=0,"",{i("S")})', MN), cell(f"G{r}", f'=IF($S{r}=0,"",{i("T")})', "0%;-0%")]
    put(f, 21, "IJK", ["Where jobs stand", "How many", "Worth"])
    for k, n in enumerate(STAT):
        r = 22 + k
        f += [cell(f"I{r}", n), cell(f"J{r}", f"=COUNTIF({jb('Y')},{k + 1})", "0"), cell(f"K{r}", f"=ROUND(SUMIFS({jb('N')},{jb('Y')},{k + 1}),2)", MN)]
    f += [cell("I28", "Jobs you win"), cell("J28", '=IF(SUM(J23:J26)=0,"-",ROUND(SUM(J23:J25)/SUM(J23:J26),3))', "0%")]
    return {"name": MO_T, "columns": [], "hide_gridlines": True, "tab_color": STL, "grid_rows": 53, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 26, "C": 13, "D": 13, "E": 13, "F": 13, "G": 13, "H": 15, "I": 20, "J": 14, "K": 15, "L": 15, "M": 2.5, "S": 3, "T": 3, "U": 3, "V": 3}, "hidden_columns": ["S", "T", "U", "V"], "section_bars": [title("B2:L2", "MONTH BY MONTH"), sub("B20:G20", "JOBS THAT PAID BEST", "left", AMB_L), sub("I20:K20", "ALL YOUR JOBS", "left", ORG_L), sub("B33:G33", "MONEY IN AND JOB COSTS"), sub("I33:L33", "CREW HOURS", "left", AMB_L)], "formulas": f,
            "conditional_formats": [cf("K6:K18", "N($K6)<0", WARN), cf("F22:G31", "N(F22)<0", WARN)], "fills": [{"range": "B5:L5", "color": STL}, {"range": "B6:L17", "color": CALC}, {"range": "B18:L18", "color": AMB}, {"range": "B21:G21", "color": ORG}, {"range": "B22:G31", "color": CALC}, {"range": "I21:K21", "color": ORG}, {"range": "I22:K26", "color": CALC}, {"range": "I28:J28", "color": AMB_L}], "borders": [{"range": "B5:L18", "color": BORDER}, {"range": "B21:G31", "color": BORDER, "inner_vertical": False}, {"range": "I21:K26", "color": BORDER}, {"range": "I28:J28", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:L5"), head("B21"), bold("C21", 9, WHITE, "left"), head("E21:G21"), head("I21:K21"), bold("B6:B18", 10), {"range": "C6:L17", "align": "center"}, bold("C18:L18", 10, None, "center"), bold("B22:B31", 10), {"range": "E22:G31", "align": "center"}, bold("I22:I28", 10), {"range": "J22:K26", "align": "center"}, bold("J28", 11, None, "center")],
            "charts": [{"type": "bar", "anchor": "B34", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 16, "height": 7.6, "colors": [STL, ORG]}, {"type": "bar", "anchor": "I34", "data": f"{MO_T}!C5:C17", "categories": f"{MO_T}!B6:B17", "width": 11.8, "height": 7.6, "colors": [AMB], "legend": False}]}


def dash_tab(data):
    op = lambda c: f"ROUND(SUMIFS({jb(c)},{jb('Y')},2)+SUMIFS({jb(c)},{jb('Y')},3),2)"
    ks = [kpi("B5", "MONEY IN THIS YEAR", f"={MO}!J18", MN, STL), kpi("D5", "JOB COSTS THIS YEAR", f"={MO}!H18", MN, ORG), kpi("F5", "CLIENTS OWE YOU", f"=ROUND(SUM({iv('T')}),2)", MN, AMB), kpi("H5", "LATE INVOICES", "=R5", "0", STL),
          kpi("B9", "OPEN JOBS", f"=COUNT({jb('AD')})", "0", ORG), kpi("D9", "WORTH", "=" + op("N"), MN, AMB), kpi("F9", "LIKELY PROFIT ON THEM", "=" + op("S"), MN, STL), kpi("H9", "JOBS YOU WIN", f"={MO}!J28", "0%", ORG)]
    pl = lambda x, a, b: f'{x}&IF({x}=1," {a}"," {b}")'
    n = lambda *s: "+".join(f'COUNTIF({jb("U")},"{x}")' for x in s)
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&", ")&TEXT({V["TODAY"]},"mmmm d, yyyy")'), cell("R4", f"={n('Losing money', 'Over budget')}", "0"), cell("R5", f'=COUNTIF({iv("I")},"Late*")', "0"), cell("R6", f"={n('Watch it', 'Running late')}", "0"), cell("R7", f'=COUNTIF({jb("Y")},">0")', "0"), cell("R8", f"={n('Check the status', 'Add a price', 'Add a budget')}", "0"), cell("R9", f"=COUNT({ch('U')})", "0"),
         cell("B13", f'=IF(R7=0,"Add your first job on Jobs.",IF(R8>0,{pl("R8", "job needs", "jobs need")}&" a fix. See the red cells on Jobs.",IF(R4>0,{pl("R4", "job is", "jobs are")}&" heading over budget. See the list below.",IF(R5>0,{pl("R5", "invoice is", "invoices are")}&" late. Time to call.",IF(R6>0,{pl("R6", "job needs", "jobs need")}&" a closer look.",IF(R9>0,{pl("R9", "change order is", "change orders are")}&" waiting for a yes.","Every job is on track. Nice work!"))))))')]
    put(f, 16, "BCDE", ["Open job", "Budget used", "Likely profit", "How it's going"])
    put(f, 16, "GHI", ["Invoice for", "Amount", "Status"])
    put(f, 28, "BCDE", ["Job", "What changed", None, "Added price"])
    put(f, 28, "GHI", ["Finished job", "Profit", "Profit %"])
    for k in range(9):
        r = 17 + k
        i, j = (lambda c: f"INDEX({jb(c)},$S{r})"), (lambda c: f"INDEX({iv(c)},$T{r})")
        f += [cell(f"S{r}", f"=IF(COUNT({jb('AD')})<{k + 1},0,MOD(SMALL({jb('AD')},{k + 1}),1000))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("B")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("Q")})', "0%"), cell(f"D{r}", f'=IF($S{r}=0,"",{i("S")})', MN), cell(f"E{r}", f'=IF($S{r}=0,"",{i("U")})'), cell(f"U{r}", f'=IF($S{r}=0,"",{i("P")})', MN), cell(f"V{r}", f'=IF($S{r}=0,"",{i("O")})', MN),
              cell(f"T{r}", f"=IF(COUNT({iv('U')})<{k + 1},0,MOD(SMALL({iv('U')},{k + 1}),1000))", "0"), cell(f"G{r}", f'=IF($T{r}=0,"",{j("C")})'), cell(f"H{r}", f'=IF($T{r}=0,"",{j("F")})', MONEY), cell(f"I{r}", f'=IF($T{r}=0,"",{j("I")})')]
    f += [cell("U16", "Spent"), cell("V16", "Budget")]
    for k in range(7):
        r = 29 + k
        i = lambda c: f"INDEX({ch(c)},$S{r})"
        f += [cell(f"S{r}", f"=IF(COUNT({ch('U')})<{k + 1},0,SMALL({ch('U')},{k + 1}))", "0"), cell(f"B{r}", f'=IF($S{r}=0,"",{i("C")})'), cell(f"C{r}", f'=IF($S{r}=0,"",{i("D")}&"")'), cell(f"E{r}", f'=IF($S{r}=0,"",{i("E")})', MN)]
        f += [cell(f"{a}{r}", f"={MO}!{b}{22 + k}", fm) for a, b, fm in (("G", "B", None), ("H", "F", MN), ("I", "G", "0%;-0%"))]
    f = [{a: b for a, b in x.items() if b is not None} for x in f]
    y, e, s = 37, "E17:E25", "I17:I25"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": STL, "grid_rows": y + 18, "grid_cols": 22, "column_widths": {"A": 2.5, "B": 26, "C": 17, "D": 17, "E": 20, "F": 14, "G": 27, "H": 15, "I": 18, "J": 2.5, "R": 5, "S": 5, "T": 5, "U": 5, "V": 5}, "hidden_columns": ["R", "S", "T", "U", "V"],
            "section_bars": [title("B2:I2", "MY JOBS"), sub("B15:E15", "OPEN JOBS, DUE FIRST"), sub("G15:I15", "WHO OWES YOU", "left", AMB_L), sub("B27:E27", "CHANGES WAITING FOR A YES", "left", AMB_L), sub("G27:I27", "JOBS THAT PAID BEST", "left", ORG_L), sub(f"B{y}:E{y}", "MONEY IN AND JOB COSTS", "left", ORG_L), sub(f"G{y}:I{y}", "OPEN JOBS, SPENT AND BUDGET")], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "OR($R$7=0,$R$8+$R$4+$R$5>0)", WARN), cf("B13:I13", "$R$6+$R$9>0", AMB), cf("B13:I13", '$B$13<>""', GOOD), eq(e, "On track", GOOD), eq(e, "Ready to start", AMB_L), eq(e, "Watch it", AMB), cf(e, '$E17<>""', WARN), cf("D17:D25", "N($D17)<0", WARN), cf(s, 'LEFT($I17,3)="Due"', AMB), cf(s, '$I17<>""', WARN), cf("H29:I35", "N(H29)<0", WARN)],
            "fills": [{"range": "B16:E16", "color": STL}, {"range": "G16:I16", "color": ORG}, {"range": "B17:E25", "color": CALC}, {"range": "G17:I25", "color": CALC}, {"range": "B28:E28", "color": ORG}, {"range": "G28:I28", "color": STL}, {"range": "B29:E35", "color": CALC}, {"range": "G29:I35", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B28:E35", "color": BORDER, "inner_vertical": False}] + [{"range": x, "color": BORDER} for x in ("B16:E25", "G16:I25", "G28:I35")],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:E16"), head("G16:I16"), head("B28"), bold("C28", 9, WHITE, "left"), head("E28"), head("G28:I28"), bold("B17:B25", 10), {"range": "C17:D25", "align": "center"}, bold(e, 10, None, "center"), bold("G17:G25", 10), {"range": "H17:H25", "align": "center"}, bold(s, 10, None, "center"), bold("B29:B35", 10), {"range": "E29:E35", "align": "center"}, bold("G29:G35", 10), {"range": "H29:I35", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{MO_T}!U5:V17", "plot_hidden": True, "categories": f"{MO_T}!B6:B17", "width": 15.3, "height": 7.6, "colors": [STL, ORG]}, {"type": "bar", "anchor": f"G{y + 1}", "data": f"{DASH_T}!U16:V22", "plot_hidden": True, "categories": f"{DASH_T}!B17:B22", "width": 11.7, "height": 7.6, "colors": [ORG, AMB]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, es_tab, jb_tab, tm_tab, co_tab, ch_tab, iv_tab, mo_tab)]
    return {"filename": "Contractor Job Costing", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": ORG, "section_colors": [STL, AMB_L, ORG_L], "chart_palette": [STL, AMB, ORG]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
