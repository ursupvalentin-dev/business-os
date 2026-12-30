def model(data):
    e = {}
    SET, SU, CA, BA, WH, PO, SA, MO, DS = G.SET_T, G.SU_T, G.CA_T, G.BA_T, G.WH_T, G.PO_T, G.SA_T, G.MO_T, G.DASH_T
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
    PACK, WS, CURE, FEE, FIX = pos(data["pack"]), min(1, pos(data["ws"])), math.floor(pos(data["cure"])), pos(data["ch"][0][1]), pos(data["ch"][0][2])
    for i, v in enumerate([nm, TD, YR, PAY, LOSS, MAR, END, PACK, WS, CURE, FEE, FIX]):
        e[(SET, f"R{4 + i}")] = v
    ck = [tkey(c[0]) for c in data["ch"]]
    for k, c in enumerate(ck):
        e[(SET, f"S{G.CH0 + k}")] = c
    den = 1 - FEE - MAR
    badden = xround(den, 6) < .05
    e[(SET, "B16")] = "Your fees and profit add up to almost the whole price. Lower one of them." if badden or xround(FEE + MAR, 6) >= .95 else ""
    uk, dk = [tkey(x[0]) for x in data["sup"]], [tkey(x[0]) for x in data["candles"]]
    uc = [r4(pos(x[4]) / x[3]) if N(x[3]) > 0 else 0 for x in data["sup"]]
    cost = lambda i: uc[i - 1] if i else 0
    # candles
    P = []
    for k, (n, wx, sc, jr, wi, wn, lb, fill, load, mi, ex, price) in enumerate(data["candles"]):
        ids = [find(tkey(x), uk) for x in (wx, sc, jr, wi, lb)]
        a, b, c, d, l = ids
        o = lambda i, x: i > 0 or not tkey(x)
        ok = int(bool(dk[k]) and a > 0 and c > 0 and o(b, sc) and o(d, wi) and o(l, lb) and N(fill) > 0)
        w8 = r4(fill / (1 + (pos(load) if b else 0))) if ok else 0
        s8 = r4(fill - w8) if ok else 0
        wn = max(0, wn) if isnum(wn) else 1
        if ok:
            p = [r2(w8 * cost(a)), r2(s8 * cost(b)), r2(cost(c) + wn * cost(d) + cost(l)), r2(pos(mi) / 60 * PAY)]
            p.append(r2(sum(p[:3]) * LOSS / (1 - LOSS)))
            t = r2(sum(p) + pos(ex))
        else:
            p, t = [""] * 5, ""
        AK = 0 if not ok or badden else (t + FIX + PACK) / den
        if not AK: pp = ""
        elif END < 0: pp = r2(AK)
        else:
            base = math.floor(AK) + END
            pp = r2(base + (1 if r2(base) < r2(AK) else 0))
        AL = 0 if not dk[k] else price if N(price) > 0 else N(pp)
        U = r2(AL * (1 - WS)) if AL else ""
        V = r2(AL * (1 - FEE) - (FIX + PACK) - t) if ok and AL else ""
        W = xround(V / AL, 3) if V != "" else ""
        st = "" if not dk[k] else "Check the wax" if not a else "Check the scent" if not o(b, sc) else "Check the jar" if not c else "Check the wick" if not o(d, wi) else "Check the label" if not o(l, lb) else "Add the fill weight" if N(fill) <= 0 else "Add a price" if V == "" else "Losing money" if V < 0 else "Price is low" if W < MAR - .02 else "Good"
        put(CA, 6 + k, ["AB", "AC", "AD", "AE", "AF", "AG", "AH", "AI", "AJ"] + list("NOPQRS") + ["AK", "T", "AL", "U", "V", "W", "X"], [dk[k], *ids, ok, w8, s8, *p, t, AK, pp, AL, U, V, W, st])
        P.append(dict(n=n, ids=ids, ok=ok, w8=w8, s8=s8, p=p, t=t, AL=AL, wn=wn, mi=pos(mi), ex=pos(ex), st=st))
    # pour log
    L = []
    for k, (d, n, g, b, cu) in enumerate(data["log"]):
        r = 6 + k
        t = D(PO, f"B{r}", d)
        s = find(tkey(n), dk)
        U = pos(g) if s else 0
        W = U + pos(b) if s else 0
        T = (ymd(t).year * 100 + ymd(t).month if t else 1) if W else 0
        gd = math.floor(t) + (math.floor(max(0, cu)) if isnum(cu) else CURE) if T > 1 else ""
        V = 0 if N(gd) > TD else 1
        c = N(P[s - 1]["t"]) if s else 0
        x = gd * 1000 + k + 1 if V == 0 and U > 0 else ""
        put(PO, r, "SUWTGVHIJX", [s, U, W, T, gd, V, "" if not W else "Add a date" if T == 1 else "Ready" if V else "Curing", r2(W * c) if W else "", r2((W - U) * c) if W else "", x])
        L.append((s, U, W, T, V, gd, t, x, n))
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
        A = [x for x in L if x[0] == k + 1]
        mine = [x for x in S if x[0] == k + 1]
        AN, AO, AP = sum(x[2] for x in mine), r2(sum(x[8] for x in mine if x[3])), sum(x[2] for x in mine if x[3])
        p["Y"] = sum(x[1] for x in A if x[4]) - AN if dk[k] else ""
        p["Z"] = sum(x[1] for x in A if not x[4]) if dk[k] else ""
        p["AM"] = am = sum(x[2] for x in A)
        g = AO + (99 - k) / 1000000 if AP > 0 else ""
        put(CA, 6 + k, ["AN", "Y", "Z", "AM", "AR", "AS", "AT", "AO", "AP", "AQ"], [AN, p["Y"], p["Z"], am, am * p["w8"], am * p["s8"], am * p["wn"], AO, AP, g])
        if g != "": AG.append((g, k, AO, AP))
    # supplies
    F, tw = [], 0
    left = {}
    for k, (n, ty, un, a, pr, pk, ro) in enumerate(data["sup"]):
        r = 6 + k
        e[(SU, f"S{r}")] = uk[k]
        if not uk[k]:
            put(SU, r, "IJKLMNT", [""] * 7); continue
        tot = pos(a) * pos(pk)
        u = 0
        for p in P:
            for j, m in enumerate((p["w8"], p["s8"], 1, p["wn"], 1)):
                if p["ids"][j] == k + 1: u += p["AM"] * m
        u = xround(u, 1)
        lf = xround(tot - u, 1)
        st = "Add amount" if N(a) <= 0 else "Out" if lf <= 0 else "Reorder" if lf < N(ro) else "Good"
        w = r2(max(0, lf) * uc[k])
        t = xround(((max(-9, lf / tot) if tot else 0) + 10) * 100000, 0) * 1000 + k + 1
        put(SU, r, "IJKLMNT", [uc[k], u, lf, bar10(max(0, lf) / tot) if tot else "", st, w, t])
        F.append((t, n, lf, st)); tw += w; left[k + 1] = lf
    e[(SU, f"B{G.UZ + 1}")], e[(SU, f"N{G.UZ + 1}")] = "Everything on the shelf", r2(tw)
    # batch
    q = data["b"]
    i, n = find(tkey(q["c"]), dk), math.floor(pos(q["n"]))
    p = P[max(1, i) - 1]
    ok, spill = p["ok"] if i else 0, 1 + pos(q["x"])
    for r, v in zip((5, 6, 7, 8), (i, n, ok, spill)):
        e[(BA, f"S{r}")] = v
    cap, short, need0 = [], 0, ""
    for k, (nn, per) in enumerate(zip(["Wax", "Scent", "Jar", "Wick", "Label"], [p["w8"] * spill, p["s8"] * spill, 1, p["wn"], 1])):
        r, s = 11 + k, p["ids"][k] if ok else 0
        T = r4(per) if s else 0
        e[(BA, f"B{r}")] = nn
        need = math.ceil(xround(xround(T * n, 6) * 10, 5)) / 10 if s else ""
        have = max(0, left[s]) if s else ""
        gl = xround(have - need, 1) if s else ""
        u = math.floor(xround(have / T, 6)) if T else ""
        put(BA, r, "STCDFGHU", [s, T, data["sup"][s - 1][0] if s else "-", need, have, gl, "" if not s else "Buy more" if gl < 0 else "Enough", u])
        if k < 2: e[(BA, f"E{r}")] = xround(T * n * 28.3495, 0) if s else ""
        if k == 0: need0 = need
        if u != "": cap.append(u)
        short += s > 0 and gl < 0
    mx = min(cap) if cap else ""
    for k, v in enumerate([r2(need0 / 16) if need0 != "" else ""] + ([xround(n * p["mi"] / 60, 1), r2(n * p["t"]), r2(n * p["AL"]), TD + CURE] if ok else [""] * 4) + [mx]):
        e[(BA, f"C{19 + k}")] = v
    for k, v in enumerate(p["p"] + [p["ex"]] if ok else [0] * 6):
        e[(BA, f"F{19 + k}")] = v
    e[(BA, "B8")] = "Pick a candle from your list." if not i else "Finish this candle on the Candles tab first." if not ok else "Add how many you want to make." if not n else f"You need more supplies. You can make {mx} right now." if short else "You have everything you need."
    # wholesale
    w = data["w"]
    dc = min(1, max(0, w["disc"])) if isnum(w["disc"]) else WS
    e[(WH, "S6")] = dc
    tq = tf = tg = 0
    for k, (n, q) in enumerate(w["lines"]):
        r, s = G.W0 + k, find(tkey(n), dk)
        p = P[s - 1] if s else None
        t = pos(q) if s and p["ok"] else 0
        if t:
            a = p["AL"]; b = r2(a * (1 - dc)); f = r2(t * b); g = r2(t * p["t"]); h = r2(f - g)
            tq += t; tf += f; tg += g
        else: a = b = f = g = h = ""
        put(WH, r, "STDEFGHI", [s, t, a, b, f, g, h, "" if not tkey(n) else "Check the name" if not s else "Add how many" if not t else "Losing money" if h < 0 else "Pour more" if t > p["Y"] else "In stock"])
    z = G.WZ + 1
    tf, tg = r2(tf), r2(tg + (PACK if tq else 0))
    th = r2(tf - tg)
    put(WH, z, "CFGHI", [tq, tf, tg, th, xround(th / tf, 3) if tf else ""])
    e[(WH, "B10")] = "Add candles from your list below." if not tq else "You'd lose money on this order." if th < 0 else "This is below your smallest order." if tf < pos(w["min"]) else f"You'd make {usd(th)} on this order."
    who, sh = trim(w["who"]), pos(w["ship"])
    e[(WH, f"B{z + 4}")] = "" if not tq else "Hi" + (" " + who if who else "") + f"! {tx(tq) if tq != int(tq) else int(tq)} " + ("candle comes" if tq == 1 else "candles come") + f" to {usd(tf)}" + (f", plus {usd(sh)} shipping" if sh else "") + ". Shall I go ahead?"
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
    lose, low, have = sum(p["st"] == "Losing money" for p in P), sum(f[3] in ("Reorder", "Out") for f in F), sum(1 for x in dk if x)
    dt = ymd(TD)
    for c, v in zip(("B3", "R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + f"{dt:%B} {dt.day}, {dt.year}", lose, len(todo), low, have, T[2], T[5], mg if mg != "" else "-", len(todo), sum(N(p["Y"]) for p in P), sum(N(p["Z"]) for p in P), T[6] + T[7], low]):
        e[(DS, c)] = v
    pl = lambda n, a, b: f"{n} {a if n == 1 else b}"
    e[(DS, "B13")] = "Add your first candle on Candles." if not have else pl(lose, "candle is", "candles are") + " losing money. See Candles." if lose else pl(len(todo), "order", "orders") + " to send. See the list below." if todo else pl(low, "supply is", "supplies are") + " running low. See Supplies." if low else "All sent and stocked. Nice work!"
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


