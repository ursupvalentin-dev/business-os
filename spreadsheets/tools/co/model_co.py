

def model(data):
    e = {}
    SET, AC, SP, TY, WI, YR, DN, CK, DS = G.SET_T, G.AC_T, G.SP_T, G.TY_T, G.WI_T, G.YR_T, G.DN_T, G.CK_T, G.DASH_T
    if isinstance(data["today"], tuple):
        e[(SET, "C6")] = lit(data["today"])
    TD = vdate(data["today"]) or serial(TODAY)
    Y0 = ymd(TD).year
    pc = lambda k, d: pctin(data[k]) if isnum(data[k]) else d
    nm, age = trim(data["name"]), min(100, max(0, math.floor(N(data["age"]))))
    ret, inf, gr = pc("ret", .07), pc("inf", .03), pc("gr", 0)
    wr = pctin(data["wr"]) if N(data["wr"]) > 0 else .04
    rage = min(age + 70, max(age + 1, math.floor(data["rage"]) if N(data["rage"]) > 0 else 65))
    pen, real = max(0, N(data["pen"])), (1 + ret) / (1 + inf) - 1
    on = [tkey(x[4]) != "no" for x in data["acc"]]
    P, S = (r2(sum(max(0, N(x[c])) for x, o in zip(data["acc"], on) if o)) for c in (2, 3))
    for k, x in enumerate(data["acc"]):
        e[(AC, f"S{6 + k}")] = int(on[k])
        e[(AC, f"G{6 + k}")] = x[2] / P if on[k] and N(x[2]) > 0 and P else ""
    e[(AC, "D20")], e[(AC, "E20")] = P, S
    e[(AC, "D21")], e[(AC, "E21")] = (r2(sum(max(0, N(x[c])) for x in data["acc"])) for c in (2, 3))
    T = [0, 0]
    for k, (n, a, b) in enumerate(data["sp"]):
        u = r2(12 * max(0, N(a)))
        v = r2(12 * max(0, b)) if isnum(b) else u
        T = [T[0] + u, T[1] + v]
        show = trim(n) != "" or N(a) or N(b)
        for c, x in zip("STEFG", [u, v, u if show else "", v if show else "", r2(v - u) if show else ""]):
            e[(SP, f"{c}{6 + k}")] = x
    now, after = r2(T[0]), r2(T[1])
    for c, x in zip("CDEFG", [r2(now / 12), r2(after / 12), now, after, r2(after - now)]):
        e[(SP, f"{c}26")] = x
    FIRE = r2(max(0, after - pen) / wr)

    def path(p, s, g):
        out = [p]
        for n in range(1, 71):
            out.append(r2(out[-1] * (1 + g) + s * (1 + gr) ** (n - 1)))
        return out

    def coast(pt, fire, g, ra):          # walk forward: first year at which growth alone would reach the target
        for n in range(0, ra - age + 1):
            if pt[n] >= r2(fire / (1 + g) ** (ra - age - n)):
                return n
        return None
    base = path(P, S, real)
    COAST = r2(FIRE / (1 + real) ** (rage - age))
    cn = coast(base, FIRE, real, rage) if FIRE else None
    big = lambda y: 1000 if y is None else y
    stopbal = r2(P * (1 + real) ** (rage - age))
    for r, v in zip(range(4, 22), [TD, nm, age, ret, inf, wr, gr, rage, pen, real, P, S, now, after, FIRE, COAST, big(cn), stopbal]):
        e[(SET, f"R{r}")] = v
    e[(SET, "C17")], e[(SET, "C18")] = real, rage - age

    def res(tab, r, cols, y, ok):
        e[(tab, f"S{r}")] = big(y)
        for c, v in zip(cols, ["", "", ""] if not ok else ["-"] * 3 if y is None else [y, age + y, Y0 + y]):
            e[(tab, f"{c}{r}")] = v
    e[(TY, "V6")] = rage
    for k, a in enumerate(data["ages"]):
        r = 6 + k
        ok = isnum(a) and age < a <= age + 70 and FIRE > 0
        ra = math.floor(a) if ok else 0
        cnum = r2(FIRE / (1 + real) ** (ra - age)) if ok else ""
        for c, v in zip("TUCDEFJ", [int(ok), ra] + ([ra - age, cnum, min(1, P / cnum), max(0, r2(cnum - P)), r2(P * (1 + real) ** (ra - age))] if ok else [""] * 5)):
            e[(TY, f"{c}{r}")] = v
        res(TY, r, "GHI", coast(base, FIRE, real, ra) if ok else 0, ok)
    for k, w in enumerate(data["within"]):
        r = 18 + k
        ok = isnum(w) and 1 <= w <= rage - age and FIRE > 0
        u = math.floor(w) if ok else 0
        if not ok:
            vals = [0, "", "", "", ""]
        else:
            tgt = r2(FIRE / (1 + real) ** (rage - age - u))
            annu = sum((1 + real) ** j for j in range(u))
            sv, me = r2(max(0, tgt - P * (1 + real) ** u) / annu / 12), r2(S / 12)
            vals = [u, tgt, sv, me, "Already there" if sv == 0 else "You save enough" if me >= sv else f"Add {money0(r2(sv - me))} a month"]
        for c, v in zip("UCDEF", vals):
            e[(TY, f"{c}{r}")] = v
    pl = lambda x, w: f"{x} year{'' if x == 1 else 's'} {w}"
    okp = FIRE > 0
    for c, v in zip("TFHL", [int(okp), rage, COAST if okp else "", "-"]):
        e[(WI, f"{c}6")] = v
    res(WI, 6, "IJK", cn, okp)
    sc = []
    for k, (n, more, less, lump, ra, dr) in enumerate(data["wi"]):
        r = 7 + k
        ok = okp and (trim(n) != "" or any(isnum(x) for x in (more, less, lump, ra, dr)))
        d = N(dr) / 100 if abs(N(dr)) >= 1 else N(dr)
        g2, s2, p2 = (1 + ret + d) / (1 + inf) - 1, max(0, S + 12 * N(more)), max(0, P + N(lump))
        a2 = min(age + 70, max(age + 1, math.floor(ra))) if N(ra) > 0 else rage
        f2 = r2(max(0, after - 12 * N(less) - pen) / wr)
        pth = path(p2, s2, g2)
        sc.append(pth)
        y = coast(pth, f2, g2, a2) if ok else 0
        for c, v in zip("TVWXYZH", [int(ok), g2, s2, p2, a2, f2, r2(f2 / (1 + g2) ** (a2 - age)) if ok else ""]):
            e[(WI, f"{c}{r}")] = v
        res(WI, r, "IJK", y, ok)
        e[(WI, f"L{r}")] = "" if not ok else "Still out of reach" if y is None and cn is None else "Now within reach" if cn is None else "Out of reach" if y is None else "Same year" if y == cn else pl(cn - y, "sooner") if y < cn else pl(y - cn, "later")
    bal = P
    for n in range(71):
        r = 6 + n
        ok = age + n <= rage
        Yv = lambda c, v: e.__setitem__((YR, f"{c}{r}"), v)
        need = r2(FIRE / (1 + real) ** (rage - age - n)) if ok and FIRE else ""
        if n and ok:
            bal = r2(bal * (1 + real) + (S * (1 + gr) ** (n - 1) if big(cn) >= n else 0))
        for c, v in zip("UKBCDEFGHIL", [n, int(ok), Y0 + n if ok else "", age + n if ok else "", base[n] if ok else "", need, "" if need == "" else max(0, r2(need - base[n])), bal if ok else "", r2(P * (1 + real) ** n) if ok else "",
                                        "" if need == "" else "Saving" if big(cn) > n else "Coast starts" if cn == n else "Retire" if age + n == rage else "Coasting", base[n]]):
            Yv(c, v)
        for k in range(8):
            Yv(G.wc(k), sc[k][n])
    # downshift
    tax = min(.9, pctin(data["tax"])) if isnum(data["tax"]) else .2
    wk = min(53, data["weeks"]) if N(data["weeks"]) > 0 else 50
    mo, need = r2(now / 12), r2(now / (1 - tax))
    e[(DN, "C5")], e[(DN, "C8")], e[(DN, "R4")], e[(DN, "R5")] = mo, need, tax, wk
    jobs = []
    for k, (n, h, p) in enumerate(data["jobs"]):
        r = 11 + k
        if N(h) > 0 and N(p) > 0:
            y = r2(h * p * wk)
            t = r2(y * (1 - tax) / 12)
            v = [y, t, t / mo if mo else "", r2(t - mo), "Covers it" if t >= mo else "Almost" if t >= .8 * mo else "Not enough"]
        else:
            v = [""] * 5
        for c, x in zip("EFGHI", v):
            e[(DN, f"{c}{r}")] = x
        jobs.append((trim(n), v[2], v[4]))
    last = None
    for k, (d, v, _) in enumerate(data["ck"]):
        r = 6 + k
        if isinstance(d, tuple):
            e[(CK, f"B{r}")] = lit(d)
        s = max(0, v) if vdate(d) != "" and isnum(v) else ""
        z = s == "" or not COAST
        for c, x in zip("SEFG", [s, "" if s == "" or last is None else r2(s - last), "" if z else s / COAST, "" if z else bar10(s / COAST)]):
            e[(CK, f"{c}{r}")] = x
        last = last if s == "" else s
    D = lambda c, v: e.__setitem__((DS, c), v)
    t = ymd(TD)
    D("B3", (nm + "  |  " if nm else "") + f"{t:%B} {t.day}, {t.year}")
    far = min(1, P / COAST) if COAST else 0
    left = max(0, r2(COAST - P)) if FIRE else 0
    D("R4", far), D("R5", left)
    D("B6", COAST), D("D6", P), D("F6", far), D("H6", "-" if cn is None else f"{age + cn} (in {Y0 + cn})")
    D("B10", left), D("D10", FIRE), D("F10", rage), D("H10", stopbal)
    D("B13", f"{bar10(far)}  {money0(P)} of {money0(COAST)}")
    D("B14", "Start on Setup: type your age." if not age else "Next, fill in Spending to get your numbers." if not after else "Your other income covers your retirement spending. You don't need a Coast number." if not FIRE
      else f"You're coasting! Growth alone could get you to retirement at {rage}." if cn == 0 else f"On this plan you won't reach your number by {rage}. Try saving more or retiring later on What If." if cn is None
      else "You get there right at retirement. Save a little more to coast sooner." if cn == rage - age else f"Keep saving until {age + cn}, then you could coast to retirement at {rage}.")
    for k in range(6):
        r = 18 + k
        D(f"B{r}", e[(TY, f"U{6 + k}")] or ""), D(f"C{r}", e[(TY, f"D{6 + k}")]), D(f"D{r}", e[(TY, f"E{6 + k}")]), D(f"E{r}", e[(TY, f"H{6 + k}")])
        D(f"G{r}", trim(data["wi"][k][0])), D(f"H{r}", e[(WI, f"J{7 + k}")]), D(f"I{r}", e[(WI, f"L{7 + k}")])
    for k, v in enumerate([now, after, S, need]):
        D(f"D{28 + k}", v), D(f"E{28 + k}", r2(v / 12))
        for c, x in zip("GHI", jobs[k]):
            D(f"{c}{28 + k}", x)
    for i in range(25):
        n = math.floor((rage - age) * i / 24 + .5 + 1e-9)
        for c, v in zip("STUVW", [n, age + n, e[(YR, f"G{6 + n}")], e[(YR, f"H{6 + n}")], FIRE]):
            D(f"{c}{18 + i}", v)
    return e


