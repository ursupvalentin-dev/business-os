"""Sheetsmith spec generator: Workout Tracker (10 tabs)."""
import copy, datetime as dt, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

CHAR, VIO, LIME, GREY, VIO_L, LIME_L, WHITE = "20242C", "5B3FD6", "C9E265", "ECEEF2", "E9E5FB", "F1F8D8", "FFFFFF"
C.configure(INK="20242C", DARK=(CHAR, VIO), MAIN=CHAR, SUBC=GREY, BORDER="DADDE4", CALC="F8F8FB")
from common import cell, bold, note, bad_input, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, PL_T, EX_T, LG_T, CD_T, PR_T, BO_T, YV_T = ("Start Here", "Dashboard", "Setup", "Plan", "Exercises", "Workout Log", "Cardio", "Progress", "Body", "Year View")
SET, PL, EX, LG, CD, PR, BO, YV = (f"'{t}'" for t in (SET_T, PL_T, EX_T, LG_T, CD_T, PR_T, BO_T, YV_T))
NAMES = ["TD", "NAME", "UNIT", "MON", "DAYS", "CARD", "GOALW", "STEP", "MSETS", "WS", "YR", "DIST", "TODAY", "TKEY"]
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(NAMES)}
F0, NP, NX, NL, NC, NB, NM, NW, NA, NK = 6, 48, 40, 500, 200, 60, 10, 6, 8, 26
PZ, XZ, LZ, CZ, BZ = (F0 + n - 1 for n in (NP, NX, NL, NC, NB))
W0, K0, M0 = 17, 27, 36           # Setup: weekday rows, workout names, muscle groups
PM, PW = 23, 37                   # Progress: first muscle row, first week row
BIG, TICK = "9000000000", "✓"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
pl = lambda c: f"{PL}!${c}${F0}:${c}${PZ}"
ex = lambda c: f"{EX}!${c}${F0}:${c}${XZ}"
lg = lambda c: f"{LG}!${c}${F0}:${c}${LZ}"
cd = lambda c: f"{CD}!${c}${F0}:${c}${CZ}"
bo = lambda c: f"{BO}!${c}${F0}:${c}${BZ}"
WKS, MUS, EXS = f"{SET}!$B${K0}:$B${K0 + NW - 1}", f"{SET}!$B${M0}:$B${M0 + NM - 1}", f"{EX}!$B${F0}:$B${XZ}"


