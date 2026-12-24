"""Sheetsmith spec generator: Savings Challenge Bundle (10 tabs, 7 challenges)."""
import copy, json, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

NAVY, CORAL, MINT, SUN, LILAC, SKY, ROSE, WHITE = "27346B", "D9573F", "2B8576", "F5C04A", "7A62B8", "2F7FB5", "C2528B", "FFFFFF"
NAVY_L, CORAL_L, MINT_L, SUN_L = "E4E8F6", "FCE5E0", "DDF1ED", "FDF1D3"
C.configure(INK="232B4A", DARK=(NAVY, CORAL, MINT, LILAC, SKY, ROSE), MAIN=NAVY, SUBC=NAVY_L, BORDER="D7DCEC", CALC="F7F8FC")
from common import cell, bold, note, bad_input, bad_date, date_of, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, okd, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T = "Start Here", "Dashboard", "Setup"
# tab, name, steps, days between, first, adds, unit, color, light tile
CH = [("52 Weeks", "52-Week Challenge", 52, 7, 1, 1, "Week", CORAL, "F9B9AD"), ("Paydays", "Payday Challenge", 26, 14, 3, 3, "Payday", MINT, "9AD6CB"), ("100 Envelopes", "100 Envelopes", 100, 0, 1, 1, "Envelope", LILAC, "C9BBEA"),
      ("365 Pennies", "Penny Challenge", 365, 1, .01, .01, "Day", SUN, "F8D27C"), ("30-Day Sprint", "30-Day Sprint", 30, 1, 1, 1, "Day", SKY, "A3CFEC"), ("Bingo", "Savings Bingo", 25, 0, 0, 0, "Square", ROSE, "F0B1D0"), ("My Own", None, 40, 0, 0, 0, "Square", NAVY, "AEB9E3")]
q = lambda t: f"'{t}'"
SET = q(SET_T)
TD, NAME, OWN, GOAL = (f"{SET}!$R${r}" for r in range(4, 8))
S0 = 11                                     # Setup: first challenge row
ORD = ["Small to big", "Big to small"]
SQ = [(0.1, "10%"), (0.25, "25%"), (0.5, "50%"), (0.75, "75%"), (1, "100%")]
M0_ = 22                                    # Setup: first milestone row


def default_data():
    r = random.Random(3)
    env = r.sample(range(1, 101), 34)
    bingo = [("Skip a coffee run", 5), ("Cook at home all week", 30), ("Sell something", 40), ("Cancel a subscription", 15), ("No online orders", 20), ("Pack lunch for 5 days", 25), ("Use a gift card", 10), ("Free weekend", 35), ("Save your change", 5), ("Library, not a bookstore", 15),
             ("Walk, don't drive", 5), ("Pantry dinner", 10), ("Free square", 0), ("Skip takeout", 20), ("Return an item", 25), ("Coupon savings", 10), ("DIY a gift", 20), ("Movie night in", 15), ("Lower a bill", 25), ("Sell old clothes", 30),
             ("No-spend day", 10), ("Carpool", 10), ("Refund or rebate", 20), ("Extra hour of work", 25), ("Save a $20 bill", 20)]
    return {"name": "Jamie", "today": (2027, 6, 15), "own": "Weekend Getaway", "goal": 600, "join": ["Yes"] * 7, "start": [(2027, 1, 1), (2027, 1, 8), None, (2027, 1, 1), (2027, 6, 1), None, None], "first": [1, 3, 1, .01, 1, None, None], "adds": [1, 3, 1, .01, 1, None, None],
            "order": ["Small to big", "Small to big", None, "Small to big", "Small to big", None, None], "what": ["Holiday gifts", "Emergency fund", "Emergency fund", "Fun money", "New tires", "Date nights", "Trip in August"],
            "rew": ["Favorite dessert", "Movie night", "Dinner out", "Spa day", "Celebrate big!"], "tick": [set(range(1, 26)), set(range(1, 13)), set(env), set(range(1, 161)), set(range(1, 16)), {1, 7, 9, 11, 13, 18, 19, 22, 25, 16}, set(range(1, 23))], "bingo": bingo, "notes": {1: "First one done", 12: "Halfway soon"}}


DATA = default_data()


def amt(k, i):
    """amount of step i of challenge k (0-4), as a formula part"""
    r = S0 + k
    s = lambda c: f"{SET}!${c}${r}"
    return f"ROUND({s('T')}+{s('U')}*IF({s('V')}=1,{s('W')}-{i},{i}-1),2)"


