def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("today", "ret", "rret", "inf", "gr", "tax", "slow", "slsh"):
        d[k] = None
    d.update(me=(None,) * 4, pa=(None,) * 4, acc=[(None,) * 6] * 14, sp=[(None,) * 5] * 20, ev=[(None,) * 6] * 10, inc=[(None,) * 6] * 8, ss=[(None, None)] * 2, wi=[(None,) * 6] * 6, ck=[(None,) * 3] * 20)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(me=(" A  B ", (1958, 2, 28), 71.5, 90.9), pa=(None, (1956, 6, 15), None, None), ret=6, rret=4, inf=2.5, gr=2, tax=22, slow=75.5, slsh=50)
    d["acc"][1] = ("x", None, "weird", -500, -20, 60)
    d["acc"][2] = (None, " PARTNER ", " roth", 1000.55, 10.05, "x")
    d["acc"][3] = ("y", "Dog", None, 250, 25, 5)
    d["sp"][0] = (None, "NICE", 100.33, 72, 70)
    d["sp"][1] = ("b", None, -50, None, None)
    d["sp"][2] = ("c", "x", 90, 71, 71)
    d["ev"] = [("past", "Cost", 60, 1000, None, None), ("past car", "Cost", 60, 20000, 4, 81), ("forever", None, 72, 500, 1, None), ("in", "money in ", 73, 9000, 5, 90), ("x", "Cost", None, 100, None, None), ("neg", "Cost", 75, -100, None, None), ("half", "Cost", 74.6, 100, .5, 80), ("today", "Money in", 69, 777, None, 60), ("z", "Cost", 70, 11, 2.9, 77.9), (None,) * 6]
    d["inc"] = [("a", "Both", 100, None, None, "No"), (None, "Partner", 200, 60, 80, "no"), ("c", None, 300, 75, None, None), ("d", "Me", 400, 72, 72, "Yes"), ("e", "Me", -5, 70, None, "Yes"), ("f", "Partner", 50, 73.7, 75.2, "NO"), ("g", "Me", 10, 99, None, "No"), (None,) * 6]
    d["ss"] = [(2000.5, 61), (1500, 75)]
    d["wi"] = [("a", 99, None, None, None, None), ("b", -99, -10000, None, None, None), (None, None, None, None, 62, None), (None,) * 6, ("e", 1.5, None, 10 ** 6, 64, 2), ("f", None, "x", -900, None, -.05)]
    d["ck"][0] = ("x", "a", " ")
    d["ck"][1] = (False, "a", "b")
    return d


SINGLE = (None,) * 4
SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "single": upd(pa=SINGLE), "runs out": upd(me=("R", (1972, 3, 14), 57, 95), pa=("J", (1974, 9, 2), 56, 95)), "young couple": upd(me=("R", (2003, 2, 28), 60, 99), pa=("J", (2004, 2, 29), 62, 100)),
             "retired now": upd(me=("R", (1950, 3, 14), 60, 88), pa=("J", (1958, 9, 2), 60, None)), "nothing saved": upd(acc=[(None,) * 6] * 14), "zero returns": upd(ret=.03, rret=.03, tax=0), "no birthday": upd(me=("R", None, 65, 90), pa=SINGLE), "leap birthday single": upd(me=("Z", (1980, 2, 29), None, None), pa=SINGLE, today=(2027, 2, 28))}