def default_data():
    exs = [("Bench press", "Chest", 3, 8, None), ("Incline dumbbell press", "Chest", 3, 10, None), ("Overhead press", "Shoulders", 3, 8, 2.5), ("Lateral raise", "Shoulders", 3, 12, 2.5), ("Triceps pushdown", "Triceps", 3, 12, None), ("Lat pulldown", "Back", 3, 10, None), ("Seated row", "Back", 3, 10, None), ("Face pull", "Shoulders", 3, 15, None), ("Dumbbell curl", "Biceps", 3, 12, 2.5),
           ("Squat", "Quads", 3, 8, None), ("Leg press", "Quads", 3, 10, 10), ("Romanian deadlift", "Hamstrings", 3, 8, None), ("Leg curl", "Hamstrings", 3, 12, None), ("Hip thrust", "Glutes", 3, 10, 10), ("Calf raise", "Calves", 3, 15, None), ("Push-up", "Chest", 3, 15, None), ("Hanging knee raise", "Core", 3, 12, None), ("Deadlift", "Back", 3, 5, None)]
    A = ["Bench press", "Lat pulldown", "Overhead press", "Seated row", "Triceps pushdown"]
    B = ["Squat", "Romanian deadlift", "Leg press", "Calf raise", "Hanging knee raise"]
    CC = ["Incline dumbbell press", "Push-up", "Lateral raise", "Face pull", "Dumbbell curl"]
    D = ["Deadlift", "Hip thrust", "Leg curl", "Calf raise", "Hanging knee raise"]
    w0 = {"Bench press": 95, "Lat pulldown": 80, "Overhead press": 55, "Seated row": 80, "Triceps pushdown": 35, "Squat": 115, "Romanian deadlift": 95, "Leg press": 180, "Calf raise": 90, "Hanging knee raise": None, "Incline dumbbell press": 30, "Push-up": None, "Lateral raise": 10, "Face pull": 30, "Dumbbell curl": 17.5, "Deadlift": 135, "Hip thrust": 115, "Leg curl": 50}
    info = {e[0]: e for e in exs}
    cur = {n: [w, info[n][3] - 2 if w else 8] for n, w in w0.items()}
    log, d0 = [], dt.date(2027, 3, 29)
    for w in range(12):
        for off, exl in ((0, A), (1, B), (3, CC), (4, D)):
            d = d0 + dt.timedelta(7 * w + off)
            if d > dt.date(2027, 6, 15) or (w in (3, 8) and off == 4) or (w == 5 and off in (1, 3)):
                continue
            for j, n in enumerate(exl):
                if d == dt.date(2027, 6, 15) and j > 1:
                    continue
                c = cur[n]
                log.append(((d.year, d.month, d.day), n, c[0], 3, c[1], None))
                t, st = info[n][3], info[n][4] or 5
                if (w + j + off) % 2:
                    if c[0] is None:
                        c[1] += (w + j) % 2
                    elif c[1] >= t:
                        c[0], c[1] = c[0] + st, t - 2
                    else:
                        c[1] += 1
    log[0] = log[0][:5] + ("First day back!",)
    log[-6] = log[-6][:5] + ("Felt strong",)
    car = []
    for w in range(12):
        for off, a, m, x, ef in ((2, "Run", 24 + w // 2, 2.1 + .1 * w, 3), (5, "Bike" if w % 3 else "Walk", 40 if w % 3 else 50, 9.5 + .2 * w if w % 3 else 2.8, 2), (6, "Yoga", 30, None, 1)):
            d = d0 + dt.timedelta(7 * w + off)
            if d <= dt.date(2027, 6, 15) and not (off == 6 and w % 3) and not (off == 5 and w % 2) and not (w == 5 and off == 2):
                car.append(((d.year, d.month, d.day), a, m, round(x, 1) if x else None, ef, None))
    body = []
    for i in range(12):
        d = d0 + dt.timedelta(7 * i)
        big = i % 4 == 0 or i == 11
        body.append(((d.year, d.month, d.day), round(172 - .7 * i + (.6 if i % 3 == 1 else 0), 1), round(.27 - .0018 * i, 3) if big else None, round(34 - .14 * i, 1) if big else None, round(38 - .02 * i, 1) if big else None, round(40 - .1 * i, 1) if big else None, round(12.5 + .04 * i, 1) if big else None, round(23 - .03 * i, 1) if big else None))
    return {"name": "Jordan", "today": (2027, 6, 15), "unit": "lb", "mon": "Monday", "days": 5, "card": 60, "goalw": 160, "step": 5, "msets": 6, "week": ["Upper A", "Lower A", None, "Upper B", "Lower B", None, None], "works": ["Upper A", "Lower A", "Upper B", "Lower B", None, None],
            "mus": ["Chest", "Back", "Shoulders", "Biceps", "Triceps", "Quads", "Hamstrings", "Glutes", "Calves", "Core"], "plan": [(w, n, "2 min" if n in ("Bench press", "Squat", "Deadlift", "Romanian deadlift", "Overhead press") else "1 min", None) for w, l in (("Upper A", A), ("Lower A", B), ("Upper B", CC), ("Lower B", D)) for n in l] + [(None,) * 4] * (NP - 20),
            "ex": exs + [(None,) * 5] * (NX - len(exs)), "log": log + [(None,) * 6] * (NL - len(log)), "car": car + [(None,) * 6] * (NC - len(car)), "acts": ["Run", "Walk", "Bike", "Swim", "Row", "Yoga", None, None], "pick": "Bench press", "body": body + [(None,) * 8] * (NB - 12), "year": None}


DATA = default_data()


def start_tab(data):
    steps = ["1. Setup: pick pounds or kilos, your goals, and which workout you do each day.", "2. Exercises: list your exercises, with the sets and reps you aim for.", "3. Plan: put your exercises into workouts, like Upper A or Leg Day.", "4. Workout Log: after each exercise, add the weight, sets and reps.", "5. Cardio and Body: log runs, walks and rides, and your measurements if you like.", "6. Dashboard: open it at the gym. It shows today's workout and the weight to try next.", "7. Progress and Year View: watch your lifts grow and your year fill with color."]
    tips = [("Try next", "Reach your rep goal and the sheet adds a little weight. Until then it asks for one more rep."), ("Your weight", "Log the heaviest set you did for all your sets, or use one row for each weight."), ("No weights?", "Leave Weight blank for push-ups and other bodyweight moves. Reps count as your record."), ("Est. max", "An estimate of the most you could lift once. It's a guide, so don't test it alone."), ("On your phone", "The free Google Sheets app works well between sets."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup."), ("Health", "This sheet isn't medical advice. Check with your doctor before a new program, and stop if something hurts.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these fill in for you."), (GOOD, "Green: done, or goal reached."), (VIO_L, "Violet: a new best, or lifting days on Year View."), (LIME, "Lime: cardio days on Year View."), (WARN, "Red: something to check, like a missing number.")]
    return C.start_tab(START, "WORKOUT TRACKER", "Know what to lift today, and see yourself get stronger.", steps, tips, colors, "Thank you for your purchase! Show up, log it, get stronger.", CHAR, VIO, VIO_L, VIO)


def set_tab(data):
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."), ("Weight in", "unit", None, "lb or kg. With lb, distance is in miles. With kg, it's in kilometers."), ("My week starts on", "mon", None, "Monday or Sunday."), ("Training days a week", "days", "0", "Lifting and cardio days both count. Blank = 3."),
            ("Cardio minutes a week", "card", "0", "Blank = no cardio goal."), ("Goal weight", "goalw", None, "Leave blank if you don't want one."), ("Add this much weight", "step", None, "When you reach your rep goal. Blank = 5 lb or 2.5 kg."), ("Sets a week for each muscle", "msets", "0", "Blank = 10.")]
    f, fm, at = [], [], {}
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for k, (lab, kk, fmt, n) in enumerate(rows):
        r = 5 + k
        put(f, r, "BCD", [lab, data[kk], n])
        at[kk] = f"C{r}"
        if fmt:
            fm.append({"range": f"C{r}", "format": fmt})
    put(f, W0 - 1, "BCD", ["My week", "Workout", "Leave a day blank to rest"])
    for k in range(7):
        put(f, W0 + k, "BC", [DAYS[k], data["week"][k]])
    put(f, K0 - 1, "BCD", ["My workouts", "Exercises", "Up to 6 names. Fill them with exercises on Plan"])
    for k in range(NW):
        r = K0 + k
        put(f, r, "B", [data["works"][k]])
        f.append(cell(f"C{r}", f'=IF({key(f"B{r}")}="","",SUMPRODUCT(({pl("T")}={key(f"B{r}")})*({pl("U")}<>"")))', "0"))
    put(f, M0 - 1, "BCD", ["Muscle groups", "Exercises", "Change them any way you like"])
    for k in range(NM):
        r = M0 + k
        put(f, r, "B", [data["mus"][k]])
        f.append(cell(f"C{r}", f'=IF({key(f"B{r}")}="","",SUMPRODUCT(({ex("T")}<>"")*({ex("S")}={key(f"B{r}")})))', "0"))
    vals = dict(TD=f"=IF({okd(at['today'])},INT({at['today']}),TODAY())", NAME=f'=TRIM({at["name"]}&"")', UNIT=f'=IF(LEFT({key(at["unit"])},1)="k","kg","lb")', MON=f'=IF(LEFT({key(at["mon"])},1)="s",0,1)', DAYS=f"=IF(N({at['days']})>=1,MIN(7,INT({at['days']})),3)", CARD=f"=MAX(0,N({at['card']}))", GOALW=f"=MAX(0,N({at['goalw']}))", STEP=f'=IF(N({at["step"]})>0,{at["step"]},IF(R6="kg",2.5,5))', MSETS=f"=IF(N({at['msets']})>0,{at['msets']},10)",
                WS="=R4-IF(R7=1,WEEKDAY(R4,2),WEEKDAY(R4))+1", YR="=YEAR(R4)", DIST='=IF(R6="kg","km","mi")', TODAY=f'=TRIM(INDEX(C{W0}:C{W0 + 6},WEEKDAY(R4,2))&"")', TKEY="=LOWER(R16)")
    f += [cell(f"R{4 + i}", vals[n], DATE_FMT if n in ("TD", "WS") else None) for i, n in enumerate(NAMES)]
    blocks = [(W0, 7, CHAR), (K0, NW, VIO), (M0, NM, CHAR)]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": CHAR, "grid_rows": M0 + NM + 1, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 32, "C": 20, "D": 62, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP")], "formulas": f,
            "conditional_formats": [bad_date(at["today"])] + [bad_input(at[k]) for k in ("days", "card", "goalw", "step", "msets")] + [cf(f"B{W0}:C{W0 + 6}", f"ROW()-{W0 - 1}=WEEKDAY($R$4,2)", LIME_L)],
            "validations": [{"range": at["unit"], "type": "list", "values": ["lb", "kg"], "strict": False}, {"range": at["mon"], "type": "list", "values": ["Monday", "Sunday"], "strict": False}, {"range": f"C{W0}:C{W0 + 6}", "type": "list_range", "source": WKS, "strict": False}],
            "fills": [{"range": "B4:D4", "color": GREY}, {"range": f"C{K0}:C{K0 + NW - 1}", "color": CALC}, {"range": f"C{M0}:C{M0 + NM - 1}", "color": CALC}] + [{"range": f"B{r - 1}:D{r - 1}", "color": c} for r, n, c in blocks], "borders": [{"range": "B4:D13", "color": BORDER}] + [{"range": f"B{r - 1}:C{r + n - 1}", "color": BORDER} for r, n, c in blocks], "number_formats": fm,
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B13", 10), bold("C5:C13", 11, VIO, "center"), note("D5:D13", 9)] + [x for r, n, c in blocks for x in (head(f"B{r - 1}:C{r - 1}"), bold(f"D{r - 1}", 9, WHITE, "left"), bold(f"B{r}:B{r + n - 1}", 10), {"range": f"C{r}:C{r + n - 1}", "align": "center"})]}


def pl_tab(data):
    f = [cell("B3", "One row for each exercise. Sets, reps and the weight to try come from Exercises and your log.")]
    put(f, 5, "BCDEFGHIJK", ["Workout", "Exercise", "Rest", "Note", "Muscle", "Sets", "Reps", "Last time", "Try next", "Done today"])
    for k in range(NP):
        r = F0 + k
        put(f, r, "BCDE", data["plan"][k])
        g = lambda c: f'IF(V{r}=0,"",INDEX({ex(c)},V{r}))'
        f += [cell(f"T{r}", f"={key(f'B{r}')}"), cell(f"U{r}", f"={key(f'C{r}')}"), cell(f"V{r}", f'=IF(U{r}="",0,IFERROR(MATCH({esc(f"U{r}")},{ex("T")},0),0))'), cell(f"W{r}", f'=IF(AND(T{r}<>"",U{r}<>"",T{r}={V["TKEY"]}),{k + 1},"")'), cell(f"F{r}", f'=IF(U{r}="","",IF(V{r}=0,"Not in Exercises",INDEX({ex("C")},V{r})&""))'), cell(f"G{r}", "=" + g("Y")), cell(f"H{r}", "=" + g("Z")), cell(f"I{r}", "=" + g("H")), cell(f"J{r}", "=" + g("L")),
              cell(f"K{r}", f'=IF(U{r}="","",IF(COUNTIFS({lg("T")},{esc(f"U{r}")},{lg("S")},{V["TD"]})>0,"{TICK}",""))')]
    hid = list("TUVW")
    return {"name": PL_T, "columns": [], "hide_gridlines": True, "tab_color": VIO, "grid_rows": PZ + 1, "grid_cols": 23, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 16, "C": 28, "D": 11, "E": 26, "F": 17, "G": 8, "H": 8, "I": 16, "J": 16, "K": 12, "L": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:K2", "MY PLAN")], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:K{PZ}", f'$W{F0}<>""', LIME_L), eq(f"F{F0}:F{PZ}", "Not in Exercises", WARN)], "fills": [{"range": "B5:K5", "color": CHAR}, {"range": f"F{F0}:K{PZ}", "color": CALC}], "borders": [{"range": f"B5:K{PZ}", "color": BORDER}],
            "validations": [{"range": f"B{F0}:B{PZ}", "type": "list_range", "source": WKS, "strict": False}, {"range": f"C{F0}:C{PZ}", "type": "list_range", "source": EXS, "strict": False}],
            "text_styles": [note("B3", 10), head("B5:K5"), bold(f"B{F0}:B{PZ}", 10, VIO, "center"), bold(f"C{F0}:C{PZ}", 10), {"range": f"D{F0}:D{PZ}", "align": "center"}, {"range": f"F{F0}:I{PZ}", "align": "center"}, bold(f"J{F0}:J{PZ}", 10, VIO, "center"), bold(f"K{F0}:K{PZ}", 12, None, "center")]}


