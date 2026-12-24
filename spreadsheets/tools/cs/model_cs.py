

def model(data):
    e = {}
    SET, EN, PD, ST, BK, LG, SF, MO, DS = G.SET_T, G.EN_T, G.PD_T, G.ST_T, G.BK_T, G.LG_T, G.SF_T, G.MO_T, G.DASH_T

    def raw(tab, c, v):
        if isinstance(v, tuple):
            e[(tab, c)] = lit(v)
    raw(SET, "C6", data["today"]), raw(SET, "C7", data["start"]), raw(MO, "C21", data["month"])
    TD = vdate(data["today"]) or serial(TODAY)
    som = lambda s: serial(ymd(s).replace(day=1))
    M0 = som(vdate(data["start"])) if vdate(data["start"]) != "" else serial(date(ymd(TD).year, 1, 1))
    nm = trim(data["name"])
    low = min(1, pctin(data["low"])) if isnum(data["low"]) else .25
    for r, v in zip(range(4, 8), [TD, M0, nm, low]):
        e[(SET, f"R{r}")] = v
    use = [tkey(b) != "no" for b in data["bills"]]
    for k, u in enumerate(use):
        e[(SET, f"R{11 + k}")] = int(u)
    # who is who
    keys = [tkey(x[0]) for x in data["env"]]
    st = [0 if not k else 1 if keys.index(k) == i else 2 for i, k in enumerate(keys)]
    plan = [r2(max(0, N(x[2]))) if s == 1 else 0 for x, s in zip(data["env"], st)]
    find = lambda v: keys.index(tkey(v)) + 1 if tkey(v) and tkey(v) in keys else 0
    # paydays and stuffing
    pay, W = [], []
    for k, (d, amt, bank, tick) in enumerate(data["pay"]):
        raw(PD, f"C{6 + k}", d)
        s = vdate(d)
        done = s != "" and tick not in (None, "", False)
        w = [0 if s == "" or st[i] != 1 else r2(max(0, data["over"][(i, k)])) if isnum(data["over"].get((i, k))) else plan[i] for i in range(20)]
        W.append(w)
        tot = r2(sum(w))
        left = "" if s == "" or N(amt) <= 0 else r2(amt - max(0, N(bank)) - tot)
        pay.append(dict(s=s, done=done, tot=tot, left=left, amt=N(amt), bank=N(bank)))
    todo = [k for k in range(26) if pay[k]["s"] != "" and not pay[k]["done"]]
    nx = min(todo, key=lambda k: (pay[k]["s"], k)) + 1 if todo else 0
    e[(PD, "R4")] = nx
    for k, p in enumerate(pay):
        r = 6 + k
        ok = p["s"] != ""
        status = "" if not ok else "Stuffed" if p["done"] else "Late" if p["s"] < TD else "Next" if nx == k + 1 else "Planned"
        p["F"] = p["tot"] if ok else ""
        for c, v in zip("STUFGI", [p["s"], int(p["done"]), p["s"] + (k + 1) / 1000 if ok and not p["done"] else "", p["F"], p["left"], status]):
            e[(PD, f"{c}{r}")] = v
        a, b = G.ic(k), G.wc(k)
        e[(ST, f"{a}4")], e[(ST, f"{a}5")], e[(ST, f"{b}4")], e[(ST, f"{b}5")], e[(ST, f"{a}26")] = status, p["s"], int(p["done"]), p["s"], p["F"]
        for i in range(20):
            e[(ST, f"{b}{6 + i}")] = W[k][i]
    good = [p for p in pay if p["s"] != ""]
    e[(PD, "D32")], e[(PD, "E32")], e[(PD, "F32")] = (r2(sum(max(0, p[x]) for p in good)) for x in ("amt", "bank", "tot"))
    e[(PD, "G32")], e[(PD, "H32")] = r2(sum(p["left"] for p in good if p["left"] != "")), sum(p["done"] for p in pay)
    # log
    LOGS = []
    bad = 0
    for i in range(300):
        r = 6 + i
        d, n, w, a, m = data["log"][i] if i < len(data["log"]) else (None,) * 5
        raw(LG, f"B{r}", d)
        empty = all(tx(x) == "" for x in (d, n, a, m))
        g = ("" if empty else "Add the date" if vdate(d) == "" else "Pick an envelope" if not tkey(n) else "Envelope not found" if not find(n) else "Add the amount" if N(a) <= 0 else "" if not tkey(m)
             else "Moved to not found" if not find(m) else "Same envelope" if tkey(m) == tkey(n) else "")
        bad += g != ""
        ok = not empty and g == ""
        x = dict(s=find(n), t=find(m) if tkey(m) else 0, a=r2(a), d=vdate(d), n=trim(n), w=tx(w)) if ok else None
        LOGS.append(x)
        for c, v in zip("GSTUVW", [g, x["s"], x["t"], x["a"], x["d"], x["d"] + (i + 1) / 1000 if not x["t"] else ""] if x else [g, 0, 0, 0, "", ""]):
            e[(LG, f"{c}{r}")] = v
    spent = lambda i, lo=0, hi=10 ** 7: r2(sum(x["a"] for x in LOGS if x and not x["t"] and (i is None or x["s"] == i) and lo <= x["d"] < hi))
    moved = lambda i, lo=0, hi=10 ** 7: r2(sum(x["a"] for x in LOGS if x and x["t"] == i and lo <= x["d"] < hi) - sum(x["a"] for x in LOGS if x and x["t"] and x["s"] == i and lo <= x["d"] < hi))
    stuffed = lambda i, lo=0, hi=10 ** 7: r2(sum((p["tot"] if i is None else W[k][i - 1]) for k, p in enumerate(pay) if p["done"] and lo <= p["s"] < hi))
    # envelopes
    E = []
    for i in range(20):
        r = 6 + i
        n, _, _, start = data["env"][i]
        e[(EN, f"R{r}")], e[(EN, f"S{r}")], e[(EN, f"T{r}")], e[(EN, f"U{r}")] = keys[i], st[i], plan[i], i + 1 if st[i] == 1 else ""
        F = GG = H = I = ""
        J = "Same name twice" if st[i] == 2 else ""
        if st[i] == 1:
            F, GG, H = stuffed(i + 1), spent(i + 1), moved(i + 1)
            I = r2(max(0, N(start)) + F - GG + H)
            J = "Overspent" if I < 0 else "Empty" if I == 0 else "Running low" if I < low * plan[i] else "OK"
        E.append(dict(n=trim(n) if st[i] == 1 else "", F=F, G=GG, H=H, I=I, J=J, start=max(0, N(start)) if st[i] == 1 else 0))
        for c, v in zip("FGHIJ", [F, GG, H, I, J]):
            e[(EN, f"{c}{r}")] = v
        e[(ST, f"B{r}")], e[(ST, f"C{r}")] = E[-1]["n"], plan[i] if st[i] == 1 else ""
    tot = lambda c: r2(sum(x[c] for x in E if x[c] != ""))
    start = tot("start")
    e[(EN, "D27")], e[(EN, "E27")] = r2(sum(plan)), start
    for c in "FGHI":
        e[(EN, f"{c}27")] = tot(c)
    e[(EN, "B3")] = f"In your envelopes: {money2(tot('I'))}   |   Each payday: {money2(r2(sum(plan)))}"
    # bank slip
    s = data["slip"]
    pk = (int(s) if pay[int(s) - 1]["s"] != "" else 0) if isnum(s) and 1 <= s <= 26 else nx
    e[(BK, "R4")] = pk
    d = ymd(pay[pk - 1]["s"]) if pk else None
    e[(BK, "B5")] = f"Payday {pk}: {d:%A}, {d:%B} {d.day}, {d.year}" if pk else "Add a payday on the Paydays tab."
    cnt, rest, total = [0] * 6, 0, 0
    for i in range(20):
        r = 8 + i
        a = W[pk - 1][i] if pk else 0
        c = round(a * 100)
        e[(BK, f"S{r}")], e[(BK, f"T{r}")], e[(BK, f"B{r}")], e[(BK, f"C{r}")] = a, c, E[i]["n"], a or ""
        total += a
        for j, b in enumerate(G.DEN):
            m, c = divmod(c, b * 100) if use[j] else (0, c)
            cnt[j] += m
            e[(BK, f"{'DEFGHI'[j]}{r}")] = m
        e[(BK, f"J{r}")] = c / 100
        rest += c / 100
    total, rest = r2(total), r2(rest)
    e[(BK, "C28")], e[(BK, "C29")], e[(BK, "J29")] = sum(cnt), total, rest
    for j, b in enumerate(G.DEN):
        e[(BK, f"{'DEFGHI'[j]}28")], e[(BK, f"{'DEFGHI'[j]}29")] = cnt[j], cnt[j] * b
    e[(BK, "B31")] = "Nothing to stuff for this payday yet." if not total else f"Ask the bank for {money0(total - rest)} in {sum(cnt)} bills" + (f", plus {money2(rest)} in coins or small change." if rest else ".")
    # sinking funds
    FU, agg = [], dict(C=0, E=0, F=0, H=0)
    for k in range(9):
        r = 6 + k
        n, g, by = data["fund"][k]
        raw(SF, f"D{r}", by)
        i = find(n) if tkey(n) and N(g) > 0 else 0
        e[(SF, f"S{r}")] = i
        if not i:
            for c in "EFGHIJ":
                e[(SF, f"{c}{r}")] = ""
            e[(SF, f"K{r}")] = "" if not tkey(n) else "Add a goal" if N(g) <= 0 else "Envelope not found"
            FU.append(("", "", "", ""))
            continue
        x = E[i - 1]["I"]
        togo = max(0, r2(g - x))
        b = vdate(by)
        left = "" if b == "" else sum(1 for q in todo if TD <= pay[q]["s"] <= b)
        need = "" if togo == 0 or not left else u2(round(togo / left, 6))
        bar = f"{bar10(x / g)} {pct0(min(1, max(0, x / g)))}"
        K = "Fully funded" if togo == 0 else "Saving" if left == "" else "No paydays left" if left == 0 else "On track" if plan[i - 1] >= need else f"Add {money2(r2(need - plan[i - 1]))}"
        for c, v in zip("EFGHIJK", [x, togo, left, need, plan[i - 1], bar, K]):
            e[(SF, f"{c}{r}")] = v
        FU.append((trim(n), bar, x, K))
        agg["C"] += g
        agg["E"] += x
        agg["F"] += togo
        agg["H"] += N(need)
    for c, v in agg.items():
        e[(SF, f"{c}15")] = r2(v)
    # monthly
    ms, now = [0, 0], som(TD)
    e[(MO, "S5")] = start
    for k in range(12):
        r, lo, hi = 6 + k, edate(M0, k), edate(M0, k + 1)
        a, b = stuffed(None, lo, hi), spent(None, lo, hi)
        ms = [ms[0] + a, ms[1] + b]
        for c, v in zip("BCDEF", [lo, a, b, r2(a - b), "" if lo > TD else r2(start + stuffed(None, 0, hi) - spent(None, 0, hi))]):
            e[(MO, f"{c}{r}")] = v
    e[(MO, "C18")], e[(MO, "D18")], e[(MO, "E18")] = r2(ms[0]), r2(ms[1]), r2(ms[0] - ms[1])
    lo = som(vdate(data["month"])) if vdate(data["month"]) != "" else now
    hi = edate(lo, 1)
    e[(MO, "R21")], e[(MO, "R22")], e[(MO, "B22")] = lo, now, f"Showing {ymd(lo):%B %Y}"
    all_ = r2(sum(spent(i + 1, lo, hi) for i in range(20) if st[i] == 1))
    T = [0, 0, 0]
    for i in range(20):
        v = [stuffed(i + 1, lo, hi), spent(i + 1, lo, hi), moved(i + 1, lo, hi)] if st[i] == 1 else [""] * 3
        T = [a + N(b) for a, b in zip(T, v)]
        for c, x in zip("BCDEF", [E[i]["n"], *v, "" if st[i] != 1 else v[1] / all_ if all_ else 0]):
            e[(MO, f"{c}{24 + i}")] = x
    for c, x in zip("CDE", T):
        e[(MO, f"{c}44")] = r2(x)
    # dashboard
    D = lambda c, v: e.__setitem__((DS, c), v)
    t = ymd(TD)
    D("B3", (nm + "  |  " if nm else "") + f"{t:%B} {t.day}, {t.year}")
    js = [x["J"] for x in E]
    R8, R9, R12 = (pay[nx - 1][x] for x in ("s", "tot", "left")) if nx else ("", 0, "")
    mst, msp, ov = stuffed(None, now, edate(now, 1)), spent(None, now, edate(now, 1)), js.count("Overspent")
    lows = ov + js.count("Empty") + js.count("Running low")
    for r, v in zip(range(4, 14), [tot("I"), mst, msp, nx, R8, R9, lows, ov, R12, bad]):
        D(f"R{r}", v)
    D("B6", tot("I")), D("D6", mst), D("G6", msp), D("I6", f"{ymd(R8):%b} {ymd(R8).day}" if nx else "-"), D("B10", R9), D("D10", "-" if R12 == "" else money2(R12)), D("G10", r2(agg["E"])), D("I10", lows)
    D("B13", f"Check your Cash Log: {bad} line{' needs' if bad == 1 else 's need'} fixing." if bad else f"{ov} envelope{' is' if ov == 1 else 's are'} overspent. Move cash in on the Cash Log." if ov else "Start on the Envelopes tab: name your first envelope." if 1 not in st
      else "It's time to stuff! See Bank Slip for the bills you need." if nx and R8 <= TD else f"Your next paycheck is {money2(-R12)} short. Trim a plan amount on Envelopes." if N(R12) < 0 else f"You have {money2(R12)} left over next payday. Give it an envelope." if N(R12) > 0
      else "Every dollar has a job. Nice work!")
    act = [i for i in range(20) if st[i] == 1]
    for k in range(20):
        i = act[k] if k < len(act) else None
        x = E[i] if i is not None else None
        p = 0 if not x else (1 if x["I"] > 0 else 0) if not plan[i] else min(1, max(0, x["I"] / plan[i]))
        for c, v in zip("SBCTDE", [i + 1, x["n"], x["I"], p, f"{bar10(p)} {pct0(p)}", x["J"]] if x else [0, "", "", 0, "", ""]):
            D(f"{c}{17 + k}", v)
    top = sorted((i for i, x in enumerate(LOGS) if x and not x["t"]), key=lambda i: (-LOGS[i]["d"], -i))
    for k in range(8):
        i = top[k] if k < len(top) else None
        x = LOGS[i] if i is not None else None
        for c, v in zip("UGHIJ", [i + 1, x["d"], x["n"], x["a"], x["w"]] if x else [0, "", "", "", ""]):
            D(f"{c}{17 + k}", v)
    for k in range(9):
        for c, v in zip("GHIJ", FU[k]):
            D(f"{c}{28 + k}", v)
    return e


