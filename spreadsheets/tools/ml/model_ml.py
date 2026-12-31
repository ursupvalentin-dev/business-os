def model(data):
    e = {}
    SET, PL, TR, CA, CO, PB, TX, MO, DS = G.SET_T, G.PL_T, G.TR_T, G.CA_T, G.CO_T, G.PB_T, G.TX_T, G.MO_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    r1 = lambda v: xround(v, 1)
    pl = lambda n, a, b: f"{n} {a if n == 1 else b}"
    def D(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v) or 0
    def put(tab, r, cols, vals):
        for c, v in zip(cols, vals):
            e[(tab, f"{c}{r}")] = v
    def find(k, keys):
        return keys.index(k) + 1 if k and k in keys else 0
    ty = [x.lower() for x in G.TYPES]
    code = lambda k: 0 if not k else find(k, ty) or 9
    ym = lambda d: ymd(d).year * 100 + ymd(d).month
    nm = trim(data["name"])
    TD = math.floor(D(SET, "C6", data["today"]) or serial(TODAY))
    YR = math.floor(data["year"]) if N(data["year"]) >= 1900 else ymd(TD).year
    TAX, QU, SOON = min(1, pos(data["tax"])), math.floor(pos(data["quiet"])), pos(data["soon"])
    for i, v in enumerate([nm, TD, YR, TAX, QU, SOON]):
        e[(SET, f"R{4 + i}")] = v
    rd = [math.floor(D(SET, f"B{G.R0 + k}", x[0])) or "" for k, x in enumerate(data["rates"])]
    so = sorted(x for x in rd if x != "")
    RT = []
    for k in range(G.NR):
        t = so[k] if k < len(so) else 9999999
        u = rd.index(t) + 1 if k < len(so) else 0
        v = [pos(q) for q in data["rates"][u - 1][1:]] if u else [0, 0, 0]
        put(SET, G.R0 + k, "STUVWX", [rd[k], t, u] + v)
        RT.append((t, v))
    def irs(d, c):
        o = 0
        for t, v in RT:
            if t <= math.floor(d): o = v[c - 1]
        return o
    pk, ck, wk = [tkey(x[0]) for x in data["places"]], [tkey(x[0]) for x in data["cars"]], [tkey(x[0]) for x in data["who"]]
    car = lambda k: (1 if ck[0] else 0) if not k else find(k, ck)
    pt = [code(tkey(x[2])) for x in data["places"]]
    T = []
    for k, (d, c, w, t, why, mi, rnd, park, who) in enumerate(data["trips"]):
        r = 6 + k; d_ = D(TR, f"B{r}", d)
        s, cc = find(tkey(w), pk), car(tkey(c))
        u = code(tkey(t)) if tkey(t) else pt[s - 1] if s else 0
        m1 = mi if N(mi) > 0 else pos(data["places"][s - 1][1]) if s else 0
        V = r1(m1 * (2 if on(rnd) else 1)) if d_ and cc and 0 < u < 9 else 0
        W = ym(d_) if V else 0
        x = 0 if not tkey(who) else find(tkey(who), wk) or -1
        AB = irs(d_, u) if V and u != 4 else 0
        AA = int(W // 100 == YR)
        if not V: L = ""
        elif x > 0:
            p = data["who"][x - 1][1]; L = max(0, p) if isnum(p) else AB
        else: L = "" if u == 4 else AB
        M = r2(r2(V * L) + pos(park)) if L != "" else ""
        Y = r2(V * L) if x == 0 and N(L) > 0 else 0
        Z = pos(park) if x == 0 and V and u < 4 else 0
        AC = math.floor(d_) * 1000 + k + 1 if V else ""
        ch = "" if blankish(d) and not tkey(w) and not N(mi) else "Add a date" if not d_ else "Check the car" if not cc else "Add the type" if not u else "Check the type" if u == 9 else "Add the miles" if not V else "Check who pays" if x < 0 else "Add a rate" if u < 4 and x == 0 and AB == 0 else "Add the reason" if u == 1 and not tkey(why) and not (s and tkey(data["places"][s - 1][3])) else "Good"
        put(TR, r, ["S", "T", "U", "V", "W", "X", "AB", "AA", "K", "L", "M", "Y", "Z", "AC", "N"], [s, cc, u, V, W, x, AB, AA, V or "", L, M, Y, Z, AC, ch])
        T.append(dict(s=s, c=cc, u=u, V=V, W=W, x=x, a=AA, M=M, Y=Y, Z=Z, AC=AC, ch=ch, d=d_, w=w))
    S_ = lambda f, k, p=2: xround(sum(N(t[k]) for t in T if f(t)), p)
    # places
    PR = []
    for k, n in enumerate(pk):
        f = lambda t: t["s"] == k + 1 and t["a"]
        F, g = (sum(1 for t in T if f(t)), S_(f, "V", 1)) if n else ("", "")
        U = g + (G.NP - k) / 1000000 if N(F) > 0 else ""
        put(PL, 6 + k, "STFGU", [n, pt[k], F, g, U])
        if U != "": PR.append((U, k, F, g))
    PR.sort(reverse=True)
    # costs
    K = []
    for k, (d, c, t, w, g, a) in enumerate(data["costs"]):
        r = 6 + k; d_ = D(CO, f"B{r}", d)
        s = car(tkey(c)) if N(a) else 0
        t_ = ym(d_) if s and d_ else 0
        U = int(t_ // 100 == YR)
        H = xround(a / g, 3) if t_ and N(g) > 0 else ""
        put(CO, r, "STUHI", [s, t_, U, H, "" if blankish(d) and not tkey(c) and not tkey(t) and not N(a) else "Add a date" if not d_ else "Add the amount" if not N(a) else "Check the car" if not s else "Good"])
        K.append((s, t_, U, N(a), N(g), H))
    # cars, tax by car
    CR, tx = [], []
    for k, (n, a, b, ev, la) in enumerate(data["cars"]):
        r, x = 6 + k, ck[k]
        ok = isnum(a) and isnum(b)
        g = r1(b - a) if x and ok and b >= a else ""
        f = lambda t: t["c"] == k + 1 and t["a"]
        h, i = (S_(f, "V", 1), S_(lambda t: f(t) and t["u"] == 1, "V", 1)) if x else ("", "")
        j = xround(min(1, i / g), 3) if N(g) > 0 else ""
        kk = r2(sum(q[3] for q in K if q[0] == k + 1 and q[2])) if x else ""
        l = xround(kk / g, 3) if N(g) > 0 else ""
        t = "" if not x or N(b) <= 0 or N(ev) <= 0 or not isnum(la) else xround(la + ev - b, 0)
        m = "" if t == "" else f"Late by {-t:,.0f} miles" if t < 0 else "Due now" if t == 0 else f"In {t:,.0f} miles"
        c = "" if not x else "Add the odometer" if not ok else "Check the odometer" if b < a else "Too many logged" if h > g else "Good"
        put(CA, r, "SGHIJKLTMNUV", [x, g, h, i, j, kk, l, t, m, c, N(i), max(0, N(g) - N(i))])
        CR.append(dict(n=n, g=g, j=j, t=t, m=m, c=c))
        q = lambda t: f(t) and t["u"] == 1 and t["x"] == 0
        C_, D_ = (S_(q, "V", 1), S_(q, "Y")) if x else ("", "")
        F = xround(min(1, C_ / g), 3) if N(g) > 0 else ""
        g2 = r2(kk * F) if F != "" else ""
        put(TX, r, "BCDEFGHI", [n if x else "", C_, D_, kk, F, g2, "" if not x else "Add the odometer" if F == "" else "Add your car costs" if kk <= 0 else "Same" if D_ == g2 else "Mileage rate" if D_ > g2 else "Real costs", "" if g2 == "" or N(kk) <= 0 else r2(abs(D_ - g2))])
        tx.append((N(C_), N(D_), N(kk), N(g2)))
    e[(CA, "T11")] = e[(DS, "S26")] = SOON
    at = [r2(sum(x[i] for x in tx)) for i in range(4)]
    put(TX, 11, "CDEG", at)
    # tax
    e[(TX, "B3")] = f"Totals for {YR}. Miles someone paid you for are left out."
    tt = [0] * 4
    for k in range(3):
        f = lambda t: t["u"] == k + 1 and t["x"] == 0 and t["a"]
        v = [S_(f, "V", 1), S_(f, "Y"), S_(f, "Z")]; v.append(r2(v[1] + v[2]))
        put(TX, 16 + k, "CDEF", v)
        if k == 0: biz = v[3]
        tt = [a + b for a, b in zip(tt, v)]
    put(TX, 19, "CDEF", [r2(x) for x in tt])
    e[(TX, "C20")] = S_(lambda t: t["x"] != 0 and t["a"], "V", 1)
    e[(TX, "C21")] = S_(lambda t: t["u"] == 4 and t["x"] == 0 and t["a"], "V", 1)
    save = xround(biz * TAX, 0)
    e[(TX, "H16")], e[(TX, "H17")] = save, f"Business total times your {xround(TAX * 100, 0):.0f}% tax rate."
    c = lambda *a: sum(t["ch"] in a for t in T)
    cc = sum(x["c"] in ("Add the odometer", "Check the odometer", "Too many logged") for x in CR)
    for k, (n, a, b) in enumerate([(c("Add a date"), "trip has no date", "trips have no date"), (c("Add the miles"), "trip has no miles", "trips have no miles"), (c("Add the reason"), "trip has no reason", "trips have no reason"), (c("Check the car", "Add the type", "Check the type"), "trip needs a look", "trips need a look"), (cc, "car needs a look", "cars need a look")]):
        put(TX, 26 + k, "SD", [n, pl(n, a, b) if n else "Ready"])
    # paid back
    pi = [find(tkey(x[1]), wk) for x in data["paid"]]
    for k, (d, w, a, _) in enumerate(data["paid"]):
        r = G.Y0 + k; D(PB, f"B{r}", d)
        put(PB, r, "SF", [pi[k], "" if not tkey(w) and not N(a) else "Check the name" if not pi[k] else "Add the amount" if not N(a) else "Good"])
    WW, tot = [], [0] * 5
    for k, n in enumerate(wk):
        v = [""] * 5; st = t_ = ""
        if n:
            f = lambda t: t["x"] == k + 1
            v = [sum(1 for t in T if f(t) and t["V"]), S_(f, "V", 1), S_(f, "M"), r2(sum(N(x[2]) for x, i in zip(data["paid"], pi) if i == k + 1))]
            v.append(r2(v[2] - v[3])); h = v[4]
            st = f"Ask for ${h:,.2f}" if h > 0 else "Paid extra" if h < 0 else "Paid up" if v[0] else "No trips yet"
            if h > 0: t_ = xround(h * 100, 0) * 100 + G.NW - k; WW.append((t_, k, v[3], h))
            tot = [a + b for a, b in zip(tot, v)]
        put(PB, 6 + k, "SDEFGHIT", [n] + v + [st, t_])
    put(PB, 22, "DEFGH", [r2(x) for x in tot])
    WW.sort(reverse=True)
    # monthly
    e[(MO, "B3")] = f"Everything here is for {YR}. Change the year on Setup."
    MM, TT = [], [0] * 11
    for m in range(1, 13):
        y = YR * 100 + m
        f = lambda t: t["W"] == y
        v = [sum(1 for t in T if f(t))] + [S_(lambda t: f(t) and t["u"] == q, "V", 1) for q in (1, 2, 3, 4)]
        v.append(r1(sum(v[1:])))
        v += [r2(sum(t["Y"] + t["Z"] for t in T if f(t))), S_(lambda t: f(t) and t["x"] > 0, "M"), r2(sum(q[3] for q in K if q[1] == y))]
        gs = [q for q in K if q[1] == y and N(q[5]) > 0]
        v += [xround(sum(q[4] for q in gs), 3), r2(sum(q[3] for q in gs))]
        put(MO, 5 + m, "CDEFGHIJKST", v)
        e[(MO, f"L{5 + m}")] = xround(v[10] / v[9], 3) if v[9] > 0 else ""
        MM.append(v); TT = [a + b for a, b in zip(TT, v)]
    TT = [r2(x) for x in TT]
    put(MO, 18, "CDEFGHIJKST", TT)
    e[(MO, "L18")] = xround(TT[10] / TT[9], 3) if TT[9] > 0 else ""
    for q in range(4):
        put(MO, 22 + q, "CDEF", [r2(sum(MM[3 * q + i][c_] for i in range(3))) for c_ in (0, 1, 6, 8)])
    for k in range(7):
        x = PR[k] if k < len(PR) else None
        v = [data["places"][x[1]][0], x[2], x[3]] if x else ["", "", ""]
        put(MO, 22 + k, "UHJK", [x[1] + 1 if x else 0] + v)
        put(DS, 29 + k, "BDE", v)
        w = WW[k] if k < len(WW) else None
        put(DS, 29 + k, "TGHI", [w[1] + 1, data["who"][w[1]][0], w[2], w[3]] if w else [0, "", "", ""])
    # dashboard
    L = sorted((t["AC"], k) for k, t in enumerate(T) if t["AC"] != "")[::-1]
    fix, svc, owe = sum(t["ch"] not in ("", "Good") for t in T), sum(x["t"] != "" and x["t"] <= SOON for x in CR), r2(sum(w[3] for w in WW))
    ago = max(0, TD - math.floor(L[0][0] / 1000)) if L else 0
    dt = ymd(TD)
    for a, v in zip(("B3", "R4", "R5", "R6", "R7", "R8", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + f"{dt:%B} {dt.day}, {dt.year}", len(L), fix, svc, owe, ago, TT[1], biz, save, owe, TT[0], TT[5], TT[8], ago if L else "-"]):
        e[(DS, a)] = v
    e[(DS, "B13")] = pl(fix, "trip needs", "trips need") + " a fix. Look at Check on Trips." if fix else "Add your first trip on Trips." if not L else pl(svc, "car is", "cars are") + " due for a service soon. See your cars below." if svc else f"No trips for {pl(ago, 'day', 'days')}. Anything to add?" if QU and ago >= QU else f"You're owed ${owe:,.2f} for miles. See the list below." if owe > 0 else "Your log is up to date. Nice work!"
    for k in range(9):
        t = T[L[k][1]] if k < len(L) else None
        put(DS, 17 + k, "SBCDE", [L[k][1] + 1, math.floor(t["d"]), t["w"] or "", t["V"], t["M"]] if t else [0, "", "", "", ""])
    for k, x in enumerate(CR):
        put(DS, 17 + k, "GHIT", [x["n"] or "", x["j"], x["m"], x["t"]])
    e[(DS, "I23")], e[(DS, "I24")] = at[1], at[3]
    for k in range(4): e[(DS, f"U{17 + k}")] = TT[1 + k]
    return e