def ex_tab(data):
    f = [cell("B3", "Type the first five columns. Your bests and the weight to try next fill in from Workout Log.")]
    put(f, 5, "BCDEFGHIJKL", ["Exercise", "Muscle", "Sets", "Reps to reach", "Add weight", "Last done", "Last time", "Best", '="Est. max ("&' + V["UNIT"] + '&")"', "Days done", "Try next"])
    at = lambda c, i: f"INDEX({lg(c)},{i})"
    for k in range(NX):
        r = F0 + k
        put(f, r, "BCDEF", data["ex"][k])
        m = f"({lg('S')}>0)*({lg('T')}=$T{r})"
        st = f"IF(N(F{r})>0,F{r},{V['STEP']})"
        sh = lambda i: f'IF(N({at("D", i)})>0,{at("D", i)}&" x "&{at("F", i)},{at("F", i)}&" reps")'
        f += [cell(f"T{r}", f"={key(f'B{r}')}"), cell(f"S{r}", f"={key(f'C{r}')}"), cell(f"Y{r}", f"=IF(N(D{r})>0,D{r},3)"), cell(f"Z{r}", f"=IF(N(E{r})>0,E{r},10)"),
              cell(f"U{r}", f'=IF(T{r}="",0,MOD(SUMPRODUCT(MAX({m}*{lg("V")})),1000))'), cell(f"V{r}", f'=IF(T{r}="",0,SUMPRODUCT(MAX({m}*{lg("U")})))'), cell(f"W{r}", f'=IF(V{r}=0,0,{NL + 1}-SUMPRODUCT(MAX({m}*({lg("U")}=V{r})*({NL + 1 + F0 - 1}-ROW({lg("U")})))))'),
              cell(f"G{r}", f'=IF(U{r}=0,"",{at("S", f"U{r}")})', DATE_FMT), cell(f"H{r}", f'=IF(U{r}=0,"",{sh(f"U{r}")})'), cell(f"I{r}", f'=IF(W{r}=0,"",{sh(f"W{r}")})'), cell(f"J{r}", f'=IF(V{r}<1,"",V{r})'), cell(f"K{r}", f'=IF(T{r}="","",SUMPRODUCT({m}*{lg("X")}))', "0"),
              cell(f"L{r}", f'=IF(T{r}="","",IF(U{r}=0,"Start light",IF(N({at("D", f"U{r}")})>0,IF({at("F", f"U{r}")}>=Z{r},ROUND({at("D", f"U{r}")}+{st},2)&" x "&Z{r},{at("D", f"U{r}")}&" x "&({at("F", f"U{r}")}+1)),({at("F", f"U{r}")}+1)&" reps")))')]
    hid = list("STUVWYZ")
    dup = f'AND($T{F0}<>"",SUMPRODUCT(($T${F0}:$T${XZ}=$T{F0})*1)>1)'
    return {"name": EX_T, "columns": [], "hide_gridlines": True, "tab_color": LIME, "grid_rows": XZ + 1, "grid_cols": 26, "freeze": f"C{F0}", "column_widths": dict({"A": 2.5, "B": 28, "C": 15, "D": 8, "E": 11, "F": 11, "G": 15, "H": 15, "I": 15, "J": 13, "K": 10, "L": 16, "M": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:L2", "EXERCISES AND PERSONAL BESTS")], "formulas": f,
            "conditional_formats": [cf(f"B{F0}:B{XZ}", dup, WARN), bad_input(f"D{F0}:F{XZ}")], "fills": [{"range": "B5:F5", "color": CHAR}, {"range": "G5:L5", "color": VIO}, {"range": f"G{F0}:L{XZ}", "color": CALC}], "borders": [{"range": f"B5:L{XZ}", "color": BORDER}], "row_heights": {"5": 32},
            "validations": [{"range": f"C{F0}:C{XZ}", "type": "list_range", "source": MUS, "strict": False}],
            "text_styles": [note("B3", 10), head("B5:L5"), bold(f"B{F0}:B{XZ}", 10), {"range": f"C{F0}:H{XZ}", "align": "center"}, bold(f"I{F0}:I{XZ}", 10, None, "center"), {"range": f"J{F0}:K{XZ}", "align": "center"}, bold(f"L{F0}:L{XZ}", 10, VIO, "center")]}


def lg_tab(data):
    f = [cell("B3", "One row for each exercise. Leave Weight blank for bodyweight moves.")]
    put(f, 5, "BCDEFGHIJ", ["Date", "Exercise", '="Weight ("&' + V["UNIT"] + '&")"', "Sets", "Reps each set", "Note", "Total lifted", "Est. max", "Record"])
    for k in range(NL):
        r = F0 + k
        put(f, r, "BCDEFG", data["log"][k])
        f += [cell(f"T{r}", f"={key(f'C{r}')}"), cell(f"S{r}", f'=IF(AND({okd(f"B{r}")},T{r}<>"",N(E{r})>0,N(F{r})>0),INT(B{r}),0)'), cell(f"U{r}", f"=IF(S{r}=0,0,IF(N(D{r})>0,ROUND(D{r}*IF(F{r}>1,1+F{r}/30,1),1),F{r}/1000))"), cell(f"V{r}", f"=IF(S{r}=0,0,S{r}*1000+{k + 1})"),
              cell(f"W{r}", f"=IF(S{r}=0,0,{'1' if k == 0 else f'IF(COUNTIF(S${F0}:S{r - 1},S{r})=0,1,0)'})"), cell(f"X{r}", f"=IF(S{r}=0,0,{'1' if k == 0 else f'IF(SUMPRODUCT((S${F0}:S{r - 1}=S{r})*(T${F0}:T{r - 1}=T{r}))=0,1,0)'})"), cell(f"Y{r}", f'=IF(T{r}="",0,IFERROR(MATCH({esc(f"T{r}")},{ex("T")},0),0))'), cell(f"Z{r}", f"=IF(S{r}=0,0,SUMPRODUCT(MAX((T${F0}:T${LZ}=T{r})*(V${F0}:V${LZ}>0)*(V${F0}:V${LZ}<V{r})*U${F0}:U${LZ})))"),
              cell(f"AA{r}", f'=IF(AND(Z{r}>0,U{r}>Z{r}),V{r},"")'), cell(f"AB{r}", f'=IF(OR(S{r}=0,Y{r}=0),"",INDEX({ex("S")},Y{r}))'), cell(f"AC{r}", f"=IF(S{r}=0,0,E{r})"),
              cell(f"H{r}", f'=IF(OR(S{r}=0,N(D{r})<=0),"",ROUND(D{r}*E{r}*F{r},1))', "#,##0"), cell(f"I{r}", f'=IF(OR(S{r}=0,N(D{r})<=0),"",U{r})'), cell(f"J{r}", f'=IF(AA{r}="","","New best")')]
    hid = list("STUVWXYZ") + ["AA", "AB", "AC"]
    return {"name": LG_T, "columns": [], "hide_gridlines": True, "tab_color": VIO, "grid_rows": LZ + 1, "grid_cols": 29, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 28, "D": 13, "E": 9, "F": 11, "G": 32, "H": 13, "I": 11, "J": 13, "K": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:J2", "WORKOUT LOG")], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{LZ}"), cf(f"C{F0}:C{LZ}", f'AND($T{F0}<>"",$Y{F0}=0)', WARN), bad_input(f"D{F0}:F{LZ}"), cf(f"B{F0}:F{LZ}", f'AND($T{F0}<>"",$S{F0}=0,B{F0}="",COLUMN()<>4)', WARN), eq(f"J{F0}:J{LZ}", "New best", VIO_L)], "fills": [{"range": "B5:J5", "color": CHAR}, {"range": f"H{F0}:J{LZ}", "color": CALC}], "borders": [{"range": f"B5:J{LZ}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{LZ}", "type": "list_range", "source": EXS, "strict": False}], "number_formats": [{"range": f"B{F0}:B{LZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:J5"), {"range": f"B{F0}:B{LZ}", "align": "center"}, bold(f"C{F0}:C{LZ}", 10), bold(f"D{F0}:D{LZ}", 10, VIO, "center"), {"range": f"E{F0}:F{LZ}", "align": "center"}, {"range": f"H{F0}:I{LZ}", "align": "center"}, bold(f"J{F0}:J{LZ}", 10, VIO, "center")]}


