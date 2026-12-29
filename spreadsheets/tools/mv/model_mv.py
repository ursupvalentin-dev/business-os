def model(data):
    e = {}
    SET, CH, BU, QU, BX, WH, NH, DY, DS = G.SET_T, G.CH_T, G.BU_T, G.QU_T, G.BX_T, G.WH_T, G.NH_T, G.DY_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    def D(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v) or 0
    pl = lambda n, a, b=None: a if n == 1 else (b or a + "s")
    TD = D(SET, "C6", data["today"]) or serial(TODAY)
    MV = D(SET, "C7", data["move"])
    nm = trim(data["name"])
    L = MV - TD if MV else ""
    for c, v in zip(("R4", "R5", "R6", "R7"), [TD, nm, MV, L]):
        e[(SET, c)] = v
    soon = lambda s: "Today" if s == TD else "Tomorrow" if s == TD + 1 else f"In {s - TD} days"
    longd = lambda s: f"{ymd(s):%A, %B} {ymd(s).day}, {ymd(s).year}"
    # checklist
    e[(CH, "B3")] = f"Moving on {longd(MV)}. Due dates move with it." if MV else "Add your moving date on Setup to see due dates."
    T = []
    for k, (n, b, w, dn) in enumerate(data["tasks"]):
        r = 6 + k
        t = 0 if blankish(n) else 2 if on(dn) else 1
        s = MV - math.floor(b) if t and MV and isnum(b) else 0
        u = (s or 99999) * 1000 + k + 1 if t == 1 else ""
        g = "" if not t or not isnum(b) else "After the move" if b < 0 else "Moving day" if b < 1 else "Day before" if b < 2 else "Last week" if b <= 7 else f"{math.ceil(b / 7)} weeks before"
        st = "" if not t else "Done" if t == 2 else "Any time" if not s else "Late" if s < TD else soon(s)
        for c, v in zip("STUFGH", [s, t, u, g, s or "", st]):
            e[(CH, f"{c}{r}")] = v
        T.append((u, n, tx(w), s or "", st, t, k + 1))
    # new home
    HT, HU, lst = 0, 0, {1: [0, 0, 0, 0], 2: [0, 0, 0, 0]}
    todo = 0
    for k, (n, _, need, es, pd, bo) in enumerate(data["home"]):
        r = 6 + k
        s = 0 if blankish(n) else 2 if on(bo) else 1
        t = r2(pos(es)) if s else 0
        u = 0 if s != 2 else r2(pos(pd)) if isnum(pd) else t
        v = 2 if tkey(need)[:1] == "l" else 1
        for c, x in zip("STUV", [s, t, u, v]):
            e[(NH, f"{c}{r}")] = x
        l = lst[v]
        l[0] += s > 0; l[1] += s == 2; l[2] += t; l[3] += u
        HT += t; HU += u; todo += t if s == 1 else 0
    for i in (1, 2):
        for c, x in zip("JKLM", lst[i]):
            e[(NH, f"{c}{5 + i}")] = xround(x, 2)
    for i, c in enumerate("JKLM"):
        e[(NH, f"{c}8")] = xround(lst[1][i], 2) + xround(lst[2][i], 2)
    area = 0
    for k, (a, b) in enumerate(data["size"]):
        x = xround(a * b) if pos(a) and pos(b) else ""
        e[(NH, f"I{13 + k}")], e[(NH, f"L{13 + k}")] = trim(data["rooms"][k]), x
        area += N(x)
    e[(NH, "L25")] = area
    # budget
    ck = [tkey(c[0]) for c in data["cats"]]
    X = []
    for k, (d, _, c, a, pd, _) in enumerate(data["exp"]):
        r = 6 + k
        D(BU, f"B{r}", d)
        kk, t = tkey(c), int(on(pd))
        u = ck.index(kk) + 1 if isnum(a) and kk and kk in ck else 0
        e[(BU, f"S{r}")], e[(BU, f"T{r}")], e[(BU, f"U{r}")] = kk, t, u
        X.append((u, t, N(a)))
    B, P, Q = 0, 0, 0
    for k, (c, b) in enumerate(data["cats"]):
        r = 6 + k
        p, q_ = (xround(sum(x[2] for x in X if x[0] == k + 1 and x[1] == t), 2) for t in (1, 0))
        kk, b = ck[k], r2(pos(b))
        for cc, v in zip("KLMN", [p, q_, xround(b - p - q_, 2), bar10((p + q_) / b) if b else ""]):
            e[(BU, f"{cc}{r}")] = v if kk else ""
        e[(BU, f"X{r}")] = kk
        if kk:
            B += b; P += p; Q += q_
    HT, HU, todo = (xround(x, 2) for x in (HT, HU, todo))
    for r, (b, p, q_) in ((20, (HT, HU, todo)), (21, (B + HT, P + HU, Q + todo))):
        for c, v in zip("JKLMN", [b, p, q_, xround(b - p - q_, 2), bar10((p if r == 20 else p + q_) / b) if b else ""]):
            e[(BU, f"{c}{r}")] = xround(v, 2) if isnum(v) else v
    e[(BU, "K22")] = xround(sum(x[2] for x in X if not x[0]), 2)
    B, P, Q = (xround(x, 2) for x in (B + HT, P + HU, Q + todo))
    left = xround(B - P - Q, 2)
    # quotes
    q = data["q"]
    tot = []
    for i in range(5):
        base = pos(q["rate"][i]) * pos(q["hours"][i]) if tkey(q["type"][i])[:1] == "h" else pos(q["flat"][i])
        tot.append(xround(base + (pos(q["fees"][i]) + pos(q["ins"][i]) if base else 0), 2))
    lo = min((t for t in tot if t), default=0)
    e[(QU, "R4")] = lo
    for i, t in enumerate(tot):
        c = "CDEFG"[i]
        e[(QU, f"{c}25")] = t
        for r, v in zip((19, 20, 21, 22), [t, xround(t - r2(pos(q["dep"][i])), 2), xround(t - lo, 2), "Best price" if t == lo else "Close" if t <= lo * 1.1 else "Costs more"]):
            e[(QU, f"{c}{r}")] = v if t else ""
    dy = 0
    for k, (_, a, b) in enumerate(data["diy"]):
        v = r2(a * b) if pos(a) and pos(b) else ""
        e[(QU, f"E{29 + k}")] = v
        dy += N(v)
    dy = xround(dy, 2)
    e[(QU, "E35")] = dy
    e[(QU, "B37")] = "Add a quote and your own costs to compare them." if not lo or not dy else f"Doing it yourself saves about {money0(lo - dy)} compared with the cheapest movers." if dy < lo else f"The cheapest movers cost about {money0(dy - lo)} less than doing it yourself."
    # boxes
    R = []
    for k, (rm, wt, fr, of, pk, un) in enumerate(data["boxes"]):
        r = 6 + k
        s = 0 if blankish(tx(rm) + tx(wt)) else 3 if on(un) else 2 if on(pk) else 1
        for c, v in zip("STBI", [s, tkey(rm), k + 1 if s else "", ["", "To pack", "Packed", "Unpacked"][s]]):
            e[(BX, f"{c}{r}")] = v
        R.append((s, tkey(rm), on(fr), on(of)))
    rows = []
    for k, rm in enumerate(data["rooms"]):
        r, kk = 6 + k, tkey(rm)
        c3 = [sum(1 for b in R if b[0] >= n and b[1] == kk) for n in (1, 2, 3)]
        e[(SET, f"C{G.R0 + k}")] = c3[0] if kk else ""
        b_ = bar10(c3[1] / c3[0]) if c3[0] and kk else ""
        for c, v in zip("KLMNO", [trim(rm)] + (c3 if kk else [""] * 3) + [b_]):
            e[(BX, f"{c}{r}")] = v
        rows.append((trim(rm), c3, b_))
    al = [sum(1 for b in R if b[0] >= n) for n in (1, 2, 3)]
    for c, v in zip("LMNO", al + [bar10(al[1] / al[0]) if al[0] else ""]):
        e[(BX, f"{c}18")] = v
    e[(BX, "L19")], e[(BX, "L20")] = sum(1 for b in R if b[0] and b[2]), sum(1 for b in R if b[0] and b[3])
    # who to tell
    W = []
    for k, (n, _, dn) in enumerate(data["tell"]):
        W.append(0 if blankish(n) else 2 if on(dn) else 1)
        e[(WH, f"S{6 + k}")] = W[-1]
    U = []
    for k, (n, _, a, b, _, dn) in enumerate(data["util"]):
        r = 6 + k
        a, b = D(WH, f"H{r}", a), D(WH, f"I{r}", b)
        t = 0 if blankish(n) else 2 if on(dn) else 1
        m = min([x for x in (a, b) if x], default=0)
        U.append(t)
        for c, v in zip("TUL", [t, m, "" if not t else "Done" if t == 2 else "Add dates" if not m else "Late" if m < TD else soon(m)]):
            e[(WH, f"{c}{r}")] = v
    n2 = lambda l: (sum(1 for x in l if x == 2), sum(1 for x in l if x))
    told = "%d of %d" % n2(W)
    e[(WH, "B3")] = told + " told. %d of %d utilities set up." % n2(U)
    # moving day
    for k, d in enumerate(data["day"]):
        pass
    e[(DY, "B3")] = "Add your moving date on Setup." if not MV else longd(MV) + (f": {L} days to go." if L > 1 else ": that's tomorrow!" if L == 1 else ": that's today!" if L == 0 else ": all done!")
    bag = [b for b in data["bag"] if not blankish(b[0])]
    e[(DY, "G30")] = f"{sum(1 for b in bag if on(b[1]))} of {len(bag)} in the bag"
    # dashboard
    done, allt, late = sum(1 for t in T if t[5] == 2), sum(1 for t in T if t[5]), sum(1 for t in T if t[4] == "Late")
    todo_b = al[0] - al[2]
    e[(DS, "B3")] = ("Hello! " if not nm else f"Hello, {nm}! ") + (f"Next stop: {trim(data['new'])}." if not blankish(data["new"]) else "")
    for c, v in zip(("R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [done, allt, late, todo_b, "-" if not MV else "Today!" if L == 0 else "Moved!" if L < 0 else L, f"{done} of {allt}", f"{al[1]} of {al[0]}", left, B, P, Q, told]):
        e[(DS, c)] = v
    e[(DS, "B13")] = ("Add your moving date on Setup to start the countdown." if not MV else f"Welcome home! {todo_b} {pl(todo_b, 'box', 'boxes')} left to unpack." if L < 0 else "It's moving day! Open the Moving Day tab." if L == 0 else f"{late} task{' is' if late == 1 else 's are'} late. Start with the first one below." if late
                      else "You're over budget. Have a look at Budget." if left < 0 else "1 day to go!" if L == 1 else f"{L} days to go. You're on track!")
    nx = sorted((t for t in T if t[0] != ""), key=lambda t: t[0])
    for k in range(9):
        r = 17 + k
        t = nx[k] if k < len(nx) else None
        for c, v in zip("SBCDE", [t[6], t[1], t[2], t[3], t[4]] if t else [0, "", "", "", ""]):
            e[(DS, f"{c}{r}")] = v
        n, c3, b_ = rows[k]
        e[(DS, f"G{r}")], e[(DS, f"H{r}")], e[(DS, f"I{r}")] = n, f"{c3[1]} of {c3[0]}" if n else "", b_
    return e


