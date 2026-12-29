def model(data):
    e = {}
    SET, PL, GA, CA, MP, CR, HA, BU, DS = G.SET_T, G.PL_T, G.GA_T, G.CA_T, G.MP_T, G.CR_T, G.HA_T, G.BU_T, G.DASH_T
    on = lambda x: x is not None and x is not False and x != ""
    pos = lambda v: max(0, N(v))
    def D(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
        return vdate(v) or 0
    TD = D(SET, "C6", data["today"]) or serial(TODAY)
    LF, FF = D(SET, "C8", data["lf"]), D(SET, "C9", data["ff"])
    now, Y = ymd(TD), ymd(TD).year
    nm, unit = trim(data["name"]), "kg" if tkey(data["unit"])[:1] == "k" else "lb"
    GY = ymd(LF).year if LF else Y
    for i, v in enumerate([TD, nm, LF, FF, Y, unit, GY]):
        e[(SET, f"R{4 + i}")] = v
    ffd = FF - LF if LF and FF and FF >= LF else ""
    tof = "" if not FF else "Past" if FF < TD else FF - TD
    e[(SET, "C13")], e[(SET, "C14")] = ffd, tof
    e[(SET, "D13")] = "Add both frost dates." if ffd == "" else "Plants that need more days than this should start indoors."
    # plant list
    P = []
    for k, (n, ty, ind, out, days, pick, sp, pr, _) in enumerate(data["plants"]):
        kk = tkey(n)
        l = LF + int(xround(7 * out)) if kk and LF and isnum(out) else ""
        i = LF - int(xround(7 * ind)) if kk and LF and pos(ind) else ""
        dd = int(days) if pos(days) else 0
        m = l + dd if l != "" and pos(days) else ""
        last = FF - dd if kk and FF and pos(days) else ""
        P.append(dict(k=k, n=n, key=kk, ty=0 if not kk else {"vegetable": 1, "herb": 2, "flower": 3, "fruit": 4}.get(tkey(ty), 5), K=i, L=l, M=m, N=last, O="" if l == "" or last == "" else "Yes" if l <= last - 14 else "Just" if l <= last else "Too long", days=days, dd=dd, pick=pos(pick), sp=pos(sp), pr=pos(pr), lb=0, w=0))
    find = lambda kk: next((p for p in P if p["key"] == kk), None) if kk else None
    e[(PL, "I5")] = "Store price per " + unit
    # harvest
    H = []
    for k, (d, n, lb, pr) in enumerate(data["harv"]):
        r, dd, kk = 6 + k, D(HA, f"B{6 + k}", d), tkey(n)
        s = dd if dd and kk and pos(lb) else 0
        p = find(kk)
        w = r2(lb * (pos(pr) if isnum(pr) else p["pr"] if p else 0)) if s else ""
        yr = bool(s) and ymd(s).year == Y
        for c, v in zip("TSUFV", [kk, s, lb if yr else 0, w, w if yr else 0]):
            e[(HA, f"{c}{r}")] = v
        if yr:
            H.append((ymd(s).month, kk, lb, w))
    tot = [0, 0]
    for m in range(12):
        a, b = xround(sum(h[2] for h in H if h[0] == m + 1), 2), xround(sum(h[3] for h in H if h[0] == m + 1), 2)
        e[(HA, f"I{6 + m}")], e[(HA, f"J{6 + m}")] = a, b
        tot[0] += a; tot[1] += b
    tot = [xround(x, 2) for x in tot]
    e[(HA, "I18")], e[(HA, "J18")] = tot
    e[(HA, "D5")], e[(HA, "E5")], e[(HA, "I5")], e[(HA, "I21")] = f"Weight ({unit})", f"Price per {unit}", f"Picked ({unit})", f"Picked ({unit})"
    for p in P:
        r = 6 + p["k"]
        if p["key"]:
            p["lb"], p["w"] = xround(sum(h[2] for h in H if h[1] == p["key"]), 2), xround(sum(h[3] for h in H if h[1] == p["key"]), 2)
        p["x"] = p["w"] + p["lb"] / 1e6 + (100 - p["k"] - 1) / 1e9 if p["lb"] > 0 else ""
        for c, v in zip("TUKLMNOVWX", [p["key"], p["ty"], p["K"], p["L"], p["M"], p["N"], p["O"], p["lb"], p["w"], p["x"]]):
            e[(PL, f"{c}{r}")] = v
    top = sorted((p for p in P if p["x"] != ""), key=lambda p: -p["x"])
    for k in range(10):
        p = top[k] if k < len(top) else None
        for c, v in zip("WHIJ", [p["k"] + 1, p["n"], p["lb"], p["w"]] if p else [0, "", "", ""]):
            e[(HA, f"{c}{22 + k}")] = v
    # my garden
    wh = lambda a, d: f"{a} " + ("today" if d == TD else "tomorrow" if d == TD + 1 else f"in {d - TD} days")
    R = []
    for k, (n, bed, q, d, dn) in enumerate(data["garden_rows"]):
        r, kk = 6 + k, tkey(n)
        p, u = find(kk), D(GA, f"E{6 + k}", d)
        g = p["L"] if p else ""
        h = "" if not p else (u + p["dd"] if pos(p["days"]) else "") if u else p["M"]
        sp = "" if not p else xround(pos(q) * (p["sp"] / 12) ** 2, 1)
        if not kk:
            v = 0
        elif on(dn):
            v = 1
        elif not p:
            v = 9
        elif u and u <= TD:
            v = 2 if h != "" and h <= TD else 3
        elif g == "":
            v = 8
        elif p["K"] != "" and p["K"] >= TD:
            v = 6
        elif g > TD:
            v = 7
        else:
            v = 5 if p["N"] != "" and p["N"] < TD else 4
        w = {2: h, 3: N(h), 4: TD, 6: p and p["K"], 7: g}.get(v, 0)
        x = max(w, TD) * 1000 + k + 1 if w else ""
        st = "" if not v else ["Done", "Ready to pick", "Growing" if h == "" else wh("Pick", h), "Plant now", "Too late this year", None, None, "Add dates", "Not on Plant List"][v - 1] or (wh("Start seeds", w) if v == 6 else wh("Plant", g))
        for c, vv in zip("TSUGHIVWXJ", [kk, p["k"] + 1 if p else 0, u, g, h, sp, v, w, x, st]):
            e[(GA, f"{c}{r}")] = vv
        R.append(dict(n=n, bed=bed, v=v, sp=N(sp), x=x, w=w, st=st, k=k))
    A = B = 0
    bar = lambda a, b: bar10(a / b) + " " + pct0(a / b)
    for k, (n, a, b) in enumerate(data["beds"]):
        r, kk = 6 + k, tkey(n)
        o = xround(a * b, 1) if kk and pos(a) and pos(b) else ""
        u = xround(sum(x["sp"] for x in R if tkey(x["bed"]) == kk and x["v"] > 1), 1) if kk else ""
        e[(GA, f"O{r}")], e[(GA, f"P{r}")], e[(GA, f"Q{r}")] = o, u, "" if o == "" or u == "" else bar(u, o)
        A += N(o); B += N(u)
    A, B = xround(A, 1), xround(B, 1)
    e[(GA, "O14")], e[(GA, "P14")], e[(GA, "Q14")] = A, B, bar(B, A) if A else ""
    # calendar
    e[(CA, "B3")] = f"Growing year {GY}.  S = start seeds indoors, P = plant outside, G = growing, H = harvest"
    st = [serial(date(GY, i // 2 + 1, 16 if i % 2 else 1)) for i in range(24)] + [serial(date(GY + 1, 1, 1))]
    e[(CA, "AC4")], e[(CA, "AA4")] = TD, st[24]
    for i in range(24):
        e[(CA, f"{G.col(3 + i)}4")] = st[i]
    for p in P:
        r = 6 + p["k"]
        s, l, h = N(p["K"]), N(p["L"]), N(p["M"])
        z = h + max(1, int(xround(7 * p["pick"]))) - 1 if h else 0
        for c, v in zip(("B", "AC", "AD", "AE", "AF"), [trim(p["n"]), s, l, h, z]):
            e[(CA, f"{c}{r}")] = v
        for i in range(24):
            a, b = st[i], st[i + 1]
            v = "" if not l else "P" if a <= l < b else "H" if h and h < b and z >= a else "G" if l < a and h >= b else "S" if s and s < b and l >= b else ""
            e[(CA, f"{G.col(3 + i)}{r}")] = v
    # map
    cnt = [0] * 6
    for i, row in enumerate(data["map"]):
        for j, x in enumerate(row):
            p = find(tkey(x))
            t = 0 if blankish(x) else p["ty"] if p else 5
            cnt[t] += 1
            e[(MP, f"{G.col(28 + j)}{5 + i}")] = t
    for i in range(5):
        e[(MP, f"X{5 + i}")] = cnt[i + 1]
    e[(MP, "X10")] = cnt[0]
    # care
    J = []
    for k, (n, ev, d) in enumerate(data["jobs"]):
        r, dd = 6 + k, D(CR, f"D{6 + k}", d)
        s = 0 if blankish(n) or N(ev) < 1 else dd + int(ev) if dd else TD
        t = "" if blankish(n) else "Add days" if not s else "Late" if s < TD else "Today" if s == TD else "Tomorrow" if s == TD + 1 else f"In {s - TD} days"
        for c, v in zip("STEF", [s, s * 1000 + k + 1 if s else "", s or "", t]):
            e[(CR, f"{c}{r}")] = v
        if s:
            J.append((s, k, n, t))
    e[(CR, "U4")] = f"{now:%B}"[:3].lower()
    # budget
    e[(BU, "B3")] = f"Costs from {Y} count here."
    X = []
    for k, (d, _, c, a) in enumerate(data["exp"]):
        dd = D(BU, f"B{6 + k}", d)
        ok = int(bool(dd) and isnum(a) and ymd(dd).year == Y)
        e[(BU, f"S{6 + k}")], e[(BU, f"T{6 + k}")] = ok, tkey(c)
        if ok:
            X.append((tkey(c), a))
    for k, (c, b) in enumerate(data["cats"]):
        kk = tkey(c)
        s = xround(sum(x[1] for x in X if x[0] == kk), 2)
        for cc, v in zip("IJK", [s, xround(pos(b) - s, 2), bar10(s / b) if pos(b) else ""]):
            e[(BU, f"{cc}{6 + k}")] = v if kk else ""
    b, s = xround(sum(pos(c[1]) for c in data["cats"]), 2), xround(sum(x[1] for x in X), 2)
    dif = xround(tot[1] - s, 2)
    for c, v in zip(("H14", "I14", "J14", "K14", "H17", "H18", "H19"), [b, s, xround(b - s, 2), bar10(s / b) if b else "", tot[1], s, dif]):
        e[(BU, c)] = v
    e[(BU, "G20")] = "Log a harvest or a cost to begin." if tot[1] + s == 0 else "Your garden has paid for itself this year!" if dif >= 0 else f"Pick {money0(-dif)} more to cover this year's costs."
    # dashboard
    n = lambda v: sum(1 for x in R if x["v"] == v)
    r4, r5, r6, r7 = n(2), n(2) + n(3), n(4), sum(1 for j in J if j[0] <= TD)
    e[(DS, "B3")] = ("Hello! " if not nm else f"Hello, {nm}! ") + (trim(data["garden"]) + ", " if not blankish(data["garden"]) else "") + fmt_full(TD)
    for c, v in zip(("R4", "R5", "R6", "R7", "B6", "D6", "F6", "H6", "B10", "D10", "F10", "H10"), [r4, r5, r6, r7, r4, r5, r7, "-" if tof == "" else tof, f"{xround(tot[0], 1):,.1f} {unit}", tot[1], s, pct0(B / A) if A else "-"]):
        e[(DS, c)] = v
    e[(DS, "B13")] = ("Add your two frost dates on Setup to get your planting dates." if not LF or not FF else f"{r4} planting{' is' if r4 == 1 else 's are'} ready to pick. Enjoy!" if r4 else f"Time to plant! {r6} row{'' if r6 == 1 else 's'} on My Garden {'is' if r6 == 1 else 'are'} waiting." if r6
                      else f"{r7} garden job{'' if r7 == 1 else 's'} to do today." if r7 else "All caught up. Go smell the flowers!")
    nx, J = sorted((x for x in R if x["x"] != ""), key=lambda x: x["x"]), sorted(J)
    for k in range(9):
        r = 17 + k
        a = nx[k] if k < len(nx) else None
        for c, v in zip("SBCDE", [a["k"] + 1, a["n"], tx(a["bed"]), a["w"], a["st"]] if a else [0, "", "", "", ""]):
            e[(DS, f"{c}{r}")] = v
        j = J[k] if k < len(J) else None
        for c, v in zip("TGHI", [j[1] + 1, j[2], j[0], j[3]] if j else [0, "", "", ""]):
            e[(DS, f"{c}{r}")] = v
    return e


def fmt_full(s):
    d = ymd(s)
    return f"{d:%B} {d.day}, {d.year}"


