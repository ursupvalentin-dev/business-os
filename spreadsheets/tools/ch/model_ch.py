def model(data):
    e = {}
    SET, YR_, IT, PC, CU, ML, SA, MO, DS = G.SET_T, G.YR_T, G.IT_T, G.PC_T, G.CU_T, G.ML_T, G.SA_T, G.MO_T, G.DASH_T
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
    PACK, FEE, FIX = pos(data["pack"]), min(1, pos(data["ch"][0][1])), pos(data["ch"][0][2])
    for i, v in enumerate([nm, TD, YR, PAY, MAR, END, PACK, FEE, FIX]):
        e[(SET, f"R{4 + i}")] = v
    ck = [tkey(c[0]) for c in data["ch"]]
    for k, c in enumerate(ck):
        e[(SET, f"S{G.CH0 + k}")] = c
    e[(SET, "B13")] = "Your fees and profit add up to almost the whole price. Lower one of them." if xround(FEE + MAR, 6) >= .95 else ""
    def up(x):
        if END < 0: return r2(x)
        b = math.floor(x) + END
        return r2(b + (1 if r2(b) < r2(x) else 0))
    uk, dk = [tkey(x[0]) for x in data["yarn"]], [tkey(x[0]) for x in data["items"]]
    uc = [r4(pos(x[4]) / x[3]) if N(x[3]) > 0 else 0 for x in data["yarn"]]
    cost = lambda i: uc[i - 1] if i else 0
    P = []
    for k, (n, a, ya, b, yb, h, ex, price) in enumerate(data["items"]):
        u, v = find(tkey(a), uk), find(tkey(b), uk)
        o2 = v > 0 or not tkey(b)
        ok = int(bool(dk[k]) and u > 0 and o2 and N(ya) > 0 and N(h) > 0)
        yc, tm = (r2(ya * cost(u) + pos(yb) * cost(v)), r2(h * PAY)) if ok else ("", "")
        t = r2(yc + tm + pos(ex)) if ok else ""
        X = 0 if not ok or xround(1 - FEE - MAR, 6) < .05 else (t + FIX + PACK) / (1 - FEE - MAR)
        M = up(X) if X else ""
        Y = 0 if not dk[k] else price if N(price) > 0 else N(M)
        Nn = r2(Y * (1 - FEE) - FIX - PACK - t) if ok and Y else ""
        O_ = xround(Nn / Y, 3) if Nn != "" else ""
        ph = r2((Nn + tm) / h) if Nn != "" else ""
        st = "" if not dk[k] else "Check yarn 1" if not u else "Check yarn 2" if not o2 else "Add yards and hours" if not ok else "Add a price" if Nn == "" else "Losing money" if ph < 0 else "Below your pay" if Nn < 0 else "A little low" if O_ < MAR - .02 else "Good"
        put(IT, 6 + k, "TUVWJKLXMYNOPQ", [dk[k], u, v, ok, yc, tm, t, X, M, Y, Nn, O_, ph, st])
        P.append(dict(n=n, u=u, v=v, ok=ok, yc=yc, tm=tm, t=t, M=M, AL=Y, h=h, ex=pos(ex), ya=pos(ya), yb=pos(yb), ph=ph))
    L = []
    for k, (d, n, q, h) in enumerate(data["log"]):
        r = 6 + k
        t = D(ML, f"B{r}", d)
        s = find(tkey(n), dk)
        p = P[s - 1] if s else None
        U = pos(q) if s else 0
        T = (ymd(t).year * 100 + ymd(t).month if t else 1) if U else 0
        yd = xround(U * (p["ya"] + p["yb"]), 0) if U else ""
        each = r2(h / U) if U and N(h) > 0 else ""
        pl = N(p["h"]) if s else 0
        cmp = "" if N(each) == 0 or pl <= 0 else "Slower" if each > r4(pl * 1.1) else "Faster" if each < r4(pl * .9) else "On plan"
        hv = pos(h) if T else 0
        put(ML, r, "SUTFGHIV", [s, U, T, yd, r2(U * N(p["yc"])) if U else "", each, cmp, hv])
        L.append((s, U, T, N(yd), hv))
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
    AG = []
    for k, p in enumerate(P):
        Z = sum(x[1] for x in L if x[0] == k + 1)
        mine = [x for x in S if x[0] == k + 1]
        AA, AB, AC = sum(x[2] for x in mine), r2(sum(x[8] for x in mine if x[3])), sum(x[2] for x in mine if x[3])
        p["R"] = Z - AA if dk[k] else ""
        p["Z"] = Z
        g = AB + (99 - k) / 1000000 if AC > 0 else ""
        put(IT, 6 + k, ["Z", "AA", "R", "AB", "AC", "AD", "AE", "AF"], [Z, AA, p["R"], AB, AC, g, Z * p["ya"], Z * p["yb"]])
        if g != "": AG.append((g, k, AB, AC))
    # custom orders
    Q = []
    for k, (who, what, due, yn, yd, h, ex, price, paid, fin) in enumerate(data["cust"]):
        r = 6 + k
        dd, ff = D(CU, f"D{r}", due), D(CU, f"K{r}", fin)
        U = int(bool(tkey(who) or tkey(what)))
        s = find(tkey(yn), uk)
        T = ymd(ff).year * 100 + ymd(ff).month if U and ff else 0
        c = r2(pos(yd) * cost(s) + pos(h) * PAY + pos(ex)) if U else ""
        m = "" if not U or not c or xround(1 - MAR, 6) < .05 else up((c + PACK) / (1 - MAR))
        W = pos(price) if U else 0
        nn = r2(W - c - PACK) if W else ""
        X = c + PACK if W else 0
        ow = r2(max(0, W - pos(paid))) if U else ""
        dd = math.floor(dd)
        st = "" if not U else ("Money owed" if ow > 0 else "Done") if T else "No due date" if not dd else "Late" if dd < TD else "Today" if dd == TD else "This week" if dd <= TD + 7 else "Later"
        v = (dd or 99999) * 1000 + k + 1 if U and not T else ""
        y, z = (pos(yd), pos(h)) if T else (0, 0)
        aa = r2(z * PAY) if W else 0
        put(CU, r, ["U", "S", "T", "L", "M", "W", "N", "X", "O", "P", "V", "Y", "Z", "AA"], [U, s, T, c, m, W, nn, X, ow, st, v, y, z, aa])
        Q.append(dict(T=T, W=W, N=N(nn), X=X, st=st, v=v, y=y, z=z, aa=aa, s=s, who=who, what=what, dd=dd))
    # yarn
    F, sj, sk, sl, so = [], 0, 0, 0, 0
    for k, (n, fb, wt, a, pr, pk, ro) in enumerate(data["yarn"]):
        r = 6 + k
        e[(YR_, f"S{r}")] = uk[k]
        if not uk[k]:
            put(YR_, r, "IJKLMNOT", [""] * 8); continue
        tot = pos(a) * pos(pk)
        u = xround(sum(p["Z"] * p["ya"] for p in P if p["u"] == k + 1) + sum(p["Z"] * p["yb"] for p in P if p["v"] == k + 1) + sum(q["y"] for q in Q if q["s"] == k + 1), 0)
        lf = xround(tot - u, 0)
        sn = xround(max(0, lf) / a, 1) if N(a) > 0 else 0
        st = "Add yards" if N(a) <= 0 else "Out" if lf <= 0 else "Low" if lf < N(ro) else "Good"
        w = r2(max(0, lf) * uc[k])
        t = xround(((max(-9, lf / tot) if tot else 0) + 10) * 100000, 0) * 1000 + k + 1
        put(YR_, r, "IJKLMNOT", [uc[k], u, lf, sn, bar10(max(0, lf) / tot) if tot else "", st, w, t])
        F.append((t, n, lf, st)); sj += u; sk += lf; sl += sn; so += w
    put(YR_, G.UZ + 1, "BJKLO", ["Your whole stash", sj, sk, r2(sl), r2(so)])
    # price check
    q = data["p"]
    i = find(tkey(q["i"]), dk)
    p = P[max(1, i) - 1]
    ok = p["ok"] if i else 0
    x7 = p["yc"] + p["ex"] if ok else 0
    for r, v in zip((5, 6, 7, 8), (i, ok, x7, p["h"] if ok else 0)):
        e[(PC, f"S{r}")] = v
    ws = [N(p["M"]), r2((p["ya"] + p["yb"]) * pos(q["y"]) + x7), r2(p["yc"] * pos(q["m"]) + p["ex"]), pos(q["o"]), p["AL"]] if ok else [0] * 5
    for k, (n, c) in enumerate(zip(["Pay for your time", "By the yard", "Yarn cost times", "What others charge", "Your price now"], ws)):
        d = r2(c * (1 - FEE) - FIX - PACK - p["t"]) if c else ""
        h = r2((d + p["tm"]) / p["h"]) if c else ""
        put(PC, 13 + k, "BCDEF", [n, c, d, h, "" if not c else "Losing money" if h < 0 else "Below your pay" if d < 0 else "Pays you well"])
    e[(PC, "B10")] = "Pick an item from your list." if not i else "Finish this item on the Items tab first." if not ok else "Add a price on the Items tab." if not c else f"Your price pays you {usd(h) if h >= 0 else '-' + usd(-h)} an hour. " + ("That covers your pay." if d >= 0 else f"You wanted {usd(PAY)}.")
    e[(PC, "C21")] = math.ceil(xround(r4((p["t"] + FIX + PACK) / (1 - FEE)) * 100, 6)) / 100 if ok and 1 - FEE >= .05 else ""
    e[(PC, "C22")] = xround(max(0, c * (1 - FEE) - FIX - PACK - x7) / PAY, 1) if c and PAY else ""
    e[(PC, "C23")], e[(PC, "C24")] = (p["h"], x7) if ok else ("", "")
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
        v = [sm(2), len(Cc), E, Fe, Co, H, r2(H + sm(11) + sum(x["aa"] for x in Cc)), sum(x[1] for x in B) + len(Cc), xround(sum(x[4] for x in B) + sum(x["z"] for x in Cc), 1), xround(sum(x[3] for x in B) + sum(x["y"] for x in Cc), 0)]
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
    put(MO, 28, "HIJK", ["Custom orders", a, b, xround(b / a, 3) if a else ""])
    # dashboard
    todo = sorted((x[9], x[10]) for x in S if x[9] != "")
    op = sorted((x["v"], k) for k, x in enumerate(Q) if x["v"] != "")
    late, low, have = sum(x["st"] == "Late" for x in Q), sum(f[3] in ("Low", "Out") for f in F), sum(1 for x in dk if x)
    dt = ymd(TD)
    for c, v in zip(("B3", "R4", "R5", "R6", "R7", "R8", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + f"{dt:%B} {dt.day}, {dt.year}", late, len(todo), low, have, len(op), T[2], T[5], T[6], len(op), sum(N(p["R"]) for p in P), T[8], T[9], low]):
        e[(DS, c)] = v
    pl = lambda n, a, b: f"{n} {a if n == 1 else b}"
    e[(DS, "B13")] = "Add your first item on Items." if have + len(op) == 0 else pl(late, "custom order is", "custom orders are") + " late. See the list below." if late else pl(len(todo), "order", "orders") + " to send. See the list below." if todo else pl(low, "yarn is", "yarns are") + " running low. See Yarn Stash." if low else "All caught up. Time to crochet!"
    F.sort()
    for k in range(9):
        r = 17 + k
        if k < len(op):
            x = Q[op[k][1]]
            put(DS, r, "SBCDE", [op[k][1] + 1, x["who"] or "", x["what"] or "", x["dd"] or "-", x["st"]])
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


