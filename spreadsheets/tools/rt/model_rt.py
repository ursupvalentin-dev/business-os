def model(data):
    e = {}
    SET, RO, ST, TH, FU, BU, SP, PK, DS = G.SET_T, G.RO_T, G.ST_T, G.TD_T, G.FU_T, G.BU_T, G.SP_T, G.PK_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    def D(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v) or 0
    def put(tab, r, cols, vals):
        for c, v in zip(cols, vals):
            e[(tab, f"{c}{r}")] = v
    dd = lambda x: f"{x:,.2f}"
    TD = D(SET, "C6", data["today"]) or serial(TODAY)
    S0, nm = D(SET, "C8", data["start"]), trim(data["name"])
    ND = min(21, max(0, math.floor(N(data["days"]))))
    mpg, pr, mx, odo, tank = (pos(data[k]) for k in ("mpg", "price", "max", "odo", "tank"))
    K = [tkey(t) for t in data["trav"]]
    np_ = sum(1 for k in K if k)
    for i, v in enumerate([TD, nm, S0, ND, mpg, pr, mx, odo, np_]):
        e[(SET, f"R{4 + i}")] = v
    for i, k in enumerate(K):
        e[(SET, f"S{18 + i}")] = k
    e[(SET, "C28")] = S0 + ND - 1 if S0 and ND else ""
    e[(SET, "C29")] = xround(mpg * tank, 0) if mpg * tank > 0 else ""
    e[(SET, "C30")] = xround(100 / mpg * pr, 2) if mpg and pr else ""
    who = lambda n: K.index(tkey(n)) + 1 if tkey(n) and tkey(n) in K else 0
    # stays
    S, tn, tc = [], 0, 0
    for k, (p, _, ci, n, c, b, _, _) in enumerate(data["stays"]):
        r, i = 6 + k, D(ST, f"D{6 + k}", ci)
        kk = tkey(p)
        s = i if kk and i and N(n) >= 1 else 0
        t = s + int(n) if s else 0
        cost = r2(int(n) * pos(c)) if kk and N(n) >= 1 else ""
        stt = "" if not kk else "Add dates" if not s else "Stayed" if t <= TD else ("Tonight" if s <= TD else "Booked") if on(b) else "Book it"
        put(ST, r, "STJKL", [s, t, t or "", cost, stt])
        S.append((s, t, p, on(b)))
        tn += t - s; tc += N(cost)
    tc = xround(tc, 2)
    e[(ST, "E26")], e[(ST, "K26")] = tn, tc
    # route
    L, fuel = [], 0
    for k, (d, a, b, mi, h, tl, _) in enumerate(data["legs"]):
        v = int(d) if 1 <= N(d) < ND + 1 else 0
        w, x = (pos(mi), pos(h)) if v else (0, 0)
        j = r2(w / mpg * pr) if w and mpg else ""
        y = N(j) + pos(tl) if v else 0
        put(RO, 6 + k, "VWXIJY", [v, w, x, S0 + v - 1 if v and S0 else "", j, y])
        L.append((v, w, x, y, tx(b)))
        fuel += N(j)
    fuel = xround(fuel, 2)
    days, tot, cov, bkd = [], [0, 0, 0], 0, 0
    for k in range(21):
        n, r = k + 1, 6 + k
        if n > ND:
            put(RO, r, ["L", "M", "AA", "N", "O", "P", "Q", "AB", "R", "S", "AC"], ["", "", 0, "", "", "", "", 0, "", "", 0])
            continue
        m = S0 + k if S0 else ""
        idx = max([i + 1 for i, l in enumerate(L) if l[0] == n], default=0)
        o, p, q = (xround(sum(l[c] for l in L if l[0] == n), 2) for c in (1, 2, 3))
        si = next((i for i, s in enumerate(S) if s[0] and m != "" and s[0] <= m < s[1]), None)
        slp = "" if m == "" else "Home" if n == ND else "No stay yet" if si is None else S[si][2]
        chk = "Long drive" if mx and p > mx else "Find a stay" if slp == "No stay yet" else "No driving" if not idx else "Good"
        bk = int(si is not None and n != ND and S[si][3])
        end = L[idx - 1][4] if idx else ""
        put(RO, r, ["L", "M", "AA", "N", "O", "P", "Q", "AB", "R", "S", "AC"], [n, m, idx, end, o, p, q, 0 if si is None else 94 - si, slp, chk, bk])
        days.append((n, m, idx, end, o, slp, chk))
        cov += si is not None and n != ND; bkd += bk
        tot = [tot[0] + o, tot[1] + p, tot[2] + q]
    tot = [xround(x, 2) for x in tot]
    put(RO, 27, "OPQ", tot)
    nights = max(0, ND - 1) if S0 else 0
    e[(RO, "AE4")], e[(RO, "AE5")], e[(RO, "AE6")] = cov, nights, bkd
    e[(ST, "B3")] = f"{cov} of {nights} nights have a place to stay, and {bkd} are booked."
    # things
    T = []
    for k, (w, _, d, ty, c, _, dn) in enumerate(data["things"]):
        kk = tkey(w)
        s = int(d) if kk and 1 <= N(d) < ND + 1 else 0
        u = 0 if not kk else 2 if on(dn) else 1
        v = r2(pos(c)) if u else 0
        i = S0 + s - 1 if s and S0 else ""
        x = "" if u != 1 or not s or (i != "" and i < TD) else s * 1000
        j = "" if not u else "Done" if u == 2 else ("Idea" if N(d) == 0 else "Check the day") if not s else "Planned" if i == "" else "Missed" if i < TD else "Today" if i == TD else "Tomorrow" if i == TD + 1 else f"In {i - TD} days"
        put(TH, 6 + k, "STUVIWXJ", [s, tkey(ty), u, v, i, x, "" if x == "" else x + k + 1, j])
        T.append((s, tkey(ty), u, v, w, i, x, j, k))
    for k, t in enumerate(G.TYPES + [None]):
        l = [x for x in T if t is None or x[1] == t.lower()]
        put(TH, 6 + k, "MNO", [sum(1 for x in l if x[2] and x[0]), sum(1 for x in l if x[2] == 2), xround(sum(x[3] for x in l if x[0]), 2)])
    tcost = e[(TH, "O12")]
    # fuel
    F = []
    od = [N(o) if N(o) > 0 and N(g) > 0 else 0 for _, _, o, g, _, _ in data["fuel"]]
    for k, (d, _, o, g, p, by) in enumerate(data["fuel"]):
        D(FU, f"B{6 + k}", d)
        s = od[k]
        t = max([x for x in od if x < s] + [odo if odo < s else 0]) if s else 0
        h = r2(g * p) if pos(g) and pos(p) else ""
        put(FU, 6 + k, "STHIJUV", [s, t, h, s - t if t else "", xround((s - t) / g, 1) if t else "", g if t else 0, who(by)])
        F.append((s - t if t else 0, g if t else 0, h, pos(g), who(by)))
    fm, fg, fc, gg = sum(x[0] for x in F), sum(x[1] for x in F), xround(sum(N(x[2]) for x in F), 2), sum(x[3] for x in F if x[2] != "")
    real = xround(fm / fg, 1) if fg else ""
    put(FU, 6, "MN", [tot[0], fm]); put(FU, 7, "MN", [xround(tot[0] / mpg, 1) if mpg else 0, xround(sum(x[3] for x in F), 1)]); put(FU, 8, "MN", [fuel, fc]); put(FU, 9, "MN", [pr, xround(fc / gg, 2) if gg else ""]); put(FU, 10, "MN", [mpg, real])
    e[(FU, "L12")] = "Log a fill-up to compare with your plan." if real == "" or not mpg else "Your car is doing better than planned." if real >= mpg else "Your car is using a bit more fuel than planned."
    # budget
    X = []
    for k, (d, _, c, a, by, fr) in enumerate(data["exp"]):
        D(BU, f"B{6 + k}", d)
        t, kf = who(by), tkey(fr)
        u = 0 if kf in ("", "everyone") else who(fr) or -1
        v = int(isnum(a) and t > 0 and u >= 0)
        put(BU, 6 + k, "STUV", [tkey(c), t, u, v])
        X.append((tkey(c), t, u, v, N(a)))
    B = 0
    for k, (c, b) in enumerate(data["cats"] + [("Fuel", data["fuelb"])]):
        kk = tkey(c)
        s = fc if k == 8 else xround(sum(x[4] for x in X if x[0] == kk), 2)
        put(BU, 6 + k, "KLM", [s, xround(pos(b) - s, 2), bar10(s / b) if pos(b) else ""] if kk else [""] * 3)
        B += pos(b)
    B, sp = xround(B, 2), xround(sum(x[4] for x in X) + fc, 2)
    left = xround(B - sp, 2)
    put(BU, 15, "JKLM", [B, sp, left, bar10(sp / B) if B else ""])
    tl = xround(tot[2] - fuel, 2)
    for r, v in zip(range(18, 23), [fuel, tl, tc, tcost, xround(fuel + tl + tc + tcost, 2)]):
        e[(BU, f"J{r}")] = v
    # split
    ev = xround(sum(x[4] for x in X if x[3] and x[2] == 0) + sum(N(x[2]) for x in F if x[4]), 2)
    e[(SP, "U4")] = ev
    bal, TC, TS = [], 0, 0
    for k in range(8):
        r, i = 6 + k, k + 1
        e[(SP, f"B{r}")] = trim(data["trav"][k])
        if not K[k]:
            put(SP, r, "CDEF", [""] * 4); bal.append(0); continue
        p = xround(sum(x[4] for x in X if x[3] and x[1] == i) + sum(N(x[2]) for x in F if x[4] == i), 2)
        s = xround(ev / np_ + sum(x[4] for x in X if x[3] and x[2] == i), 2)
        b = xround(p - s, 2)
        put(SP, r, "CDEF", [p, s, b, f"Gets back ${dd(b)}" if b >= .05 else f"Owes ${dd(-b)}" if b <= -.05 else "All square"])
        bal.append(b); TC += p; TS += s
    TC, TS = xround(TC, 2), xround(TS, 2)
    miss = xround(sp - TC, 2)
    put(SP, 14, "CD", [TC, TS]); put(SP, 16, "CD", [miss, "Every cost is in the split." if miss == 0 else "Add a Paid by name to the red cells on Budget and Fuel."])
    first = 0
    for j in range(7):
        for k in range(8):
            e[(SP, f"{G.col(13 + j)}{6 + k}")] = bal[k]
        hi, lo = max(bal), min(bal)
        amt = xround(min(hi, -lo), 2) if hi >= .05 and lo <= -.05 else 0
        a, b = (bal.index(lo), bal.index(hi)) if amt else (-1, -1)
        put(SP, 6 + j, "UVWHIJ", [amt, a + 1, b + 1] + ([trim(data["trav"][a]), trim(data["trav"][b]), amt] if amt else [""] * 3))
        first = first or amt
        bal = [xround(x + (amt if k == a else 0) - (amt if k == b else 0), 2) for k, x in enumerate(bal)]
    e[(SP, "H13")] = "Do these payments and you're all even." if first else "Log a cost to begin." if TC == 0 else "All square. Nobody owes anything."
    # packing
    stt = lambda n, d: 0 if blankish(n) else 2 if on(d) else 1
    P = []
    for k, (n, _, g, d) in enumerate(data["pack"]):
        P.append((stt(n, d), tkey(g)))
        put(PK, 6 + k, "ST", P[-1])
    C = [stt(n, d) for n, d in data["car"]]
    for k, c in enumerate(C):
        e[(PK, f"U{6 + k}")] = c
    for k, g in enumerate(data["groups"]):
        kk = tkey(g)
        a, b = (sum(1 for p in P if p[1] == kk and p[0] >= m) if kk else 0 for m in (1, 2))
        put(PK, 6 + k, "VWKL", [a, b, f"{b} of {a}" if kk else "", bar10(b / a) if a else ""])
    n2 = lambda l: f"{sum(1 for x in l if x == 2)} of {sum(1 for x in l if x)}"
    e[(PK, "B3")] = f"{n2([p[0] for p in P])} things packed. {n2(C)} car checks done."
    # dashboard
    now = ymd(TD)
    dn = TD - S0 + 1 if S0 and ND else 0
    ph = 0 if not S0 or not ND else 1 if dn < 1 else 3 if dn > ND else 2
    lng, need = sum(1 for d in days if d[6] == "Long drive"), nights - cov
    e[(DS, "B3")] = ("Hello! " if not nm else f"Hello, {nm}! ") + (trim(data["trip"]) + ", " if not blankish(data["trip"]) else "") + f"{now:%B} {now.day}, {now.year}"
    for c, v in zip(("R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [dn, lng, ph, need, ["-", f"{S0 - TD} day{'' if S0 - TD == 1 else 's'} to go", f"Day {dn} of {ND}", "Home again"][ph], tot[0], tot[1], f"{bkd} of {nights}", B, sp, left, fc]):
        e[(DS, c)] = v
    if ph == 0: m = "Add your first day and number of days on Setup."
    elif ph == 3: m = f"Welcome home! {xround(tot[0], 0):,.0f} miles of memories."
    elif left < 0: m = "You're over budget. Have a look at Budget."
    elif need > 0: m = f"{need} night{' still needs' if need == 1 else 's still need'} a place to stay. See Stays."
    elif lng: m = f"{lng} day{' is' if lng == 1 else 's are'} longer than your driving limit. See Route."
    elif ph == 1: m = "All planned. Enjoy the countdown!"
    else: m = "No driving today. Enjoy it!" if not days[dn - 1][2] else f"Next stop: {days[dn - 1][3]}. Drive safe!"
    e[(DS, "B13")] = m
    nx = sorted((t for t in T if t[6] != ""), key=lambda t: (t[0], t[8]))
    for k in range(9):
        r, n = 17 + k, (dn if ph == 2 else 1) + k
        d = days[n - 1] if ph != 3 and n <= ND else None
        put(DS, r, "SBCDE", [n, d[3] if d[2] else "No driving", f"Day {n}" + (f", {ymd(d[1]):%b} {ymd(d[1]).day}" if S0 else ""), d[4], d[5]] if d else [0, "", "", "", ""])
        t = nx[k] if k < len(nx) else None
        put(DS, r, "TGHI", [t[8] + 1, t[4], t[5], t[7]] if t else [0, "", "", ""])
    return e


