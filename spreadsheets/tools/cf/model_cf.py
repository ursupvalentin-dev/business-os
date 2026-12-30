def model(data):
    e = {}
    SET, PR, FA, SL, BP, PK, CB, MO, DS = G.SET_T, G.PR_T, G.FA_T, G.SL_T, G.BP_T, G.PK_T, G.CB_T, G.MO_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    r1 = lambda v: xround(v, 1)
    whole = lambda v: f"${xround(v, 0):,.0f}"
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
    nm = trim(data["name"])
    TD = math.floor(D(SET, "C6", data["today"]) or serial(TODAY))
    YR = math.floor(data["year"]) if N(data["year"]) >= 1900 else ymd(TD).year
    FEE, MILE, PACK, GOAL, WANT, SOON = min(1, pos(data["fee"])), pos(data["mile"]), pos(data["pack"]), pos(data["goal"]), pos(data["want"]), math.floor(pos(data["soon"]))
    for i, v in enumerate([nm, TD, YR, FEE, MILE, PACK, GOAL, WANT, SOON]):
        e[(SET, f"R{4 + i}")] = v
    pk, fk = [tkey(x[0]) for x in data["prod"]], [tkey(x[1]) for x in data["fairs"]]
    FD, FT = [], []
    names = [x.lower() for x in G.STAT]
    for k, x in enumerate(data["fairs"]):
        FD.append((D(FA, f"B{6 + k}", x[0]), D(FA, f"J{6 + k}", x[8])))
        ks = tkey(x[3])
        FT.append(0 if not fk[k] else 3 if not ks else names.index(ks) + 1 if ks in names else 9)
    # sales
    S = []
    for k, (a, b, q, p, pay) in enumerate(data["sales"]):
        s, t = find(tkey(a), fk), find(tkey(b), pk)
        st = FT[s - 1] if s else None
        U = pos(q) if s and t and st in (3, 4) else 0
        kp = tkey(pay)
        W = 1 if not kp else {"cash": 1, "card": 2, "app": 3}.get(kp, 3)
        if U:
            pr = data["prod"][t - 1]
            g = r2(U * (max(0, p) if isnum(p) else pos(pr[3])))
            h = r2(g * FEE) if W == 2 else 0
            i = r2(U * (pos(pr[2]) + PACK))
            j = r2(g - h - i)
            V = ymd(FD[s - 1][0]).year * 100 + ymd(FD[s - 1][0]).month if FD[s - 1][0] else 0
        else: g = h = i = j = ""; V = 0
        X = U if st == 4 else 0
        c = "" if not tkey(a) and not tkey(b) else "Check the fair" if not s else "Check the product" if not t else "Mark the fair Done" if st not in (3, 4) else "Add how many" if not U else "Good"
        put(SL, 6 + k, "STUWGHIJVXYZK", [s, t, U, W, g, h, i, j, V, X, N(g), N(j), c])
        S.append(dict(s=s, t=t, U=U, W=W, g=N(g), h=N(h), i=N(i), j=N(j), V=V, X=X))
    # products
    P = []
    for k, (n, kind, co, p, md, el, lo) in enumerate(data["prod"]):
        m = [x for x in S if x["t"] == k + 1]
        o = pk[k]
        I = r2(p * (1 - FEE) - pos(co) - PACK) if o and N(p) > 0 else ""
        J = xround(I / p, 3) if I != "" else ""
        K = sum(x["U"] for x in m) if o else ""
        L = pos(md) - pos(el) - K if o else ""
        M, NN = (r2(sum(x["g"] for x in m)), r2(sum(x["j"] for x in m))) if o else ("", "")
        st = "" if not o else "Add a price" if I == "" else "Losing money" if I < 0 else "Check the count" if L < 0 else "Sold out" if L == 0 else "Make more" if L < N(lo) else "Good"
        T = NN + (G.NP - k) / 1000000 if N(K) > 0 else ""
        V = sum(x["X"] for x in m) if o else 0
        U = xround(L + 10000, 0) * 1000 + k + 1 if o else ""
        W = xround(V, 0) * 1000 + G.NP - k if o else ""
        put(PR, 6 + k, "SIJKLMNOTUVW", [o, I, J, K, L, M, NN, st, T, U, V, W])
        P.append(dict(n=n, K=K, L=L, N=NN, st=st, T=T, U=U, V=V, W=W, p=pos(p)))
    # fairs
    F = []
    for k, (d, n, w, st_, hr, bf, oc, mi, ap) in enumerate(data["fairs"]):
        m = [x for x in S if x["s"] == k + 1]
        T, (t, a) = FT[k], FD[k]
        V = int(T == 4 or (T == 3 and sum(x["U"] for x in m) > 0))
        U = ymd(t).year * 100 + ymd(t).month if V and t else 0
        W = r2(pos(bf) + pos(oc) + pos(mi) * MILE) if V else 0
        K, L = (r2(sum(x["g"] for x in m)), r2(W + sum(x["h"] + x["i"] for x in m))) if V else ("", "")
        M = r2(K - L) if V else ""
        H = r2(M / hr) if V and N(hr) > 0 else ""
        dd, aa = math.floor(t) - TD, math.floor(a) - TD
        if T == 0: o = ""
        elif T == 9: o = "Check the status"
        elif T == 5: o = "Not going"
        elif T == 2: o = "Waiting to hear"
        elif T == 1: o = "To apply" if not a else "Missed the date" if aa < 0 else "Apply soon" if aa <= SOON else "To apply"
        elif not t: o = "Add a date"
        elif T == 3: o = "Mark as Done" if dd < 0 else "Today" if dd == 0 else "Tomorrow" if dd == 1 else f"In {dd} days"
        else: o = "Add your sales" if K == 0 else "Lost money" if M < 0 else "Add your hours" if H == "" else "Go again" if H >= WANT else "Maybe"
        X = (math.floor(t) if t else 99999) * 1000 + k + 1 if T == 3 else ""
        Y = (math.floor(a) if a else 99999) * 1000 + k + 1 if T == 1 else ""
        Z = H + (G.NF - k) / 1000000 if N(K) > 0 and H != "" else ""
        put(FA, 6 + k, "STVUWKLMNOXYZ", [fk[k], T, V, U, W, K, L, M, H, o, X, Y, Z])
        F.append(dict(n=n, t=t, a=a, T=T, V=V, U=U, W=W, K=K, L=L, M=M, H=H, o=o, X=X, Y=Y, Z=Z, hr=pos(hr), bf=pos(bf), cost=r2(pos(bf) + pos(oc) + pos(mi) * MILE)))
    # planner
    b = data["b"]
    i = find(tkey(b["fair"]), fk)
    dn = [f["K"] for f in F if f["T"] == 4 and N(f["K"]) > 0]
    n6 = len(dn)
    avg = sum(dn) / n6 if n6 else 0
    tg = b["goal"] if N(b["goal"]) > 0 else avg
    sc = tg / avg if avg else 1
    ts = sum(x["g"] for x in S)
    mg = xround(sum(x["j"] for x in S) / ts, 4) if ts else 0
    f = F[i - 1] if i else None
    cost = f["cost"] if f else 0
    put(BP, 5, ["S"], [i])
    for r, v in zip(range(6, 12), (n6, avg, tg, sc, mg, cost)): e[(BP, f"S{r}")] = v
    be = r2(cost / mg) if f and mg > 0 else ""
    pf = r2(tg * mg - cost) if f and mg and tg else ""
    for k, v in enumerate([r2(f["bf"]) if f else "", r2(cost - r2(f["bf"])) if f else "", r2(mg) if mg else "", be, r2(tg) if tg else "", pf, r2(pf / f["hr"]) if pf != "" and f["hr"] > 0 else ""]):
        e[(BP, f"G{5 + k}")] = v
    R = sorted((int(p["W"]) for p in P if p["W"] != ""), reverse=True)
    more = 0
    for k in range(G.NB):
        r = G.B0 + k
        if k >= len(R):
            put(BP, r, "STBCDEFGH", [0, 0] + [""] * 7); continue
        j = G.NP + 1 - R[k] % 1000
        p = P[j - 1]
        t = p["V"] / n6 if n6 else 0
        br = math.ceil(xround(t * sc * (1 + pos(b["x"])), 6))
        hv = max(0, p["L"])
        mk = max(0, br - hv)
        h = "New, try a few" if t == 0 else "Make more" if mk > 0 else "Ready"
        more += h == "Make more"
        put(BP, r, "STBCDEFGH", [j, t, p["n"], r1(t), br, hv, mk, p["p"], h])
    e[(BP, "B12")] = "Pick a fair from your list." if not i else "Add some fair sales first. Then this fills in." if mg == 0 else "Your products cost more than you sell them for. See Products." if mg < 0 else f"You'd lose money here. You need about {whole(be)} in sales to break even." if N(pf) < 0 else f"You need about {whole(be)} in sales to break even. " + (pl(more, "product runs", "products run") + " short." if more else "Your stock is ready.")
    # packing
    cat = {c.lower(): [0, 0] for c in G.CATS}
    tot = [0, 0]
    for k, (c, n, q, tk) in enumerate(data["pack_"]):
        s = int(bool(tkey(n))); t = int(s and on(tk))
        put(PK, G.K0 + k, "STF", [s, t, "" if not s else "Packed" if t else "To pack"])
        x = cat.get(str(c or "").lower())
        if x: x[0] += s; x[1] += t
        tot[0] += s; tot[1] += t
    e[(PK, "S5")], e[(PK, "S6")] = tot
    e[(PK, "E5")] = bar10(tot[1] / tot[0]) if tot[0] else ""
    e[(PK, "B5")] = "Add what you need to bring." if not tot[0] else "All packed. Have a great fair!" if tot[0] == tot[1] else f"Packed {tot[1]} of {tot[0]}. {tot[0] - tot[1]} to go."
    vs = [cat[c.lower()] for c in G.CATS]
    vs.append([tot[0] - sum(x[0] for x in vs), tot[1] - sum(x[1] for x in vs)])
    for k, (c, (a, t)) in enumerate(zip(G.CATS + ["Everything else"], vs)):
        put(PK, G.K0 + k, "HIJK", [c, a, a - t, bar10(t / a) if a else ""])
    # cash box
    bi = [find(tkey(x[0]), fk) for x in data["box"]]
    tt = [0, 0, 0]
    for k, (n, st, ou, en) in enumerate(data["box"]):
        s = bi[k]
        c = r2(sum(x["g"] for x in S if x["s"] == s and x["W"] == 1)) if s else ""
        g = r2(pos(st) + c - pos(ou)) if s else ""
        h = r2(en - g) if s and isnum(en) else ""
        o = r2(sum(x["g"] for x in S if x["s"] == s and x["W"] > 1)) if s else ""
        put(CB, 6 + k, "SFGHIJ", [s, c, g, h, o, "" if not tkey(n) else "Check the fair" if not s else "Listed twice" if bi.count(s) > 1 else "Count your cash" if h == "" else "Matches" if h == 0 else "Over" if h > 0 else "Short"])
        tt = [a + N(b_) for a, b_ in zip(tt, (c, h, o))]
    put(CB, G.CZ + 1, "BFHI", ["All fairs"] + [r2(x) for x in tt])
    # monthly
    e[(MO, "B3")] = f"Everything here is for {YR}. Change the year on Setup."
    TT = [0] * 8
    def rest(r, v): put(MO, r, "CDEFGHIJKL", v + [r2(v[6] / v[7]) if v[7] else "", r2(v[2] / v[0]) if v[0] else ""])
    for m in range(1, 13):
        A, B = [x for x in S if x["V"] == YR * 100 + m], [x for x in F if x["U"] == YR * 100 + m]
        v = [len(B), sum(x["U"] for x in A)] + [r2(sum(x[c] for x in A)) for c in "ghi"] + [r2(sum(x["W"] for x in B))]
        v += [r2(v[2] - v[3] - v[4] - v[5]), r1(sum(x["hr"] for x in B))]
        rest(5 + m, v)
        put(MO, 5 + m, "UV", [v[2], v[6]])
        TT = [a + b_ for a, b_ in zip(TT, v)]
    TT = [r2(x) for x in TT]
    rest(18, TT)
    Z = sorted(((f_["Z"], k) for k, f_ in enumerate(F) if f_["Z"] != ""), reverse=True)
    for k in range(10):
        if k < len(Z):
            x = F[Z[k][1]]
            put(MO, 22 + k, "SBCDEFG", [Z[k][1] + 1, x["n"], math.floor(x["t"]) if x["t"] else "No date", x["K"], x["M"], x["H"], x["o"]])
        else: put(MO, 22 + k, "SBCDEFG", [0] + [""] * 6)
    ps = [r2(sum(x["g"] for x in S if x["W"] == w and x["V"] // 100 == YR)) for w in (1, 2, 3)]
    for k, n in enumerate(["Cash", "Card", "App or other"]):
        put(MO, 22 + k, "IJK", [n, ps[k], xround(ps[k] / sum(ps), 3) if sum(ps) else ""])
    # dashboard
    c = lambda *a: sum(x["o"] in a for x in F)
    past, ap, low, have, fix = c("Mark as Done", "Add your sales"), c("Apply soon"), sum(p["st"] in ("Make more", "Sold out") for p in P), sum(t > 0 for t in FT), c("Check the status", "Add a date", "Add your hours")
    dt = ymd(TD)
    for a, v in zip(("B3", "R4", "R5", "R6", "R7", "R8", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + f"{dt:%B} {dt.day}, {dt.year}", past, ap, low, have, fix, TT[2], TT[6], r2(TT[6] / TT[7]) if TT[7] else "-", xround(TT[2] / GOAL, 3) if GOAL else "-", TT[0], sum(t == 3 for t in FT), r2(TT[2] / TT[0]) if TT[0] else "-", low]):
        e[(DS, a)] = v
    e[(DS, "B13")] = "Add your first fair on Fairs." if not have else pl(fix, "fair needs", "fairs need") + " a fix. See the red cells on Fairs." if fix else pl(past, "past fair needs", "past fairs need") + " sales added or a Done." if past else pl(ap, "application is", "applications are") + " due soon. See the list below." if ap else pl(low, "product is", "products are") + " running low. See Products." if low else "All set. Enjoy your next fair!"
    od = lambda L_, c_: sorted(x[c_] for x in L_ if x[c_] != "")
    fd = lambda x: math.floor(x) if x else "No date"
    A, B, Y = od(F, "X"), od(P, "U"), od(F, "Y")
    T = sorted(((p["T"], k) for k, p in enumerate(P) if p["T"] != ""), reverse=True)
    for k in range(9):
        r = 17 + k
        x = F[int(A[k] % 1000) - 1] if k < len(A) else None
        put(DS, r, "SBCDE", [A[k] % 1000, x["n"], fd(x["t"]), x["bf"], x["o"]] if x else [0, "", "", "", ""])
        p = P[int(B[k] % 1000) - 1] if k < len(B) else None
        put(DS, r, "TGHI", [B[k] % 1000, p["n"], p["L"], p["st"]] if p else [0, "", "", ""])
    for k in range(7):
        r = 29 + k
        x = F[int(Y[k] % 1000) - 1] if k < len(Y) else None
        put(DS, r, "SBCDE", [Y[k] % 1000, x["n"], fd(x["t"]), fd(x["a"]), x["o"]] if x else [0, "", "", "", ""])
        p = P[T[k][1]] if k < len(T) else None
        put(DS, r, "TGHI", [T[k][1] + 1, p["n"], p["K"], p["N"]] if p else [0, "", "", ""])
    return e


