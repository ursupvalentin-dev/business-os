def model(data):
    e = {}
    SET, MT, IT, ME, CU, ML, SA, MO, DS = G.SET_T, G.MT_T, G.PI_T, G.ME_T, G.CU_T, G.ML_T, G.SA_T, G.MO_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    r4 = lambda v: xround(v, 4)
    usd = lambda v: f"${v:,.2f}"
    def D(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v) or 0
    def put(tab, r, cols, vals):
        for c, v in zip(cols, vals):
            e[(tab, f"{c}{r}")] = v
    def find(k, keys):
        return keys.index(k) + 1 if k and k in keys else 0
    nm = trim(data["name"])
    TD = math.floor(D(SET, "C6", data["today"]) or serial(TODAY))
    YR = math.floor(data["year"]) if N(data["year"]) >= 1900 else ymd(TD).year
    PAY, MAR = pos(data["pay"]), pos(data["mar"])
    END = min(.99, max(0, data["end"])) if isnum(data["end"]) else -1
    PACK, WS, KEEP, FEE, FIX = pos(data["pack"]), min(1, pos(data["ws"])), min(1, pos(data["keep"])), min(1, pos(data["ch"][0][1])), pos(data["ch"][0][2])
    for i, v in enumerate([nm, TD, YR, PAY, MAR, END, PACK, WS, KEEP, FEE, FIX]):
        e[(SET, f"R{4 + i}")] = v
    ck = [tkey(c[0]) for c in data["ch"]]
    for k, c in enumerate(ck):
        e[(SET, f"S{G.CH0 + k}")] = c
    e[(SET, "B15")] = "Your fees and profit add up to almost the whole price. Lower one of them." if xround(FEE + MAR, 6) >= .95 else ""
    def up(x):
        if END < 0: return r2(x)
        b = math.floor(x) + END
        return r2(b + (1 if r2(b) < r2(x) else 0))
    uk, dk = [tkey(x[0]) for x in data["mats"]], [tkey(x[0]) for x in data["items"]]
    uc = [r4(pos(x[4]) / x[3]) if N(x[3]) > 0 else 0 for x in data["mats"]]
    cost = lambda i: uc[i - 1] if i else 0
    P = []
    for k, row in enumerate(data["items"]):
        n, mi, ex, price = row[0], *row[9:]
        ms = [(row[1 + 2 * i], row[2 + 2 * i]) for i in range(4)]
        ids = [find(tkey(a), uk) for a, _ in ms]
        bad = [i + 1 for i in range(4) if not ids[i] and (i == 0 or tkey(ms[i][0]))]
        ok = int(bool(dk[k]) and not bad and N(ms[0][1]) > 0 and N(mi) > 0)
        qs = [pos(b) for _, b in ms]
        mc, tm = (r2(sum(q * cost(i) for q, i in zip(qs, ids))), r2(mi / 60 * PAY)) if ok else ("", "")
        t = r2(mc + tm + pos(ex)) if ok else ""
        X = 0 if not ok or xround(1 - FEE - MAR, 6) < .05 else (t + FIX + PACK) / (1 - FEE - MAR)
        M = up(X) if X else ""
        Y = 0 if not dk[k] else price if N(price) > 0 else N(M)
        w = r2(Y * (1 - WS)) if Y else ""
        s = r2(Y * (1 - FEE) - FIX - PACK - t) if ok and Y else ""
        O_ = xround(s / Y, 3) if s != "" else ""
        ph = r2((s + tm) / mi * 60) if s != "" else ""
        st = "" if not dk[k] else f"Check material {bad[0]}" if bad else "Add amounts and minutes" if not ok else "Add a price" if s == "" else "Losing money" if ph < 0 else "Below your pay" if s < 0 else "A little low" if O_ < MAR - .02 else "Good"
        put(IT, 6 + k, ["AA", "AB", "AC", "AD", "AE", "AF", "N", "O", "P", "AG", "Q", "AH", "R", "S", "T", "U", "V"], [dk[k], *ids, ok, mc, tm, t, X, M, Y, w, s, O_, ph, st])
        P.append(dict(n=n, ids=ids, qs=qs, mc=mc, tm=tm, t=t, AL=Y, mi=N(mi), ph=ph, st=st))
    L = []
    for k, (d, n, q, h) in enumerate(data["log"]):
        r = 6 + k
        t = D(ML, f"B{r}", d)
        s = find(tkey(n), dk)
        p = P[s - 1] if s else None
        U = pos(q) if s else 0
        T = (ymd(t).year * 100 + ymd(t).month if t else 1) if U else 0
        mu = r2(U * N(p["mc"])) if U else ""
        each = xround(h / U, 1) if U and N(h) > 0 else ""
        pl = p["mi"] if s else 0
        cmp = "" if N(each) == 0 or pl <= 0 else "Slower" if each > r4(pl * 1.1) else "Faster" if each < r4(pl * .9) else "On plan"
        hv = pos(h) / 60 if T else 0
        put(ML, r, "SUTFGHV", [s, U, T, mu, each, cmp, hv])
        L.append((s, U, T, N(mu), hv))
    # sales
    S = []
    for k, (d, o, n, q, price, sc, sp, w, sent) in enumerate(data["sales"]):
        r = 6 + k
        t = D(SA, f"B{r}", d)
        s = find(tkey(n), dk)
        T = find(tkey(w), ck) if tkey(w) else 1
        V = pos(q) if s else 0
        X = int(V > 0 and t > 0 and ymd(t).year == YR)
        W = ymd(t).month if X else 0
        if V:
            K = r2(V * (max(0, price) if isnum(price) else P[s - 1]["AL"]) + pos(sc))
            fe = r2(K * pos(data["ch"][T - 1][1]) + pos(data["ch"][T - 1][2])) if T else 0
            co = r2(V * N(P[s - 1]["t"]) + PACK + pos(sp))
            pf = r2(K - fe - co)
        else:
            K = fe = co = pf = ""
        y = (math.floor(t) if t else 99999) * 1000 + k + 1 if V > 0 and not on(sent) else ""
        z = r2(V * N(P[s - 1]["tm"])) if X else 0
        put(SA, r, "STVXWKLMNYZ", [s, T, V, X, W, K, fe, co, pf, y, z])
        S.append((s, T, V, X, W, N(K), N(fe), N(co), N(pf), y, k, z))
    # consignment
    Q = []
    for k, (store, piece, sent, e_, g, h, price, keep, paid) in enumerate(data["cust"]):
        r = 6 + k
        dd, pp = math.floor(D(CU, f"D{r}", sent)), D(CU, f"J{r}", paid)
        U = int(bool(tkey(store) or tkey(piece)))
        s = find(tkey(piece), dk)
        p = P[s - 1] if s else None
        T = ymd(pp).year * 100 + ymd(pp).month if s and pp else 0
        E, g, h = pos(e_), pos(g), pos(h)
        K = E - g - h if s else ""
        get = r2(g * (max(0, price) if isnum(price) else p["AL"]) * (1 - (min(1, max(0, keep)) if isnum(keep) else KEEP))) if s else ""
        pf = r2(get - g * N(p["t"])) if s else ""
        y = max(0, E - h) if s else 0
        st = "" if not U else "Check the piece" if not s else "Check the numbers" if K < 0 else ("Split the row" if K > 0 else "Paid") if T else "Money owed" if g > 0 else "Came back" if K == 0 else "Time to check in" if dd and TD - dd >= 60 else "At the store"
        v = ((0 if st == "Money owed" else 100000) + (dd or 99999)) * 1000 + k + 1 if st in ("Money owed", "Time to check in", "At the store") else ""
        W, X = (get, get - pf) if T else (0, 0)
        aa = r2(g * N(p["tm"])) if T else 0
        owe = get if st == "Money owed" else 0
        put(CU, r, ["U", "S", "T", "K", "L", "M", "Y", "N", "V", "W", "X", "Z", "AA"], [U, s, T, K, get, pf, y, st, v, W, X, owe, aa])
        Q.append(dict(T=T, W=W, N=N(pf), X=X, st=st, v=v, z=0, y=y, aa=aa, s=s, store=store, piece=piece, get=get, owe=owe))
    AG = []
    for k, p in enumerate(P):
        Z = sum(x[1] for x in L if x[0] == k + 1)
        mine = [x for x in S if x[0] == k + 1]
        AJ, AB, AC = sum(x[2] for x in mine) + sum(q["y"] for q in Q if q["s"] == k + 1), r2(sum(x[8] for x in mine if x[3])), sum(x[2] for x in mine if x[3])
        p["R"] = Z - AJ if dk[k] else ""
        p["Z"] = Z
        g = AB + (99 - k) / 1000000 if AC > 0 else ""
        put(IT, 6 + k, ["AI", "AJ", "W", "AK", "AL", "AM", "AN", "AO", "AP", "AQ"], [Z, AJ, p["R"], AB, AC, g] + [Z * q for q in p["qs"]])
        if g != "": AG.append((g, k, AB, AC))
    # materials
    F, so = [], 0
    for k, (n, ty, un, a, pr, pk, ro) in enumerate(data["mats"]):
        r = 6 + k
        e[(MT, f"S{r}")] = uk[k]
        if not uk[k]:
            put(MT, r, "IJKLMNT", [""] * 7); continue
        tot = pos(a) * pos(pk)
        u = xround(sum(p["Z"] * q for p in P for i, q in zip(p["ids"], p["qs"]) if i == k + 1), 1)
        lf = xround(tot - u, 1)
        st = "Add amount" if N(a) <= 0 else "Out" if lf <= 0 else "Low" if lf < N(ro) else "Good"
        w = r2(max(0, lf) * uc[k])
        t = xround(((max(-9, lf / tot) if tot else 0) + 10) * 100000, 0) * 1000 + k + 1
        put(MT, r, "IJKLMNT", [uc[k], u, lf, bar10(max(0, lf) / tot) if tot else "", st, w, t])
        F.append((t, n, lf, st)); so += w
    put(MT, G.UZ + 1, "BN", ["All your materials", r2(so)])
    # metal calculator
    m = data["me"]
    spot = dict(zip(("gold", "silver", "platinum"), map(pos, m["spot"])))
    mk, mw = [], []
    for k, (n, pu, fr) in enumerate(m["metals"]):
        sp = spot.get(tkey(fr), 0)
        w = r2(sp / 31.1035 * min(1, pu)) if tkey(n) and N(pu) > 0 and sp else ""
        put(ME, G.M0R + k, "STE", [tkey(n), sp, w])
        mk.append(tkey(n)); mw.append(N(w))
    ga = va = ya = 0
    for k, (n, mm, g, ad) in enumerate(m["rows"]):
        i = find(tkey(mm), mk)
        v = r2(g * mw[i - 1]) if i and N(g) > 0 else ""
        y = r2(v * max(0, 1 + N(ad))) if v != "" else ""
        put(ME, G.MWR + k, "SFG", [i, v, y])
        ga += pos(g); va += N(v); ya += N(y)
    put(ME, G.MZR + 1, "BDFG", ["Everything", r2(ga), r2(va), r2(ya)])
    # monthly
    e[(MO, "B3")] = f"Everything here is for {YR}. Change the year on Setup."
    T = [0] * 10
    for m in range(1, 13):
        A = [x for x in S if x[4] == m]
        B = [x for x in L if x[2] == YR * 100 + m]
        Cc = [x for x in Q if x["T"] == YR * 100 + m]
        sm = lambda i: sum(x[i] for x in A)
        E, Fe, Co = r2(sm(5) + sum(x["W"] for x in Cc)), r2(sm(6)), r2(sm(7) + sum(x["X"] for x in Cc))
        H = r2(E - Fe - Co)
        v = [sm(2), len(Cc), E, Fe, Co, H, r2(H + sm(11) + sum(x["aa"] for x in Cc)), sum(x[1] for x in B), xround(sum(x[4] for x in B) + sum(x["z"] for x in Cc), 1), xround(sum(x[3] for x in B), 2)]
        T = [a + b for a, b in zip(T, v)]
        put(MO, 5 + m, "CDEFGHIJKLUV", v + [v[2], v[6]])
    T = [r2(x) for x in T]
    put(MO, 18, "CDEFGHIJKL", T)
    AG.sort(reverse=True)
    for k in range(10):
        if k < len(AG):
            _, i, ab, ac = AG[k]
            v = [i + 1, P[i]["n"], ac, ab, r2(ab / ac), P[i]["ph"]]
        else: v = [0] + [""] * 5
        put(MO, 22 + k, "SBCDEF", v)
        if k < 7: put(DS, 29 + k, "GHI", v[1:4])
    for k in range(6):
        A = [x for x in S if x[1] == k + 1 and x[3]]
        a, b = r2(sum(x[5] for x in A)), r2(sum(x[8] for x in A))
        put(MO, 22 + k, "HIJK", [trim(data["ch"][k][0]), a, b, xround(b / a, 3) if a else ""] if ck[k] else ["", "", "", ""])
    Cc = [x for x in Q if x["T"] // 100 == YR]
    a, b = r2(sum(x["W"] for x in Cc)), r2(sum(x["N"] for x in Cc))
    put(MO, 28, "HIJK", ["Stores", a, b, xround(b / a, 3) if a else ""])
    # dashboard
    todo = sorted((x[9], x[10]) for x in S if x[9] != "")
    op = sorted((x["v"], k) for k, x in enumerate(Q) if x["v"] != "")
    owed = r2(sum(x["owe"] for x in Q))
    late, low, have = sum(p["st"] == "Losing money" for p in P), sum(f[3] in ("Low", "Out") for f in F), sum(1 for x in dk if x)
    dt = ymd(TD)
    for c, v in zip(("B3", "R4", "R5", "R6", "R7", "R8", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + f"{dt:%B} {dt.day}, {dt.year}", late, len(todo), low, have, owed, T[2], T[5], T[6], owed, sum(N(p["R"]) for p in P), T[8], T[9], low]):
        e[(DS, c)] = v
    pl = lambda n, a, b: f"{n} {a if n == 1 else b}"
    e[(DS, "B13")] = "Add your first piece on Pieces." if not have else pl(late, "piece is", "pieces are") + " losing money. See Pieces." if late else pl(len(todo), "order", "orders") + " to send. See the list below." if todo else f"Stores owe you {usd(owed)}. See the list below." if owed > 0 else pl(low, "material is", "materials are") + " running low. See Materials." if low else "All caught up. Time to make something!"
    F.sort()
    for k in range(9):
        r = 17 + k
        if k < len(op):
            x = Q[op[k][1]]
            put(DS, r, "SBCDE", [op[k][1] + 1, x["store"] or "", x["piece"] or "", x["get"], x["st"]])
        else: put(DS, r, "SBCDE", [0, "", "", "", ""])
        put(DS, r, "TGHI", [F[k][0] % 1000, *F[k][1:]] if k < len(F) else [0, "", "", ""])
    for k in range(7):
        r = 29 + k
        if k < len(todo):
            y, i = todo[k]
            x = data["sales"][i]
            put(DS, r, "SBCDE", [i + 1, x[2], x[1] or "", x[3], y // 1000 if y // 1000 != 99999 else "No date"])
        else: put(DS, r, "SBCDE", [0, "", "", "", ""])
    return e


