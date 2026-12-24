def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "live", "goal", "tax", "high", "big", "add", "gy", "gd", "gp"):
        d[k] = None
    d.update(ho=[(None,) * 10] * 30, pay=[(None,) * 5] * 400, bills=[(None, None)] * 12)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A ", today=(2028, 2, 29), live="yes", goal=250.5, tax=22, high=5, big=15, add=-5, gy=4, gd=0, gp=6)
    d["ho"][0] = (" a*b ", "Star", " TECHNOLOGY", 10.5, 0, 20, 1.333, 1.5, "monthly", 13)
    d["ho"][1] = ("a?b", None, "Tech?", 10, 5, None, 1, None, "semi", "x")
    d["ho"][2] = ("A*B", "Copy", "Funds", 1, 5, 10, 1, 1, None, None)
    d["ho"][3] = (None, "Nameless", "Funds", 100, 5, 10, 1, 1, "Monthly", "Jan")
    d["ho"][4] = ("neg", "Neg", None, -5, -5, -10, -1, -1, "Yearly", "December")
    d["ho"][5] = ("NOD", None, "Energy", 5, 5, 10, None, 1, "Annual", 0)
    d["ho"][6] = ("YR", "Yearly Co", "Energy", 500, 5, 10, 1, 0, "Yearly", "sept")
    d["ho"][29] = ("last", "Last", "Funds", 3, 3, 3, .3, .3, "Half", "aug")
    d["pay"][0] = ((2028, 1, 31), "A*b", 5.55, "YES", None)
    d["pay"][1] = ((2028, 2, 1), "a?B ", 7, "no", None)
    d["pay"][2] = ((2028, 2, 2), None, 9, "Yes", None)
    d["pay"][3] = ((2028, 2, 2), "ZZZ", -9, "Yes", None)
    d["pay"][4] = (None, "YR", 11, "Yes", None)
    d["pay"][5] = ((2023, 12, 31), "YR", 11, "Yes", None)
    d["pay"][6] = ((2022, 12, 31), "YR", 13, "Yes", None)
    d["pay"][399] = ((2028, 12, 31), "last", 3.21, "Yes", "future")
    d["sect"] = ["Technology", "energy", "Energy ", None, "Tech?", "Funds", " ", "New", "Industrials", "Tech*", None, "Utilities"]
    d["bills"] = [("a", 10), (None, 20.255), ("c", None), ("d", -5), ("e", 0), ("f", 1000)] + [(None, None)] * 5 + [("z", 5)]
    return d


def prices():
    d = copy.deepcopy(G.DATA)
    d["ho"] = [x[:5] + (None,) + x[6:] for x in d["ho"]]
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "no prices": prices, "january": upd(today=(2027, 1, 2)), "december": upd(today=(2027, 12, 31)), "goal reached": upd(goal=50, ho=[x[:7] + (x[6],) + x[8:] for x in (y[:10] for y in G.EX)][:13] + [(None,) * 10] * 17), "far goal": upd(goal=99999, high=50, big=100, add=None)}
