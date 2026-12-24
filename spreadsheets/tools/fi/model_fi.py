

def model(data):
    e = {}
    SET, AC, SP, TY, WI, YR, CK, DS = G.SET_T, G.AC_T, G.SP_T, G.TY_T, G.WI_T, G.YR_T, G.CK_T, G.DASH_T
    if isinstance(data["today"], tuple):
        e[(SET, "C6")] = lit(data["today"])
    TD = vdate(data["today"]) or serial(TODAY)
    Y0 = ymd(TD).year
    pc = lambda k, d: pctin(data[k]) if isnum(data[k]) else d
    nm, age = trim(data["name"]), min(100, max(0, math.floor(N(data["age"]))))
    ret, inf, gr, rr = pc("ret", .07), pc("inf", .03), pc("gr", 0), pc("rr", .05)
    wr = pctin(data["wr"]) if N(data["wr"]) > 0 else .04
    pos = lambda k, d: math.floor(data[k]) if N(data[k]) > 0 else d
    stop = max(age, pos("stop", 0)) if N(data["stop"]) > 0 else ""
    end = min(age + 70, max(age + 1, pos("end", 95)))
    pen, page = max(0, N(data["pen"])), pos("page", 67)
    real, realr = (1 + ret) / (1 + inf) - 1, (1 + rr) / (1 + inf) - 1
    # accounts
    on = [tkey(x[4]) != "no" for x in data["acc"]]
    P, S = (r2(sum(max(0, N(x[c])) for x, o in zip(data["acc"], on) if o)) for c in (2, 3))
    for k, x in enumerate(data["acc"]):
        e[(AC, f"S{6 + k}")] = int(on[k])
        e[(AC, f"G{6 + k}")] = x[2] / P if on[k] and N(x[2]) > 0 and P else ""
    e[(AC, "D20")], e[(AC, "E20")] = P, S
    e[(AC, "D21")], e[(AC, "E21")] = (r2(sum(max(0, N(x[c])) for x in data["acc"])) for c in (2, 3))
    # spending
    T = [0, 0]
    for k, (n, a, b) in enumerate(data["sp"]):
        r = 6 + k
        u = r2(12 * max(0, N(a)))
        v = r2(12 * max(0, b)) if isnum(b) else u
        T = [T[0] + u, T[1] + v]
        show = trim(n) != "" or N(a) or N(b)
        for c, x in zip("STEFG", [u, v, u if show else "", v if show else "", r2(v - u) if show else ""]):
            e[(SP, f"{c}{r}")] = x
    now, after = r2(T[0]), r2(T[1])
    for c, x in zip("CDEFG", [r2(now / 12), r2(after / 12), now, after, r2(after - now)]):
        e[(SP, f"{c}26")] = x
    FIRE = r2(after / wr)

    def path(p, s, g):
        out = [p]
        for n in range(1, 71):
            out.append(r2(out[-1] * (1 + g) + s * (1 + gr) ** (n - 1)))
        return out

    def years(pt, t):
        return next((i for i, b in enumerate(pt) if b >= t), None)
    base = path(P, S, real)
    yrs = years(base, FIRE) if FIRE else None
    big = lambda y: min(range(71), key=lambda i: i) + 1000 if y is None else y
    work = stop - age if stop != "" else big(yrs)
    for r, v in zip(range(4, 25), [TD, nm, age, ret, inf, wr, gr, rr, stop, end, pen, page, real, realr, P, S, now, after, FIRE, big(yrs), work]):
        e[(SET, f"R{r}")] = v
    e[(SET, "C21")], e[(SET, "C22")] = real, realr

    def res(tab, r, num, cols, y, h="S"):
        e[(tab, f"{h}{r}")] = 0 if num == "" else big(y)
        for c, v in zip(cols, ["", "", ""] if num == "" else ["70+", "-", "-"] if y is None else [y, age + y, Y0 + y]):
            e[(tab, f"{c}{r}")] = v
    # types
    types = []
    e[(TY, "T6")] = wr
    for k, (n, sh, inc) in enumerate(data["ty"]):
        r = 6 + k
        if trim(n) == "" or after == 0:
            need = num = pt = ""
        else:
            s = (sh / 100 if sh >= 10 else max(0, sh)) if isnum(sh) else 1
            need = r2(max(0, after * s - max(0, N(inc))))
            num = r2(need / wr)
            pt = min(1, P / num) if num else 1
        for c, v in zip("EFG", [need, num, pt]):
            e[(TY, f"{c}{r}")] = v
        res(TY, r, num, "HIJ", None if num == "" else years(base, num) if num else 0)
        types.append((trim(n), num, e[(TY, f"I{r}")]))
    for k, w in enumerate(data["wr2"]):
        r = 15 + k
        t = pctin(w) if N(w) > 0 else 0
        num = r2(after / t) if t and after else ""
        e[(TY, f"T{r}")], e[(TY, f"C{r}")], e[(TY, f"G{r}")] = t, num, r2(P * t / 12) if t else ""
        res(TY, r, num, "DEF", None if num == "" else years(base, num))
    # what if
    pl = lambda x, w: f"{x} year{'' if x == 1 else 's'} {w}"
    e[(WI, "H6")], e[(WI, "L6")] = FIRE or "", "-"
    res(WI, 6, FIRE or "", "IJK", yrs)
    e[(WI, "S6")] = big(yrs)
    sc = []
    for k, (n, more, less, lump, dr, w) in enumerate(data["wi"]):
        r = 7 + k
        act = trim(n) != "" or any(isnum(x) for x in (more, less, lump, dr, w))
        w2 = pctin(w) if N(w) > 0 else wr
        d = N(dr) / 100 if abs(N(dr)) >= 1 else N(dr)
        g2, s2, p2 = (1 + ret + d) / (1 + inf) - 1, max(0, S + 12 * N(more)), max(0, P + N(lump))
        pth = path(p2, s2, g2)
        sc.append(pth)
        num = r2(max(0, after - 12 * N(less)) / w2) if act and after else ""
        y = None if num == "" else years(pth, num) if num else 0
        for c, v in zip("TUVWXH", [int(act), w2, g2, s2, p2, num]):
            e[(WI, f"{c}{r}")] = v
        res(WI, r, num, "IJK", y)
        e[(WI, f"L{r}")] = ("" if num == "" else "Still 70+ years" if y is None and yrs is None else "Now within reach" if yrs is None else "Out of reach" if y is None else "Same year" if y == yrs else pl(yrs - y, "sooner") if y < yrs else pl(y - yrs, "later"))
    # year by year
    bal, short = P, []
    for n in range(71):
        r = 6 + n
        ok = age + n <= end
        Yv = lambda c, v: e.__setitem__((YR, f"{c}{r}"), v)
        Yv("U", n), Yv("K", int(ok)), Yv("B", Y0 + n if ok else ""), Yv("C", age + n if ok else ""), Yv("H", FIRE if ok and FIRE else ""), Yv("L", base[n])
        for k in range(8):
            Yv(G.wc(k), sc[k][n])
        if n == 0:
            for c, v in zip("DEFGIV", [0, 0, 0, P, "Today", 0]):
                Yv(c, v)
            continue
        if not ok:
            for c in "DEFGI":
                Yv(c, "")
            Yv("V", 0)
            continue
        if n <= work:
            add, out, g, ph, sh = r2(S * (1 + gr) ** (n - 1)), 0, r2(bal * real), "Saving", 0
        else:
            need = max(0, after - (pen if age + n - 1 >= page else 0))
            add, out = 0, r2(min(bal, need))
            sh = int(bal + .005 < need)
            g, ph = r2((bal - out) * realr), "Money ran out" if sh else "FIRE"
        bal = r2(bal + add + g - out)
        short.append(sh)
        for c, v in zip("DEFGVI", [add, g, out, bal, sh, ph]):
            Yv(c, v)
    # check-ins
    last = None
    for k, (d, v, _) in enumerate(data["ck"]):
        r = 6 + k
        if isinstance(d, tuple):
            e[(CK, f"B{r}")] = lit(d)
        s = max(0, v) if vdate(d) != "" and isnum(v) else ""
        for c, x in zip("SEFG", [s, "" if s == "" or last is None else r2(s - last), "" if s == "" or not FIRE else s / FIRE, "" if s == "" or not FIRE else bar10(s / FIRE)]):
            e[(CK, f"{c}{r}")] = x
        last = last if s == "" else s
    # dashboard
    D = lambda c, v: e.__setitem__((DS, c), v)
    t = ymd(TD)
    D("B3", (nm + "  |  " if nm else "") + f"{t:%B} {t.day}, {t.year}")
    far, rate, nsh = min(1, P / FIRE) if FIRE else 0, S / (S + now) if S + now else 0, sum(short)
    lasts = end if not nsh else age + short.index(1)
    for r, v in zip(range(4, 9), [far, big(yrs), rate, nsh, lasts]):
        D(f"R{r}", v)
    D("B6", FIRE), D("D6", P), D("F6", far), D("H6", "-" if not FIRE else "70+" if yrs is None else yrs)
    D("B10", "-" if yrs is None else f"{age + yrs} (in {Y0 + yrs})"), D("D10", S), D("F10", rate), D("H10", "-" if not after else f"Age {lasts}" + ("" if nsh else "+"))
    D("B13", f"{bar10(far)}  {money0(P)} of {money0(FIRE)}")
    D("B14", "Start on Setup: type your age." if not age else "Next, fill in Spending to get your FIRE number." if not after else "You've reached your FIRE number. Congratulations!" if yrs == 0
      else "You're more than 70 years away on this plan. Try saving more or spending less on What If." if yrs is None else f"Careful: this plan runs out of money at age {lasts}. Try a later stop age, or a lower withdrawal rate." if nsh
      else f"Keep going! You could reach FIRE at age {age + yrs}." if stop == "" else f"You plan to stop at {stop}, {yrs - work} year{'' if yrs - work == 1 else 's'} before you reach your FIRE number." if work < yrs else f"Your stop age of {stop} gives you time to reach your FIRE number.")
    for k, p in enumerate([None, .25, .5, .75, 1]):
        r = 18 + k
        x = 100000 if p is None else r2(FIRE * p) if FIRE else ""
        y = None if x == "" else years(base, x)
        for c, v in zip("CSDE", [x, 0 if x == "" else big(y), "" if x == "" else "-" if y is None else "Reached" if y == 0 else age + y, "" if x == "" else "-" if y is None else "✓" if y == 0 else Y0 + y]):
            D(f"{c}{r}", v)
        for c, v in zip("GHI", types[k]):
            D(f"{c}{r}", v)
    for i in range(25):
        n = math.floor((end - age) * i / 24 + .5 + 1e-9)
        D(f"S{40 + i}", n), D(f"T{18 + i}", age + n), D(f"U{18 + i}", e[(YR, f"G{6 + n}")]), D(f"V{18 + i}", FIRE)
    for k in range(4):
        D(f"B{27 + k}", trim(data["wi"][k][0])), D(f"D{27 + k}", e[(WI, f"I{7 + k}")]), D(f"E{27 + k}", e[(WI, f"L{7 + k}")])
    for k, v in enumerate([now, after, S, pen]):
        D(f"H{27 + k}", v), D(f"I{27 + k}", r2(v / 12))
    return e


