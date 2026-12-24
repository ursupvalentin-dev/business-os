def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "age", "ret", "inf", "wr", "gr", "rage", "pen", "tax", "weeks"):
        d[k] = None
    d.update(acc=[(None,) * 5] * 14, sp=[(None,) * 3] * 20, ages=[None] * 8, within=[None] * 6, wi=[(None,) * 6] * 8, jobs=[(None,) * 3] * 8, ck=[(None,) * 3] * 30)
    return d


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A  B ", age=41.9, ret=6, inf=2.5, wr=3.25, gr=0, rage=58.7, pen=-5, tax=22, weeks=60)
    d["acc"][2] = ("Loan", "x", -500, -20, None)
    d["acc"][3] = (None, None, 1000.55, "x", "NO ")
    d["acc"][9] = (None, None, 12.34, 99.99, "maybe")
    d["sp"][1] = (None, 100.333, None)
    d["sp"][2] = ("Zero", None, None)
    d["sp"][3] = ("Neg", -50, -10)
    d["sp"][17] = (None, None, 45.5)
    d["ages"] = [41, 42, "x", None, 111, 112, 60.5, -3]
    d["within"] = [0, 1, 16, 17, "x", 5.5]
    d["wi"] = [("a", -9000, None, None, None, None), (None, None, None, None, None, 2), ("c", None, 99999, None, None, None), (None,) * 6, ("e", None, None, -10 ** 7, None, None), ("f", None, None, None, 20, -3), ("g", "x", "x", "x", "x", "x"), ("h", None, -500, None, 200, None)]
    d["jobs"] = [("a", 40, 60), (None, 20, 31.5), ("c", None, 20), ("d", -5, 20), ("e", 30, "x"), (None,) * 3, ("g", 37.5, 38.25), ("h", 10, 10)]
    d["ck"] = [(None, 5, None), ((2027, 1, 1), 100, None), ((2027, 2, 1), None, "skip"), ((2027, 3, 1), 80, None), ((2027, 4, 1), -5, None), ("x", 7, None), ((2027, 5, 1), 10 ** 7, None)] + [(None,) * 3] * 23
    return d


def upd(acc=None, **k):
    def go():
        d = copy.deepcopy(G.DATA)
        if acc:
            d["acc"] = [acc] + [(None,) * 5] * 13
        d.update(k)
        return d
    return go


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "already coasting": upd(("IRA", "x", 600000, 0, None)), "never": upd(("Savings", "Cash", 1000, 100, "Yes"), rage=50),
             "pension covers all": upd(pen=90000), "zero real return": upd(ret=.03, rage=70), "at retirement exactly": upd(("IRA", "x", 0, 1063500 / 10, None), ret=.03, gr=0, rage=42), "no age, no spending": upd(age=None, sp=[(None,) * 3] * 20)}
