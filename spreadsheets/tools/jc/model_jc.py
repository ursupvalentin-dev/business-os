def model(data):
    e = {}
    SET, ES, JB, TM, CO, CH, IV, MO, DS = G.SET_T, G.ES_T, G.JB_T, G.TM_T, G.CO_T, G.CH_T, G.IV_T, G.MO_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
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
    mc = lambda d: ymd(d).year * 100 + ymd(d).month if d else 0
    long = lambda s: f"{ymd(s):%B} {ymd(s).day}, {ymd(s).year}"
    nm = trim(data["name"])
    TD = math.floor(D(SET, "C6", data["today"]) or serial(TODAY))
    YR = math.floor(data["year"]) if N(data["year"]) >= 1900 else ymd(TD).year
    OVH, MAR, TAX, DUE = pos(data["ovh"]), min(.9, pos(data["mar"])), pos(data["tax"]), math.floor(pos(data["due"]))
    WATCH = data["watch"] if N(data["watch"]) > 0 else 1
    for i, v in enumerate([nm, TD, YR, OVH, MAR, TAX, DUE, WATCH]):
        e[(SET, f"R{4 + i}")] = v
    ck = [tkey(x[0]) for x in data["crew"]]
    rate = [r2(pos(x[1]) * (1 + TAX)) for x in data["crew"]]
    for k, c in enumerate(ck):
        put(SET, G.W0 + k, "SD", [c, rate[k] if c else ""])
    # estimate
    b = data["es"]
    ov = max(0, b["ovh"]) if isnum(b["ovh"]) else OVH
    ma = min(.9, max(0, b["mar"])) if isnum(b["mar"]) else MAR
    e[(ES, "S5")], e[(ES, "S6")] = ov, ma
    types = [x.lower() for x in G.LT]
    tot, bad = [0] * 5, 0
    for k, (w, t, q, u, c) in enumerate(b["lines"]):
        kt = tkey(t)
        s = 4 if not kt else find(kt, types)
        g = "" if s == 0 or N(q) <= 0 or N(c) <= 0 else r2(q * c)
        h = "" if not tkey(w) and not kt and not N(q) and not N(c) else "Check the type" if not s else "Add how many" if N(q) <= 0 else "Add the cost" if N(c) <= 0 else "Good"
        tot[s] += N(g); bad += h not in ("", "Good")
        put(ES, G.E0 + k, "SGH", [s, g, h])
    a = [r2(x) for x in tot[1:]]
    cost = r2(sum(a)); oh = r2(cost * ov)
    price = math.ceil(r2((cost + oh) / (1 - ma)))
    pr = r2(price - cost - oh)
    for k, (n, v) in enumerate(zip(G.LT + ["Total cost", "Overhead", "Profit", "Price to ask for"], a + [cost, oh, pr, price])):
        put(ES, 5 + k, "EG", [n, v])
    e[(ES, "B12")] = "Fix the rows in red below." if bad else "Add your first line below." if not cost else f"Ask for {whole(price)}. You'd keep {whole(pr)}."
    m, dy = G.EZ + 3, math.floor(pos(b["days"]))
    who, job = trim(b["who"]), trim(b["job"])
    e[(ES, f"B{m}")] = "" if not cost else f"Hi{' ' + who if who else ''}! My price for {job or 'your job'} is {whole(price)}."
    e[(ES, f"B{m + 1}")] = "" if not cost else (f"That price is good until {long(TD + dy)}. " if dy > 0 else "") + "Shall I put you on the schedule?"
    # logs
    jk = [tkey(x[0]) for x in data["jobs"]]
    T = []
    for k, (d, w, j, h, _) in enumerate(data["time"]):
        r = 6 + k; t = D(TM, f"B{r}", d)
        s, i = find(tkey(w), ck), find(tkey(j), jk)
        U = pos(h) if s and i else 0
        V = mc(t) if U else 0
        g = r2(U * rate[s - 1]) if U else ""
        put(TM, r, "STUVGH", [s, i, U, V, g, "" if not tkey(w) and not tkey(j) and not N(h) else "Check the crew" if not s else "Check the job" if not i else "Add the hours" if not U else "Add a date" if not V else "Good"])
        T.append((i, U, V, N(g)))
    CS = []
    for k, (d, j, ty, _, _, am) in enumerate(data["costs"]):
        r = 6 + k; t = D(CO, f"B{r}", d)
        i = find(tkey(j), jk); U = N(am) if i else 0; V = mc(t) if U else 0
        ty = {"materials": 1, "subs": 2}.get(tkey(ty), 3)
        put(CO, r, "STUVI", [i, ty, U, V, "" if not tkey(j) and not N(am) else "Check the job" if not i else "Add the amount" if not U else "Add a date" if not V else "Good"])
        CS.append((i, ty, U, V))
    X = []
    for k, (d, j, w, p, c, tk) in enumerate(data["chg"]):
        r = 6 + k; D(CH, f"B{r}", d)
        i = find(tkey(j), jk); t = i if on(tk) else 0
        st = "" if not tkey(j) and not tkey(w) and not N(p) else "Check the job" if not i else "Add the price" if not N(p) else "Approved" if t else "Waiting for a yes"
        u = k + 1 if st == "Waiting for a yes" else ""
        put(CH, r, "STHIU", [i, t, "" if not i or not N(p) else r2(p - N(c)), st, u])
        X.append((t, N(p), N(c), u, j, w))
    I = []
    for k, (d, j, _, _, am, pd) in enumerate(data["inv"]):
        r = 6 + k; t, p = D(IV, f"B{r}", d), D(IV, f"G{r}", pd)
        i = find(tkey(j), jk) if N(am) > 0 else 0
        h = math.floor(t) + DUE if t else ""
        o = am if i and not p else 0
        u = (99999 if h == "" else h) * 1000 + k + 1 if o else ""
        n = h - TD if h != "" else 0
        st = "" if not tkey(j) and not N(am) else "Add the amount" if N(am) <= 0 else "Check the job" if not i else "Paid" if not o else "Add a date" if h == "" else "Late by " + pl(-n, "day", "days") if n < 0 else "Due today" if n == 0 else "Due in " + pl(n, "day", "days")
        put(IV, r, "SHTUVWI", [i, h, o, u, mc(p) if i else 0, mc(t) if i else 0, st])
        I.append(dict(am=N(am), o=o, u=u, v=mc(p) if i else 0, w=mc(t) if i else 0, st=st, j=j))
    # jobs
    J = []
    stat = [x.lower() for x in G.STAT]
    for k, (n, cl, st, d1, d2, p, *bud, dn) in enumerate(data["jobs"]):
        r = 6 + k; D(JB, f"E{r}", d1); f = D(JB, f"F{r}", d2)
        x, ks, i = jk[k], tkey(st), k + 1
        Y = 0 if not x else 1 if not ks else find(ks, stat) or 9
        dn = min(1, pos(dn))
        Z = r2(sum(t[3] for t in T if t[0] == i))
        c3 = [r2(sum(c[2] for c in CS if c[0] == i and c[1] == q)) for q in (1, 2, 3)]
        M = r2(sum(c[1] for c in X if c[0] == i)) if x else ""
        P_ = r2(pos(p) + M) if x else ""
        B = r2(sum(pos(q) for q in bud) + sum(c[2] for c in X if c[0] == i)) if x else ""
        S = r2(Z + sum(c3)) if x else ""
        no = Y in (0, 5, 9)
        Q = "" if no or B <= 0 else xround(S / B, 3)
        R = "" if no else S if Y == 4 else r2(S / dn) if Y == 3 and dn >= .2 else max(B, S)
        pf = "" if no or P_ <= 0 else r2(P_ - R * (1 + OVH))
        pc = "" if pf == "" else xround(pf / P_, 3)
        if Y == 0: u = ""
        elif Y == 9: u = "Check the status"
        elif Y == 5: u = "Lost"
        elif P_ <= 0: u = "Add a price"
        elif B <= 0: u = "Add a budget"
        elif Y == 1: u = "Waiting to hear"
        elif Y == 4: u = "Lost money" if pf < 0 else "Made money"
        elif pf < 0: u = "Losing money"
        elif R > B: u = "Over budget"
        elif f and math.floor(f) < TD: u = "Running late"
        elif Q >= WATCH and dn < Q: u = "Watch it"
        else: u = "Ready to start" if Y == 2 else "On track"
        AD = (math.floor(f) if f else 99999) * 1000 + i if Y in (2, 3) else ""
        AE = pc + (G.NJ - k) / 1000000 if Y == 4 and P_ > 0 else ""
        AF = mc(f) if Y == 4 else 0
        put(JB, r, ["X", "Y", "Z", "AA", "AB", "AC", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "AD", "AE", "AF"], [x, Y, Z] + c3 + [M, P_, B, S, Q, R, pf, pc, u, AD, AE, AF])
        J.append(dict(n=n, c=cl, Y=Y, M=M, N=N(P_), O=B, P=S, Q=Q, R=R, S=pf, T=pc, U=u, AD=AD, AE=AE, AF=AF))
    for k, c in enumerate(CS):
        e[(CO, f"H{6 + k}")] = r2(J[c[0] - 1]["O"] - J[c[0] - 1]["P"]) if c[0] else ""
    # monthly
    e[(MO, "B3")] = f"Everything here is for {YR}. Change the year on Setup."
    TT = [0] * 10
    for m_ in range(1, 13):
        c = YR * 100 + m_
        v = [xround(sum(t[1] for t in T if t[2] == c), 1), r2(sum(t[3] for t in T if t[2] == c))] + [r2(sum(x[2] for x in CS if x[3] == c and x[1] == q)) for q in (1, 2, 3)]
        v.append(r2(sum(v[1:])))
        v += [r2(sum(x["am"] for x in I if x["w"] == c)), r2(sum(x["am"] for x in I if x["v"] == c))]
        v += [r2(v[7] - v[5]), sum(j["AF"] == c for j in J)]
        put(MO, 5 + m_, "CDEFGHIJKL", v); put(MO, 5 + m_, "UV", [v[7], v[5]])
        TT = [a_ + b_ for a_, b_ in zip(TT, v)]
    TT = [r2(x) for x in TT]
    put(MO, 18, "CDEFGHIJKL", TT)
    best = sorted(((j["AE"], k) for k, j in enumerate(J) if j["AE"] != ""), reverse=True)
    bl = []
    for k in range(10):
        j = J[best[k][1]] if k < len(best) else None
        v = [best[k][1] + 1, j["n"], j["c"] or "", j["N"], j["S"], j["T"]] if j else [0] + [""] * 5
        bl.append(v); put(MO, 22 + k, "SBCEFG", v)
    cn = [sum(j["Y"] == y for j in J) for y in range(1, 6)]
    for k in range(5):
        put(MO, 22 + k, "JK", [cn[k], r2(sum(j["N"] for j in J if j["Y"] == k + 1))])
    win = xround(sum(cn[1:4]) / sum(cn[1:]), 3) if sum(cn[1:]) else "-"
    e[(MO, "J28")] = win
    # dashboard
    c = lambda *a_: sum(j["U"] in a_ for j in J)
    over, late, watch, have, fix = c("Losing money", "Over budget"), sum(x["st"].startswith("Late") for x in I), c("Watch it", "Running late"), sum(j["Y"] > 0 for j in J), c("Check the status", "Add a price", "Add a budget")
    wait = sum(x[3] != "" for x in X)
    op = [j for j in J if j["Y"] in (2, 3)]
    for a_, v in zip(("B3", "R4", "R5", "R6", "R7", "R8", "R9", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + long(TD), over, late, watch, have, fix, wait, TT[7], TT[5], r2(sum(x["o"] for x in I)), late, len(op), r2(sum(j["N"] for j in op)), r2(sum(N(j["S"]) for j in op)), win]):
        e[(DS, a_)] = v
    e[(DS, "B13")] = "Add your first job on Jobs." if not have else pl(fix, "job needs", "jobs need") + " a fix. See the red cells on Jobs." if fix else pl(over, "job is", "jobs are") + " heading over budget. See the list below." if over else pl(late, "invoice is", "invoices are") + " late. Time to call." if late else pl(watch, "job needs", "jobs need") + " a closer look." if watch else pl(wait, "change order is", "change orders are") + " waiting for a yes." if wait else "Every job is on track. Nice work!"
    A, B = sorted(j["AD"] for j in op), sorted(x["u"] for x in I if x["u"] != "")
    for k in range(9):
        r = 17 + k
        j = J[A[k] % 1000 - 1] if k < len(A) else None
        put(DS, r, "SBCDEUV", [A[k] % 1000, j["n"], j["Q"], j["S"], j["U"], j["P"], j["O"]] if j else [0] + [""] * 6)
        x = I[B[k] % 1000 - 1] if k < len(B) else None
        put(DS, r, "TGHI", [B[k] % 1000, x["j"], x["am"], x["st"]] if x else [0, "", "", ""])
    W = [x for x in X if x[3] != ""]
    for k in range(7):
        x = W[k] if k < len(W) else None
        put(DS, 29 + k, "SBCE", [x[3], x[4], x[5] or "", x[1]] if x else [0, "", "", ""])
        put(DS, 29 + k, "GHI", [bl[k][1], bl[k][4], bl[k][5]])
    return e


