def model(data):
    e = {}
    SET, PL, EX, LG, CD, PR, BO, YV, DS = G.SET_T, G.PL_T, G.EX_T, G.LG_T, G.CD_T, G.PR_T, G.BO_T, G.YV_T, G.DASH_T
    def D(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v) or 0
    pos = lambda v: max(0, N(v))
    def num(v):                               # how a number looks inside text
        return str(int(v)) if float(v).is_integer() else repr(round(float(v), 10))
    sh = lambda w, r: f"{num(w)} x {num(r)}" if pos(w) else f"{num(r)} reps"
    TD = D(SET, "C6", data["today"]) or serial(TODAY)
    now, Y = ymd(TD), ymd(TD).year
    nm = trim(data["name"])
    unit = "kg" if tkey(data["unit"])[:1] == "k" else "lb"
    dist = "km" if unit == "kg" else "mi"
    mon = int(tkey(data["mon"])[:1] != "s")
    days = min(7, int(data["days"])) if N(data["days"]) >= 1 else 3
    card, goalw = pos(data["card"]), pos(data["goalw"])
    step = pos(data["step"]) or (2.5 if unit == "kg" else 5)
    ms = pos(data["msets"]) or 10
    WS = TD - (now.weekday() if mon else now.isoweekday() % 7)
    today = trim(data["week"][now.weekday()])
    for i, v in enumerate([TD, nm, unit, mon, days, card, goalw, step, ms, WS, Y, dist, today, today.lower()]):
        e[(SET, f"R{4 + i}")] = v
    # log
    L = []
    for k, (d, x, w, s, r, _) in enumerate(data["log"]):
        dd, kk = D(LG, f"B{6 + k}", d), tkey(x)
        ok = bool(dd and kk and pos(s) and pos(r))
        a = dict(k=k, d=dd if ok else 0, x=kk, w=w, s=s, r=r)
        a["u"] = 0 if not ok else xround(w * (1 + r / 30 if r > 1 else 1), 1) if pos(w) else r / 1000
        a["v"] = a["d"] * 1000 + k + 1 if ok else 0
        L.append(a)
    exkeys = [tkey(x[0]) for x in data["ex"]]
    muskeys = [tkey(x[1]) for x in data["ex"]]
    seen, seen2, best = set(), set(), {}
    for a in L:                               # first line of a day / of an exercise that day, in sheet order
        a["f1"] = int(bool(a["d"]) and a["d"] not in seen)
        a["f2"] = int(bool(a["d"]) and (a["d"], a["x"]) not in seen2)
        if a["d"]:
            seen.add(a["d"]); seen2.add((a["d"], a["x"]))
    for a in sorted((a for a in L if a["d"]), key=lambda a: a["v"]):
        a["prev"] = best.get(a["x"], 0)
        a["pr"] = 0 < a["prev"] < a["u"]
        best[a["x"]] = max(a["prev"], a["u"])
    for a in L:
        r, ok = 6 + a["k"], a["d"] > 0
        a.setdefault("prev", 0); a.setdefault("pr", False)
        y = exkeys.index(a["x"]) + 1 if a["x"] and a["x"] in exkeys else 0
        a["m"] = muskeys[y - 1] if ok and y else ""
        a["vol"] = xround(a["w"] * a["s"] * a["r"], 1) if ok and pos(a["w"]) else ""
        a["sets"] = a["s"] if ok else 0
        for c, v in zip(["T", "S", "U", "V", "W", "X", "Y", "Z", "AA", "AB", "AC", "H", "I", "J"], [a["x"], a["d"], a["u"], a["v"], a["f1"], a["f2"], y, a["prev"], a["v"] if a["pr"] else "", a["m"], a["sets"], a["vol"], a["u"] if ok and pos(a["w"]) else "", "New best" if a["pr"] else ""]):
            e[(LG, f"{c}{r}")] = v
    e[(LG, "D5")] = f"Weight ({unit})"
    V_ = [a for a in L if a["d"]]
    # exercises
    E = []
    e[(EX, "J5")] = f"Est. max ({unit})"
    for k, (x, mu, ts, tr, st) in enumerate(data["ex"]):
        r, kk = 6 + k, exkeys[k]
        mine = sorted((a for a in V_ if a["x"] == kk), key=lambda a: a["v"]) if kk else []
        ts_, tr_, st_ = pos(ts) or 3, pos(tr) or 10, pos(st) or step
        la = mine[-1] if mine else None
        mxu = max((a["u"] for a in mine), default=0)
        be = min((a for a in mine if a["u"] == mxu), key=lambda a: a["k"], default=None)
        tn = "" if not kk else "Start light" if not la else sh(la["w"], la["r"] + 1) if not pos(la["w"]) or la["r"] < tr_ else sh(xround(la["w"] + st_, 2), tr_)
        o = dict(T=kk, S=muskeys[k], Y=ts_, Z=tr_, U=la["k"] + 1 if la else 0, V=mxu, W=be["k"] + 1 if be else 0, G=la["d"] if la else "", H=sh(la["w"], la["r"]) if la else "", I=sh(be["w"], be["r"]) if be else "", J="" if mxu < 1 else mxu, K="" if not kk else sum(a["f2"] for a in mine), L=tn)
        for c, v in o.items():
            e[(EX, f"{c}{r}")] = v
        o["mu"] = tx(mu)
        E.append(o)
    # plan
    P = []
    for k, (w, x, _, _) in enumerate(data["plan"]):
        r, wk, xk = 6 + k, tkey(w), tkey(x)
        o = E[exkeys.index(xk)] if xk and xk in exkeys else None
        done = "✓" if xk and any(a["x"] == xk and a["d"] == TD for a in V_) else ""
        t = bool(wk and xk and wk == today.lower())
        vals = dict(T=wk, U=xk, V=exkeys.index(xk) + 1 if o else 0, W=k + 1 if t else "", F="" if not xk else o["mu"] if o else "Not in Exercises", G=o["Y"] if o else "", H=o["Z"] if o else "", I=o["H"] if o else "", J=o["L"] if o else "", K=done)
        for c, v in vals.items():
            e[(PL, f"{c}{r}")] = v
        P.append(dict(vals, x=x, k=k))
    for k, w in enumerate(data["works"]):
        e[(SET, f"C{G.K0 + k}")] = "" if blankish(w) else sum(1 for p in P if p["T"] == tkey(w) and p["U"])
    for k, m in enumerate(data["mus"]):
        e[(SET, f"C{G.M0 + k}")] = "" if blankish(m) else sum(1 for a, b in zip(exkeys, muskeys) if a and b == tkey(m))
    # cardio
    pace = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
    e[(CD, "E5")], e[(CD, "H5")] = f"Distance ({dist})", f"Pace (min per {dist})"
    C_, cs = [], set()
    lift = {a["d"] for a in V_}
    for k, (d, x, mi, di, _, _) in enumerate(data["car"]):
        r, dd = 6 + k, D(CD, f"B{6 + k}", d)
        ok = bool(dd and pos(mi))
        dd = dd if ok else 0
        pc = int(xround(mi / di * 60)) if ok and pos(di) else 0
        a = dict(d=dd, x=tkey(x), mi=N(mi), di=N(di), pc=pc, f=int(ok and dd not in cs and dd not in lift))
        if ok:
            cs.add(dd)
        for c, v in zip("TSUVHW", [a["x"], dd, a["f"], pc, pace(pc) if pc else "", di if pc else 0]):
            e[(CD, f"{c}{r}")] = v
        C_.append(a)
    C_ = [a for a in C_ if a["d"]]
    CY = [a for a in C_ if ymd(a["d"]).year == Y]
    big = int(G.BIG)
    for k, x in enumerate(data["acts"]):
        r, kk = 6 + k, tkey(x)
        m = [a for a in CY if a["x"] == kk]
        bp = min((a["pc"] for a in m if a["pc"]), default=big)
        e[(CD, f"X{r}")] = bp
        for c, v in zip("KLMNO", [len(m), sum(a["mi"] for a in m), xround(sum(a["di"] for a in m), 1), max((a["di"] for a in m if a["pc"]), default=0), "" if bp == big else pace(bp)]):
            e[(CD, f"{c}{r}")] = v if kk else ""
    e[(CD, "K14")], e[(CD, "L14")], e[(CD, "M14")] = len(CY), sum(a["mi"] for a in CY), xround(sum(a["di"] for a in CY), 1)
    # progress
    pk = tkey(data["pick"])
    o = E[exkeys.index(pk)] if pk and pk in exkeys else None
    mine = sorted((a for a in V_ if a["x"] == pk), key=lambda a: a["v"]) if pk else []
    last = mine[-12:]
    for c, v in zip(("S4", "T4", "U4", "F4", "H4"), [pk, exkeys.index(pk) + 1 if o else 0, len(mine), (o["I"] or "-") if o else "-", o["L"] if o else "-"]):
        e[(PR, c)] = v
    md = lambda d: f"{ymd(d):%b} {ymd(d).day}"
    for k in range(12):
        r = 7 + k
        a = last[k] if k < len(last) else None
        for c, v in zip("SBCDEFGH", [a["k"] + 1, a["d"], a["w"] if pos(a["w"]) else "Body", a["s"], a["r"], a["vol"], a["u"] if pos(a["w"]) else "", "New best" if a["pr"] else ""] if a else [0] + [""] * 7):
            e[(PR, f"{c}{r}")] = v
        a = last[max(0, len(last) - 12 + k)] if last else None
        e[(PR, f"T{r}")], e[(PR, f"U{r}")], e[(PR, f"V{r}")] = (a["k"] + 1, md(a["d"]), a["u"] if pos(a["w"]) else a["r"]) if a else (0, "", 0)
    mw = []
    for k, m in enumerate(data["mus"]):
        r, kk = G.PM + k, tkey(m)
        s = lambda lo, hi: sum(a["sets"] for a in V_ if a["m"] == kk and lo <= a["d"] <= hi)
        c = s(WS, WS + 6)
        for q_, v in zip("CDEFH", [c, s(WS - 28, WS - 1) / 4, ms, bar10(c / ms), "Goal reached" if c >= ms else f"{num(xround(ms - c, 1))} to go"]):
            e[(PR, f"{q_}{r}")] = v if kk else ""
        e[(PR, f"S{r}")], e[(PR, f"B{r}")] = kk, trim(m)
    def span(lo, hi):
        l, c = [a for a in V_ if lo <= a["d"] <= hi], [a for a in C_ if lo <= a["d"] <= hi]
        return dict(days=sum(a["f1"] for a in l) + sum(a["f"] for a in c), sets=sum(a["sets"] for a in l), vol=xround(sum(N(a["vol"]) for a in l), 4), mi=sum(a["mi"] for a in c), pr=sum(a["pr"] for a in l))
    W, st = [], 0
    for k in range(G.NK):
        r, lo = G.PW + k, WS - 7 * (G.NK - 1 - k)
        w = span(lo, lo + 6)
        st0, st = st, st + 1 if w["days"] >= days else 0
        for c, v in zip("BCDEFGHST", [lo, w["days"], w["sets"], w["vol"], w["mi"], w["pr"], "✓" if w["days"] >= days else "", st, md(lo)]):
            e[(PR, f"{c}{r}")] = v
        W.append(w)
        if k >= G.NK - 12:
            e[(DS, f"T{17 + k - G.NK + 12}")], e[(DS, f"U{17 + k - G.NK + 12}")] = w["days"], md(lo)
    streak = st or st0
    # body
    e[(BO, "C5")] = f"Weight ({unit})"
    B = []
    for k, row in enumerate(data["body"]):
        d = D(BO, f"B{6 + k}", row[0])
        kk = d * 1000 + k + 1 if d else 0
        e[(BO, f"S{6 + k}")] = kk
        B.append((kk, *row[1:]))
    first = {}
    for i, n in enumerate(G.BM):
        r = 6 + i
        m = sorted(b for b in ((b[0], b[1 + i]) for b in B) if b[0] and isnum(b[1]) and b[1] > 0)
        first[i] = (m[0][1], m[-1][1]) if m else ("", "")
        e[(BO, f"T{r}")], e[(BO, f"U{r}")] = (big - m[0][0], m[-1][0]) if m else (0, 0)
        e[(BO, f"L{r}")], e[(BO, f"M{r}")] = first[i]
        e[(BO, f"N{r}")] = xround(m[-1][1] - m[0][1], 4) if m else ""
        if i == 0:
            e[(BO, "U17")] = len(m)
            for k in range(12):
                b = m[max(0, len(m) - 12 + k)] if m else None
                e[(BO, f"X{6 + k}")], e[(BO, f"V{6 + k}")], e[(BO, f"W{6 + k}")] = (b[0] % 1000, md(b[0] // 1000), b[1]) if b else (0, "", 0)
    a, b = first[0]
    p = "" if not goalw or a == "" else 1 if a == goalw else min(1, max(0, (a - b) / (a - goalw)))
    e[(BO, "M14")], e[(BO, "U14")], e[(BO, "L15")] = goalw or "", p, "" if p == "" else bar10(p) + "  " + pct0(p)
    # year view
    yr = int(data["year"]) if 1901 <= N(data["year"]) <= 2200 else Y
    e[(YV, "AN3")], e[(YV, "B5")], e[(YV, "AN4")] = yr, str(yr), TD
    tot = [0] * 5
    car = {a["d"] for a in C_}
    for m in range(12):
        r, lo = 6 + m, serial(date(yr, m + 1, 1))
        hi = lo + days_in(yr, m + 1) - 1
        e[(YV, f"AN{r}")], e[(YV, f"AO{r}")] = lo, hi
        for i in range(31):
            d = lo + i
            e[(YV, f"{G.col(3 + i)}{r}")] = "" if d > hi else {3: "B", 1: "L", 2: "C", 0: ""}[(d in lift) + 2 * (d in car)]
        w = span(lo, hi)
        v = [len({d for d in lift | car if lo <= d <= hi}), w["sets"], w["vol"], w["mi"], w["pr"]]
        for i, c in enumerate(("AH", "AI", "AJ", "AK", "AL")):
            e[(YV, f"{c}{r}")] = v[i]
            tot[i] += v[i]
    for i, c in enumerate(("AH", "AI", "AJ", "AK", "AL")):
        e[(YV, f"{c}18")] = tot[i]
    # dashboard
    w = W[-1]
    T = [p for p in P if p["W"] != ""]
    done = sum(1 for p in T[:8] if p["K"])
    left = days - w["days"]
    e[(DS, "B3")] = ("Hello! " if not nm else f"Hello, {nm}! ") + f"{now:%A, %B} {now.day}, {Y}"
    ms0 = serial(now.replace(day=1))
    for c, v in zip(("R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"),
                    [len(T), done, streak, left, today or "Rest day", f"{w['days']} of {days}", "26+" if streak >= 26 else streak, sum(1 for a in V_ if a["pr"] and ms0 <= a["d"] <= TD), w["sets"], f"{int(xround(w['vol'])):,} {unit}", num(w["mi"]) + (f" of {num(card)}" if card else "") + " min", "-" if b == "" else f"{num(b)} {unit}"]):
        e[(DS, c)] = v
    n = min(8, len(T))
    if not today:
        msg = f"Rest day. {left} more training day{'' if left == 1 else 's'} to reach your goal this week." if left > 0 else "Rest day. You reached your goal this week!"
    elif not T:
        msg = f"Add exercises to {today} on the Plan tab."
    elif not done:
        msg = f"Today is {today}: {len(T)} exercise{'' if len(T) == 1 else 's'}. Let's go!"
    else:
        msg = f"{done} of {n} exercises done. Keep going!" if done < n else "Workout done. Nice work!"
    e[(DS, "B13")] = msg
    rec = sorted((a for a in V_ if a["pr"]), key=lambda a: -a["v"])
    for k in range(8):
        r = 17 + k
        p = T[k] if k < len(T) else None
        for c, v in zip("RBCDEF", [p["k"] + 1, p["x"], f"{num(p['G'])} x {num(p['H'])}" if p["V"] else "-", p["I"], p["J"], p["K"]] if p else [0] + [""] * 5):
            e[(DS, f"{c}{r}")] = v
        a = rec[k] if k < len(rec) else None
        for c, v in zip("SHIJ", [a["k"] + 1, a["d"], data["log"][a["k"]][1], sh(a["w"], a["r"])] if a else [0, "", "", ""]):
            e[(DS, f"{c}{r}")] = v
    return e


