

def model(data):
    e = {}
    SET, HO, PA, CA, IN, GR, BI, DS = G.SET_T, G.HO_T, G.PA_T, G.CA_T, G.IN_T, G.GR_T, G.BI_T, G.DASH_T
    pos = lambda x: max(0, N(x))
    if isinstance(data["today"], tuple):
        e[(SET, "C6")] = lit(data["today"])
    TD = vdate(data["today"]) or serial(TODAY)
    now = ymd(TD)
    Y = now.year
    nm, live, goal = trim(data["name"]), int(tkey(data["live"])[:1] == "y"), pos(data["goal"])
    tax = min(.9, pctin(data["tax"])) if isnum(data["tax"]) else 0
    high = pctin(data["high"]) if N(data["high"]) > 0 else .08
    bigl = pctin(data["big"]) if N(data["big"]) > 0 else .2
    e[(SET, "C15")] = "Not found"
    H = []
    for k, (t, co, se, sh, paid, price, dv, last, pays, first) in enumerate(data["ho"]):
        x = dict(k=k, t=trim(t), key=tkey(t), co="" if co is None else co, sec=tkey(se), sh=0, paid=pos(paid), first=first)
        x["sh"] = pos(sh) if x["key"] else 0
        x["price"] = price if x["key"] and isnum(price) else ""
        x["val"], x["inc"], x["dv"] = r2(x["sh"] * pos(x["price"])), r2(x["sh"] * pos(dv)), pos(dv)
        x["step"] = {"m": 1, "t": 6, "s": 6, "h": 6, "y": 12, "a": 12}.get(tkey(pays)[:1], 3)
        if isnum(first):
            m = min(12, max(1, math.floor(first)))
        else:
            z = tkey(first)[:3]
            m = [a.lower() for a in G.MON].index(z) + 1 if z in [a.lower() for a in G.MON] else x["step"]
        x["m"] = m
        x["rk"] = x["inc"] + (40 - k) / 1e6 if x["inc"] > 0 else ""
        on = x["key"] != ""
        x["y"] = x["dv"] / x["price"] if on and pos(x["price"]) else ""
        x["yc"] = x["dv"] / x["paid"] if on and x["paid"] else ""
        x["up"] = dv / last - 1 if on and pos(dv) and pos(last) else ""
        x["months"] = [mm for mm in range(1, 13) if x["inc"] and (mm - m) % x["step"] == 0]
        H.append(x)
    VAL, INC = r2(sum(x["val"] for x in H)), r2(sum(x["inc"] for x in H))
    COST = r2(sum(x["sh"] * x["paid"] for x in H if x["inc"]))
    YLD = sum(x["inc"] for x in H if x["val"]) / VAL if VAL else 0
    YOC = sum(x["inc"] for x in H if x["paid"]) / COST if COST else 0
    st = []
    for x in H:
        r = 6 + x["k"]
        on = x["key"] != ""
        s = "" if not on else "Add shares" if not x["sh"] else "Add a dividend" if not x["dv"] else "Add a price" if not pos(x["price"]) else "Dividend cut" if N(x["up"]) < 0 else "High yield" if x["y"] > high else "Big share of income" if x["inc"] > bigl * INC else "OK"
        st.append(s)
        for c, v in zip("TLUVWXYZMNOPQR", [x["key"], x["price"], x["sh"], x["paid"], x["val"], x["step"], x["inc"], x["m"], x["val"] if on else "", x["inc"] if on else "", x["y"], x["yc"], x["up"], s]):
            e[(HO, f"{c}{r}")] = v
        e[(HO, f"AA{r}")], e[(HO, f"AB{r}")] = x["rk"], x["sec"]
    for c, v in zip("MNOP", [VAL, INC, YLD, YOC]):
        e[(HO, f"{c}36")] = v
    # payments
    pays = []
    for k, (d, t, a, ri, _) in enumerate(data["pay"]):
        r = 6 + k
        if isinstance(d, tuple):
            e[(PA, f"B{r}")] = lit(d)
        dd = vdate(d)
        code = ymd(dd).year * 100 + ymd(dd).month if dd != "" and N(a) > 0 else 0
        kk = tkey(t)
        hit = next((x for x in H if x["key"] == kk), None) if kk else None
        e[(PA, f"S{r}")], e[(PA, f"T{r}")], e[(PA, f"G{r}")] = code, kk, "" if not kk else hit["co"] if hit else "Not in Holdings"
        if code:
            pays.append((code // 100, code % 100, kk, a, tkey(ri) if isinstance(ri, str) else ""))
    got = lambda y, m=None, t=None: r2(sum(p[3] for p in pays if p[0] == y and (m is None or p[1] == m) and (t is None or p[2] == t)))
    REC, RECL = got(Y), got(Y - 1)
    rein = r2(sum(p[3] for p in pays if p[0] == Y and p[4] == "yes"))
    for c, v in zip(("J6", "J7", "J8", "J9"), [REC, rein, r2(REC - rein), sum(1 for p in pays if p[0] == Y)]):
        e[(PA, c)] = v
    # calendar
    e[(CA, "B3")] = f"Expected dividends in {Y}, before tax. Actual pay dates can move a little."
    exp, cnt = [0] * 13, [0] * 13
    for x in H:
        r = 6 + x["k"]
        e[(CA, f"B{r}")] = x["t"]
        e[(CA, f"C{r}")] = {1: "Monthly", 3: "Quarterly", 6: "Twice a year", 12: "Yearly"}[x["step"]] if x["inc"] else ""
        one = r2(x["inc"] * x["step"] / 12)
        for m in range(1, 13):
            hit = m in x["months"]
            e[(CA, f"{G.col(3 + m)}{r}")] = one if hit else ""
            exp[m] += one if hit else 0
            cnt[m] += hit
        e[(CA, f"P{r}")] = one * len(x["months"]) if x["inc"] else ""
        e[(CA, f"Q{r}")] = got(Y, None, x["key"]) if x["key"] else ""
    for m in range(1, 13):
        c = G.col(3 + m)
        exp[m] = r2(exp[m])
        e[(CA, f"{c}36")], e[(CA, f"{c}37")] = exp[m], got(Y, m) if m <= now.month else ""
    e[(CA, "P36")], e[(CA, "Q36")], e[(CA, "P37")] = r2(sum(exp)), REC, REC
    # income
    e[(IN, "C5")], e[(IN, "D5")] = str(Y - 1), str(Y)
    for m in range(1, 13):
        a, b = got(Y - 1, m), got(Y, m)
        for c, v in zip("CDEF", [a, b, exp[m], b / a - 1 if m < now.month and a else ""]):
            e[(IN, f"{c}{5 + m}")] = v
    e[(IN, "C18")], e[(IN, "D18")], e[(IN, "E18")] = RECL, REC, r2(sum(exp))
    for k in range(6):
        a, b = got(Y - 6 + k), got(Y - 5 + k)
        e[(IN, f"H{6 + k}")], e[(IN, f"I{6 + k}")] = str(Y - 5 + k), b
        if k < 5:
            e[(IN, f"J{6 + k}")] = b / a - 1 if k and a else ""
    seen, sv, si = set(), 0, 0
    for k, s in enumerate(data["sect"]):
        r, z = 23 + k, tkey(s)
        if not z or z in seen:
            v = ["", "", ""]
        else:
            seen.add(z)
            a, b = r2(sum(x["val"] for x in H if x["sec"] == z)), r2(sum(x["inc"] for x in H if x["sec"] == z))
            sv, si = sv + a, si + b
            v = [a, b, b / INC if INC else ""]
        for c, x in zip("IJK", v):
            e[(IN, f"{c}{r}")] = x
    e[(IN, "I35")], e[(IN, "J35")], e[(IN, "K35")] = r2(VAL - sv), r2(INC - si), r2(INC - si) / INC if INC else ""
    top = sorted((x for x in H if x["rk"] != ""), key=lambda x: -x["rk"])
    for k in range(10):
        r = 23 + k
        x = top[k] if k < len(top) else None
        for c, v in zip("SBCDEF", [x["k"] + 1, x["t"], x["co"], x["inc"], x["inc"] / INC, x["y"]] if x else [0, "", "", "", "", ""]):
            e[(IN, f"{c}{r}")] = v
    # growth
    add, gy = pos(data["add"]), pctin(data["gy"]) if isnum(data["gy"]) else YLD
    gd, gp = pctin(data["gd"]) if isnum(data["gd"]) else .05, pctin(data["gp"]) if isnum(data["gp"]) else .04
    for c, v in zip(("R4", "R5", "R6", "R7"), [add, gy, gd, gp]):
        e[(GR, c)] = v
    v1 = v2 = VAL
    fut, GN = [], None
    for n in range(31):
        r = 14 + n
        yn = gy * ((1 + gd) / (1 + gp)) ** n
        i1 = r2(v1 * yn)
        mo, alt = r2(i1 * (1 - tax) / 12), r2(v2 * yn * (1 - tax) / 12)
        ok = goal > 0 and mo >= goal
        GN = n if ok and GN is None else GN
        for c, v in zip("BCDSEFGHU", [str(Y + n), r2(add * 12 * n), v1, v2, i1, mo, alt, min(1, mo / goal) if goal else "", int(ok)]):
            e[(GR, f"{c}{r}")] = v
        fut.append((mo, v1))
        v1, v2 = r2(v1 * (1 + gp) + add * 12 + i1 * (1 - tax)), r2(v2 * (1 + gp) + add * 12)
    if VAL + add == 0:
        GN = None
    gt = money0(goal)
    e[(GR, "B11")] = "Set a monthly goal on Setup to see when you could reach it." if not goal else f"Your goal of {gt} a month is more than 30 years away. Try adding more each month." if GN is None else f"You've reached your goal of {gt} a month!" if GN == 0 else f"You could reach {gt} a month in {Y + GN}, {GN} year{'' if GN == 1 else 's'} from now."
    # bills
    NET = r2(INC * (1 - tax) / 12)
    left, tot, cov, done, bl = NET, 0, 0, 0, []
    for k, (n, c) in enumerate(data["bills"]):
        r = 9 + k
        if pos(c):
            d = r2(min(c, max(0, left)))
            left -= c
            tot, cov, done = tot + c, cov + d, done + (d >= c)
            v = [d, d / c, bar10(d / c), "Covered" if d >= c else "Partly covered" if d > 0 else "Not yet", 0 if d >= c else "-" if not YLD else math.floor(max(0, -left) * 12 / (YLD * (1 - tax)) + .5)]
        else:
            v = [""] * 5
        for a, x in zip("DEFGH", v):
            e[(BI, f"{a}{r}")] = x
        bl.append((trim(n), c if pos(c) else "", v[3]))
    e[(BI, "D5")], e[(BI, "D6")] = NET, f"{done} of {sum(1 for x in bl if x[1] != '')}"
    e[(BI, "C21")], e[(BI, "D21")], e[(BI, "E21")] = r2(tot), r2(cov), r2(cov) / r2(tot) if tot else ""
    for k, v in enumerate([TD, nm, live, goal, tax, high, bigl, Y, VAL, COST, INC, YLD, YOC, NET, REC, RECL, 1000 if GN is None else GN]):
        e[(SET, f"R{4 + k}")] = v
    # dashboard
    D = lambda c, v: e.__setitem__((DS, c), v)
    D("B3", (nm + "  |  " if nm else "") + f"{now:%B} {now.day}, {Y}")
    far, cuts, hi = min(1, NET / goal) if goal else 0, st.count("Dividend cut"), st.count("High yield")
    D("R4", far), D("R5", cuts), D("R6", hi)
    for c, v in zip(("B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [INC, NET, VAL, YLD, REC, YOC, e[(BI, "D6")], "-" if not goal else "30+ years" if GN is None else "Now" if GN == 0 else Y + GN]):
        D(c, v)
    D("B13", "Set a monthly goal on Setup." if not goal else f"{bar10(far)}  {money0(NET)} of {gt} a month")
    pl = lambda n: f"{n} stock{'' if n == 1 else 's'}"
    D("B14", "Start on Holdings: add your stocks, shares and dividends." if not INC else f"Heads up: {pl(cuts)} cut the dividend. Check Holdings." if cuts else f"Heads up: {pl(hi)} with a very high yield. Check Holdings." if hi else "Goal reached! Your dividends pay you enough each month." if goal and far >= 1 else "All good. No cuts and no yield warnings.")
    import datetime as dt
    for k in range(6):
        yy, mm = divmod(Y * 12 + now.month - 1 + k, 12)
        r = 18 + k
        d = dt.date(yy, mm + 1, 1)
        for c, v in zip("SBCDE", [serial(d), f"{d:%B} {yy}", exp[mm + 1], cnt[mm + 1], got(Y, mm + 1) if k == 0 else "-"]):
            D(f"{c}{r}", v)
        x = top[k] if k < len(top) else None
        for c, v in zip("GHI", [x["co"] or x["t"], x["inc"], x["inc"] / INC] if x else [""] * 3):
            D(f"{c}{r}", v)
        for c, v in zip("BDE", bl[k]):
            D(f"{c}{28 + k}", v)
        f = fut[(0, 5, 10, 15, 20, 30)[k]]
        D(f"H{28 + k}", f[0]), D(f"I{28 + k}", f[1])
    return e


