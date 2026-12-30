def model(data):
    e = {}
    SET, IN, RC, CA, BA, PO, SA, MO, DS = G.SET_T, G.IN_T, G.RC_T, G.PD_T, G.BA_T, G.PO_T, G.SA_T, G.MO_T, G.DASH_T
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
    PAY, LOSS, MAR = pos(data["pay"]), min(.9, pos(data["loss"])), pos(data["mar"])
    END = min(.99, max(0, data["end"])) if isnum(data["end"]) else -1
    PACK, WS, SOON, FEE, FIX = pos(data["pack"]), min(1, pos(data["ws"])), math.floor(pos(data["soon"])), pos(data["ch"][0][1]), pos(data["ch"][0][2])
    for i, v in enumerate([nm, TD, YR, PAY, LOSS, MAR, END, PACK, WS, SOON, FEE, FIX]):
        e[(SET, f"R{4 + i}")] = v
    ck = [tkey(c[0]) for c in data["ch"]]
    for k, c in enumerate(ck):
        e[(SET, f"S{G.CH0 + k}")] = c
    den = 1 - FEE - MAR
    badden = xround(den, 6) < .05
    e[(SET, "B16")] = "Your fees and profit add up to almost the whole price. Lower one of them." if badden or xround(FEE + MAR, 6) >= .95 else ""
    uk, dk = [tkey(x[0]) for x in data["ing"]], [tkey(x[0]) for x in data["prod"]]
    uc = [r4(pos(x[4]) / x[3]) if N(x[3]) > 0 else 0 for x in data["ing"]]
    cost = lambda i: uc[i - 1] if i else 0
    def edate(t, n):
        d = ymd(t); y, mo = divmod(d.month - 1 + n, 12); y += d.year
        last = [31, 29 if y % 4 == 0 and (y % 100 or y % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mo]
        return serial(date(y, mo + 1, min(d.day, last)))
    # recipes
    q = data["b"]
    bi, bn, bx = find(tkey(q["c"]), dk), math.floor(pos(q["n"])), 1 + pos(q["x"])
    RR = []
    for a, b, c in data["rec"]:
        s, t = find(tkey(a), dk), find(tkey(b), uk)
        u = pos(c) if s and t else 0
        un = trim(data["ing"][t - 1][2]) if t else ""
        RR.append(dict(s=s, t=t, u=u, un=un, f=r4(u * uc[t - 1]) if u else 0, w=u if un.lower() == "oz" else 0, any=tkey(a) or tkey(b)))
    for k, x in enumerate(RR):
        tw = sum(y["w"] for y in RR if y["s"] == x["s"])
        dup = sum(y["s"] == x["s"] and y["t"] == x["t"] for y in RR) > 1
        st = "" if not x["any"] else "Check the product" if not x["s"] else "Check the ingredient" if not x["t"] else "Add the amount" if not x["u"] else "Listed twice" if dup else "Good"
        put(RC, 6 + k, "STUEFWGHX", [x["s"], x["t"], x["u"], x["un"], x["f"] if x["u"] else "", x["w"], xround(x["w"] / tw, 3) if x["w"] else "", st, k + 1 if x["s"] and x["u"] and x["s"] == bi else ""])
    # products
    P = []
    for k, (n, kind, mk, mi, dy, gf, ex, price) in enumerate(data["prod"]):
        mine = [x for x in RR if x["s"] == k + 1]
        W = sum(x["u"] == 0 for x in mine) if dk[k] else 0
        AE = sum(x["u"] > 0 for x in mine)
        V = sum(x["f"] for x in mine)
        ok = int(bool(dk[k]) and W == 0 and AE > 0 and N(mk) > 0)
        J = K = Lo = t = ""
        if ok:
            J, K = r2(V / mk), r2(pos(mi) / 60 * PAY / mk)
            Lo = r2(J * LOSS / (1 - LOSS))
            t = r2(J + K + Lo + pos(ex))
        X = 0 if not ok or badden else (t + FIX + PACK) / den
        if not X: pp = ""
        elif END < 0: pp = r2(X)
        else:
            base = math.floor(X) + END
            pp = r2(base + (1 if r2(base) < r2(X) else 0))
        AL = 0 if not dk[k] else price if N(price) > 0 else N(pp)
        o = r2(AL * (1 - WS)) if AL else ""
        pf = r2(AL * (1 - FEE) - (FIX + PACK) - t) if ok and AL else ""
        mg = xround(pf / AL, 3) if pf != "" else ""
        st = "" if not dk[k] else "Check the recipe" if W else "Add the recipe" if not AE else "Add how many it makes" if N(mk) <= 0 else "Add a price" if pf == "" else "Losing money" if pf < 0 else "Price is low" if mg < MAR - .02 else "Good"
        put(CA, 6 + k, ["T", "W", "V", "AE", "U", "J", "K", "L", "M", "X", "N", "Y", "O", "P", "Q", "R"], [dk[k], W, V, AE, ok, J, K, Lo, t, X, pp, AL, o, pf, mg, st])
        P.append(dict(n=n, ok=ok, mk=N(mk), mi=pos(mi), dy=N(dy), gf=N(gf), t=t, AL=AL, st=st, AE=AE))
    # batch log
    L, codes, cum = [], [], {}
    sold = {}
    for d, o, n, q_, *_r in data["sales"]:
        s = find(tkey(n), dk)
        if s: sold[s] = sold.get(s, 0) + pos(q_)
    for k, (d, n, g, b) in enumerate(data["log"]):
        r = 6 + k
        t = D(PO, f"B{r}", d)
        s = find(tkey(n), dk)
        p = P[s - 1] if s else None
        U = pos(g) if s else 0
        W = U + pos(b) if s else 0
        T = (ymd(t).year * 100 + ymd(t).month if t else 1) if W else 0
        dated = T > 1
        cd = trim(n).replace(" ", "")[:3].upper() + f"-{ymd(t):%y%m%d}" if dated else ""
        codes.append(cd)
        c_ = codes.count(cd)
        G_ = math.floor(t) + math.floor(max(0, p["dy"])) if dated else ""
        H = edate(t, math.floor(p["gf"])) if dated and p["gf"] > 0 else ""
        V = 0 if N(G_) > TD else 1
        cum[s] = cum.get(s, 0) + U
        st = "" if not W else "Add a date" if T == 1 else "All spoiled" if not U else "Sold out" if cum[s] <= sold.get(s, 0) else "Past its date" if H != "" and H < TD else "Not ready" if not V else "Use soon" if H != "" and H <= TD + SOON else "Ready"
        c = N(p["t"]) if s else 0
        x = G_ * 1000 + k + 1 if V == 0 and U > 0 else ""
        put(PO, r, "YSUWTFGHVIJKX", [cd, s, U, W, T, cd + (f"-{c_}" if dated and c_ > 1 else ""), G_, H, V, st, r2(W * c) if W else "", r2((W - U) * c) if W else "", x])
        L.append((s, U, W, T, V, G_, t, x, n))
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
        put(SA, r, "STVXWKLMNY", [s, T, V, X, W, K, fe, co, pf, y])
        S.append((s, T, V, X, W, N(K), N(fe), N(co), N(pf), y, k))
    AG = []
    for k, p in enumerate(P):
        A_ = [x for x in L if x[0] == k + 1]
        mine = [x for x in S if x[0] == k + 1]
        AN, AO, AP = sum(x[2] for x in mine), r2(sum(x[8] for x in mine if x[3])), sum(x[2] for x in mine if x[3])
        p["Y"] = sum(x[1] for x in A_ if x[4]) - AN if dk[k] else ""
        p["Z"] = sum(x[1] for x in A_ if not x[4])
        p["W"] = sum(x[2] for x in A_)
        g = AO + (99 - k) / 1000000 if AP > 0 else ""
        put(CA, 6 + k, ["AA", "S", "AF", "Z", "AB", "AC", "AD"], [AN, p["Y"], p["Z"], p["W"], AO, AP, g])
        if g != "": AG.append((g, k, AO, AP))
    for k, x in enumerate(RR):
        x["v"] = x["u"] * P[x["s"] - 1]["W"] / P[x["s"] - 1]["mk"] if x["u"] and P[x["s"] - 1]["mk"] > 0 else 0
        e[(RC, f"V{6 + k}")] = x["v"]
    # ingredients
    F, tw, left, stat = [], 0, {}, {}
    for k, (n, ty, un, a, pr, pk, ro, ub) in enumerate(data["ing"]):
        r = 6 + k
        ud = math.floor(D(IN, f"I{r}", ub))
        e[(IN, f"S{r}")] = uk[k]
        if not uk[k]:
            put(IN, r, "JKLMNOT", [""] * 7); continue
        tot = pos(a) * pos(pk)
        u = xround(sum(x["v"] for x in RR if x["t"] == k + 1), 1)
        lf = xround(tot - u, 1)
        st = "Add amount" if N(a) <= 0 else "Out" if lf <= 0 else "Out of date" if ud and ud < TD else "Low" if lf < N(ro) else "Use soon" if ud and ud <= TD + SOON else "Good"
        w = r2(max(0, lf) * uc[k])
        t = xround(((max(-9, lf / tot) if tot else 0) + 10) * 100000, 0) * 1000 + k + 1
        put(IN, r, "JKLMNOT", [uc[k], u, lf, bar10(max(0, lf) / tot) if tot else "", st, w, t])
        F.append((t, n, lf, st)); tw += w; left[k + 1] = lf; stat[k + 1] = st
    e[(IN, f"B{G.UZ + 1}")], e[(IN, f"O{G.UZ + 1}")] = "Everything on the shelf", r2(tw)
    # planner
    p = P[max(1, bi) - 1]
    ok = p["ok"] if bi else 0
    s9 = bn / p["mk"] if ok else 0
    for r, v in zip(range(5, 10), (bi, bn, ok, bx, s9)):
        e[(BA, f"S{r}")] = v
    wt = sum(x["w"] for x in RR if x["s"] == bi) if bi else 0
    for k, v in enumerate([r2(s9), r2(wt * s9 * bx / 16), xround(s9 * p["mi"] / 60, 1), r2(bn * p["t"]), r2(bn * p["AL"]), TD + math.floor(max(0, p["dy"]))] if ok else [""] * 6):
        e[(BA, f"F{6 + k}")] = v
    ls = [(k, x) for k, x in enumerate(RR) if x["s"] == bi and x["u"]] if ok else []
    short = old = 0
    for k in range(G.NB):
        r = G.B0 + k
        if k >= len(ls):
            put(BA, r, "STUBCDEFGH", [0, 0, 0] + [""] * 7); continue
        i, x = ls[k]
        w = x["w"] > 0
        need = math.ceil(xround(xround(x["u"] * s9 * bx, 6) * 10, 5)) / 10 if w else math.ceil(xround(x["u"] * s9, 6))
        have = max(0, left[x["t"]])
        gl = xround(have - need, 1)
        st = "Out of date" if stat[x["t"]] == "Out of date" else "Buy more" if gl < 0 else "Enough"
        short += st == "Buy more"; old += st == "Out of date"
        put(BA, r, "STUBCDEFGH", [i + 1, x["t"], int(w), data["ing"][x["t"] - 1][0], need, xround(x["u"] * s9 * bx * 28.3495, 0) if w else "-", have, gl, r2(need * uc[x["t"] - 1]), st])
    e[(BA, "B9")] = "Pick a product from your list." if not bi else "Finish this product on Products and Recipes." if not ok else "Add how many you want to make." if not bn else f"This recipe is long. Only the first {G.NB} rows show." if p["AE"] > G.NB else f"You need more of {short} ingredient{'s' if short != 1 else ''}." if short else "Something is out of date." if old else "You have everything you need."
    # monthly
    e[(MO, "B3")] = f"Everything here is for {YR}. Change the year on Setup."
    T = [0] * 8
    for m in range(1, 13):
        A = [x for x in S if x[4] == m]
        B = [x for x in L if x[3] == YR * 100 + m]
        gd = sum(x[1] for x in B)
        v = [len(A), sum(x[2] for x in A)] + [r2(sum(x[i] for x in A)) for i in (5, 6, 7, 8)] + [gd, sum(x[2] for x in B) - gd]
        T = [a + b for a, b in zip(T, v)]
        put(MO, 5 + m, "CDEFGHJKILUV", v + [xround(v[5] / v[2], 3) if v[2] else "", xround(v[7] / (v[6] + v[7]), 3) if v[6] + v[7] else "", v[2], v[5]])
    T = [r2(x) for x in T]
    mg = xround(T[5] / T[2], 3) if T[2] else ""
    put(MO, 18, "CDEFGHJKIL", T + [mg, xround(T[7] / (T[6] + T[7]), 3) if T[6] + T[7] else ""])
    AG.sort(reverse=True)
    for k in range(10):
        if k < len(AG):
            _, i, ao, ap = AG[k]
            v = [i + 1, P[i]["n"], ap, ao, r2(ao / ap), P[i]["Y"]]
        else: v = [0] + [""] * 5
        put(MO, 22 + k, "SBCDEF", v)
        if k < 7: put(DS, 29 + k, "GHI", v[1:4])
    for k in range(6):
        A = [x for x in S if x[1] == k + 1 and x[3]]
        a, b = r2(sum(x[5] for x in A)), r2(sum(x[8] for x in A))
        put(MO, 22 + k, "HIJK", [trim(data["ch"][k][0]), a, b, xround(b / a, 3) if a else ""] if ck[k] else ["", "", "", ""])
    # dashboard
    todo = sorted((x[9], x[10]) for x in S if x[9] != "")
    lose, low, have = sum(p["st"] == "Losing money" for p in P), sum(f[3] in ("Low", "Out", "Out of date") for f in F), sum(1 for x in dk if x)
    dt = ymd(TD)
    for c, v in zip(("B3", "R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + f"{dt:%B} {dt.day}, {dt.year}", lose, len(todo), low, have, T[2], T[5], mg if mg != "" else "-", len(todo), sum(N(p["Y"]) for p in P), sum(N(p["Z"]) for p in P), T[6] + T[7], low]):
        e[(DS, c)] = v
    pl = lambda n, a, b: f"{n} {a if n == 1 else b}"
    e[(DS, "B13")] = "Add your first product on Products." if not have else pl(lose, "product is", "products are") + " losing money. See Products." if lose else pl(len(todo), "order", "orders") + " to send. See the list below." if todo else pl(low, "ingredient needs", "ingredients need") + " buying. See Ingredients." if low else "All sent and stocked. Nice work!"
    F.sort()
    for k in range(9):
        r = 17 + k
        if k < len(todo):
            y, i = todo[k]
            x = data["sales"][i]
            put(DS, r, "SBCDE", [i + 1, x[2], x[1] or "", x[3], y // 1000 if y // 1000 != 99999 else "No date"])
        else:
            put(DS, r, "SBCDE", [0, "", "", "", ""])
        put(DS, r, "TGHI", [F[k][0] % 1000, *F[k][1:]] if k < len(F) else [0, "", "", ""])
    cu = sorted(x[7] for x in L if x[7] != "")
    for k in range(7):
        if k < len(cu):
            x = L[int(cu[k] % 1000) - 1]
            put(DS, 29 + k, "SBCDE", [cu[k] % 1000, x[8], x[1], math.floor(x[6]), x[5]])
        else: put(DS, 29 + k, "SBCDE", [0, "", "", "", ""])
    return e


