def model(data):
    e = {}
    SET, PR, FI, PD, QU, LG, SA, MO, DS = G.SET_T, G.PR_T, G.FI_T, G.PD_T, G.QU_T, G.LG_T, G.SA_T, G.MO_T, G.DASH_T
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
    YR = math.floor(data["year"]) if N(data["year"]) >= 1900 else TODAY.year
    KWH, PAY, FAIL, MAR = pos(data["kwh"]), pos(data["pay"]), min(.9, pos(data["fail"])), pos(data["mar"])
    END = min(.99, max(0, data["end"])) if isnum(data["end"]) else -1
    PACK, FEE, FIX = pos(data["pack"]), pos(data["ch"][0][1]), pos(data["ch"][0][2])
    for i, v in enumerate([nm, YR, KWH, PAY, FAIL, MAR, END, PACK, FEE, FIX]):
        e[(SET, f"R{4 + i}")] = v
    ck = [tkey(c[0]) for c in data["ch"]]
    for k, c in enumerate(ck):
        e[(SET, f"S{G.CH0 + k}")] = c
    e[(SET, "B15")] = "Your fees and profit add up to almost the whole price. Lower one of them." if xround(FEE + MAR, 6) >= .95 else ""
    den = 1 - FEE - MAR
    badden = xround(den, 6) < .05
    pk, fk, dk = ([tkey(x[0]) for x in data[z]] for z in ("printers", "fil", "prod"))
    prod = data["prod"]
    pc = []
    for (n, price, hrs, w, up), k in zip(data["printers"], pk):
        wear, pw = r4((pos(price) / hrs if N(hrs) > 0 else 0) + pos(up)), r4(pos(w) / 1000 * KWH)
        pc.append((wear, pw, r4(wear + pw)) if k else None)
    fc = [r4(pos(x[3]) / x[2]) if N(x[2]) > 0 else 0 for x in data["fil"]]
    px = [find(tkey(x[1]), fk) for x in prod]
    py = [find(tkey(x[2]), pk) for x in prod]
    # print log
    L = []
    for k, (d, n, g, b, op, of) in enumerate(data["log"]):
        r = 6 + k
        t = D(LG, f"B{r}", d)
        s = find(tkey(n), dk)
        tt = find(tkey(of), fk) if tkey(of) else px[s - 1] if s else 0
        u = find(tkey(op), pk) if tkey(op) else py[s - 1] if s else 0
        runs = pos(g) + pos(b)
        v = (ymd(t).year * 100 + ymd(t).month if t else 1) if s and runs > 0 else 0
        gr = pos(prod[s - 1][4]) if s else 0
        h = xround(runs * gr, 1) if v else ""
        i = r2(runs * pos(prod[s - 1][5])) if v else ""
        put(LG, r, "STUVHIJ", [s, tt, u, v, h, i, "" if not v else r2(pos(b) * gr * fc[tt - 1]) if tt else 0])
        L.append((s, tt, u, v, N(h), N(i), pos(g), pos(b)))
    # printers
    th = 0
    for k, (n, price, hrs, w, up) in enumerate(data["printers"]):
        r = 6 + k
        e[(PR, f"S{r}")] = pk[k]
        if not pk[k]:
            put(PR, r, "GHIJKL", [""] * 6); continue
        j = xround(sum(x[5] for x in L if x[2] == k + 1), 1)
        th += j
        ok = N(hrs) > 0
        put(PR, r, "GHIJKL", [*pc[k], j, bar10(j / hrs) + " " + pct0(j / hrs) if ok else "", "Add hours it should last" if not ok else "Past its hours" if j > hrs else "Good"])
    e[(PR, "B14")] = "All printers"; e[(PR, "C14")] = r2(sum(pos(x[1]) for x in data["printers"])); e[(PR, "J14")] = xround(th, 1)
    # filament
    F, tu, tl, tw = [], 0, 0, 0
    for k, (n, m, g, p, sp, ro) in enumerate(data["fil"]):
        r = 6 + k
        e[(FI, f"S{r}")] = fk[k]
        if not fk[k]:
            put(FI, r, "HIJKLMT", [""] * 7); continue
        tot, u = pos(g) * pos(sp), xround(sum(x[4] for x in L if x[1] == k + 1), 0)
        j = xround(tot - u, 0)
        st = "Add grams" if N(g) <= 0 else "Out" if j <= 0 else "Reorder" if j < N(ro) else "Good"
        w = r2(max(0, j) * fc[k])
        put(FI, r, "HIJKLMT", [fc[k], u, j, bar10(max(0, j) / tot) if tot else "", st, w, (j + 1000000) * 1000 + k + 1])
        F.append(((j + 1000000) * 1000 + k + 1, n, j, st)); tu += u; tl += j; tw += w
    z = G.FZ + 1
    for c, v in zip("BFIJM", ["All filament", sum(pos(x[4]) for x in data["fil"]), tu, tl, r2(tw)]):
        e[(FI, f"{c}{z}")] = v
    # sales
    S = []
    P = []
    for k, (n, f, pr, m, g, h, mi, ex, price) in enumerate(prod):
        q = math.floor(m) if N(m) >= 1 else 1
        X, Y = px[k], py[k]
        Z = int(bool(dk[k]) and X > 0 and Y > 0 and N(g) > 0 and N(h) > 0)
        if Z:
            a, b, t = r2(g * fc[X - 1] / q), r2(h * pc[Y - 1][2] / q), r2(pos(mi) / 60 * PAY / q)
            fl = r2((a + b) * FAIL / (1 - FAIL))
            c = r2(a + b + t + fl + pos(ex))
        else:
            a = b = t = fl = c = ""
        AA = 0 if not Z or badden else (c + FIX + PACK) / den
        if not AA: pp = ""
        elif END < 0: pp = r2(AA)
        else:
            base = math.floor(AA) + END
            pp = r2(base + (1 if r2(base) < r2(AA) else 0))
        AB = 0 if not dk[k] else price if N(price) > 0 else N(pp)
        Q = r2(AB * (1 - FEE) - (FIX + PACK) - c) if Z and AB else ""
        R = xround(Q / AB, 3) if Q != "" else ""
        st = "" if not dk[k] else "Check the filament" if not X else "Check the printer" if not Y else "Add grams and hours" if not Z else "Add a price" if Q == "" else "Losing money" if Q < 0 else "Price is low" if R < MAR - .02 else "Good"
        P.append(dict(q=q, X=X, Y=Y, Z=Z, c=c, AB=AB, st=st, h=h, n=n))
        put(PD, 6 + k, ["V", "X", "Y", "Z", "K", "L", "M", "N", "O", "AA", "P", "AB", "Q", "R", "S"], [dk[k], X, Y, Z, a, b, t, fl, c, AA, pp, AB, Q, R, st])
    for k, (d, o, n, q, price, sc, sp, w, sent) in enumerate(data["sales"]):
        r = 6 + k
        t = D(SA, f"B{r}", d)
        s = find(tkey(n), dk)
        T = find(tkey(w), ck) if tkey(w) else 1
        V = pos(q) if s else 0
        X = int(V > 0 and t > 0 and ymd(t).year == YR)
        W = ymd(t).month if X else 0
        if V:
            K = r2(V * (max(0, price) if isnum(price) else P[s - 1]["AB"]) + pos(sc))
            fe = r2(K * pos(data["ch"][T - 1][1]) + pos(data["ch"][T - 1][2])) if T else 0
            co = r2(V * N(P[s - 1]["c"]) + PACK + pos(sp))
            pf = r2(K - fe - co)
        else:
            K = fe = co = pf = ""
        y = (math.floor(t) if t else 99999) * 1000 + k + 1 if V > 0 and not on(sent) else ""
        put(SA, r, "STVXWKLMNY", [s, T, V, X, W, K, fe, co, pf, y])
        S.append((s, T, V, X, W, N(K), N(fe), N(co), N(pf), y, k))
    AG = []
    for k, p in enumerate(P):
        AC = sum(x[6] for x in L if x[0] == k + 1 and x[3] > 0) * p["q"]
        mine = [x for x in S if x[0] == k + 1]
        AD, AE, AF = sum(x[2] for x in mine), r2(sum(x[8] for x in mine if x[3])), sum(x[2] for x in mine if x[3])
        g = AE + (99 - k) / 1000000 if AF > 0 else ""
        put(PD, 6 + k, ["AC", "AD", "T", "AE", "AF", "AG"], [AC, AD, AC - AD if dk[k] else "", AE, AF, g])
        if g != "": AG.append((g, k, AE, AF))
    # quote
    q = data["q"]
    qx, qy = find(tkey(q["fil"]), fk), find(tkey(q["pr"]), pk)
    n = math.floor(q["qty"]) if N(q["qty"]) >= 1 else 1
    ok = int(qx > 0 and qy > 0 and N(q["g"]) > 0 and N(q["h"]) > 0)
    put(QU, 6, "S", [qx]); put(QU, 7, "S", [qy]); put(QU, 8, "S", [n]); put(QU, 9, "S", [ok])
    if ok:
        a, b = r2(q["g"] * n * fc[qx - 1]), r2(q["h"] * n * pc[qy - 1][2])
        ls = [a, b, r2((a + b) * FAIL / (1 - FAIL)), r2(pos(q["min"]) / 60 * PAY * n), r2(pos(q["des"]) * PAY), r2(pos(q["ext"]) * n), r2(PACK)]
    else:
        ls = [0] * 7
    for k, (nme, v) in enumerate(zip(["Filament", "Printer and power", "Fails", "Your time", "Design", "Extras", "Packaging"], ls)):
        put(QU, 6 + k, "EF", [nme, v])
    c, sh = r2(sum(ls)), pos(q["ship"])
    p0 = 0 if not ok or badden else r2((c + FIX + sh * FEE) / den)
    ru = r2(p0 * pos(q["rush"]))
    di = -r2((p0 + ru) * min(1, pos(q["disc"])))
    pj = r2(p0 + ru + di)
    fe = r2((pj + sh) * FEE + FIX) if pj else 0
    pf = r2(pj - fe - c) if pj else 0
    pp = xround(pf / pj, 3) if pj else ""
    for r, v in zip((13, 16, 17, 18, 19, 20, 21, 22, 23), [c, p0, ru, di, pj, r2(pj / n), fe, pf, pp]):
        e[(QU, f"F{r}")] = v
    who, what = trim(q["who"]), trim(q["what"])
    e[(QU, "B26")] = ("Pick a filament from your list." if not qx else "Pick a printer from your list." if not qy else "Add grams and hours.") if not ok else "Check your fees and profit on Setup." if not p0 else \
        "Hi" + (" " + who if who else "") + f"! {n} x {what or 'your print'} would be {usd(pj)}" + (f" ({usd(r2(pj / n))} each)" if n > 1 else "") + (f", plus {usd(sh)} shipping" if sh else "") + ". Shall I start?"
    e[(QU, "B20")] = "" if not pj else "You'd lose money on this job. Lower the discount." if pf < 0 else "The discount takes you below the profit you want." if pp < MAR - .02 else "This job reaches the profit you want."
    # monthly
    e[(MO, "B3")] = f"Everything here is for {YR}. Change the year on Setup."
    T = [0] * 10
    for m in range(1, 13):
        A = [x for x in S if x[4] == m]
        B = [x for x in L if x[3] == YR * 100 + m]
        v = [len(A), sum(x[2] for x in A)] + [r2(sum(x[i] for x in A)) for i in (5, 6, 7, 8)] + [xround(sum(x[5] for x in B), 1), xround(sum(x[4] for x in B), 0), sum(x[6] for x in B), sum(x[7] for x in B)]
        T = [a + b for a, b in zip(T, v)]
        put(MO, 5 + m, "CDEFGHJKSTIL", v + [xround(v[5] / v[2], 3) if v[2] else "", xround(v[9] / (v[8] + v[9]), 3) if v[8] + v[9] else ""])
        put(MO, 5 + m, "UV", [v[2], v[5]])
    T = [r2(x) for x in T]
    mg, fr = xround(T[5] / T[2], 3) if T[2] else "", xround(T[9] / (T[8] + T[9]), 3) if T[8] + T[9] else ""
    put(MO, 18, "CDEFGHJKSTIL", T + [mg, fr])
    AG.sort(reverse=True)
    for k in range(10):
        if k < len(AG):
            _, i, ae, af = AG[k]
            per = r2(ae / af)
            put(MO, 22 + k, "SBCDEF", [i + 1, P[i]["n"], af, ae, per, r2(per / (P[i]["h"] / P[i]["q"])) if P[i]["Z"] else ""])
        else:
            put(MO, 22 + k, "SBCDEF", [0] + [""] * 5)
    for k in range(6):
        A = [x for x in S if x[1] == k + 1 and x[3]]
        a, b = r2(sum(x[5] for x in A)), r2(sum(x[8] for x in A))
        put(MO, 22 + k, "HIJK", [trim(data["ch"][k][0]), a, b, xround(b / a, 3) if a else ""] if ck[k] else ["", "", "", ""])
    # dashboard
    todo = sorted((x[9], x[10]) for x in S if x[9] != "")
    lose, low, have = sum(p["st"] == "Losing money" for p in P), sum(f[3] in ("Reorder", "Out") for f in F), sum(1 for x in dk if x)
    for c, v in zip(("B3", "R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + str(YR), lose, len(todo), low, have, T[2], T[5], mg if mg != "" else "-", len(todo), T[6], xround(T[7] / 1000, 1), fr if fr != "" else "-", low]):
        e[(DS, c)] = v
    pl = lambda n, a, b: f"{n} {a if n == 1 else b}"
    e[(DS, "B13")] = "Add your first product on Products." if not have else pl(lose, "product is", "products are") + " losing money. See Products." if lose else pl(len(todo), "order", "orders") + " to send. See the list below." if todo else pl(low, "filament is", "filaments are") + " running low. See Filament." if low else "All sent and stocked. Nice work!"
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
    return e