def start_tab(data):
    steps = ["1. Setup: join the challenges you want, set a start date and what the money is for. Choose No for the rest.", "2. Open a challenge tab and tick ✓ each time you save.", "3. Dashboard: see everything you've saved, your pace and what to save next.",
             "4. Bingo: write your own 25 squares, then go for a full line.", "5. My Own: name your goal and its amount on Setup. The sheet splits it into 40 squares."]
    tips = [("Start small", "One or two challenges at a time is plenty. You can join more later."), ("Money is tight?", "On Setup, lower the first amount and what it adds each time. The totals change with it."), ("Holiday trick", "Pick Big to small, so the biggest amounts are done before December."),
            ("Penny Challenge", "Pennies a day add up to $667.95 in a year. Many people move it to savings once a week."), ("Missed one?", "Leave it blank and keep going. Dashboard shows how much it takes to catch up."), ("Start fresh", "Clear the ticks, then clear Today on Setup and type a new start date.")]
    colors = [(WHITE, "White cells: type or tick here."), (CALC, "Tinted cells: these calculate for you."), (GOOD, "Green: complete, ahead or on plan."), (SUN_L, "Yellow: a little behind."), (WARN, "Red: something to check.")]
    return C.start_tab(START, "SAVINGS CHALLENGE BUNDLE", "Seven challenges, one dashboard. Pick your favorite and start today.", steps, tips, colors, "Thank you for your purchase! Every tick counts.", NAVY, CORAL, CORAL_L, NAVY)


