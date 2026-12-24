

def fd(s):
    return fmt_d(s)


def model(data):
    e = {}
    ST, ENt, BO, PKt, GOt, MIt, MOt, CAt, DS = G.SET_T, G.EN_T, G.BO_T, G.PK_T, G.GO_T, G.MI_T, G.MO_T, G.CA_T, G.DASH_T
    for c, k in (("C6", "today"), ("C7", "beg")):
        if isinstance(data[k], tuple):
            e[(ST, c)] = lit(data[k])
    TD = vdate(data["today"]) or serial(TODAY)
    B = vdate(data["beg"]) or TD
    first = data["first"] if N(data["first"]) > 0 else 1
    step = max(0, data["step"]) if isnum(data["step"]) else 1
    ev = {"every day": 1, "once a week": 7, "every 2 weeks": 14}.get(trim(data["freq"]).lower(), 3.5)
    per = int(data["per"]) if N(data["per"]) >= 1 else 1
    amt = [r2(first + k * step) for k in range(100)]
    TOT = r2(first * 100 + step * 4950)
    planned = lambda d: 0 if d < B else min(100, (math.floor((d - B) / ev) + 1) * per)
    due = planned(TD)
    pend = B + math.ceil((math.ceil(100 / per) - 1) * ev)
    nm = trim(data["name"])
    for r, v in zip(range(4, 14), [TD, B, first, step, ev, per, nm, TOT, due, pend]):
        e[(ST, f"R{r}")] = v
    e[(ST, "C13")], e[(ST, "C14")], e[(ST, "C15")] = TOT, pend, r2(TOT / 100)
    # envelopes
    done, sav, key, bank = [], [], [], []
    for k in range(100):
        r = 6 + k
        t, d, a, w, _ = data["env"].get(k + 1, (None,) * 5)
        d = lit(d)
        if isinstance(data["env"].get(k + 1, (None,) * 5)[1], tuple):
            e[(ENt, f"E{r}")] = d
        has = isnum(d) and d >= 1
        dn = t not in (None, "", False) or has
        s = (max(0, a) if isnum(a) else amt[k]) if dn else ""
        ky = int(d) + (k + 1) / 1000 if has else ""
        done.append(dn), sav.append(s), key.append(ky)
        bank.append(0 if not dn else 2 if trim(w).lower() == "bank" else 1)
        for c, v in zip("CSITUV", [amt[k], int(dn), s, ky, "" if dn else k + 1, bank[-1]]):
            e[(ENt, f"{c}{r}")] = v
        c, a0 = G.C.col(2 + k % 10), 5 + 2 * (k // 10)
        e[(BO, f"{c}{a0}")] = f"${amt[k]:,.0f}" if amt[k] == int(amt[k]) else f"${amt[k]:,.2f}"
        e[(BO, f"{c}{a0 + 1}")] = "✓" if dn else ""
    cnt = sum(done)
    saved = r2(sum(x for x in sav if x != ""))
    e[(ENt, "R4")], e[(ENt, "R5")] = cnt, saved
    e[(ENt, "B3")] = f"Filled: {cnt} of 100   |   Saved: {money2(saved)}"
    e[(BO, "B3")] = f"{cnt} down, {100 - cnt} to go. Tick them on the Envelopes tab."
    # pick one
    left = [k + 1 for k in range(100) if not done[k]]
    L = len(left)
    pick = left[(TD * 37 + L * 11) % L] if L else 0
    sp = max(0, N(data["spare"]))
    p = lambda c, v: e.__setitem__((PKt, c), v)
    p("R4", L), p("R5", pick), p("R6", sp)
    p("C5", f"Envelope {pick}" if L else "All done!"), p("D5", amt[pick - 1] if L else "")
    rem, lim, got = sp, 101, 0
    for k in range(6):
        r = 13 + k
        c = [n for n in left if n < lim and amt[n - 1] <= r2(rem)] if lim else []
        s = max(c) if c else 0
        if s:
            rem, got = r2(rem - amt[s - 1]), got + 1
        lim = s
        p(f"S{r}", s), p(f"T{r}", rem), p(f"B{r}", f"Envelope {s}" if s else ""), p(f"C{r}", amt[s - 1] if s else ""), p(f"D{r}", rem if s else "")
    p("B19", "You filled every envelope. Congratulations!" if not L else "Type an amount above." if not sp else f"The smallest one left is {money2(amt[left[0] - 1])}. Save a little more, then come back." if not got
      else f"{money2(sp - rem)} fills {got} envelope{'' if got == 1 else 's'}.")
    p("C22", amt[left[0] - 1] if L else "-"), p("C23", amt[left[-1] - 1] if L else "-"), p("C24", L), p("C25", r2(r2(sum(amt[n - 1] for n in left)) / L) if L else "-")
    # goals
    pool, tot, sv = saved, 0, 0
    glist = []
    for k in range(8):
        r = 6 + k
        n, a = data["goals"][k]
        if trim(n) == "" or N(a) <= 0:
            for c in "DEFG":
                e[(GOt, f"{c}{r}")] = ""
            e[(GOt, f"S{r}")] = 0
            glist.append(("", ""))
            continue
        x = r2(max(0, min(a, saved - tot)))
        tot, sv = tot + a, sv + x
        bar = f"{bar10(x / a)} {pct0(x / a)}"
        for c, v in zip("SDEFG", [a, x, r2(a - x), bar, "Funded" if r2(a - x) == 0 else "Filling up" if x > 0 else "Next in line"]):
            e[(GOt, f"{c}{r}")] = v
        glist.append((trim(n), bar))
    tot, sv = r2(tot), r2(sv)
    e[(GOt, "C14")], e[(GOt, "D14")], e[(GOt, "E14")] = tot, sv, r2(tot - sv)
    e[(GOt, "B15")] = ("Add your first goal above." if tot == 0 else f"Your goals add up to {money0(tot - TOT)} more than the challenge saves." if tot > TOT
                       else "Your goals use every dollar of the challenge." if tot == TOT else f"You still have {money0(TOT - tot)} of the challenge to give a goal.")
    # milestones
    ks = sorted(x for x in key if x != "")
    for k, n in enumerate([1, 10, 25, 50, 75, 100]):
        r = 6 + k
        e[(MIt, f"D{r}")] = f"{bar10(cnt / n)} {min(n, cnt)} of {n}"
        e[(MIt, f"E{r}")] = "Reached" if cnt >= n else f"{n - cnt} to go"
        e[(MIt, f"F{r}")] = int(ks[n - 1]) if cnt >= n and len(ks) >= n else ""
    for k, q in enumerate([.1, .25, .5, .75, 1]):
        r, g = 15 + k, r2(TOT * q)
        e[(MIt, f"B{r}")] = money2(g)
        e[(MIt, f"D{r}")] = f"{bar10(saved / g)} {pct0(min(1, saved / g))}"
        e[(MIt, f"E{r}")] = "Reached" if saved >= g else f"{money2(g - saved)} to go"
    # monthly
    m0 = serial(ymd(B).replace(day=1))
    e[(MOt, "S4")] = m0
    cn = cs = 0
    for k in range(24):
        r, lo, hi = 6 + k, edate(m0, k), edate(m0, k + 1)
        idx = [i for i in range(100) if key[i] != "" and lo <= int(key[i]) < hi]
        m = r2(sum(sav[i] for i in idx))
        cn, cs = cn + len(idx), cs + m
        T = min(hi - 1, TD)
        F = "" if lo > TD else planned(T)
        for c, v in zip("BCDETFG", [lo, len(idx), m, r2(cs), T, F, "" if F == "" else "On plan" if cn == F else f"{cn - F} ahead" if cn > F else f"{F - cn} behind"]):
            e[(MOt, f"{c}{r}")] = v
    # cash
    tc = 0
    for k, b in enumerate([100, 50, 20, 10, 5, 2, 1, 1]):
        v = b * max(0, N(data["cash"][k]))
        e[(CAt, f"D{6 + k}")] = v
        tc += v
    tc = r2(tc)
    ex, bk = (r2(sum(sav[i] for i in range(100) if bank[i] == w)) for w in (1, 2))
    e[(CAt, "D15")], e[(CAt, "D16")], e[(CAt, "D17")] = tc, ex, bk
    e[(CAt, "B19")] = ("Type how many of each bill you have." if tc == 0 else "It matches. Perfect!" if tc == ex else f"You have {money2(tc - ex)} extra. Did you forget to tick an envelope?" if tc > ex
                       else f"You're {money2(ex - tc)} short. Count again, or check your ticks.")
    # dashboard
    D = lambda c, v: e.__setitem__((DS, c), v)
    still = r2(sum(amt[n - 1] for n in left))
    diff = cnt - due
    pace = "" if cnt in (0, 100) or TD < B else TD + math.ceil(round((100 - cnt) * (TD - B + 1) / cnt, 9))
    far = saved / (saved + still) if saved + still else 1
    t = ymd(TD)
    D("B3", (nm + "  |  " if nm else "") + f"{t:%B} {t.day}, {t.year}")
    for r, v in zip(range(4, 11), [saved, cnt, still, diff, pace, far, len(ks)]):
        D(f"R{r}", v)
    D("B6", saved), D("D6", f"{cnt} of 100"), D("F6", still), D("H6", far)
    D("B10", money2(amt[pick - 1]) if L else "All done!"), D("D10", "Finished!" if cnt == 100 else "On plan" if diff == 0 else f"{diff} ahead" if diff > 0 else f"{-diff} behind")
    D("F10", fd(pace) if pace != "" else "-"), D("H10", fd(pend))
    D("B13", f"{bar10(far)}  {money0(saved)} of {money0(saved + still)}")
    D("B14", "You did it! All 100 envelopes are full." if cnt == 100 else "Fill your first envelope today. Try the draw!" if cnt == 0 else "You're right where you planned to be, or better. Keep going!" if diff >= 0
      else f"You're {-diff} envelope{'' if diff == -1 else 's'} behind. Fill a small one today to catch up.")
    top = sorted((i for i in range(100) if key[i] != ""), key=lambda i: -key[i])
    for k in range(8):
        r = 18 + k
        i = top[k] if k < len(top) else None
        for c, v in zip("SBCDE", ([i + 1, f"Envelope {i + 1}", sav[i], int(key[i]), "Bank" if bank[i] == 2 else "Cash"] if i is not None else [0, "", "", "", ""])):
            D(f"{c}{r}", v)
        D(f"G{r}", glist[k][0]), D(f"H{r}", glist[k][1])
    return e


