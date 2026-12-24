

def model(data):
    e = {}
    SET, DS = G.SET_T, G.DASH_T
    CH, H = G.CH, [G.HC(k) for k in range(7)]
    TAB = [c[0] for c in CH]
    if isinstance(data["today"], tuple):
        e[(SET, "C6")] = lit(data["today"])
    TD = vdate(data["today"]) or serial(TODAY)
    nm, own, goal = trim(data["name"]), trim(data["own"]) or "My Own Challenge", r2(max(0, N(data["goal"])))
    for r, v in zip(range(4, 8), [TD, nm, own, goal]):
        e[(SET, f"R{r}")] = v
    on = lambda k, i: i in data["tick"][k]
    joined = [tkey(x) != "no" for x in data["join"]]
    names = [c[1] or own for c in CH]
    A, START, DUE = {}, {}, {}
    for k in range(5):
        r = 11 + k
        n, days, a, s = CH[k][2:6]
        f0 = r2(data["first"][k]) if N(data["first"][k]) > 0 else a
        f0 = f0 if f0 > 0 else 0
        s0 = r2(max(0, data["adds"][k])) if isnum(data["adds"][k]) else s
        big = tkey(data["order"][k]) == "big to small"
        up = [r2(f0 + s0 * i) for i in range(n)]
        A[k] = up[::-1] if big else up
        for c, v in zip("TUVH", [f0, s0, int(big), r2(sum(up))]):
            e[(SET, f"{c}{r}")] = v
        if days:
            if isinstance(data["start"][k], tuple):
                e[(SET, f"D{r}")] = lit(data["start"][k])
            st = vdate(data["start"][k]) or TD
            due = sum(1 for i in range(n) if st + days * i <= TD)
            START[k], DUE[k] = st, (due, r2(sum(A[k][:due])))
            for c, v in zip(["S", "I", "Z", "AA"], [st, st + days * (n - 1), *DUE[k]]):
                e[(SET, f"{c}{r}")] = v
    for k in range(7):
        e[(SET, f"Y{11 + k}")] = int(joined[k])
    e[(SET, "B17")] = own
    # my own: 40 near-equal whole-dollar (or cent) squares
    unit = 100 if goal == int(goal) and goal >= 40 else 1
    big_ = round(goal * 100 / unit)
    q, m = divmod(big_, 40)
    A[6] = [r2((q + (i < m)) * unit / 100) for i in range(40)]
    e[("My Own", "L9")], e[("My Own", "L10")], e[("My Own", "B4")] = unit, big_, own
    SUMM = {}

    def summ(k, saved, done, g, steps, nxt):
        for r, v in zip(range(4, 9), [saved, done, g, steps, nxt]):
            e[(TAB[k], f"{H[k]}{r}")] = v
        e[(TAB[k], "B3")] = f"{money2(saved)} of {money2(g)}   |   {done} of {steps} {CH[k][6].lower()}s" + ("   |   Complete!" if steps and done == steps else "")
        SUMM[k] = (saved, done, g, steps, nxt)
    nxt = lambda k, n: next((i for i in range(1, n + 1) if not on(k, i)), 0)
    for k in (0, 1):
        n, days, tab = CH[k][2], CH[k][3], TAB[k]
        per = 26
        for i in range(n):
            a, b, c, h = [("B", "C", "D", 1), ("G", "H", "I", 2)][i // per]
            r = 6 + i % per
            e[(tab, f"{b}{r}")], e[(tab, f"{c}{r}")] = START[k] + days * i, A[k][i]
            e[(tab, f"{G.col(G.C.colnum(H[k]) + h)}{r}")] = int(on(k, i + 1))
        e[(tab, f"{H[k]}9")] = TD
        summ(k, r2(sum(A[k][i] for i in range(n) if on(k, i + 1))), sum(on(k, i + 1) for i in range(n)), e[(SET, f"H{11 + k}")], n, nxt(k, n))
    for k, w in ((2, 10), (3, 25), (4, 6), (6, 8)):
        n, tab = CH[k][2], TAB[k]
        x1, x2, x3 = (G.col(G.C.colnum(H[k]) + j) for j in (1, 2, 3))
        for i in range(0, n, w):
            r = 5 + 2 * (i // w)
            idx = range(i + 1, min(n, i + w) + 1)
            for s in idx:
                e[(tab, f"{G.col(1 + s - i)}{r}")] = A[k][s - 1]
            e[(tab, f"{x1}{r}")] = sum(on(k, s) for s in idx)
            e[(tab, f"{x2}{r}")] = r2(sum(A[k][s - 1] for s in idx if on(k, s)))
            e[(tab, f"{x3}{r}")] = min(s + 100000 * on(k, s) for s in idx)
        summ(k, r2(sum(A[k][s - 1] for s in range(1, n + 1) if on(k, s))), sum(on(k, s) for s in range(1, n + 1)), goal if k == 6 else e[(SET, f"H{11 + k}")], (n if goal > 0 else 0) if k == 6 else n, nxt(k, n))
    e[("30-Day Sprint", "B4")] = f"Starts {fmt_d(START[4])}   |   Finishes {fmt_d(START[4] + 29)}"
    # bingo
    T = "Bingo"
    val = [trim(a) != "" or N(b) > 0 for a, b in data["bingo"]]
    am = [max(0, N(b)) for _, b in data["bingo"]]
    ok = [int(val[i] and on(5, i + 1)) for i in range(25)]
    rows = [ok[5 * i:5 * i + 5] for i in range(5)]
    cols = [list(c) for c in zip(*rows)]
    for i in range(5):
        r = 5 + 3 * i
        for j in range(5):
            e[(T, f"{'JKLMN'[j]}{r}")] = rows[i][j]
        e[(T, f"O{r}")], e[(T, f"P{r}")], e[(T, f"Q{r}")] = sum(a * o for a, o in zip(am[5 * i:5 * i + 5], rows[i])), sum(am[5 * i:5 * i + 5]), sum(val[5 * i:5 * i + 5])
        e[(T, f"J{r + 1}")], e[(T, f"K{r + 1}")] = int(all(rows[i])), int(all(cols[i]))
    dg = int(all(rows[i][i] for i in range(5))) + int(all(rows[i][4 - i] for i in range(5)))
    lines = sum(all(x) for x in rows + cols) + dg
    e[(T, "I9")], e[(T, "I10")] = dg, lines
    e[(T, "B4")] = "Write your own squares and amounts, then tick them off." if not any(val) else "No full line yet. Keep going!" if not lines else f"{lines} bingo{'' if lines == 1 else 's'}! Rows, columns and diagonals all count."
    summ(5, r2(sum(a * o for a, o in zip(am, ok))), sum(ok), r2(sum(am)), sum(val), 0)
    e[(SET, "H16")], e[(SET, "H17")] = SUMM[5][2], goal
    # dashboard
    D = lambda c, v: e.__setitem__((DS, c), v)
    t = ymd(TD)
    D("B3", (nm + "  |  " if nm else "") + f"{t:%B} {t.day}, {t.year}")
    tot = [0, 0, 0, 0, 0]
    for k in range(7):
        r = 17 + k
        sv, dn, g, st, nx = SUMM[k] if joined[k] else (0, 0, 0, 0, SUMM[k][4])
        full = int(st > 0 and dn == st)
        p = dn / st if st else 0
        dif = dn - DUE[k][0] if k in DUE and joined[k] and not full else 0
        ct = max(0, r2(DUE[k][1] - sv)) if dif < 0 else 0
        if not joined[k]:
            pace = "Not joined"
        elif not st:
            pace = "Not set up"
        elif full:
            pace = "Complete"
        elif k not in DUE:
            pace = "In progress" if dn else "Ready to start"
        elif TD < START[k]:
            d = ymd(START[k])
            pace = f"{dn} ahead" if dn else f"Starts {d:%b} {d.day}"
        else:
            pace = "On plan" if dif == 0 else f"{dif} ahead" if dif > 0 else f"{-dif} behind"
        step = "" if not st or full else "Any square" if k == 5 else f"{CH[k][6]} {nx}: {money2(A[k][nx - 1])}"
        for c, v in zip("BSTUVWXCDEFGHIYZ", [names[k], sv, g, dn, st, full, p, f"{bar10(p)} {pct0(p)}" if st else "", sv if st else "", g if st else "", f"{dn} of {st}" if st else "", pace, step, trim(data["what"][k]) if joined[k] else "", dif, ct]):
            D(f"{c}{r}", v)
        for i, v in enumerate([sv, g, dn, full, ct]):
            tot[i] += v
    sv, g, dn, fu, ct = r2(tot[0]), r2(tot[1]), tot[2], tot[3], r2(tot[4])
    far, left = min(1, sv / g) if g else 0, max(0, r2(g - sv))
    for r, v in zip(range(4, 12), [sv, g, far, sum(joined), dn, fu, ct, left]):
        D(f"R{r}", v)
    for c, v in (("B6", sv), ("D6", left), ("F6", far), ("H6", ct), ("B10", sum(joined)), ("D10", dn), ("F10", fu), ("H10", lines if joined[5] else 0)):
        D(c, v)
    D("B13", "Join a challenge on Setup to begin." if not any(joined) else "Pick a challenge and make your first tick today!" if not dn else "You finished everything you joined. Amazing!" if g and sv >= g else f"Save {money2(ct)} to catch up. A little at a time is fine." if ct
      else "You're right on plan. Keep those ticks coming!")
    for i, p in enumerate([.1, .25, .5, .75, 1]):
        r, x = 27 + i, r2(g * p)
        for c, v in zip("SCDEF", [x, f"{bar10(sv / x)} {pct0(min(1, sv / x))}" if x else "", x or "", ("Reached" if sv >= x else f"{money0(x - sv)} to go") if x else "", trim(data["rew"][i])]):
            D(f"{c}{r}", v)
    return e