def set_tab(data):
    f = []
    put(f, 4, "BCD", ["Setting", "Yours", "Note"])
    for r, a, v, n in ((5, "Your name", data["name"], "Shown on the Dashboard."), (6, "Today", data["today"], "Leave blank to use today. The example uses Jun 15, 2027."), (7, "My own challenge", data["own"], "Name it anything you like."), (8, "Its goal", data["goal"], "Split into 40 squares on My Own.")):
        put(f, r, "BCD", [a, v, n])
    put(f, 10, "BCDEFGHIJ", ["Challenge", "Join?", "Start date", "First amount", "Adds each time", "Order", "Saves in total", "Finishes", "What it's for"])
    f += [cell("R4", f"=IF({okd('C6')},INT(C6),TODAY())", DATE_FMT), cell("R5", '=TRIM(C5&"")'), cell("R6", '=IF(TRIM(C7&"")="","My Own Challenge",TRIM(C7&""))'), cell("R7", "=ROUND(MAX(0,N(C8)),2)")]
    dash, bad, inp = [], [], []
    for k, (tab, nm, n, days, a, st, _, _, _) in enumerate(CH):
        r = S0 + k
        f.append(cell(f"B{r}", nm or "=R6"))
        put(f, r, "CJ", [data["join"][k], data["what"][k]])
        f += [cell(f"Y{r}", f'=IF({key(f"C{r}")}="no",0,1)'), cell(f"W{r}", n)]
        if k > 4:
            f += [cell(f"{c}{r}", "-") for c in "DEFGI"] + [cell(f"H{r}", f"={q(tab)}!{HC(k)}6", MONEY), cell(f"Z{r}", 0), cell(f"AA{r}", 0)]
            dash.append(f"D{r}:G{r}")
            continue
        put(f, r, "EF", [data["first"][k], data["adds"][k]])
        f += [cell(f"T{r}", f"=IF(N(E{r})>0,ROUND(E{r},2),{a})"), cell(f"U{r}", f"=IF(ISNUMBER(F{r}),ROUND(MAX(0,F{r}),2),{st})"), cell(f"V{r}", f'=IF({key(f"G{r}")}="big to small",1,0)'), cell(f"H{r}", f"=ROUND(W{r}*T{r}+U{r}*W{r}*(W{r}-1)/2,2)", MONEY)]
        if not days:
            f += [cell(f"{c}{r}", t) for c, t in (("D", "Any time"), ("G", "Any order"), ("I", "-"))] + [cell(f"Z{r}", 0), cell(f"AA{r}", 0)]
            dash += [f"D{r}", f"G{r}"]
            continue
        put(f, r, "DG", [data["start"][k], data["order"][k]])
        f += [cell(f"S{r}", f"=IF({okd(f'D{r}')},INT(D{r}),$R$4)", DATE_FMT), cell(f"I{r}", f"=S{r}+{days}*(W{r}-1)", DATE_FMT), cell(f"Z{r}", f"=IF($R$4<S{r},0,MIN(W{r},INT(($R$4-S{r})/{days})+1))"),
              cell(f"AA{r}", f"=ROUND(IF(V{r}=1,Z{r}*(T{r}+U{r}*(W{r}-1))-U{r}*Z{r}*(Z{r}-1)/2,Z{r}*T{r}+U{r}*Z{r}*(Z{r}-1)/2),2)")]
        bad.append(bad_date(f"D{r}"))
        inp.append(f"G{r}")
    f.append(cell("B18", "Type a start date for each challenge you join. While it's blank, the dates start from today and move every day."))
    put(f, M0_ - 1, "BC", ["Milestone", "My reward"])
    for i, (_, t) in enumerate(SQ):
        put(f, M0_ + i, "BC", [f"{t} of everything saved", data["rew"][i]])
    z = S0 + 6
    hid = list("RSTUVWXYZ") + ["AA"]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": NAVY, "grid_rows": M0_ + 6, "grid_cols": 27, "column_widths": dict({"A": 2.5, "B": 27, "C": 24, "D": 16, "E": 14, "F": 15, "G": 15, "H": 15, "I": 15, "J": 26, "K": 2.5}, **{c: 4 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:J2", "SETUP"), sub(f"B{M0_ - 2}:J{M0_ - 2}", "MY REWARDS", "left", SUN_L)], "formulas": f, "conditional_formats": bad + [bad_date("C6"), bad_input("C8"), bad_input(f"E{S0}:F{S0 + 4}"), cf(f"B{S0}:J{z}", f"$Y{S0}=0", "E3E3E8")],
            "fills": [{"range": "B4:G4", "color": NAVY_L}, {"range": "B10:J10", "color": NAVY}, {"range": f"H{S0}:I{z}", "color": CALC}, {"range": f"B{M0_ - 1}:C{M0_ - 1}", "color": SUN_L}] + [{"range": x, "color": CALC} for x in dash], "borders": [{"range": "B4:G8", "color": BORDER, "inner_vertical": False}, {"range": f"B10:J{z}", "color": BORDER}, {"range": f"B{M0_ - 1}:C{M0_ + 4}", "color": BORDER}],
            "validations": [{"range": f"C{S0}:C{z}", "type": "list", "values": ["Yes", "No"], "strict": False}] + [{"range": x, "type": "list", "values": ORD, "strict": False} for x in inp],
            "number_formats": [{"range": "C6", "format": DATE_FMT}, {"range": "C8", "format": MONEY}, {"range": f"D{S0}:D{z}", "format": DATE_FMT}, {"range": f"E{S0}:F{z}", "format": MONEY}],
            "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B8", 10), bold("C5:C8", 11, CORAL, "center"), note("D5:D8", 9), head("B10:J10"), bold(f"B{S0}:B{z}", 10), bold(f"C{S0}:C{z}", 10, MINT, "center"), {"range": f"D{S0}:J{z}", "align": "center"}, bold(f"H{S0}:H{z}", 11, CORAL, "center"), note("B18", 9), bold(f"B{M0_ - 1}:C{M0_ - 1}", 10, None, "center"), bold(f"B{M0_}:B{M0_ + 4}", 10), {"range": f"C{M0_}:C{M0_ + 4}", "align": "center"}]}


def HC(k):
    """hidden summary column of challenge k: row 4 saved, 5 done, 6 goal, 7 steps, 8 next step"""
    return ["M", "I", "N", "AC", "J", "I", "L"][k]


def summary(k, saved, done, goal, steps, nxt):
    h, u = HC(k), CH[k][6]
    return [cell(f"{h}4", f"={saved}"), cell(f"{h}5", f"={done}"), cell(f"{h}6", f"={goal}"), cell(f"{h}7", f"={steps}"), cell(f"{h}8", f"={nxt}"),
            cell("B3", f'=TEXT({h}4,"$#,##0.00")&" of "&TEXT({h}6,"$#,##0.00")&"   |   "&{h}5&" of "&{h}7&" {u.lower()}s"&IF(AND({h}7>0,{h}5={h}7),"   |   Complete!","")')]


DN = lambda r: f'({r}<>"")*({r}<>FALSE)'


