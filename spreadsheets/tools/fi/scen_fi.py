def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "age", "ret", "inf", "wr", "gr", "rr", "stop", "end", "pen", "page"):
        d[k] = None
    d.update(acc=[(None,) * 5] * 14, sp=[(None,) * 3] * 20, ty=[(None,) * 3] * 5, wr2=[None] * 5, wi=[(None,) * 6] * 8, ck=[(None,) * 3] * 30)
    return d


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A  B ", age=41.9, ret=6, inf=2.5, wr=3.25, gr=0, rr=0, stop=50, end=88, pen=-5, page=62)
    d["acc"][2] = ("Loan", "x", -500, -20, None)
    d["acc"][3] = (None, None, 1000.55, "x", "NO ")
    d["acc"][9] = (None, None, 12.34, 99.99, "maybe")
    d["sp"][1] = (None, 100.333, None)
    d["sp"][2] = ("Zero", None, None)
    d["sp"][3] = ("Neg", -50, -10)
    d["sp"][17] = (None, None, 45.5)
    d["ty"] = [("A", 70, None), (None, 1, None), ("C", "x", -10), ("D", 0, None), ("E", None, 10 ** 7)]
    d["wr2"] = [3, None, "x", 3.25, -1]
    d["wi"] = [("a", -9000, None, None, None, None), (None, None, None, None, 2, None), ("c", None, 99999, None, None, None), (None,) * 6, ("e", None, None, -10 ** 7, None, None), ("f", None, None, None, -3, None), ("g", "x", "x", "x", "x", "x"), ("h", None, -500, None, None, 5)]
    d["ck"] = [(None, 5, None), ((2027, 1, 1), 100, None), ((2027, 2, 1), None, "skip"), ((2027, 3, 1), 80, None), ((2027, 4, 1), -5, None), ("x", 7, None), ((2027, 5, 1), 10 ** 7, None)] + [(None,) * 3] * 23
    return d


def there():
    d = copy.deepcopy(G.DATA)
    d["acc"][3] = ("Brokerage", "Investing", 2000000, 0, "Yes")
    d.update(age=60, stop=None)
    return d


def never():
    d = copy.deepcopy(G.DATA)
    d["acc"] = [("Savings", "Cash", 1000, 100, "Yes")] + [(None,) * 5] * 13
    d.update(age=22, ret=.02)
    return d


def runs_out():
    d = copy.deepcopy(G.DATA)
    d.update(stop=45, pen=None)
    return d


def later():
    d = copy.deepcopy(G.DATA)
    d.update(stop=60, age=20, end=120)
    return d


def no_age():
    d = copy.deepcopy(G.DATA)
    d.update(age=None, stop=52)
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "already there": there, "never": never, "money runs out": runs_out, "stop later, young": later, "no age": no_age}
