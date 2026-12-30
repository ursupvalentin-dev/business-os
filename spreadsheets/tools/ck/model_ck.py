def model(data):
    e = {}
    SET, IN, RC, FL, SZ, QU, OD, MO, DS = G.SET_T, G.IN_T, G.RC_T, G.FL_T, G.SZ_T, G.QU_T, G.OD_T, G.MO_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    r4 = lambda v: xround(v, 4)
    r1 = lambda v: xround(v, 1)
    usd = lambda v: f"${v:,.2f}"
    pl = lambda n, a, b: f"{n} {a if n == 1 else b}"
    num = lambda v: tx(v) if v != int(v) else str(int(v))
    wk = lambda t: math.floor((math.floor(t) - 2) / 7)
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
    PAY, OVH, LOSS, MAR = pos(data["pay"]), pos(data["ovh"]), min(.9, pos(data["loss"])), pos(data["mar"])
    END = min(.99, max(0, data["end"])) if isnum(data["end"]) else -1
    DEP, FEE, MILE, CAP = min(1, pos(data["dep"])), pos(data["fee"]), pos(data["mile"]), math.floor(pos(data["cap"]))
    for i, v in enumerate([nm, TD, YR, PAY, OVH, LOSS, MAR, END, DEP, FEE, MILE, CAP]):
        e[(SET, f"R{4 + i}")] = v
    den = xround(1 - FEE - MAR, 6)
    bad = den < .05
    e[(SET, "B18")] = "Your fees and profit add up to almost the whole price. Lower one of them." if bad else ""
    def up(x):
        if END < 0: return r2(x)
        b = math.floor(x) + END
        return r2(b + (1 if r2(b) < r2(x) else 0))
    ik, fk = [tkey(x[0]) for x in data["ing"]], [tkey(x[0]) for x in data["fla"]]
    ic = [r4(pos(x[4]) / x[3]) if N(x[3]) > 0 else 0 for x in data["ing"]]
    # recipes
    RR = []
    for a, b, c in data["rec"]:
        s, t = find(tkey(a), fk), find(tkey(b), ik)
        u = pos(c) if s and t else 0
        RR.append((s, t, u, r4(u * ic[t - 1]) if u else "", tkey(a) or tkey(b)))
    for k, (s, t, u, f, an) in enumerate(RR):
        tot = sum(N(x[3]) for x in RR if x[0] == s)
        st = "" if not an else "Check the flavor" if not s else "Check the ingredient" if not t else "Add the amount" if not u else "Listed twice" if sum(x[0] == s and x[1] == t for x in RR) > 1 else "Good"
        put(RC, 6 + k, "STUEFGH", [s, t, u, trim(data["ing"][t - 1][2]) if t else "", f, xround(f / tot, 3) if N(f) else "", st])
    for k, x in enumerate(data["ing"]):
        o = ik[k]
        put(IN, 6 + k, "SGHI", [o] + ([ic[k], sum(y[1] == k + 1 and y[2] > 0 for y in RR), "Listed twice" if ik.count(o) > 1 else "Add amount" if N(x[3]) <= 0 else "Add price" if N(x[4]) <= 0 else "Good"] if o else [""] * 3))
    # flavors
    FF = []
    for k, (n, part, sv, mi) in enumerate(data["fla"]):
        m = [x for x in RR if x[0] == k + 1]
        VV, W, X = sum(N(x[3]) for x in m), sum(x[2] == 0 for x in m) if fk[k] else 0, sum(x[2] > 0 for x in m)
        ok = int(bool(fk[k]) and not W and X > 0 and N(sv) > 0)
        a = [r2(VV), r4(VV / sv / (1 - LOSS)), r4(pos(mi) / sv)] if ok else ["", "", ""]
        put(FL, 6 + k, "TVWXUYFGHI", [fk[k], VV, W, X, ok, fk[k] if ok else "", *a, "" if not fk[k] else "Check the recipe" if W else "Add the recipe" if not X else "Add the servings" if N(sv) <= 0 else "Good"])
        FF.append((fk[k] if ok else "", N(a[1]), N(a[2])))
    yk = [x[0] for x in FF]
    def flav(three):
        ks = [tkey(x) for x in three]
        ids = [find(k, yk) for k in ks]
        ok = int(ids[0] > 0 and all(i or not k for i, k in zip(ids[1:], ks[1:])))
        msg = "Check the cake" if not ids[0] else "Check the filling" if ks[1] and not ids[1] else "Check the frosting" if ks[2] and not ids[2] else "Good"
        return ks, ids, ok, msg, sum(FF[i - 1][1] for i in ids if i), sum(FF[i - 1][2] for i in ids if i)
    # sizes
    e[(SZ, "B4")] = "How it works"
    sk = [tkey(x[0]) for x in data["size"]]
    xk = [a if a and N(x[1]) > 0 else "" for a, x in zip(sk, data["size"])]
    for k in range(G.NZ):
        put(SZ, G.Z0 + k, "WX", [sk[k], xk[k]])
    for (n, a, b, c, mi, ex), cc, h in zip(data["style"], "FGHI", "STUV"):
        ks, ids, ok, msg, cs, ms = flav((a, b, c))
        ok = int(ok and bool(tkey(n)))
        for r, i in zip((5, 6, 7), ids): e[(SZ, f"{h}{r}")] = i
        cs, ms = (cs + pos(ex), ms + pos(mi)) if ok else (0, 0)
        for r, v in zip((8, 9, 10), (ok, cs, ms)): e[(SZ, f"{h}{r}")] = v
        e[(SZ, f"{cc}10")] = "" if not any(ks) and not tkey(n) else "Add a name" if not tkey(n) else msg
        e[(SZ, f"{cc}{G.Z0 - 1}")] = trim(n) or "-"
        for k, (z, sv, bd, xm) in enumerate(data["size"]):
            v = r2(sv * cs + pos(bd) + (sv * ms + pos(xm)) / 60 * (PAY + OVH)) / den if xk[k] and ok and not bad else 0
            e[(SZ, f"{h}{G.Z0 + k}")] = v
            e[(SZ, f"{cc}{G.Z0 + k}")] = up(v) if v else ""
    e[(SZ, "B12")] = "Your fees and profit are too high to work out a price. See Setup." if bad else ""
    # orders
    P = []
    for k, (d, who, cake, sv, pr, co, hr, pd, full, st) in enumerate(data["orders"]):
        r = 6 + k
        t = D(OD, f"B{r}", d)
        ks = tkey(st)
        S = 0 if not tkey(who) and not tkey(cake) and N(pr) <= 0 else 2 if not ks else {"quote": 1, "booked": 2, "done": 3, "cancelled": 4}.get(ks, 9)
        live = S in (2, 3)
        T = ymd(t).year * 100 + ymd(t).month if live and t else 0
        U = wk(t) if live and t else 0
        L = (0 if on(full) else max(0, r2(pos(pr) - pos(pd)))) if live else ""
        X = r2(pos(pr) * FEE) if live else 0
        M = r2(pr - X - pos(co)) if live and N(pr) > 0 else ""
        H = r2((M + hr * PAY) / hr) if M != "" and N(hr) > 0 else ""
        dd = math.floor(t) - TD
        nx = "" if not S else "Check the status" if S == 9 else "Cancelled" if S == 4 else ("Money owed" if L > 0 else "All done") if S == 3 else "Add a date" if not t else ("Old quote" if S == 1 else "Mark as Done") if dd < 0 else "Waiting to hear" if S == 1 else "Today" if dd == 0 else "Tomorrow" if dd == 1 else f"In {dd} days"
        b = (math.floor(t) if t else 99999) * 1000 + k + 1
        vv, w = b if S == 2 else "", b if N(L) > 0 else ""
        y = M + (G.NO - k) / 1000000 if T // 100 == YR and M != "" else ""
        put(OD, r, "STULXMNOVWY", [S, T, U, L, X, M, H, nx, vv, w, y])
        P.append(dict(t=t, who=who or "", cake=cake or "", sv=pos(sv), pr=pos(pr), co=pos(co), hr=pos(hr), S=S, T=T, U=U, L=L, X=X, M=M, nx=nx, v=vv, w=w, y=y))
    # quote
    q = data["q"]
    qd = D(QU, "C6", q["date"])
    good = chk = sv = mins = ingr = brd = 0
    for k, (z, a, b, c) in enumerate(q["tiers"]):
        s = find(tkey(z), xk)
        ks, ids, ok, msg, cs, ms = flav((a, b, c))
        ok = int(ok and s > 0)
        row = data["size"][s - 1] if s else None
        x = pos(row[2]) if ok else 0
        F = [row[1], r2(row[1] * cs), r1(row[1] * ms + pos(row[3]))] if ok else [""] * 3
        m = "" if not tkey(z) and not any(ks) else "Check the size" if not s else msg
        put(QU, G.T0 + k, "STUVWXFGHI", [s, *ids, ok, x, *F, m])
        good += ok; chk += m.startswith("Check"); brd += x
        if ok: sv += F[0]; ingr += F[1]; mins += F[2]
    dc = 0
    for k, (n, h, c, m) in enumerate(q["decor"]):
        a, b = (r2(h * pos(c)), r1(h * pos(m))) if N(h) > 0 else ("", "")
        put(QU, G.X0 + k, "FG", [a, b])
        dc += N(a); mins += N(b)
    mins = r1(mins)
    ls = [r2(x) for x in (ingr, brd, dc, mins / 60 * PAY, mins / 60 * OVH, pos(q["miles"]) * MILE)] if good else [""] * 6
    tot = r2(sum(ls)) if good else 0
    raw = tot / den if good and not bad else 0
    base = up(raw) if raw else 0
    P_ = r2((base + (pos(q["extra"]) if base else 0)) * (1 - min(1, pos(q["disc"]))))
    wc = sum(p["U"] == wk(qd) for p in P) if qd else 0
    for r, v in zip((5, 6, 7, 8, 9, 13, 10, 11, 12), (good, chk, sv, mins, tot, raw, base, P_, wc)):
        e[(QU, f"S{r}")] = v
    fe, pf = (r2(P_ * FEE), 0) if P_ else ("", "")
    if P_: pf = r2(P_ - tot - fe)
    dp = r2(P_ * DEP) if P_ else ""
    left = r2(P_ - dp) if P_ else ""
    for k, v in enumerate([P_ or "", r2(P_ / sv) if P_ else "", dp, left, tot if good else "", r1(mins / 60) if good else "", r2((pf + ls[3]) / mins * 60) if P_ and mins else ""]):
        e[(QU, f"F{5 + k}")] = v
    for k, v in enumerate(ls + [fe, pf, P_ or ""]):
        e[(QU, f"L{5 + k}")] = v
    e[(QU, "B12")] = "Check the tiers in red." if chk else "Pick a size and a cake below." if not good else "Your fees and profit are too high. See Setup." if bad else "You'd lose money at this price." if N(pf) < 0 else f"This cake serves {num(sv)}. They need {num(q['need'])}." if sv < N(q["need"]) else f"That week is full. You already have {pl(wc, 'cake', 'cakes')}." if CAP > 0 and wc >= CAP else f"Looks good. It serves {num(sv)}. Send the message below."
    m = G.X0 + G.NX + 2
    w = trim(q["who"])
    dt = ymd(qd) if qd else None
    lines = [f"Hi{' ' + w if w else ''}! Your cake{f' for {dt:%B} {dt.day}' if dt else ''} serves {num(sv)}.", f"The price is {usd(P_)}" + (", with delivery." if pos(q["miles"]) > 0 else "."), "Shall I save the date for you?" if not N(dp) else f"To book the date, the deposit is {usd(dp)}" + (f". The rest, {usd(left)}, is due before the day." if left > 0 else ".")] if P_ else [""] * 3
    for k, v in enumerate(lines): e[(QU, f"B{m + k}")] = v
    # monthly
    e[(MO, "B3")] = f"Booked and done cakes for {YR}, by due date. Change the year on Setup."
    tt = [0] * 7
    def rest(r, v):
        i = r2(v[5] + v[6] * PAY)
        put(MO, r, "CDEFGHJIKL", v + [i, r2(i / v[6]) if v[6] else "", r2(v[2] / v[1]) if v[1] else ""])
        return i
    for mm in range(1, 13):
        A = [p for p in P if p["T"] == YR * 100 + mm]
        v = [len(A), sum(p["sv"] for p in A)] + [r2(sum(p[c] for p in A)) for c in ("pr", "X", "co")]
        v += [r2(v[2] - v[3] - v[4]), r1(sum(p["hr"] for p in A))]
        i = rest(5 + mm, v)
        put(MO, 5 + mm, "UV", [v[2], i])
        tt = [a + b for a, b in zip(tt, v)]
    tt = [r2(x) for x in tt]
    ty = rest(18, tt)
    B = sorted(((p["y"], k) for k, p in enumerate(P) if p["y"] != ""), reverse=True)
    for k in range(10):
        if k < len(B):
            p = P[B[k][1]]
            v = [B[k][1] + 1, p["who"], p["cake"], p["pr"], p["M"]]
        else: v = [0] + [""] * 4
        put(MO, 22 + k, "SBCEF", v)
        if k < 7: put(DS, 29 + k, "GHI", [v[1], v[3], v[4]])
    for k, n in enumerate(["Quotes waiting", "Booked", "Done", "Cancelled"]):
        A = [p for p in P if p["S"] == k + 1]
        put(MO, 22 + k, "HIJ", [n, len(A), r2(sum(p["pr"] for p in A))])
    # dashboard
    c = lambda s: sum(p["nx"] == s for p in P)
    late, tw, owe, have, owed, fix = c("Mark as Done"), sum(p["U"] == wk(TD) for p in P), c("Money owed"), sum(p["S"] > 0 for p in P), r2(sum(N(p["L"]) for p in P)), c("Check the status") + c("Add a date")
    dt = ymd(TD)
    for a, v in zip(("B3", "R4", "R5", "R6", "R7", "R8", "R9", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [(nm + ", " if nm else "") + f"{dt:%B} {dt.day}, {dt.year}", late, tw, owe, have, owed, fix, tt[2], ty, r2(ty / tt[6]) if tt[6] else "-", owed, tw, sum(p["S"] == 2 for p in P), sum(p["S"] == 1 for p in P), r2(tt[2] / tt[1]) if tt[1] else "-"]):
        e[(DS, a)] = v
    e[(DS, "B13")] = "Add your first cake on Orders." if not have else pl(fix, "order needs", "orders need") + " a fix. See the red cells on Orders." if fix else pl(late, "cake is", "cakes are") + " past the due date. Mark them Done on Orders." if late else pl(owe, "finished cake isn't", "finished cakes aren't") + " paid for yet. See the list below." if owe else f"You have {tw} cakes this week. That's over your limit." if CAP > 0 and tw > CAP else pl(tw, "cake", "cakes") + " this week. Happy baking!" if tw else "No cakes this week. Time to rest or find new orders."
    A, O_ = sorted(p["v"] for p in P if p["v"] != ""), sorted(p["w"] for p in P if p["w"] != "")
    for k in range(9):
        r = 17 + k
        if k < len(A):
            i = int(A[k] % 1000); p = P[i - 1]
            put(DS, r, "SBCE", [i, p["who"], p["cake"], (f"{ymd(p['t']):%b} {ymd(p['t']).day}, " if p["t"] else "") + p["nx"].lower()])
        else: put(DS, r, "SBCE", [0, "", "", ""])
        if k < len(O_):
            i = int(O_[k] % 1000); p = P[i - 1]
            put(DS, r, "TGHI", [i, p["who"], math.floor(p["t"]) if p["t"] else "No date", p["L"]])
        else: put(DS, r, "TGHI", [0, "", "", ""])
    for k in range(7):
        w = wk(TD) + k
        A = [p for p in P if p["U"] == w]
        n = len(A)
        put(DS, 29 + k, "SBCDE", [w, w * 7 + 2, n, r1(sum(p["hr"] for p in A)), "-" if not CAP else f"Over by {n - CAP}" if n > CAP else "Full" if n == CAP else f"{CAP - n} open"])
    return e