def base(k, f, rows, vis, widths, hid, **kw):
    tab, nm, _, _, _, _, _, c, _ = CH[k]
    t = {"name": tab, "columns": [], "hide_gridlines": True, "tab_color": c, "grid_rows": rows, "grid_cols": C.colnum(hid[-1]), "column_widths": dict(widths, **{x: 4 for x in hid}), "hidden_columns": hid, "formulas": f, "conditional_formats": [], "fills": [], "borders": [], "validations": [], "text_styles": []}
    b = title(f"B2:{vis}2", (nm or "MY OWN CHALLENGE").upper())
    b.update(color=c, font_color=C.on(c))
    t["section_bars"] = [b]
    for a, v in kw.items():
        t[a] = t.get(a, []) + v if isinstance(v, list) else v
    t["text_styles"].insert(0, bold("B3", 12, c if c != SUN else INK))
    return t


TICK = lambda r: {"range": r, "type": "list", "values": ["✓"], "strict": False}


def list_tab(k, data):
    """52 Weeks (two blocks) and Paydays (one block): a line per step"""
    n, days, u, c, tile = CH[k][2], CH[k][3], CH[k][6], CH[k][7], CH[k][8]
    blocks = [("B", "C", "D", "E"), ("G", "H", "I", "J")] if k == 0 else [("B", "C", "D", "E")]
    per = n // len(blocks)
    h = HC(k)
    h2, h3 = col(C.colnum(h) + 1), col(C.colnum(h) + 2)
    f, z = [], 5 + per
    for j, (a, b, m, t) in enumerate(blocks):
        put(f, 5, [a, b, m, t], [u, "Date", "Save", "✓"])
        for i in range(per):
            r, s = 6 + i, j * per + i + 1
            f += [cell(f"{a}{r}", s), cell(f"{b}{r}", f"={SET}!$S${S0 + k}+{days * (s - 1)}", DATE_FMT), cell(f"{m}{r}", f"={amt(k, s)}", MONEY)]
            if s in data["tick"][k]:
                f.append(cell(f"{t}{r}", "✓"))
            f.append(cell(f"{[h2, h3][j]}{r}", f'=IF(AND({t}{r}<>"",{t}{r}<>FALSE),1,0)'))
    hs = [h2, h3][:len(blocks)]
    flags = [f"{x}6:{x}{z}" for x in hs]
    sv = "+".join(f"SUMPRODUCT({x},{b[2]}6:{b[2]}{z})" for x, b in zip(flags, blocks))
    nx = f"IF({h}5={n},0,IF(SUM({flags[0]})<{per},MATCH(0,{flags[0]},0)," + (f"{per}+MATCH(0,{flags[1]},0)))" if len(blocks) > 1 else "0))")
    f += summary(k, f"ROUND({sv},2)", "+".join(f"SUM({x})" for x in flags), f"{SET}!H{S0 + k}", n, nx)
    ts, cfs, fl, bd, va = [], [], [], [], []
    for (a, b, m, t), x in zip(blocks, hs):
        rg = f"{a}6:{t}{z}"
        ts += [head(f"{a}5:{t}5", 10, C.on(c)), {"range": rg, "align": "center"}, bold(f"{m}6:{m}{z}", 11, INK, "center"), bold(f"{t}6:{t}{z}", 13, INK, "center")]
        cfs += [cf(rg, f"${x}6=1", tile), cf(f"{a}6:{b}{z}", f"${b}6<={h}$9", SUN_L)]
        fl += [{"range": f"{a}5:{t}5", "color": c}, {"range": f"{a}6:{m}{z}", "color": CALC}]
        bd.append({"range": f"{a}5:{t}{z}", "color": BORDER})
        va.append(TICK(f"{t}6:{t}{z}"))
    f.append(cell(f"{h}9", f"={TD}", DATE_FMT))
    w = {"A": 2.5, "B": 10, "C": 16, "D": 13, "E": 9, "F": 3, "G": 10, "H": 16, "I": 13, "J": 9, "K": 2.5} if k == 0 else {"A": 2.5, "B": 11, "C": 18, "D": 15, "E": 10, "F": 34, "G": 2.5}
    hid = [h] + hs
    if k == 1:
        f.append(cell("F5", "Note"))
        f += [cell(f"F{5 + s}", v) for s, v in data["notes"].items()]
        ts.append(head("F5", 10, C.on(c)))
        fl.append({"range": "F5", "color": c})
        bd.append({"range": f"F5:F{z}", "color": BORDER})
    return base(k, f, z + 1, "J" if k == 0 else "F", w, hid, freeze="A6", text_styles=ts, conditional_formats=cfs, fills=fl, borders=bd, validations=va)


