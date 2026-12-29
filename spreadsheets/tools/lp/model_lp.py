def model(data):
    from collections import defaultdict
    e = {}
    SET, CA, EV, TA, LG, ME, MO, GO, DS = G.SET_T, G.CA_T, G.EV_T, G.TA_T, G.LG_T, G.ME_T, G.MO_T, G.GO_T, G.DASH_T
    WD = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    on = lambda x: x is not None and x is not False and x != ""
    def D(tab, c, v):                      # typed dates are written as =DATE()
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v)
    pos = lambda v, d: v if N(v) > 0 else d
    TD = D(SET, "C6", data["today"]) or serial(TODAY)
    now = ymd(TD)
    Y = now.year
    nm, word = trim(data["name"]), trim(data["word"])
    mon = int(tkey(data["mon"])[:1] == "m")
    water, sleep = pos(data["water"], 8), pos(data["sleep"], 8)
    L0 = D(SET, "C11", data["log0"]) or serial(date(Y, 1, 1))
    rot = min(4, int(data["rot"])) if N(data["rot"]) >= 1 else 4
    MS = serial(now.replace(day=1))
    wk = lambda s: s - (ymd(s).weekday() if mon else ymd(s).isoweekday() % 7)
    WS, CYC = wk(TD), wk(L0)
    TI = TD - L0 + 1 if 0 <= TD - L0 < G.NL else 0
    habits = [trim(h) for h in data["habits"]]
    NHAB = sum(1 for h in habits if h)
    for n, v in zip(G.NAMES, [TD, nm, word, mon, water, sleep, L0, rot, MS, WS, TI, CYC, Y, NHAB]):
        e[(SET, f"R{4 + G.NAMES.index(n)}")] = v
    WEEK = (WS - CYC) // 7 % rot
    # events
    EVS = []
    for k, (d, t, n, a, rep, _) in enumerate(data["ev"]):
        r = 6 + k
        dd = D(EV, f"B{r}", d)
        S = dd if dd != "" and not blankish(n) else 0
        T = {"y": 1, "m": 2, "w": 3}.get(tkey(rep)[:1], 0)
        U = int(xround(t * 1440)) if isnum(t) and 0 < t < 1 else 0
        nxt = ""
        if S:
            nxt = S if S >= TD else ""
            if S < TD and T == 3:
                nxt = next(x for x in range(TD, TD + 7) if (x - S) % 7 == 0)
            elif S < TD and T:
                step = 12 if T == 1 else 1
                i = 0
                while edate(S, i) < TD:
                    i += step
                nxt = edate(S, i)
        w = "" if not S else "Past" if nxt == "" else "Today" if nxt == TD else "Tomorrow" if nxt == TD + 1 else f"In {nxt - TD} days"
        sk = U * 1000 + k + 1
        for c, v in zip("STUVWYXZHI", [S, T, U, ymd(S).day if S else 0, ymd(S).month if S else 0, sk, nxt, "" if nxt == "" else nxt * 10000000 + sk, nxt, w]):
            e[(EV, f"{c}{r}")] = v
        EVS.append(dict(S=S, T=T, U=U, n=n, sk=sk, nx=nxt, w=w))
    def on_day(d):
        x = ymd(d)
        last = days_in(x.year, x.month)
        out = []
        for v in EVS:
            if not v["S"] or v["S"] > d:
                continue
            s = ymd(v["S"])
            dm = min(s.day, last) == x.day
            if v["S"] == d or (v["T"] == 1 and s.month == x.month and dm) or (v["T"] == 2 and dm) or (v["T"] == 3 and s.weekday() == x.weekday()):
                out.append(v)
        return sorted(out, key=lambda v: v["sk"])
    def show(v):
        h, m = divmod(v["U"], 60)
        return (f"{(h + 11) % 12 + 1}:{m:02d} {'AM' if h < 12 else 'PM'} " if v["U"] else "") + tx(v["n"])
    # tasks
    T_ = []
    for k, (n, a, due, pr, dn) in enumerate(data["ta"]):
        r = 6 + k
        S = D(TA, f"D{r}", due) or 0
        U = 0 if blankish(n) else 2 if on(dn) else 1
        P = {"h": 1, "l": 3}.get(tkey(pr)[:1], 2)
        W = P * 1000 + k + 1
        X = (S or 99999) * 100000 + W if U == 1 else ""
        g = "" if not U else "Done" if U == 2 else "Any time" if not S else "Late" if S < TD else "Today" if S == TD else "Tomorrow" if S == TD + 1 else f"In {S - TD} days"
        for c, v in zip("STUVWXG", [S, tkey(a), U, P, W, X, g]):
            e[(TA, f"{c}{r}")] = v
        T_.append(dict(S=S, a=tkey(a), U=U, P=P, W=W, X=X, g=g, n=n, r=r))
    order = sorted((t for t in T_ if t["U"] == 1), key=lambda t: t["X"])
    for t in T_:
        e[(TA, f"H{t['r']}")] = order.index(t) + 1 if t["U"] == 1 else ""
    for k, a in enumerate(data["areas"]):
        e[(SET, f"C{G.A0 + k}")] = "" if blankish(a) else sum(1 for t in order if t["a"] == tkey(a))
    # calendar
    show0 = D(CA, "C3", data["show"])
    M0 = serial(ymd(show0).replace(day=1)) if show0 != "" else MS
    G0 = wk(M0)
    e[(CA, "R3")], e[(CA, "R4")], e[(CA, "R5")] = M0, G0, TD
    e[(CA, "B5")] = f"{ymd(M0):%B %Y}".upper()
    big = int(G.BIG)
    for i in range(7):
        e[(CA, f"{'BCDEFGH'[i]}6")] = WD[ymd(G0 + i).weekday()]
    for n in range(42):
        w, i = divmod(n, 7)
        r, c, h = G.GR0 + 5 * w, "BCDEFGH"[i], G.col(20 + i)
        o = on_day(G0 + n)
        e[(CA, f"{c}{r}")] = G0 + n
        for k in range(3):
            e[(CA, f"{h}{r + 1 + k}")] = o[k]["sk"] if k < len(o) else big
            e[(CA, f"{c}{r + 1 + k}")] = show(o[k]) if k < len(o) else ""
        e[(CA, f"{h}{r + 4}")], e[(CA, f"{c}{r + 4}")] = len(o), f"+ {len(o) - 3} more" if len(o) > 3 else ""
    a = G.WK0
    e[(CA, f"R{a}")] = WS
    meal = lambda d, k, wk_=None: data["me"][WEEK * 3 + k][ymd(d).weekday()]
    for i in range(7):
        c, h, d = "BCDEFGH"[i], G.col(20 + i), WS + i
        e[(CA, f"{c}{a}")] = d
        o = on_day(d)
        tt = sorted((t for t in order if t["S"] == d), key=lambda t: t["W"])
        for k in range(4):
            e[(CA, f"{h}{a + 1 + k}")] = o[k]["sk"] if k < len(o) else big
            e[(CA, f"{c}{a + 1 + k}")] = show(o[k]) if k < len(o) else ""
        for k in range(3):
            e[(CA, f"{h}{a + 5 + k}")] = tt[k]["W"] if k < len(tt) else big
            e[(CA, f"{c}{a + 5 + k}")] = "▢ " + tx(tt[k]["n"]) if k < len(tt) else ""
            e[(CA, f"{c}{a + 8 + k}")] = "" if blankish(meal(d, k)) else tx(meal(d, k))
    # daily log
    for k, h in enumerate(habits):
        e[(LG, f"{G.col(4 + k)}5")] = h
    e[(LG, "V4")], e[(LG, "W4")], e[(LG, "X4")] = TD, water, sleep
    st, days = [[] for _ in range(8)], []
    for n, row in enumerate(data["log"]):
        r = 6 + n
        d = L0 + n
        e[(LG, f"B{r}")], e[(LG, f"C{r}")] = d, f"{ymd(d):%a}"
        for k in range(8):
            v = (st[k][-1] if st[k] else 0) + 1 if habits[k] and on(row[k]) else 0
            st[k].append(v)
            e[(LG, f"{G.col(24 + k)}{r}")] = v
        cnt = sum(1 for k in range(8) if st[k][-1])
        e[(LG, f"AF{r}")] = cnt
        days.append((d, cnt, *row[8:11]))
    avg = lambda c, lo, hi: (lambda x: sum(x) / len(x) if x else "")([z[c] for z in days if lo <= z[0] <= hi and N(z[c]) > 0])
    m0 = serial(ymd(L0).replace(day=1))
    for k in range(12):
        r, lo = 6 + k, edate(m0, k)
        hi = min(edate(lo, 1) - 1, TD, L0 + G.NL - 1)
        nd = hi - max(lo, L0) + 1
        e[(LG, f"V{r}")], e[(LG, f"W{r}")], e[(LG, f"Q{r}")] = lo, hi, f"{ymd(lo):%b %Y}"
        e[(LG, f"R{r}")] = "" if nd <= 0 or not NHAB else sum(z[1] for z in days if lo <= z[0] <= hi) / (nd * NHAB)
        for c, i in (("S", 3), ("T", 2), ("U", 4)):
            e[(LG, f"{c}{r}")] = "" if nd <= 0 else avg(i, lo, hi)
    for k, h in enumerate(habits):
        b = max(st[k])
        e[(SET, f"C{G.H0 + k}")] = "" if not h else f"{b} day" + ("" if b == 1 else "s")
    # meals
    e[(ME, "B3")], e[(ME, "R4")] = f"This is week {WEEK + 1} of your meal plan.", WEEK + 1
    al = [s for s in data["shop"] if not blankish(s[0])]
    e[(ME, "B19")] = f"{sum(1 for s in al if not on(s[2]))} left to buy of {len(al)}" if al else "Your shopping list is empty."
    # money
    e[(MO, "B3")] = f"Budget for {now:%B %Y}. Log each amount on the left."
    cats = [(tkey(c), 0 if blankish(c) else {"in": 1, "sa": 3}.get(tkey(t)[:2], 2), b) for c, t, b in data["cats"]]
    X = []
    for k, (d, _, c, am, _) in enumerate(data["x"]):
        r = 6 + k
        dd = D(MO, f"B{r}", d)
        code = ymd(dd).year * 100 + ymd(dd).month if dd != "" and N(am) else 0
        kk = tkey(c)
        ty = next((t for q_, t, _ in cats if q_ == kk), 0) if kk else 0
        e[(MO, f"T{r}")], e[(MO, f"U{r}")], e[(MO, f"V{r}")] = code, kk, ty
        X.append((code, kk, ty, N(am)))
    cur = Y * 100 + now.month
    for k, (kk, ty, b) in enumerate(cats):
        r = 6 + k
        sp = r2(sum(x[3] for x in X if x[0] == cur and x[1] == kk))
        for c, v in zip("RSKLM", [kk, ty, sp if kk else "", r2(max(0, N(b)) - sp) if kk else "", bar10(sp / b) if kk and N(b) > 0 else ""]):
            e[(MO, f"{c}{r}")] = v
    a = G.CZ + 2
    left = {}
    tot = lambda code, t: r2(sum(x[3] for x in X if x[0] == code and x[2] == t))
    for t in (1, 2, 3):
        b = r2(sum(max(0, N(c[2])) for c in cats if c[1] == t))
        s = tot(cur, t)
        left[t] = r2(b - s)
        e[(MO, f"J{a + t}")], e[(MO, f"K{a + t}")], e[(MO, f"L{a + t}")] = b, s, left[t]
    e[(MO, f"K{a + 4}")] = tot(cur, 0)
    for t, c in zip((1, 2, 3), "JKL"):
        v = [tot(Y * 100 + m, t) for m in range(1, 13)]
        for m in range(12):
            e[(MO, f"{c}{a + 8 + m}")] = v[m]
        e[(MO, f"{c}{a + 20}")] = r2(sum(v))
    # goals
    ST = []
    for k, (g, s, by, dn) in enumerate(data["steps"]):
        r = G.P0 + k
        d = D(GO, f"D{r}", by)
        t = 0 if blankish(s) else 2 if on(dn) else 1
        e[(GO, f"S{r}")], e[(GO, f"T{r}")] = tkey(g), t
        e[(GO, f"F{r}")] = "" if not t else "Done" if t == 2 else "Any time" if d == "" else "Late" if d < TD else "This week" if d < TD + 8 else "Later"
        ST.append((tkey(g), t))
    GL = []
    for k, (g, _, by, _) in enumerate(data["goals"]):
        r = 6 + k
        d, kk = D(GO, f"D{r}", by), tkey(g)
        n, m = sum(1 for s in ST if s[0] == kk and s[1]), sum(1 for s in ST if s[0] == kk and s[1] == 2)
        p = m / n if kk and n else 0
        s = "" if not kk else "Add steps" if not n else "Done" if n == m else "On the way" if d == "" else "Late" if d < TD else "Almost time" if d < TD + 31 else "On the way"
        for c, v in zip("FGRHI", [n if kk else "", m if kk else "", p, bar10(p) + "  " + pct0(p) if kk else "", s]):
            e[(GO, f"{c}{r}")] = v
        GL.append((trim(g), p, s))
    # dashboard
    late, tod = sum(1 for t in order if t["S"] and t["S"] < TD), sum(1 for t in order if t["S"] == TD)
    evt, tk = sum(1 for v in EVS if v["nx"] == TD), days[TI - 1][1] if TI else 0
    MD = TD - max(MS, L0) + 1
    for c, v in zip(("R4", "R5", "R6", "R7", "R8"), [late, tod, evt, tk, MD]):
        e[(DS, c)] = v
    e[(DS, "B3")] = ("Hello! " if not nm else f"Hello, {nm}! ") + f"{now:%A, %B} {now.day}, {Y}" + (f"  |  My word: {word}" if word else "")
    a7 = lambda i: (lambda v: "-" if v == "" else v)(avg(i, TD - 6, TD))
    streak = []
    for k, h in enumerate(habits):
        r = 27 + k
        t = st[k][TI - 1] if TI else 0
        s = "" if not h else t or (st[k][TI - 2] if TI > 1 else 0)
        streak.append(N(s))
        e[(DS, f"B{r}")], e[(DS, f"C{r}")], e[(DS, f"E{r}")] = h, "✓" if h and t else "", s
        e[(DS, f"D{r}")] = "" if not h or MD <= 0 else sum(1 for n in range(G.NL) if st[k][n] and MS <= L0 + n <= TD) / MD
    b = max(streak)
    for c, v in zip(("B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [late + tod, evt, f"{tk} of {NHAB}", left[2], f"{sum(1 for s in ST if s[1] == 2)} of {sum(1 for s in ST if s[1])}", a7(3), a7(4), f"{b} day" + ("" if b == 1 else "s")]):
        e[(DS, c)] = v
    s = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")
    e[(DS, "B13")] = s(late, "late task") + " to catch up on. Start with the smallest one." if late else s(tod, "task") + " for today. You can do this." if tod else "You're over budget this month. Have a look at Money." if left[2] < 0 else f"No tasks due today. {s(NHAB - tk, 'habit')} left to tick." if tk < NHAB else "All clear! Enjoy your day."
    up = sorted((v for v in EVS if v["nx"] != ""), key=lambda v: (v["nx"], v["sk"]))
    for k in range(7):
        r = 17 + k
        v = up[k] if k < len(up) else None
        e[(DS, f"S{r}")], e[(DS, f"B{r}")], e[(DS, f"D{r}")], e[(DS, f"E{r}")] = (v["sk"] % 1000, v["n"], v["nx"], v["w"]) if v else (0, "", "", "")
        t = order[k] if k < len(order) else None
        e[(DS, f"T{r}")], e[(DS, f"G{r}")], e[(DS, f"H{r}")], e[(DS, f"I{r}")] = (t["W"] % 1000, t["n"], ["High", "Medium", "Low"][t["P"] - 1], t["g"]) if t else (0, "", "", "")
    for k in range(4):
        g = GL[k]
        e[(DS, f"G{27 + k}")], e[(DS, f"H{27 + k}")], e[(DS, f"I{27 + k}")] = g[0], g[1] if g[0] else "", g[2]
    for k in range(3):
        e[(DS, f"H{32 + k}")] = tx(meal(TD, k))
    return e


