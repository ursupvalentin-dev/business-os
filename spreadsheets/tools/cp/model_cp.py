def model(data):
    e = {}
    SET, SI, GE, ME, SH, JO, BU, LO, DS = G.SET_T, G.SI_T, G.GE_T, G.ME_T, G.SH_T, G.JO_T, G.BU_T, G.LO_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    up = lambda x: math.ceil(xround(x, 4))
    def D(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v) or 0
    def put(tab, r, cols, vals):
        for c, v in zip(cols, vals):
            e[(tab, f"{c}{r}")] = v
    pl = lambda n, a, b=None: f"{n} {a if n == 1 else b or a + 's'}"
    TD = D(SET, "C6", data["today"]) or serial(TODAY)
    A, nm, Y = D(SET, "C8", data["arr"]), trim(data["name"]), ymd(TD).year
    NT = min(9, max(0, math.floor(N(data["nights"]))))
    wat, wood, ice = pos(data["water"]), pos(data["wood"]), pos(data["ice"])
    K = [tkey(c[0]) for c in data["camp"]]
    P = sum(1 for k in K if k)
    kids = sum(1 for k, c in zip(K, data["camp"]) if k and tkey(c[1])[:1] == "k")
    for i, v in enumerate([TD, nm, A, NT, P, wat, wood, ice, Y, kids]):
        e[(SET, f"R{4 + i}")] = v
    for i, k in enumerate(K):
        e[(SET, f"S{18 + i}")] = k
    bring = [up(wat * P * (NT + 1)), up(wood * NT), up(ice * (NT + 1))] if NT else [""] * 3
    put(SET, 28, "CD", [P, "Add names above." if not P else pl(P - kids, "adult") + " and " + pl(kids, "kid")])
    for r, v in zip((29, 30, 31, 32), bring + [A + NT if A and NT else ""]):
        e[(SET, f"C{r}")] = v
    # campsites
    S = []
    for k, row in enumerate(data["sites"]):
        s = int(bool(tkey(row[0])))
        S.append((s, sum(1 for x in row[4:9] if on(x)), max(0, row[3]) if s and isnum(row[3]) else "", row))
    prices = [x[2] for x in S if x[2] != "" and x[2] > 0]
    lo = min(prices, default=0)
    sc = [xround(8 * t + 8 * min(5, pos(row[9])) + (0 if u == "" else 20 if u == 0 else 20 * lo / u), 0) if s else "" for s, t, u, row in S]
    hi = max([x for x in sc if x != ""], default=-1)
    pick = next((k for k, (s, _, _, row) in enumerate(S) if s and on(row[10])), None)
    e[(SI, "U4")], e[(SI, "V4")], e[(SI, "W4")], e[(SI, "S3")] = lo, hi, 0 if pick is None else 15 - pick, 0 if pick is None else pick + 1
    stay = 0
    for k, (s, t, u, row) in enumerate(S):
        m = "" if u == "" else r2(u * NT)
        w = 15 - k if s and on(row[10]) else 0
        put(SI, 6 + k, "STUWMNO", [s, t, u, w, m, sc[k], "" if not s else "My pick" if w else "Top score" if sc[k] == hi else ""])
        if k == pick:
            stay = N(m)
    # gear
    GR = []
    for k, (n, g, _, q, h, p, c) in enumerate(data["gear"]):
        s = 0 if blankish(n) else 3 if on(p) else 2 if on(h) else 1
        u = r2(pos(c) * (q if N(q) > 0 else 1)) if s == 1 else 0
        put(GE, 6 + k, "STUVI", [s, tkey(g), u, k + 1 if s == 1 else "", ["", "Buy or borrow", "To pack", "Packed"][s]])
        GR.append((s, tkey(g), u, n))
    for k, g in enumerate(data["groups"] + [None]):
        kk = tkey(g)
        l = [x for x in GR if x[0] and (k == 8 or x[1] == kk)]
        a, b, c = len(l), sum(1 for x in l if x[0] == 3), sum(1 for x in l if x[0] == 1)
        put(GE, 6 + k, "LMNO", [a, b, c, bar10(b / a) if a else ""] if kk or k == 8 else [""] * 4)
    gbuy = xround(sum(x[2] for x in GR), 2)
    e[(GE, "L15")] = gbuy
    e[(GE, "B3")] = f"{b} of {a} things packed. " + (f"{c} still to buy or borrow." if c else "You have everything.")
    ga, gp, gb = a, b, c
    # meals
    todo = 0
    for k, m in enumerate(data["meals"]):
        d = k + 1 if NT and k <= NT else ""
        x = [int(d != "" and k > 0 and blankish(m[0])), int(d != "" and blankish(m[1])), int(d != "" and d != NT + 1 and blankish(m[2]))]
        n = sum(x)
        todo += n
        put(ME, 6 + k, "BCSTUI", [d, A + k if d != "" and A else "", *x, "" if d == "" else "All planned" if not n else "Add " + ("breakfast" if x[0] else "lunch" if x[1] else "dinner") + (" and more" if n > 1 else "")])
    e[(ME, "U4")] = todo
    e[(ME, "B3")] = "Add your nights on Setup to see each day." if not NT else "Every meal is planned." if not todo else pl(todo, "meal") + " still to plan."
    # shopping
    F = []
    keep = [x.lower() for x in G.KEEP]
    for k, (n, kp, each, tot, un, pr, got) in enumerate(data["shop"]):
        s = 0 if blankish(n) else 2 if on(got) else 1
        t = keep.index(tkey(kp)) + 1 if tkey(kp) in keep else 0
        u = r2(pos(pr)) if s else 0
        w = 0 if not s else tot if N(tot) > 0 else up(pos(each) * P)
        put(SH, 6 + k, "STUVWIJ", [s, t, u, k + 1 if s == 1 else "", w, trim(gfmt(w) + " " + tx(un)) if w and blankish(un) is False else gfmt(w) + " " if w else "", ["", "To buy", "Got it"][s]])
        F.append((s, t, u, n))
    e[(SH, "B3")] = f"Amounts per person are for {pl(P, 'camper')}."
    for k in range(5):
        l = [x for x in F if x[0] and (k == 4 or x[1] == k + 1)]
        put(SH, 6 + k, "MNO", [len(l), sum(1 for x in l if x[0] == 2), xround(sum(x[2] for x in l), 2)])
    fa, fg, fp = len(l), sum(1 for x in l if x[0] == 2), xround(sum(x[2] for x in l), 2)
    e[(SH, "O11")] = xround(fp / P, 2) if P else ""
    for r, v in zip((14, 15, 16), bring):
        e[(SH, f"O{r}")] = v
    # jobs
    J = []
    when = [x.lower() for x in G.WHEN]
    for k, (w, n, who, dn) in enumerate(data["jobs"]):
        s = 0 if blankish(n) else 2 if on(dn) else 1
        t = when.index(tkey(w)) + 1 if tkey(w) in when else 5
        put(JO, 6 + k, "STUV", [s, t, tkey(who), t * 1000 + k + 1 if s == 1 else ""])
        J.append((s, t, tkey(who), k, n, tx(w), tx(who)))
    def line(r, l, show=True):
        a, b = sum(1 for x in l if x[0]), sum(1 for x in l if x[0] == 2)
        put(JO, r, "HIJ", [a, b, bar10(b / a) if a else ""] if show else [""] * 3)
        return a, b
    for k in range(4):
        line(6 + k, [x for x in J if x[1] == k + 1])
    a, b = line(10, J)
    e[(JO, "B3")] = f"{b} of {a} jobs done."
    for k in range(8):
        e[(JO, f"G{14 + k}")] = trim(data["camp"][k][0])
        line(14 + k, [x for x in J if x[2] == K[k]], bool(K[k]))
    # budget
    X = [(tkey(c), N(v)) for _, _, c, v in data["exp"]]
    for k, (d, _, c, _) in enumerate(data["exp"]):
        D(BU, f"B{6 + k}", d)
        e[(BU, f"S{6 + k}")] = tkey(c)
    for k, (c, bd) in enumerate(data["cats"]):
        kk = tkey(c)
        s = xround(sum(x[1] for x in X if x[0] == kk), 2)
        put(BU, 6 + k, "IJK", [s, xround(pos(bd) - s, 2), bar10(s / bd) if pos(bd) else ""] if kk else [""] * 3)
    B, sp = xround(sum(pos(c[1]) for c in data["cats"]), 2), xround(sum(x[1] for x in X), 2)
    left = xround(B - sp, 2)
    put(BU, 14, "HIJK", [B, sp, left, bar10(sp / B) if B else ""])
    for r, v in zip((17, 18, 19, 20, 22, 23), [stay, fp, gbuy, xround(stay + fp + gbuy, 2), xround(sp / P, 2) if P else "", xround(sp / NT, 2) if NT else ""]):
        e[(BU, f"H{r}")] = v
    # log
    L = []
    for k, (d, n, _, nt, _, c, rt, _) in enumerate(data["log"]):
        dd = D(LO, f"B{6 + k}", d)
        s = ymd(dd).year if dd and tkey(n) else 0
        t, u = (pos(nt), pos(c)) if s else (0, 0)
        v = min(5, rt) * 1000000 + int(t) * 1000 + 40 - k if s and N(rt) > 0 else ""
        put(LO, 6 + k, "STUV", [s, t, u, v])
        L.append((s, t, u, v, n, rt, k))
    for k in range(6):
        y = Y - 5 + k
        l = [x for x in L if x[0] == y]
        put(LO, 6 + k, "KLMN", [y, len(l), sum(x[1] for x in l), xround(sum(x[2] for x in l), 2)])
    ny = sum(x[1] for x in l)
    tn, tc = sum(x[1] for x in L), xround(sum(x[2] for x in L), 2)
    put(LO, 12, "LMN", [sum(1 for x in L if x[0]), tn, tc])
    e[(LO, "N13")] = xround(tc / tn, 2) if tn else ""
    fav = sorted((x for x in L if x[3] != ""), key=lambda x: -x[3])
    for k in range(5):
        x = fav[k] if k < len(fav) else None
        put(LO, 17 + k, "WKLMN", [x[6] + 1, x[4], x[0], x[1], "★" * max(1, int(xround(min(5, x[5]), 0)))] if x else [0, "", "", "", ""])
    # dashboard
    now = ymd(TD)
    dn = TD - A + 1 if A and NT else 0
    ph = 0 if not A or not NT else 1 if dn < 1 else 3 if dn > NT + 1 else 2
    buy, pack = gb + fa - fg, ga - gp - gb
    e[(DS, "B3")] = ("Hello! " if not nm else f"Hello, {nm}! ") + (trim(data["trip"]) + ", " if not blankish(data["trip"]) else "") + f"{now:%B} {now.day}, {now.year}"
    for c, v in zip(("R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [dn, buy, ph, pack, ["-", pl(A - TD, "day") + " to go", f"Day {dn} of {NT + 1}", "Home again"][ph], f"{gp} of {ga}", f"{fg} of {fa}", todo, B, sp, left, ny]):
        e[(DS, c)] = v
    if ph == 0: m = "Add your arrival day and nights on Setup."
    elif ph == 3: m = "Welcome back! Add this trip to your Trip Log."
    elif ph == 2:
        din = data["meals"][dn - 1][2]
        m = "Last day. Go through the Leaving jobs before you drive off." if dn == NT + 1 else f"Day {dn}. " + ("Enjoy the campfire!" if blankish(din) else f"Dinner tonight: {trim(din)}.")
    elif left < 0: m = "You're over budget. Have a look at Budget."
    elif buy: m = pl(buy, "thing") + " still to buy. See the list below."
    elif todo: m = pl(todo, "meal") + " still to plan. See Meals."
    elif pack: m = pl(pack, "thing") + " still to pack. See Gear."
    else: m = "All packed. Time to go!"
    e[(DS, "B13")] = m
    nj = sorted((x for x in J if x[0] == 1), key=lambda x: (x[1], x[3]))
    g1, s1 = [(k + 1, x) for k, x in enumerate(GR) if x[0] == 1], [(k + 1, x) for k, x in enumerate(F) if x[0] == 1]
    for k in range(9):
        r = 17 + k
        x = nj[k] if k < len(nj) else None
        put(DS, r, "SBDE", [x[3] + 1, x[4], x[5], x[6]] if x else [0, "", "", ""])
        i = k - len(g1)
        if i < 0: v = [g1[k][0], 0, g1[k][1][3], g1[k][1][2], "Gear"]
        elif i < len(s1): v = [0, s1[i][0], s1[i][1][3], s1[i][1][2], "Shopping"]
        else: v = [0, 0, "", "", ""]
        put(DS, r, "TUGHI", v)
    return e


def gfmt(v):
    return str(int(v)) if float(v).is_integer() else repr(v)