def tile_tab(k, data):
    """100 Envelopes, 365 Pennies, 30-Day Sprint, My Own: a board of squares, amount on top and tick below"""
    n, c, tile = CH[k][2], CH[k][7], CH[k][8]
    wide = {2: 10, 3: 25, 4: 6, 6: 8}[k]
    h = HC(k)
    x1, x2, x3 = (col(C.colnum(h) + i) for i in (1, 2, 3))
    f, ts, cfs, bd, va = [], [], [], [], []
    top = 5
    if k == 4:
        f += [cell("B4", f'="Starts "&TEXT({SET}!$S${S0 + k},"mmm d, yyyy")&"   |   Finishes "&TEXT({SET}!$I${S0 + k},"mmm d, yyyy")')]
        ts.append(note("B4", 10))
    if k == 3:
        f.append(cell("B4", "Tip: copy one ✓ and paste it over several squares at once."))
        ts.append(note("B4", 9))
    if k == 6:
        f += [cell(f"{h}9", f"=IF(AND({GOAL}=INT({GOAL}),{GOAL}>=40),100,1)"), cell(f"{h}10", f"=ROUND({GOAL}*100/{h}9,0)"), cell("B4", f"={OWN}")]
        ts.append(bold("B4", 11))
    rows = -(-n // wide)
    last = col(1 + wide)
    for i in range(rows):
        a, b = top + 2 * i, top + 2 * i + 1
        cnt = min(wide, n - i * wide)
        e = col(1 + cnt)
        for j in range(cnt):
            s, x = i * wide + j + 1, col(2 + j)
            f.append(cell(f"{x}{a}", f"=(INT(${h}$10/40)+IF({s}<=MOD(${h}$10,40),1,0))*${h}$9/100" if k == 6 else f"={amt(k, s)}", "$0.00" if k == 3 else MONEY))
            if s in data["tick"][k]:
                f.append(cell(f"{x}{b}", "✓"))
        t = f"B{b}:{e}{b}"
        f += [cell(f"{x1}{a}", f"=SUMPRODUCT({DN(t)})"), cell(f"{x2}{a}", f"=SUMPRODUCT({DN(t)}*B{a}:{e}{a})"), cell(f"{x3}{a}", f"=SUMPRODUCT(MIN({DN(t)}*100000+COLUMN({t})))+{i * wide - 1}")]
        cfs += [cf(f"B{a}:{e}{a}", f'AND(B{b}<>"",B{b}<>FALSE)', tile), cf(f"B{b}:{e}{b}", f'AND(B{b}<>"",B{b}<>FALSE)', tile)]
        bd.append({"range": f"B{a}:{e}{b}", "color": BORDER, "inner_horizontal": False})
        va.append(TICK(t))
        sz = 8 if k == 3 else 11
        ts += [bold(f"B{a}:{e}{a}", sz, None, "center"), bold(f"B{b}:{e}{b}", 9 if k == 3 else 14, INK, "center")]
    z = top + 2 * rows - 1
    g = "ROUND(%s,2)" % GOAL if k == 6 else f"{SET}!H{S0 + k}"
    f += summary(k, f"ROUND(SUM({x2}{top}:{x2}{z}),2)", f"SUM({x1}{top}:{x1}{z})", g, f"IF({GOAL}>0,{n},0)" if k == 6 else n, f"IF(MIN({x3}{top}:{x3}{z})>{n},0,MIN({x3}{top}:{x3}{z}))")
    w = dict({"A": 2.5, col(2 + wide): 2.5}, **{col(2 + j): {2: 10, 3: 6.4, 4: 14, 6: 12}[k] for j in range(wide)})
    fills = [{"range": f"B{top + 2 * i}:{col(1 + min(wide, n - i * wide))}{top + 2 * i}", "color": CALC} for i in range(rows)]
    return base(k, f, z + 1, last, w, [h, x1, x2, x3], text_styles=ts, conditional_formats=cfs, borders=bd, validations=va, fills=fills, row_heights={str(top + j): 16 if k == 3 else 24 for j in range(2 * rows)}, freeze="A5")


def bingo_tab(k, data):
    c, tile, h = CH[k][7], CH[k][8], HC(k)
    f, ts, cfs, bd, va = [], [note("B4", 10)], [], [], []
    ok = [col(C.colnum(h) + 1 + j) for j in range(5)]      # J:N done flags; amounts in O
    am, sm, vl = (col(C.colnum(h) + 6 + j) for j in range(3))
    for i in range(5):
        t, a, b = 5 + 3 * i, 6 + 3 * i, 7 + 3 * i
        for j in range(5):
            x, s = "BCDEF"[j], 5 * i + j + 1
            nm, v = data["bingo"][s - 1]
            put(f, t, [x], [nm]), put(f, a, [x], [v])
            if s in data["tick"][k]:
                f.append(cell(f"{x}{b}", "✓"))
            f.append(cell(f"{ok[j]}{t}", f'=IF(AND({x}{b}<>"",{x}{b}<>FALSE,OR(TRIM({x}{t}&"")<>"",N({x}{a})>0)),1,0)'))
        rs = ["B", "F"]
        f += [cell(f"{am}{t}", f"=" + "+".join(f"IF({ok[j]}{t}=1,MAX(0,N({x}{a})),0)" for j, x in enumerate("BCDEF"))), cell(f"{sm}{t}", "=" + "+".join(f"MAX(0,N({x}{a}))" for x in "BCDEF")), cell(f"{vl}{t}", "=" + "+".join(f'IF(OR(TRIM({x}{t}&"")<>"",N({x}{a})>0),1,0)' for x in "BCDEF")),
              cell(f"{ok[0]}{a}", f"=IF(SUM({ok[0]}{t}:{ok[4]}{t})=5,1,0)"), cell(f"{ok[1]}{a}", "=IF(" + "+".join(f"{ok[i]}{5 + 3 * y}" for y in range(5)) + "=5,1,0)")]
        cfs += [cf(f"B{r}:F{r}", f'AND(B{b}<>"",B{b}<>FALSE)', tile) for r in (t, a, b)] + [bad_input(f"B{a}:F{a}")]
        bd.append({"range": f"B{t}:F{b}", "color": c, "style": "medium", "inner_horizontal": False})
        va.append(TICK(f"B{b}:F{b}"))
        ts += [{"range": f"B{t}:F{t}", "wrap": True, "bold": True, "size": 10, "color": INK, "align": "center"}, bold(f"B{a}:F{a}", 11, INK, "center"), bold(f"B{b}:F{b}", 14, INK, "center")]
    dg = lambda g: "IF(" + "+".join(f"{ok[g(y)]}{5 + 3 * y}" for y in range(5)) + "=5,1,0)"
    f += [cell(f"{h}9", f"={dg(lambda y: y)}+{dg(lambda y: 4 - y)}"), cell(f"{h}10", "=" + "+".join(f"{ok[0]}{6 + 3 * i}+{ok[1]}{6 + 3 * i}" for i in range(5)) + f"+{h}9"),
          cell("B4", f'=IF({h}7=0,"Write your own squares and amounts, then tick them off.",IF({h}10=0,"No full line yet. Keep going!",{h}10&IF({h}10=1," bingo!"," bingos!")&" Rows, columns and diagonals all count."))')]
    f += summary(k, f"ROUND(SUM({am}5:{am}19),2)", f"SUM({ok[0]}5:{ok[4]}5)+SUM({ok[0]}8:{ok[4]}8)+SUM({ok[0]}11:{ok[4]}11)+SUM({ok[0]}14:{ok[4]}14)+SUM({ok[0]}17:{ok[4]}17)", f"ROUND(SUM({sm}5:{sm}19),2)", f"SUM({vl}5:{vl}19)", 0)
    ts.append(bold("B4", 11, c))
    return base(k, f, 21, "F", dict({"A": 2.5, "G": 2.5}, **{x: 20 for x in "BCDEF"}), [h] + ok + [am, sm, vl], text_styles=ts, conditional_formats=cfs, borders=bd, validations=va, number_formats=[{"range": f"B{6 + 3 * i}:F{6 + 3 * i}", "format": MONEY} for i in range(5)], row_heights={str(5 + 3 * i): 34 for i in range(5)})


D0 = 17


def dash_tab(data):
    z = D0 + 6
    f = [cell("B3", f'=IF({NAME}="","",{NAME}&"  |  ")&TEXT({TD},"mmmm d, yyyy")')]
    put(f, D0 - 1, "BCDEFGHI", ["Challenge", "Progress", "Saved", "Goal", "Done", "Pace", "Save next", "What it's for"])
    for k, (tab, nm, n, days, _, _, u, _, _) in enumerate(CH):
        r, s, h = D0 + k, S0 + k, HC(k)
        T = q(tab)
        j = f"{SET}!Y{s}=0"
        f += [cell(f"B{r}", f"={SET}!B{s}"), cell(f"S{r}", f"=IF({j},0,{T}!{h}4)"), cell(f"T{r}", f"=IF({j},0,{T}!{h}6)"), cell(f"U{r}", f"=IF({j},0,{T}!{h}5)"), cell(f"V{r}", f"=IF({j},0,{T}!{h}7)"), cell(f"W{r}", f"=IF(AND(V{r}>0,U{r}=V{r}),1,0)"),
              cell(f"X{r}", f"=IF(V{r}=0,0,U{r}/V{r})"), cell(f"C{r}", f'=IF(V{r}=0,"",{bar10(f"X{r}")}&" "&TEXT(X{r},"0%"))'), cell(f"D{r}", f'=IF(V{r}=0,"",S{r})', MONEY), cell(f"E{r}", f'=IF(V{r}=0,"",T{r})', MONEY), cell(f"F{r}", f'=IF(V{r}=0,"",U{r}&" of "&V{r})'),
              cell(f"I{r}", f'=IF({j},"",TRIM({SET}!J{s}&""))')]
        no = f'IF({j},"Not joined",IF(V{r}=0,"Not set up",IF(W{r}=1,"Complete",'
        if days:
            f += [cell(f"Y{r}", f"=IF(OR({j},W{r}=1),0,U{r}-{SET}!Z{s})"), cell(f"G{r}", f'={no}IF({TD}<{SET}!S{s},IF(U{r}=0,"Starts "&TEXT({SET}!S{s},"mmm d"),U{r}&" ahead"),IF(Y{r}=0,"On plan",IF(Y{r}>0,Y{r}&" ahead",-Y{r}&" behind"))))))'), cell(f"Z{r}", f"=IF(Y{r}<0,MAX(0,ROUND({SET}!AA{s}-S{r},2)),0)")]
        else:
            f += [cell(f"Y{r}", 0), cell(f"Z{r}", 0), cell(f"G{r}", f'={no}IF(U{r}=0,"Ready to start","In progress"))))')]
        x = f"{T}!{h}8"
        if k < 5:
            nx = f'"{u} "&{x}&": "&TEXT({amt(k, x)},"$#,##0.00")'
        elif k == 5:
            nx = '"Any square"'
        else:
            nx = f'"Square "&{x}&": "&TEXT((INT({T}!{h}10/40)+IF({x}<=MOD({T}!{h}10,40),1,0))*{T}!{h}9/100,"$#,##0.00")'
        f.append(cell(f"H{r}", f'=IF(OR(V{r}=0,W{r}=1),"",{nx})'))
    f += [cell("R4", f"=ROUND(SUM(S{D0}:S{z}),2)"), cell("R5", f"=ROUND(SUM(T{D0}:T{z}),2)"), cell("R6", "=IF(R5=0,0,MIN(1,R4/R5))"), cell("R7", f"=SUM({SET}!Y{S0}:Y{S0 + 6})"), cell("R8", f"=SUM(U{D0}:U{z})"), cell("R9", f"=SUM(W{D0}:W{z})"), cell("R10", f"=ROUND(SUM(Z{D0}:Z{z}),2)"), cell("R11", "=MAX(0,ROUND(R5-R4,2))")]
    ks = [kpi("B5", "TOTAL SAVED", "=R4", MONEY, NAVY), kpi("D5", "STILL TO SAVE", "=R11", MONEY, CORAL), kpi("F5", "HOW FAR", "=R6", "0%", MINT), kpi("H5", "TO CATCH UP", "=R10", MONEY, SUN),
          kpi("B9", "CHALLENGES JOINED", "=R7", "0", MINT), kpi("D9", "STEPS TICKED", "=R8", "0", SUN), kpi("F9", "CHALLENGES COMPLETE", "=R9", "0", NAVY), kpi("H9", "BINGOS", f"=IF({SET}!Y{S0 + 5}=0,0,{q('Bingo')}!{HC(5)}10)", "0", CORAL)]
    f.append(cell("B13", '=IF(R7=0,"Join a challenge on Setup to begin.",IF(R8=0,"Pick a challenge and make your first tick today!",IF(AND(R5>0,R4>=R5),"You finished everything you joined. Amazing!",IF(R10>0,"Save "&TEXT(R10,"$#,##0.00")&" to catch up. A little at a time is fine.","You\'re right on plan. Keep those ticks coming!"))))'))
    t = z + 2
    put(f, t + 1, "BCDEF", ["Milestone", "Progress", "Amount", "Status", "My reward"])
    for i, (p, lab) in enumerate(SQ):
        r = t + 2 + i
        f += [cell(f"B{r}", f"{lab} saved"), cell(f"S{r}", f"=ROUND(R5*{p},2)".replace("R5", "$R$5")), cell(f"C{r}", f'=IF(S{r}=0,"",{bar10(f"$R$4/S{r}")}&" "&TEXT(MIN(1,$R$4/S{r}),"0%"))'), cell(f"D{r}", f'=IF(S{r}=0,"",S{r})', MONEY), cell(f"E{r}", f'=IF(S{r}=0,"",IF($R$4>=S{r},"Reached",TEXT(S{r}-$R$4,"$#,##0")&" to go"))'), cell(f"F{r}", f'=TRIM({SET}!C{M0_ + i}&"")')]
    y = t + 6
    g = f"G{D0}:G{z}"
    hid = list("RSTUVWXYZ")
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": NAVY, "grid_rows": y + 21, "grid_cols": 26, "column_widths": dict({"A": 2.5, "B": 22, "C": 21, "D": 14, "E": 16, "F": 14, "G": 16, "H": 23, "I": 20, "J": 2.5}, **{c: 4 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:I2", "MY SAVINGS CHALLENGES"), sub(f"B{D0 - 2}:I{D0 - 2}", "ALL MY CHALLENGES"), sub(f"B{t}:I{t}", "MILESTONES", "left", SUN_L), sub(f"B{y + 2}:I{y + 2}", "SAVED AND GOAL", "left", CORAL_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B13:I13", "AND($R$8>0,$R$10=0)", GOOD), cf("B13:I13", '$B$13<>""', SUN_L), cf(g, f'OR($G{D0}="Complete",$G{D0}="On plan",RIGHT($G{D0},5)="ahead")', GOOD), cf(g, f'RIGHT($G{D0},6)="behind"', SUN_L), cf(f"B{D0}:I{z}", f"$V{D0}=0", "E3E3E8"), eq(f"E{t + 2}:E{y}", "Reached", GOOD)],
            "fills": [{"range": f"B{D0 - 1}:I{D0 - 1}", "color": NAVY}, {"range": f"B{D0}:I{z}", "color": CALC}, {"range": f"B{t + 1}:F{t + 1}", "color": SUN}, {"range": f"B{t + 2}:F{y}", "color": CALC}], "borders": [card_border(k) for k in ks] + [{"range": f"B{D0 - 1}:I{z}", "color": BORDER}, {"range": f"B{t + 1}:F{y}", "color": BORDER}],
            "text_styles": [note("B3", 11), bold("B13", 11), head(f"B{D0 - 1}:I{D0 - 1}"), bold(f"B{D0}:B{z}", 10), bold(f"C{D0}:C{z}", 10, MINT), bold(f"D{D0}:D{z}", 11, CORAL, "center"), {"range": f"E{D0}:I{z}", "align": "center"}, head(f"B{t + 1}:F{t + 1}", 9, INK), bold(f"B{t + 2}:B{y}", 10), bold(f"C{t + 2}:C{y}", 10, MINT), {"range": f"D{t + 2}:F{y}", "align": "center"}],
            "charts": [{"type": "bar", "anchor": f"B{y + 3}", "data": f"{DASH_T}!D{D0 - 1}:E{z}", "categories": f"{DASH_T}!B{D0}:B{z}", "width": 27.5, "height": 8, "colors": [CORAL, "B9C2E3"]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [start_tab(d), dash_tab(d), set_tab(d), list_tab(0, d), list_tab(1, d), tile_tab(2, d), tile_tab(3, d), tile_tab(4, d), bingo_tab(5, d), tile_tab(6, d)]
    return {"filename": "Savings Challenge Bundle", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": CORAL, "section_colors": [NAVY, NAVY_L, SUN_L], "chart_palette": [CORAL, NAVY, MINT, SUN]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