pace = lambda x: f'INT({x}/60)&":"&TEXT(MOD({x},60),"00")'


def cd_tab(data):
    f = [cell("B3", "Runs, walks, rides, classes: anything that gets you moving.")]
    put(f, 5, "BCDEFGH", ["Date", "Activity", "Minutes", '="Distance ("&' + V["DIST"] + '&")"', "Effort 1-5", "Note", '="Pace (min per "&' + V["DIST"] + '&")"'])
    for k in range(NC):
        r = F0 + k
        put(f, r, "BCDEFG", data["car"][k])
        f += [cell(f"T{r}", f"={key(f'C{r}')}"), cell(f"S{r}", f"=IF(AND({okd(f'B{r}')},N(D{r})>0),INT(B{r}),0)"), cell(f"U{r}", f"=IF(S{r}=0,0,IF({'0' if k == 0 else f'COUNTIF(S${F0}:S{r - 1},S{r})'}+COUNTIF({lg('S')},S{r})=0,1,0))"), cell(f"V{r}", f"=IF(OR(S{r}=0,N(E{r})<=0),0,ROUND(D{r}/E{r}*60,0))"), cell(f"H{r}", f'=IF(V{r}=0,"",{pace(f"V{r}")})')]
    put(f, 5, "JKLMNO", ["Activity", "Times", "Minutes", "Distance", "Longest", "Best pace"])
    yr = f"(S${F0}:S${CZ}>=DATE({V['YR']},1,1))*(S${F0}:S${CZ}<=DATE({V['YR']},12,31))"
    for k in range(NA):
        r = F0 + k
        put(f, r, "J", [data["acts"][k]])
        m = f"{yr}*(T${F0}:T${CZ}={key(f'J{r}')})"
        w = lambda x: f'=IF({key(f"J{r}")}="","",{x})'
        f += [cell(f"K{r}", w(f"SUMPRODUCT({m})"), "0"), cell(f"L{r}", w(f"SUMPRODUCT({m},D${F0}:D${CZ})"), "#,##0"), cell(f"M{r}", w(f"ROUND(SUMPRODUCT({m},E${F0}:E${CZ}),1)"), "#,##0.0"), cell(f"N{r}", w(f'SUMPRODUCT(MAX({m}*(V${F0}:V${CZ}>0)*W${F0}:W${CZ}))'), "0.0"), cell(f"X{r}", f"={BIG}-SUMPRODUCT(MAX({m}*(V${F0}:V${CZ}>0)*({BIG}-V${F0}:V${CZ})))"), cell(f"O{r}", f'=IF(OR({key(f"J{r}")}="",X{r}={BIG}),"",{pace(f"X{r}")})')]
    f += [cell(f"W{F0 + k}", f"=IF(V{F0 + k}=0,0,E{F0 + k})") for k in range(NC)]
    z = F0 + NA
    f += [cell(f"J{z}", "All cardio"), cell(f"K{z}", f"=SUMPRODUCT({yr})", "0"), cell(f"L{z}", f"=SUMPRODUCT({yr},D{F0}:D{CZ})", "#,##0"), cell(f"M{z}", f"=ROUND(SUMPRODUCT({yr},E{F0}:E{CZ}),1)", "#,##0.0")]
    hid = list("STUVWX")
    return {"name": CD_T, "columns": [], "hide_gridlines": True, "tab_color": LIME, "grid_rows": CZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 18, "D": 10, "E": 13, "F": 10, "G": 28, "H": 15, "I": 3, "J": 18, "K": 9, "L": 10, "M": 11, "N": 10, "O": 11, "P": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:H2", "CARDIO"), sub("J2:O2", "THIS YEAR", "center", LIME)], "formulas": f, "row_heights": {"5": 32},
            "conditional_formats": [bad_date(f"B{F0}:B{CZ}"), bad_input(f"D{F0}:F{CZ}"), cf(f"D{F0}:D{CZ}", f'AND($C{F0}<>"",$D{F0}="")', WARN)], "fills": [{"range": "B5:H5", "color": CHAR}, {"range": f"H{F0}:H{CZ}", "color": CALC}, {"range": "J5:O5", "color": VIO}, {"range": f"K{F0}:O{z - 1}", "color": CALC}, {"range": f"J{z}:O{z}", "color": LIME_L}], "borders": [{"range": f"B5:H{CZ}", "color": BORDER}, {"range": f"J5:O{z}", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{CZ}", "type": "list_range", "source": f"{CD}!$J${F0}:$J${z - 1}", "strict": False}, {"range": f"F{F0}:F{CZ}", "type": "list", "values": list("12345"), "strict": False}], "number_formats": [{"range": f"B{F0}:B{CZ}", "format": DATE_FMT}],
            "text_styles": [note("B3", 10), head("B5:H5"), head("J5:O5"), {"range": f"B{F0}:B{CZ}", "align": "center"}, bold(f"C{F0}:C{CZ}", 10), {"range": f"D{F0}:F{CZ}", "align": "center"}, bold(f"H{F0}:H{CZ}", 10, VIO, "center"), bold(f"J{F0}:J{z}", 10), {"range": f"K{F0}:O{z}", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"J{z + 2}", "data": f"{CD_T}!L5:L{z - 1}", "categories": f"{CD_T}!J{F0}:J{z - 1}", "width": 13, "height": 7.5, "colors": [VIO], "legend": False}]}


def nth(mask, keyr, k):
    return f"SUMPRODUCT(SMALL({BIG}-{mask}*({BIG}-{keyr}),{k}))"


def pr_tab(data):
    f = [cell("B4", "Pick an exercise"), cell("E4", "Best"), cell("G4", "Try next")]
    put(f, 4, "C", [data["pick"]])
    f += [cell("S4", f"={key('C4')}"), cell("T4", f'=IF(S4="",0,IFERROR(MATCH({esc("S4")},{ex("T")},0),0))'), cell("U4", f'=IF(S4="",0,SUMPRODUCT(({lg("T")}=S4)*({lg("S")}>0)))'), cell("F4", f'=IF(T4=0,"-",IF(INDEX({ex("I")},T4)="","-",INDEX({ex("I")},T4)))'), cell("H4", f'=IF(T4=0,"-",INDEX({ex("L")},T4))')]
    put(f, 6, "BCDEFGH", ["Date", "Weight", "Sets", "Reps", "Total lifted", "Est. max", "Record"])
    m = f"({lg('T')}=$S$4)*({lg('S')}>0)"
    for k in range(12):
        r = 7 + k
        kk = f"MOD({nth(m, lg('V'), f'MAX(0,$U$4-12)+{k + 1}')},1000)"
        f.append(cell(f"S{r}", f"=IF($U$4<{k + 1},0,{kk})"))
        for c, s, fm in (("B", "S", DATE_FMT), ("C", "D", None), ("D", "E", "0"), ("E", "F", None), ("F", "H", "#,##0"), ("G", "I", None), ("H", "J", None)):
            v = f"INDEX({lg(s)},$S{r})"
            f.append(cell(f"{c}{r}", f'=IF($S{r}=0,"",{v})' if s != "D" else f'=IF($S{r}=0,"",IF(N({v})>0,{v},"Body"))', fm))
        f += [cell(f"T{r}", f"=IF($U$4=0,0,INDEX(S$7:S$18,MAX(1,MIN(12,$U$4)-12+{k + 1})))"), cell(f"U{r}", f'=IF(T{r}=0,"",TEXT(INDEX({lg("S")},T{r}),"mmm d"))'), cell(f"V{r}", f'=IF(T{r}=0,0,IF(N(INDEX({lg("D")},T{r}))>0,INDEX({lg("U")},T{r}),INDEX({lg("F")},T{r})))')]
    f.append(cell("V6", "Est. max"))
    put(f, PM - 1, "BCDEFGH", ["Muscle", "Sets this week", "4-week average", "Goal", "Progress", None, "Status"])
    ws = V["WS"]
    for k in range(NM):
        r = PM + k
        s = lambda a, b: f'SUMIFS({lg("AC")},{lg("AB")},{esc(f"S{r}")},{lg("S")},">="&{a},{lg("S")},"<="&{b})'
        f += [cell(f"S{r}", f"={key(f'{SET}!B{M0 + k}')}"), cell(f"B{r}", f'=TRIM({SET}!B{M0 + k}&"")'), cell(f"C{r}", f'=IF(S{r}="","",{s(ws, ws + "+6")})', "0"), cell(f"D{r}", f'=IF(S{r}="","",{s(ws + "-28", ws + "-1")}/4)', "0.0"), cell(f"E{r}", f'=IF(S{r}="","",{V["MSETS"]})', "0"), cell(f"F{r}", f'=IF(S{r}="","",{bar10(f"C{r}/E{r}")})'), cell(f"H{r}", f'=IF(S{r}="","",IF(C{r}>=E{r},"Goal reached",ROUND(E{r}-C{r},1)&" to go"))')]
    put(f, PW - 1, "BCDEFGH", ["Week of", "Training days", "Sets", "Total lifted", "Cardio minutes", "New bests", "Goal"])
    for k in range(NK):
        r = PW + k
        b = lambda c: f'{c},">="&$B{r},{c},"<="&$B{r}+6'
        f += [cell(f"B{r}", f"={ws}-{7 * (NK - 1 - k)}", DATE_FMT), cell(f"C{r}", f"=SUMIFS({lg('W')},{b(lg('S'))})+SUMIFS({cd('U')},{b(cd('S'))})", "0"), cell(f"D{r}", f"=SUMIFS({lg('AC')},{b(lg('S'))})", "0"), cell(f"E{r}", f"=SUMIFS({lg('H')},{b(lg('S'))})", "#,##0"), cell(f"F{r}", f"=SUMIFS({cd('D')},{b(cd('S'))})", "#,##0"), cell(f"G{r}", f'=COUNTIFS({lg("J")},"New best",{b(lg("S"))})', "0"),
              cell(f"H{r}", f'=IF(C{r}>={V["DAYS"]},"{TICK}","")'), cell(f"S{r}", f"=IF(C{r}>={V['DAYS']},{'1' if k == 0 else f'S{r - 1}+1'},0)"), cell(f"T{r}", f'=TEXT(B{r},"mmm d")')]
    z = PW + NK - 1
    hid = list("STUV")
    return {"name": PR_T, "columns": [], "hide_gridlines": True, "tab_color": VIO, "grid_rows": z + 2, "grid_cols": 24, "column_widths": dict({"A": 2.5, "B": 20, "C": 24, "D": 15, "E": 13, "F": 17, "G": 12, "H": 15, "I": 3, "J": 16, "K": 16, "L": 16, "M": 16, "N": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:M2", "PROGRESS"), sub(f"B{PM - 2}:H{PM - 2}", "MUSCLE BALANCE", "left", LIME_L), sub(f"B{PW - 2}:H{PW - 2}", "WEEK BY WEEK", "left", VIO_L), sub("J5:M5", "MY LAST 12 TIMES", "left", VIO_L), sub(f"J{PM - 2}:M{PM - 2}", "SETS THIS WEEK", "left", LIME_L), sub(f"J{PW - 2}:M{PW - 2}", "TRAINING DAYS, LAST 12 WEEKS", "left", VIO_L)], "formulas": f,
            "conditional_formats": [cf("C4", "AND($C$4<>\"\",$T$4=0)", WARN), eq("H7:H18", "New best", VIO_L), eq(f"H{PM}:H{PM + NM - 1}", "Goal reached", GOOD), eq(f"H{PW}:H{z}", TICK, GOOD), cf(f"B{z}:G{z}", "TRUE", LIME_L)],
            "fills": [{"range": "B6:H6", "color": VIO}, {"range": "B7:H18", "color": CALC}, {"range": f"B{PM - 1}:H{PM - 1}", "color": CHAR}, {"range": f"B{PM}:H{PM + NM - 1}", "color": CALC}, {"range": f"B{PW - 1}:H{PW - 1}", "color": VIO}, {"range": f"B{PW}:H{z}", "color": CALC}, {"range": "F4", "color": VIO_L}, {"range": "H4", "color": LIME_L}],
            "borders": [{"range": x, "color": BORDER} for x in ("C4", "F4", "H4", "B6:H18", f"B{PW - 1}:H{z}")] + [{"range": f"B{PM - 1}:H{PM + NM - 1}", "color": BORDER, "inner_vertical": False}], "validations": [{"range": "C4", "type": "list_range", "source": EXS, "strict": False}],
            "text_styles": [bold("B4", 10), bold("C4", 12, VIO, "center"), bold("E4", 10, None, "right"), bold("F4", 11, None, "center"), bold("G4", 10, None, "right"), bold("H4", 11, None, "center"), head("B6:H6"), {"range": "B7:G18", "align": "center"}, bold("H7:H18", 10, VIO, "center"), head(f"B{PM - 1}:H{PM - 1}"), bold(f"B{PM}:B{PM + NM - 1}", 10), {"range": f"C{PM}:E{PM + NM - 1}", "align": "center"}, bold(f"F{PM}:F{PM + NM - 1}", 10, VIO), bold(f"H{PM}:H{PM + NM - 1}", 10, None, "center"), head(f"B{PW - 1}:H{PW - 1}"), {"range": f"B{PW}:G{z}", "align": "center"}, bold(f"H{PW}:H{z}", 12, None, "center")],
            "charts": [{"type": "line", "anchor": "J6", "data": f"{PR_T}!V6:V18", "categories": f"{PR_T}!U7:U18", "width": 12, "height": 7, "colors": [VIO], "legend": False, "plot_hidden": True}, {"type": "barh", "anchor": f"J{PM - 1}", "data": f"{PR_T}!C{PM - 1}:C{PM + NM - 1}", "categories": f"{PR_T}!B{PM}:B{PM + NM - 1}", "width": 12, "height": 6.4, "colors": [LIME], "legend": False}, {"type": "bar", "anchor": f"J{PW - 1}", "data": f"{DASH_T}!T16:T28", "categories": f"{DASH_T}!U17:U28", "width": 12, "height": 7.5, "colors": [VIO], "legend": False, "plot_hidden": True}]}


BM = ["Weight", "Body fat", "Waist", "Chest", "Hips", "Arms", "Thighs"]


def bo_tab(data):
    f = [cell("B3", "Fill in only what you want to track. Once a week is plenty.")]
    put(f, 5, "BCDEFGHI", ["Date"] + ['="Weight ("&' + V["UNIT"] + '&")"'] + BM[1:])
    for k in range(NB):
        r = F0 + k
        put(f, r, "BCDEFGHI", data["body"][k])
        f += [cell(f"S{r}", f"=IF({okd(f'B{r}')},INT(B{r})*1000+{k + 1},0)")]
    put(f, 5, "KLMN", ["Measure", "Start", "Now", "Change"])
    K = f"$S${F0}:$S${BZ}"
    for k, n in enumerate(BM):
        r, c = F0 + k, "CDEFGHI"[k]
        g = f"${c}${F0}:${c}${BZ}"
        m = f"ISNUMBER({g})*({g}>0)*({K}>0)"
        fm = "0.0%" if k == 1 else "0.0"
        f += [cell(f"K{r}", n), cell(f"T{r}", f"=SUMPRODUCT(MAX({m}*({BIG}-{K})))"), cell(f"U{r}", f"=SUMPRODUCT(MAX({m}*{K}))"), cell(f"L{r}", f'=IF(U{r}=0,"",INDEX({g},MOD({BIG}-T{r},1000)))', fm), cell(f"M{r}", f'=IF(U{r}=0,"",INDEX({g},MOD(U{r},1000)))', fm), cell(f"N{r}", f'=IF(U{r}=0,"",ROUND(M{r}-L{r},4))', "+0.0%;-0.0%;0.0%" if k == 1 else "+0.0;-0.0;0.0")]
    z = F0 + 8
    f += [cell(f"K{z}", "Goal weight"), cell(f"M{z}", f'=IF({V["GOALW"]}=0,"",{V["GOALW"]})', "0.0"), cell(f"U{z}", f'=IF(OR({V["GOALW"]}=0,U{F0}=0),"",IF(L{F0}={V["GOALW"]},1,MIN(1,MAX(0,(L{F0}-M{F0})/(L{F0}-{V["GOALW"]})))))'), cell(f"K{z + 1}", "Progress"), cell(f"L{z + 1}", f'=IF(U{z}="","",{bar10(f"U{z}")}&"  "&TEXT(U{z},"0%"))')]
    n = f"$U${z + 3}"
    mk = f"ISNUMBER($C${F0}:$C${BZ})*($C${F0}:$C${BZ}>0)*({K}>0)"
    f += [cell(f"U{z + 3}", f"=SUMPRODUCT({mk})"), cell("W5", "Weight")]
    for k in range(12):
        r = F0 + k
        f += [cell(f"X{r}", f"=IF({n}=0,0,MOD({nth(mk, K, f'MAX(1,{n}-12+{k + 1})')},1000))"), cell(f"V{r}", f'=IF(X{r}=0,"",TEXT(INDEX($B${F0}:$B${BZ},X{r}),"mmm d"))'), cell(f"W{r}", f"=IF(X{r}=0,0,INDEX($C${F0}:$C${BZ},X{r}))")]
    hid = list("STUVWX")
    return {"name": BO_T, "columns": [], "hide_gridlines": True, "tab_color": LIME, "grid_rows": BZ + 1, "grid_cols": 24, "freeze": f"A{F0}", "column_widths": dict({"A": 2.5, "B": 15, "C": 13, "D": 11, "E": 10, "F": 10, "G": 10, "H": 10, "I": 10, "J": 3, "K": 17, "L": 13, "M": 13, "N": 13, "O": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid, "section_bars": [title("B2:I2", "BODY"), sub("K2:N2", "MY CHANGE", "center", LIME), sub(f"K{z + 3}:N{z + 3}", "WEIGHT, LAST 12 ENTRIES", "left", VIO_L)], "formulas": f,
            "conditional_formats": [bad_date(f"B{F0}:B{BZ}"), bad_input(f"C{F0}:I{BZ}"), cf(f"B{F0}:B{BZ}", f'AND($B{F0}="",COUNT($C{F0}:$I{F0})>0)', WARN)], "fills": [{"range": "B5:I5", "color": CHAR}, {"range": "K5:N5", "color": VIO}, {"range": f"K{F0}:N{F0 + 6}", "color": CALC}, {"range": f"K{z}:N{z + 1}", "color": LIME_L}], "borders": [{"range": f"B5:I{BZ}", "color": BORDER}, {"range": f"K5:N{F0 + 6}", "color": BORDER}, {"range": f"K{z}:N{z + 1}", "color": BORDER, "inner_vertical": False}],
            "number_formats": [{"range": f"B{F0}:B{BZ}", "format": DATE_FMT}, {"range": f"C{F0}:C{BZ}", "format": "0.0"}, {"range": f"D{F0}:D{BZ}", "format": "0.0%"}, {"range": f"E{F0}:I{BZ}", "format": "0.0"}],
            "text_styles": [note("B3", 10), head("B5:I5"), head("K5:N5"), {"range": f"B{F0}:I{BZ}", "align": "center"}, bold(f"C{F0}:C{BZ}", 10, VIO, "center"), bold(f"K{F0}:K{z + 1}", 10), {"range": f"L{F0}:M{F0 + 6}", "align": "center"}, bold(f"N{F0}:N{F0 + 6}", 10, None, "center"), bold(f"M{z}", 11, None, "center"), bold(f"L{z + 1}", 10, VIO)],
            "charts": [{"type": "line", "anchor": f"K{z + 4}", "data": f"{BO_T}!W5:W17", "categories": f"{BO_T}!V{F0}:V17", "width": 10.6, "height": 7, "colors": [VIO], "legend": False, "plot_hidden": True}]}


def yv_tab(data):
    f = [cell("B3", "Year to show"), cell("F3", "Blank = this year. L = lifting, C = cardio, B = both."), cell("AN3", f"=IF(AND(N(C3)>=1901,N(C3)<=2200),INT(C3),{V['YR']})"), cell("B5", "=AN3&\"\""), cell("AN4", f"={V['TD']}")]
    put(f, 3, "C", [data["year"]])
    dc = [col(3 + i) for i in range(31)]
    f += [cell(f"{c}5", i + 1) for i, c in enumerate(dc)]
    T = ["AH", "AI", "AJ", "AK", "AL"]
    for c, t in zip(T, ["Days", "Sets", "Total lifted", "Cardio minutes", "New bests"]):
        f.append(cell(f"{c}5", t))
    for m in range(12):
        r = 6 + m
        f += [cell(f"B{r}", MON[m]), cell(f"AN{r}", f"=DATE($AN$3,{m + 1},1)", DATE_FMT), cell(f"AO{r}", f"=EDATE(AN{r},1)-1", DATE_FMT)]
        for i, c in enumerate(dc):
            d = f"$AN{r}+{i}"
            f.append(cell(f"{c}{r}", f'=IF({d}>$AO{r},"",IF(COUNTIF({lg("S")},{d})>0,IF(COUNTIF({cd("S")},{d})>0,"B","L"),IF(COUNTIF({cd("S")},{d})>0,"C","")))'))
        b = lambda c: f'{c},">="&$AN{r},{c},"<="&$AO{r}'
        f += [cell(f"AH{r}", f'=COUNTIF(C{r}:AG{r},"L")+COUNTIF(C{r}:AG{r},"C")+COUNTIF(C{r}:AG{r},"B")', "0"), cell(f"AI{r}", f"=SUMIFS({lg('AC')},{b(lg('S'))})", "0"), cell(f"AJ{r}", f"=SUMIFS({lg('H')},{b(lg('S'))})", "#,##0"), cell(f"AK{r}", f"=SUMIFS({cd('D')},{b(cd('S'))})", "#,##0"), cell(f"AL{r}", f'=COUNTIFS({lg("J")},"New best",{b(lg("S"))})', "0")]
    f.append(cell("B18", "Year"))
    f += [cell(f"{c}18", f"=SUM({c}6:{c}17)", "#,##0") for c in T]
    g = "C6:AG17"
    return {"name": YV_T, "columns": [], "hide_gridlines": True, "tab_color": CHAR, "grid_rows": 40, "grid_cols": 41, "column_widths": dict({"A": 2.5, "B": 14, "AH": 8, "AI": 8, "AJ": 13, "AK": 11, "AL": 10, "AM": 2.5, "AN": 3, "AO": 3}, **{c: 4.2 for c in dc}), "hidden_columns": ["AN", "AO"], "section_bars": [title("B2:AL2", "YEAR VIEW"), sub("B20:R20", "TRAINING DAYS EACH MONTH", "left", VIO_L), sub("T20:AL20", "TOTAL LIFTED EACH MONTH", "left", LIME_L)], "formulas": f, "row_heights": dict({"5": 32}, **{str(r): 24 for r in range(6, 19)}),
            "conditional_formats": [cf("C3", 'AND($C$3<>"",OR(N($C$3)<1901,N($C$3)>2200))', WARN), cf(g, 'C6="L"', "B9ABF3"), cf(g, 'C6="C"', LIME), cf(g, 'C6="B"', "8F79E8"), cf(g, "$AN6+C$5-1>$AO6", "D5D8DF"), cf(g, "$AN6+C$5-1=$AN$4", "FBD9A5")],
            "fills": [{"range": "B5:AG5", "color": CHAR}, {"range": "AH5:AL5", "color": VIO}, {"range": "B6:B17", "color": GREY}, {"range": g, "color": CALC}, {"range": "AH6:AL17", "color": CALC}, {"range": "B18:AL18", "color": LIME_L}], "borders": [{"range": "C3", "color": BORDER}, {"range": "B5:AL17", "color": WHITE}, {"range": "AH5:AL18", "color": BORDER}],
            "text_styles": [bold("B3", 10), bold("C3", 8, VIO, "center"), note("F3", 9), head("B5:AL5", 8), bold("B6:B18", 10), {"range": g, "align": "center", "size": 8, "bold": True}, {"range": "AH6:AL17", "align": "center"}, bold("AH18:AL18", 10, None, "center")],
            "charts": [{"type": "bar", "anchor": "B21", "data": f"{YV_T}!AH5:AH17", "categories": f"{YV_T}!B6:B17", "width": 16, "height": 7.5, "colors": [VIO], "legend": False}, {"type": "bar", "anchor": "T21", "data": f"{YV_T}!AJ5:AJ17", "categories": f"{YV_T}!B6:B17", "width": 21, "height": 7.5, "colors": [LIME], "legend": False}]}


def dash_tab(data):
    z = PW + NK - 1
    wk = lambda c: f"{PR}!{c}{z}"
    f = [cell("B3", f'=IF({V["NAME"]}="","Hello! ","Hello, "&{V["NAME"]}&"! ")&TEXT({V["TD"]},"dddd, mmmm d, yyyy")'),
         cell("R4", f"=COUNT({pl('W')})"), cell("R5", f'=COUNTIF(F17:F24,"{TICK}")'), cell("R6", f"=IF({PR}!S{z}>0,{PR}!S{z},{PR}!S{z - 1})"), cell("R7", f"={V['DAYS']}-{wk('C')}")]
    ks = [kpi("B5", "TODAY", f'=IF({V["TODAY"]}="","Rest day",{V["TODAY"]})', None, VIO), kpi("D5", "TRAINING DAYS THIS WEEK", f'={wk("C")}&" of "&{V["DAYS"]}', None, CHAR), kpi("F5", "WEEKS IN A ROW", f'=IF(R6>={NK},"{NK}+",R6)', "0", LIME), kpi("H5", "NEW BESTS THIS MONTH", f'=COUNTIFS({lg("J")},"New best",{lg("S")},">="&DATE({V["YR"]},MONTH({V["TD"]}),1),{lg("S")},"<="&{V["TD"]})', "0", VIO, w=3),
          kpi("B9", "SETS THIS WEEK", f"={wk('D')}", "0", CHAR), kpi("D9", "TOTAL LIFTED THIS WEEK", f'=TEXT({wk("E")},"#,##0")&" "&{V["UNIT"]}', None, LIME), kpi("F9", "CARDIO THIS WEEK", f'={wk("F")}&IF({V["CARD"]}>0," of "&{V["CARD"]},"")&" min"', None, VIO), kpi("H9", "WEIGHT NOW", f'=IF({BO}!M{F0}="","-",{BO}!M{F0}&" "&{V["UNIT"]})', None, CHAR, w=3)]
    more = '(R7&IF(R7=1," more training day"," more training days")&" to reach your goal this week.")'
    f.append(cell("B13", f'=IF({V["TKEY"]}="",IF(R7>0,"Rest day. "&{more},"Rest day. You reached your goal this week!"),IF(R4=0,"Add exercises to "&{V["TODAY"]}&" on the Plan tab.",IF(R5=0,"Today is "&{V["TODAY"]}&": "&R4&IF(R4=1," exercise"," exercises")&". Let\'s go!",IF(R5<MIN(8,R4),R5&" of "&MIN(8,R4)&" exercises done. Keep going!","Workout done. Nice work!"))))'))
    put(f, 16, "BCDEF", ["Exercise", "Sets x reps", "Last time", "Try next", "Done"])
    for k in range(8):
        r = 17 + k
        i = lambda c: f"INDEX({pl(c)},$R{r})"
        f += [cell(f"R{r}", f"=IF($R$4<{k + 1},0,SMALL({pl('W')},{k + 1}))"), cell(f"B{r}", f'=IF($R{r}=0,"",{i("C")})'), cell(f"C{r}", f'=IF($R{r}=0,"",IF({i("G")}="","-",{i("G")}&" x "&{i("H")}))'), cell(f"D{r}", f'=IF($R{r}=0,"",{i("I")})'), cell(f"E{r}", f'=IF($R{r}=0,"",{i("J")})'), cell(f"F{r}", f'=IF($R{r}=0,"",{i("K")})')]
    put(f, 16, "HIJ", ["Date", "Exercise", "Lifted"])
    for k in range(8):
        r = 17 + k
        x = f"$S{r}"
        i = lambda c: f"INDEX({lg(c)},{x})"
        f += [cell(f"S{r}", f"=IF(COUNT({lg('AA')})<{k + 1},0,MOD(LARGE({lg('AA')},{k + 1}),1000))"), cell(f"H{r}", f'=IF({x}=0,"",{i("S")})', "mmm d"), cell(f"I{r}", f'=IF({x}=0,"",{i("C")})'), cell(f"J{r}", f'=IF({x}=0,"",IF(N({i("D")})>0,{i("D")}&" x "&{i("F")},{i("F")}&" reps"))')]
    f.append(cell("T16", "Training days"))
    for k in range(12):
        f += [cell(f"T{17 + k}", f"={PR}!C{z - 11 + k}", "0"), cell(f"U{17 + k}", f"={PR}!T{z - 11 + k}")]
    y = 26
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": VIO, "grid_rows": y + 19, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 28, "C": 13, "D": 16, "E": 16, "F": 14, "G": 14, "H": 13, "I": 28, "J": 15, "K": 2.5, "R": 5, "S": 5, "T": 5, "U": 5}, "hidden_columns": ["R", "S", "T", "U"],
            "section_bars": [title("B2:J2", "MY TRAINING"), sub("B15:F15", "TODAY'S WORKOUT", "left", LIME_L), sub("H15:J15", "LATEST NEW BESTS", "left", VIO_L), sub(f"B{y}:F{y}", "TRAINING DAYS, LAST 12 WEEKS", "left", VIO_L), sub(f"H{y}:J{y}", "SETS BY MUSCLE THIS WEEK", "left", LIME_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:J13", 'OR(LEFT($B$13,12)="Workout done",ISNUMBER(SEARCH("reached your goal",$B$13)))', GOOD), cf("B13:J13", 'LEFT($B$13,3)="Add"', WARN), cf("B13:J13", '$B$13<>""', VIO_L), cf("B17:F24", f'$F17="{TICK}"', GOOD)],
            "fills": [{"range": "B16:F16", "color": CHAR}, {"range": "H16:J16", "color": VIO}, {"range": "B17:F24", "color": CALC}, {"range": "H17:J24", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": "B16:F24", "color": BORDER}, {"range": "H16:J24", "color": BORDER}],
            "text_styles": [note("B3", 12), bold("B13", 12), head("B16:F16"), head("H16:J16"), bold("B17:B24", 11), {"range": "C17:D24", "align": "center"}, bold("E17:E24", 11, VIO, "center"), bold("F17:F24", 12, None, "center"), {"range": "H17:H24", "align": "center"}, bold("I17:I24", 10), bold("J17:J24", 10, VIO, "center")],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{DASH_T}!T16:T28", "categories": f"{DASH_T}!U17:U28", "width": 17, "height": 8, "colors": [VIO], "legend": False, "plot_hidden": True}, {"type": "barh", "anchor": f"H{y + 1}", "data": f"{PR_T}!C{PM - 1}:C{PM + NM - 1}", "categories": f"{PR_T}!B{PM}:B{PM + NM - 1}", "width": 10.5, "height": 8, "colors": [LIME], "legend": False}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, pl_tab, ex_tab, lg_tab, cd_tab, pr_tab, bo_tab, yv_tab)]
    return {"filename": "Workout Tracker", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": VIO, "section_colors": [CHAR, VIO_L, LIME_L], "chart_palette": [VIO, LIME, CHAR]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
