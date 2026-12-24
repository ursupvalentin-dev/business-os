

def share(claim, fra):                 # month by month, as Social Security describes it
    m, x = 12 * claim - fra, 1.0
    for i in range(1, abs(m) + 1):
        x += 2 / 300 if m > 0 else -(5 / 900 if i <= 36 else 5 / 1200)
    return x


def edate(d, months):
    y, m = divmod(d.year * 12 + d.month - 1 + months, 12)
    import calendar
    import datetime as dt
    return serial(dt.date(y, m + 1, min(d.day, calendar.monthrange(y, m + 1)[1])))


def model(data):
    e = {}
    SET, SV, SP, IN, SS, TL, WI, KD, DS = G.SET_T, G.SV_T, G.SP_T, G.IN_T, G.SS_T, G.TL_T, G.WI_T, G.KD_T, G.DASH_T
    if isinstance(data["today"], tuple):
        e[(SET, "C12")] = lit(data["today"])
    TD = vdate(data["today"]) or serial(TODAY)
    now = ymd(TD)
    pc = lambda k, d: pctin(data[k]) if isnum(data[k]) else d

    class P:
        pass

    def person(t):
        p = P()
        p.name, p.b = trim(t[0]), vdate(t[1])
        p.has = p.b != ""
        if p.has:
            p.d = ymd(p.b)
            n = now.year - p.d.year
            p.age = min(100, max(0, n - int(TD < edate(p.d, 12 * n))))
            p.fra = 804 if p.d.year >= 1960 else 792 if p.d.year <= 1954 else 792 + 2 * (p.d.year - 1954)
        else:
            p.age, p.fra = 0, 804
        p.retage = math.floor(t[2]) if N(t[2]) > 0 else 65
        p.ret = max(0, p.retage - p.age)
        p.end = max(1, (math.floor(t[3]) if N(t[3]) > 0 else 95) - p.age)
        return p
    me, pa = person(data["me"]), person(data["pa"])
    has = pa.has
    for c, t in (("C6", data["me"][1]), ("D6", data["pa"][1])):
        if isinstance(t, tuple):
            e[(SET, c)] = lit(t)
    if not has:
        pa.age, pa.ret, pa.end, pa.fra = me.age, me.ret, me.end, me.fra
    nm, pn = me.name or "Me", (pa.name or "Partner") if has else ""
    EN = min(74, max(me.end, pa.end))
    RN = min(EN, max(me.ret, pa.ret))
    ret, rret, inf, gr = pc("ret", .07), pc("rret", .05), pc("inf", .03), pc("gr", 0)
    tax = min(.9, max(0, pctin(data["tax"]))) if isnum(data["tax"]) else .1
    slow = math.floor(data["slow"]) - me.age if N(data["slow"]) > 0 else 999
    slsh = max(0, data["slsh"] / 100 if data["slsh"] >= 2 else data["slsh"]) if isnum(data["slsh"]) else 1
    real, realr = (1 + ret) / (1 + inf) - 1, (1 + rret) / (1 + inf) - 1
    e[(SET, "C9")], e[(SET, "D9")] = me.age if me.has else "", pa.age if has else ""
    e[(SET, "C21")], e[(SET, "C22")] = real, realr
    # savings
    pos = lambda x: max(0, N(x))
    BAL = r2(sum(pos(x[3]) for x in data["acc"]))
    tot = [0, 0, 0]
    by = {}
    for k, (n, w, t, b, a, em) in enumerate(data["acc"]):
        r = 6 + k
        i = {"me": 0, "partner": 1}.get(tkey(w), 2)
        for j in range(3):
            v = pos(a) + pos(em) if i == j else 0
            tot[j] += v
            e[(SV, f"{'STU'[j]}{r}")] = v
        e[(SV, f"V{r}")] = tkey(t)
        by[tkey(t)] = by.get(tkey(t), 0) + pos(b)
        e[(SV, f"H{r}")] = b / BAL if pos(b) and BAL else ""
    adds = r2(sum(pos(x[4]) for x in data["acc"])), r2(sum(pos(x[5]) for x in data["acc"]))
    for c, v in zip("EFGSTU", [BAL, *adds, *tot]):
        e[(SV, f"{c}20")] = v
    CM, CP, CB = (r2(12 * x) for x in tot)
    left = BAL
    for k, t in enumerate(["pre-tax", "roth", "taxable", "cash", None]):
        v = r2(by.get(t, 0)) if t else r2(left)
        left -= v
        e[(SV, f"E{24 + k}")], e[(SV, f"C{24 + k}")] = v, v / BAL if BAL else ""
    # spending and events
    sp = []
    for k, (n, t, m, a, b) in enumerate(data["sp"]):
        r = 6 + k
        y = r2(12 * pos(m))
        lo, hi = a - me.age if N(a) > 0 else 0, b - me.age if N(b) > 0 else 999
        nice = tkey(t).startswith("nice")
        sp.append((y, lo, hi, nice))
        for c, v in zip("STUVGH", [y, lo, hi, int(nice), y if pos(m) else "", (y if lo <= RN < hi else 0) if pos(m) else ""]):
            e[(SP, f"{c}{r}")] = v
    G26, H26 = sum(x[0] for x in sp), sum(x[0] for x in sp if x[1] <= RN < x[2])
    e[(SP, "G26")], e[(SP, "H26")], e[(SP, "D26")] = G26, H26, r2(G26 / 12)
    cost, inn = [0] * 75, [0] * 75
    for k, (n, kind, age, amt, rep, until) in enumerate(data["ev"]):
        r = 31 + k
        on = pos(amt) and pos(age)
        mi = tkey(kind).startswith("money")
        a0 = math.floor(N(age))
        rp = math.floor(rep) if N(rep) >= 1 else None
        last = a0 if rp is None or rp == 999 else math.floor(until) - 1 if N(until) > 0 else 998 + me.age
        for c, v in zip("STUVW", [amt if on and not mi else 0, amt if on and mi else 0, a0 - me.age, rp or 999, last - me.age]):
            e[(SP, f"{c}{r}")] = v
        if on:
            for y in range(75):
                A = me.age + y
                if A == a0 or (rp and A > a0 and A <= last and (A - a0) % rp == 0):
                    (inn if mi else cost)[y] += amt
    # other income
    inc = []
    for k, (n, w, m, a, b, up) in enumerate(data["inc"]):
        r = 6 + k
        who = pa if tkey(w) == "partner" else me
        pend = pa.end if tkey(w) == "partner" else me.end if tkey(w) == "me" else EN
        y = r2(12 * pos(m))
        s0 = max(0, math.floor(a) - who.age) if N(a) > 0 else 0
        s1 = min(math.floor(b) - 1 - who.age if N(b) > 0 else 999, pend)
        fx = tkey(up) == "no"
        inc.append((y, s0, s1, fx))
        for c, v in zip("HSTUV", [y if pos(m) else "", y, s0, s1, int(fx)]):
            e[(IN, f"{c}{r}")] = v
    # social security
    ben, cl = [], []
    for i, p in enumerate((me, pa)):
        b, c = data["ss"][i]
        cl.append(min(70, max(62, math.floor(c))) if N(c) > 0 else 67)
        ben.append(r2(pos(b) * share(cl[i], p.fra)) if i == 0 or has else 0)
        e[(SS, f"{'RS'[i]}7")], e[(SS, f"{'CD'[i]}9")] = cl[i], ben[i]
        e[(SS, f"{'RS'[i]}8")] = p.age if i == 0 or has else 0
        yy, mm = divmod(p.fra, 12)
        e[(SS, f"{'CD'[i]}8")] = "" if i and not has else f"{yy}" + (f" and {mm} months" if mm else "")
        off = not pos(b) or (i == 1 and not has)
        for k in range(9):
            r = 14 + k
            c3 = "CDE" if i == 0 else "FGH"
            if off:
                v = ["", "", ""]
            else:
                a62, a = r2(b * share(62, p.fra)), r2(b * share(62 + k, p.fra))
                v = [a, r2(a * 12 * max(0, p.age + p.end - (62 + k) + 1)), None]
                if k:
                    x = (a * (62 + k) - a62 * 62) / (a - a62)
                    v[2] = math.ceil(round(x, 6))
            v[2] = "-" if k == 0 else v[2]
            for c, x in zip(c3, v):
                e[(SS, f"{c}{r}")] = x
    e[(SS, "C5")], e[(SS, "D5")] = nm, pn if has else "Partner"
    e[(SS, "C12")], e[(SS, "F12")] = e[(SS, "C5")], e[(SS, "D5")]
    kM, kP = max(0, cl[0] - me.age), max(0, cl[1] - pa.age)
    GS, SSN, OT = [], [], []

    def ssy(n, sm, s_p, km, kp):
        return 12 * ((sm if km <= n <= me.end else 0) + (s_p if has and kp <= n <= pa.end else 0))
    for n in range(75):
        GS.append(r2(sum(y * (slsh if nice and n >= slow else 1) for y, lo, hi, nice in sp if lo <= n < hi) / (1 - tax)))
        SSN.append(r2(ssy(n, *ben, kM, kP)))
        OT.append(r2(sum(y / (1 + inf) ** (n - a if fx else 0) for y, a, b, fx in inc if a <= n <= b)))

    def run(rn, d, more, less, sm, s_p, km, kp, g1, g2, base=False):
        """walk the years; returns end balances, short flags and row details"""
        bal, out, fl, det = BAL, [], [], []
        for n in range(75):
            if n > EN:
                out.append(0), fl.append(0)
                continue
            rt = n >= rn
            add = 0 if rt else ((CM if n < me.ret + d else 0) + (CP if n < pa.ret + d else 0) + CB) * (1 + gr) ** n + 12 * more
            if base:
                add = r2(add)
            bills = max(0, GS[n] - 12 * less / (1 - tax) - (SSN[n] if base else ssy(n, sm, s_p, km, kp)) - OT[n]) if rt else 0
            want, have = bills + cost[n], bal + add + inn[n]
            take = min(have, want)
            g = max(0, bal + inn[n] - take) * (g2 if rt else g1)
            if base:
                g = r2(g)
            end = r2(have - take + g)
            det.append((bal, add, take, g, end))
            out.append(end), fl.append(int(want > have + .5))
            bal = end
        return out, fl, det
    bout, bfl, det = run(RN, 0, 0, 0, *ben, kM, kP, real, realr, True)
    req = [0] * 76
    for n in range(74, -1, -1):
        if n <= EN:
            req[n] = max(0, r2(req[n + 1] / (1 + realr) + max(0, GS[n] - SSN[n] - OT[n]) + cost[n] - inn[n]))
    for n in range(75):
        r = 6 + n
        ok, rt = n <= EN, n >= RN
        for c, v in zip("RSTUVWZXY", [n, int(ok), GS[n], SSN[n], OT[n], cost[n], inn[n], req[n], bfl[n]]):
            e[(TL, f"{c}{r}")] = v
        if ok:
            b, a, t, g, m = det[n]
            v = [now.year + n, me.age + n, pa.age + n if has else "", "Money ran out" if bfl[n] else "Retired" if rt else "Saving", b, a, SSN[n] + OT[n] if rt else 0, GS[n] if rt else 0, inn[n] - cost[n], t, g, m]
        else:
            v = [""] * 12
            if n == 0:
                v[4] = BAL
        for c, x in zip("BCDEFGHIJKLM", v):
            e[(TL, f"{c}{r}")] = x
    HAVE, NEED, NSH = det[RN][0], req[RN], sum(bfl)
    LAST, LEFT = me.age + (bfl.index(1) if NSH else EN), bout[EN]
    vals = [TD, nm, pn, int(has), me.age, pa.age, me.ret, pa.ret, me.end, pa.end, EN, RN, ret, rret, inf, gr, tax, slow, slsh, real, realr, BAL, CM, CP, CB, me.fra, pa.fra, *ben, kM, kP, HAVE, NEED, NSH, LAST, LEFT]
    for k, v in enumerate(vals):
        e[(SET, f"R{4 + k}")] = v
    # paycheck
    pay = []
    for k in range(6):
        r, n = 18 + k, RN + 5 * k
        ok = n <= EN
        v = [""] * 6
        if ok:
            a, b, c = r2(SSN[n] / 12), r2(OT[n] / 12), r2(max(0, GS[n] - SSN[n] - OT[n]) / 12)
            v = [me.age + n, a, b, c, a + b + c, r2(GS[n] * tax / 12)]
        e[(IN, f"S{r}")], e[(IN, f"T{r}")] = n, int(ok)
        for c, x in zip("CDEFGH", v):
            e[(IN, f"{c}{r}")] = x
        pay.append(v)
    # what if
    vd = lambda bad: "Runs out" if bad else "Money lasts"
    for c, v in zip("HUIJL", [me.age + RN, NSH, f"{LAST}" + ("" if NSH else "+"), LEFT, vd(NSH)]):
        e[(WI, f"{c}6")] = v
    wi = []
    for k, (n, yrs, more, less, cla, dr) in enumerate(data["wi"]):
        r = 7 + k
        on = trim(n) != "" or any(isnum(x) for x in (yrs, more, less, cla, dr))
        d = math.floor(N(yrs))
        rn = max(0, min(EN, RN + d))
        x = N(dr) / 100 if abs(N(dr)) >= 1 else N(dr)
        g1, g2 = (1 + ret + x) / (1 + inf) - 1, (1 + rret + x) / (1 + inf) - 1
        b2, k2 = list(ben), [kM, kP]
        if N(cla) > 0:
            ca = min(70, max(62, math.floor(cla)))
            b2 = [r2(pos(data["ss"][i][0]) * share(ca, p.fra)) for i, p in enumerate((me, pa))]
            k2 = [max(0, ca - me.age), max(0, ca - pa.age)]
        o, fl, _ = run(rn, d, N(more), N(less), *b2, *k2, g1, g2)
        for i in range(75):
            e[(WI, f"{G.wb(k)}{8 + i}")], e[(WI, f"{G.wf(k)}{8 + i}")] = o[i], fl[i]
        s = fl.index(1) if sum(fl) else EN
        v = [me.age + rn, f"{me.age + s}" + ("" if sum(fl) else "+"), o[EN], r2(o[EN] - LEFT), vd(sum(fl))] if on else [""] * 5
        for c, y in zip("TMNOPQRVWUSHIJKL", [int(on), rn, x, g1, g2, *k2, *b2, sum(fl), s] + v):
            e[(WI, f"{c}{r}")] = y
        wi.append((trim(n), *v))
    # key dates
    e[(KD, "C5")], e[(KD, "E5")] = nm, pn if has else "Partner"

    def when(d):
        if d == "":
            return ""
        g = d - TD
        half = lambda q: math.floor(q + .5)
        return "Passed" if g <= 0 else f"In {g} day{'' if g == 1 else 's'}" if g < 61 else f"In {half(g / 30.4375)} months" if g < 730 else f"In {math.floor(g / 365.25)} years"
    mine = []
    for i, p in enumerate((me, pa)):
        ok = p.has
        for k, m in enumerate([12 * p.retage, 600, 714, 720, 744, 780, p.fra, 840, None]):
            d = edate(p.d, m if m is not None else 900 if p.d.year >= 1960 else 876) if ok else ""
            e[(KD, f"{'CE'[i]}{6 + k}")], e[(KD, f"{'DF'[i]}{6 + k}")] = d, when(d)
            if i == 0:
                mine.append(d)
    todo = [x for x in data["ck"] if trim(x[2]) != ""]
    e[(KD, "S5")], e[(KD, "S6")] = len(todo), sum(1 for x in todo if trim(x[0]) != "" and x[0] is not False)
    # dashboard
    D = lambda c, v: e.__setitem__((DS, c), v)
    D("B3", nm + (f" and {pn}" if has else "") + f"  |  {now:%B} {now.day}, {now.year}")
    far, gap = 1 if NEED <= 0 else min(1, HAVE / NEED), max(0, r2(NEED - HAVE))
    mo = r2(gap / sum((1 + real) ** i for i in range(RN)) / 12) if gap and RN else 0
    rdy = int(me.has and G26 != 0)
    for r, v in zip(range(4, 8), [far, gap, mo, rdy]):
        D(f"R{r}", v)
    o = lambda v: v if rdy else "-"
    D("B6", f"{RN} year{'' if RN == 1 else 's'} ({now.year + RN})" if RN else "Now"), D("D6", BAL), D("F6", HAVE), D("H6", o(NEED))
    D("B10", o(far)), D("D10", o(f"{LAST}" + ("" if NSH else "+"))), D("F10", pay[0][4]), D("H10", o(LEFT))
    D("B13", f"{bar10(far)}  {math.floor(far * 100 + .5)}% of what you need")
    D("B14", "Start on Setup: add your birthday." if not me.has else "Next, fill in Spending so the plan knows what you need." if not rdy else "On track! Your money lasts through your plan." if not NSH
      else f"Not there yet. Saving about {money0(mo)} more a month until you retire would close the gap." if mo > 0 else "Careful: a big event costs more than you have saved at that point. Check Timeline." if not gap
      else f"Careful: your money runs out at age {LAST}. Try spending less or adding income on What If.")
    for k in range(5):
        D(f"B{18 + k}", "First year" if k == 0 else f"{5 * k} years in")
        for c, v in zip("CDEF", pay[k]):
            D(f"{c}{18 + k}", v)
        D(f"I{18 + k}", mine[(0, 4, 5, 6, 8)[k]])
        for c, i in zip("BDEF", (0, 2, 3, 4)):
            D(f"{c}{27 + k}", wi[k][i])
    for k, v in enumerate([sum(adds), *ben, e[(SV, "C24")], f"{e[(KD, 'S6')]} of {len(todo)}"]):
        D(f"I{27 + k}", v)
    for i in range(25):
        n = math.floor(EN * i / 24 + .5 + 1e-9)
        D(f"S{18 + i}", n), D(f"T{18 + i}", me.age + n), D(f"U{18 + i}", det[n][0])
    return e


