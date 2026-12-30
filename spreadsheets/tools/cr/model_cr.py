def model(data):
    import calendar
    e = {}
    SET, IT, EX, DI, PA, BU, PY, PK, DS = G.SET_T, G.IT_T, G.EX_T, G.DI_T, G.PA_T, G.BU_T, G.PY_T, G.PK_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    def D(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v) or 0
    def put(tab, r, cols, vals):
        for c, v in zip(cols, vals):
            e[(tab, f"{c}{r}")] = v
    pl = lambda n, a, b=None: f"{n} {a if n == 1 else b or a + 's'}"
    soon = lambda s: "Today" if s == TD else "Tomorrow" if s == TD + 1 else f"In {s - TD} days"
    tm = lambda f: (lambda m: f"{(m // 60 % 12) or 12}:{m % 60:02d} {'AM' if m < 720 else 'PM'}")(int(round(f * 1440)))
    TD = D(SET, "C6", data["today"]) or serial(TODAY)
    S0, nm = D(SET, "C10", data["sail"]), trim(data["name"])
    NT = min(14, max(0, math.floor(N(data["nights"]))))
    cred, tips = r2(pos(data["cred"])), pos(data["tips"])
    lim = 0
    if S0 and NT:
        b = ymd(S0 + NT)
        y, m = b.year + (b.month + 5) // 12, (b.month + 5) % 12 + 1
        lim = serial(date(y, m, min(b.day, calendar.monthrange(y, m)[1])))
    P = bad = 0
    for k, (n, p) in enumerate(data["trav"]):
        r, p1 = 18 + k, D(SET, f"D{18 + k}", p)
        s = int(bool(tkey(n)))
        if not S0:
            t = 0
        elif not s or not p1:
            t = 0
        else:
            ret = S0 + NT
            if NT == 0:
                b = ymd(ret); y, m = b.year + (b.month + 5) // 12, (b.month + 5) % 12 + 1
                lim = serial(date(y, m, min(b.day, calendar.monthrange(y, m)[1])))
            t = 3 if p1 < ret else 2 if p1 < lim else 1
        P += s; bad += t > 1
        put(SET, r, "STE", [s, t, "" if not s or p in (None, "") else ["Check the dates", "Good", "Under 6 months left", "Ends before you're home"][t]])
    for i, v in enumerate([TD, nm, S0, NT, P, cred, tips, bad]):
        e[(SET, f"R{4 + i}")] = v
    tipt = xround(tips * P * NT, 2)
    for r, v in zip((28, 29, 30), [S0 + NT if S0 and NT else "", P, tipt]):
        e[(SET, f"C{r}")] = v
    # plans
    ports = data["ports"]
    def plans(tab, rows, labels, last):
        out = []
        for k, row in enumerate(rows):
            d, n, ty = row[0], row[1], row[2]
            pr, pp, bk = row[5], row[6], row[7]
            r = 6 + k
            t = 0 if blankish(n) else 2 if on(bk) else 1
            s = int(d) if t and NT and 1 <= N(d) < NT + 2 else 0
            u = r2(pos(pr) * (max(0, pp) if isnum(pp) else P)) if t else 0
            w = S0 + s - 1 if s and S0 else 0
            stt = "" if not t else ("Idea" if N(d) == 0 else "Check the day") if not s else "Past" if w and w < TD else "Booked" if t == 2 else "Book it"
            put(tab, r, "TSUWV", [t, s, u, w, tkey(ty)])
            out.append((s, t, u, tkey(ty), w, stt, row))
        tot = None
        a, b, c = last
        for k, l in enumerate(labels + [None]):
            q = [x for x in out if x[0] and (l is None or x[3] == l.lower())]
            tot = (len(q), sum(1 for x in q if x[1] == 2), xround(sum(x[2] for x in q), 2))
            put(tab, 6 + k, last, tot)
        return out, tot
    X, xt = plans(EX, data["exc"], G.WITH, "PQR")
    for k, (s, t, u, _, w, stt, row) in enumerate(X):
        pt = ports[s - 1] if s else None
        spare = xround(xround((pt[2] - row[4]) * 24, 4), 1) if s and isnum(pt[2]) and isnum(row[4]) else ""
        put(EX, 6 + k, "JKLM", [trim(pt[0]) if s else "", u if t else "", spare, stt])
    Y, yt = plans(DI, data["din"], G.KINDS, "OPQ")
    for k, (s, t, u, _, w, stt, row) in enumerate(Y):
        put(DI, 6 + k, "JKL", [w or "", "" if not t else u or "Included", stt])
    # itinerary
    days = []
    for k, (p, a, b, _, _) in enumerate(ports):
        d = k + 1 if NT and k <= NT else ""
        kk = tkey(p)
        s = 0 if d == "" else 1 if not kk else 2 if d == 1 else 3 if d == NT + 1 else 4 if kk == "at sea" else 5
        c = sum(1 for x in X + Y if x[0] == d) if d != "" else ""
        put(IT, 6 + k, "BCSIJK", [d, S0 + k if d != "" and S0 else "", s, xround(xround((b - a) * 24, 4), 1) if d != "" and isnum(a) and isnum(b) and b > a else "", c, ["", "Add a port", "Sail away", "Home", "Sea day", "Port day"][s]])
        days.append((s, c))
    np5, np4 = sum(1 for x in days if x[0] == 5), sum(1 for x in days if x[0] == 4)
    e[(IT, "B22")] = pl(np5, "port day") + " and " + pl(np4, "sea day") + "."
    # packages
    q = tot = 0
    for k, (_, p, h) in enumerate(data["drinks"]):
        ok = pos(p) and pos(h)
        v = r2(p * h) if ok else ""
        e[(PA, f"E{6 + k}")] = v
        q += h if ok else 0; tot += N(v)
    q, tot = xround(q, 2), xround(tot, 2)
    sv = 1 + pos(data["svc"])
    h9, h10 = r2(pos(data["pkg"]) * sv), r2(tot * sv)
    h11 = xround(h10 - h9, 2)
    ppl = pos(data["ppl"])
    ready = tot and h9
    for c, v in zip(("D16", "E16", "H9", "H10", "H11", "H12", "H13"), [q, tot, h9, h10, h11, xround(h11 * ppl * NT, 2), math.ceil(xround(data["pkg"] / (tot / q), 4)) if ready else ""]):
        e[(PA, c)] = v
    e[(PA, "G15")] = "Add your drinks and the package price to see the answer." if not ready else f"The package is worth it. You'd save about {money0(h11)} a person each day." if h11 > 0 else "It costs the same either way." if h11 == 0 else f"Pay by the drink. The package costs about {money0(-h11)} more a person each day."
    xs = 0
    for k, (n, p, per, pp, b) in enumerate(data["other"]):
        r = 21 + k
        s = 0 if blankish(n) else xround(pos(p) * (NT if tkey(per)[:1] == "d" else 1) * (max(0, pp) if isnum(pp) else 1), 2)
        put(PA, r, "SHT", [s, "" if blankish(n) else s, s if on(b) else 0])
        xs += s if on(b) else 0
    xs, dp = xround(xs, 2), xround(h9 * ppl * NT, 2)
    for r, v in zip((29, 30, 31), [xs, dp, xround(xs + dp, 2)]):
        e[(PA, f"H{r}")] = v
    # payments
    Z = []
    for k, (n, d, a, b) in enumerate(data["pays"]):
        r = 6 + k
        t = D(PY, f"C{r}", d)
        s = 0 if blankish(n) else 2 if on(b) else 1
        u = r2(pos(a)) if s else 0
        put(PY, r, "STUFGV", [s, t, u, "" if not s else 0 if s == 2 else u, "" if not s else "Paid" if s == 2 else "Add a date" if not t else "Late" if t < TD else soon(t), int(s == 1 and 0 < t < TD)])
        Z.append((s, t, u, n))
    pd, pn = (xround(sum(z[2] for z in Z if z[0] == i), 2) for i in (2, 1))
    pa = xround(pd + pn, 2)
    plate = sum(1 for z in Z if z[0] == 1 and 0 < z[1] < TD)
    for c, v in zip(("J6", "J7", "J8", "J9", "V4"), [pd, pn, pa, pct0(pd / pa) if pa else "", plate]):
        e[(PY, c)] = v
    # budget
    E_ = [(tkey(c), N(v)) for _, _, c, v in data["exp"]]
    for k, (d, _, c, _) in enumerate(data["exp"]):
        D(BU, f"B{6 + k}", d)
        e[(BU, f"S{6 + k}")] = tkey(c)
    B = 0
    for k, (c, b) in enumerate(data["cats"] + [("Payments", data["payb"])]):
        kk = tkey(c)
        s = pd if k == 8 else xround(sum(x[1] for x in E_ if x[0] == kk), 2)
        put(BU, 6 + k, "IJK", [s, xround(pos(b) - s, 2), bar10(s / b) if pos(b) else ""] if kk else [""] * 3)
        B += pos(b)
    B, sp = xround(B, 2), xround(sum(x[1] for x in E_) + pd, 2)
    left = xround(B - sp, 2)
    put(BU, 15, "HIJK", [B, sp, left, bar10(sp / B) if B else ""])
    allp = xround(xs + dp, 2)
    ptot = xround(pa + xt[2] + yt[2] + allp + tipt - cred, 2)
    for r, v in zip(range(18, 27), [pa, xt[2], yt[2], allp, tipt, -cred, ptot, xround(ptot / P, 2) if P else "", xround(ptot / P / NT, 2) if P * NT else ""]):
        e[(BU, f"H{r}")] = v
    # packing
    K = []
    for k, (n, _, g, b) in enumerate(data["pack"]):
        K.append((0 if blankish(n) else 2 if on(b) else 1, tkey(g)))
        put(PK, 6 + k, "ST", K[-1])
    J, dn2, al = [], 0, 0
    late = 0
    for k, (n, h, b) in enumerate(data["todo"]):
        u = 0 if blankish(n) else 2 if on(b) else 1
        v = S0 - math.floor(h) if u and S0 and isnum(h) else 0
        w = (v or 99999) * 1000 + k + 1 if u == 1 else ""
        put(PK, 6 + k, "UVJKW", [u, v, v or "", "" if not u else "Done" if u == 2 else "Any time" if not v else "Late" if v < TD else soon(v), w])
        if u == 1: J.append((w, n, "Jobs"))
        late += u == 1 and 0 < v < TD
        dn2 += u == 2; al += u > 0
    for k, z in enumerate(Z):
        w = (z[1] or 99999) * 1000 + 41 + k if z[0] == 1 else ""
        e[(PK, f"W{46 + k}")] = w
        if w != "": J.append((w, z[3], "Payments"))
    for k, g in enumerate(data["groups"]):
        kk = tkey(g)
        a, b = (sum(1 for x in K if x[1] == kk and x[0] >= i) if kk else 0 for i in (1, 2))
        put(PK, 6 + k, "XYNO", [a, b, f"{b} of {a}" if kk else "", bar10(b / a) if a else ""])
    ka, kb = sum(1 for x in K if x[0]), sum(1 for x in K if x[0] == 2)
    for c, v in zip(("X4", "Y4", "V4", "B3", "G3"), [ka, kb, late, f"{kb} of {ka} things packed.", f"{dn2} of {al} jobs done."]):
        e[(PK, c)] = v
    # dashboard
    now = ymd(TD)
    dn = TD - S0 + 1 if S0 and NT else 0
    ph = 0 if not S0 or not NT else 1 if dn < 1 else 3 if dn > NT + 1 else 2
    e[(DS, "B3")] = ("Hello! " if not nm else f"Hello, {nm}! ") + (trim(data["trip"]) + ", " if not blankish(data["trip"]) else "") + f"{now:%B} {now.day}, {now.year}"
    for c, v in zip(("R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [dn, plate, ph, late, ["-", pl(S0 - TD, "day") + " to go", f"Day {dn} of {NT + 1}", "Home again"][ph], np5, f"{xt[1]} of {xt[0]}", f"{kb} of {ka}", B, sp, left, pn]):
        e[(DS, c)] = v
    if ph == 0: m = "Add your sail date and nights on Setup."
    elif ph == 3: m = "Welcome home! Hope it was a great cruise."
    elif ph == 2:
        p, b = trim(ports[dn - 1][0]), ports[dn - 1][2]
        m = f"Day {dn}. Enjoy the ship!" if not p else "At sea today. Relax!" if p.lower() == "at sea" else f"{p} today." + (f" Back on board by {tm(b)}." if isnum(b) else "")
    elif plate: m = pl(plate, "payment is", "payments are") + " late. See Payments."
    elif bad: m = "Check your passports. See Setup."
    elif left < 0: m = "You're over budget. Have a look at Budget."
    elif late: m = pl(late, "job is", "jobs are") + " late. See Packing."
    else: m = pl(S0 - TD, "day") + " until you sail!"
    e[(DS, "B13")] = m
    J.sort()
    for k in range(9):
        r, n = 17 + k, (dn if ph == 2 else 1) + k
        ok = ph != 3 and NT and n <= NT + 1
        if ok:
            p, b = trim(ports[n - 1][0]), ports[n - 1][2]
            dt = S0 + n - 1
            put(DS, r, "SBCDE", [n, p or "Add a port", f"Day {n}" + (f", {ymd(dt):%b} {ymd(dt).day}" if S0 else ""), days[n - 1][1], b if isnum(b) else "-"])
        else:
            put(DS, r, "SBCDE", [0, "", "", "", ""])
        j = J[k] if k < len(J) else None
        put(DS, r, "TUGHI", [j[0], j[0] % 1000, j[1], "Any time" if j[0] // 1000 == 99999 else j[0] // 1000, j[2]] if j else [0, 0, "", "", ""])
    return e


