def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "word", "mon", "water", "sleep", "log0", "rot", "show"):
        d[k] = None
    d.update(areas=[None] * 8, habits=[None] * 8, ev=[(None,) * 6] * 150, ta=[(None,) * 5] * 150, log=[(None,) * 12] * 366, x=[(None,) * 5] * 400, cats=[(None,) * 3] * 16,
             goals=[(None,) * 4] * 10, steps=[(None,) * 4] * 60, me=[[None] * 7 for _ in range(12)], shop=[(None,) * 3] * 40)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A  b ", today=(2028, 2, 29), word=None, mon="monday", water=0, sleep=7.5, log0=(2027, 9, 15), rot=3.7, show=(2028, 4, 17))
    d["areas"] = ["home ", "H*", None, "?", "Work", "Money", " ", "Me"]
    d["habits"] = ["One", None, " two ", "Three", " ", "Six", "Seven", "Eight"]
    Z = [((2028, 1, 31), .5, "M31", None, "monthly", None), ((2024, 2, 29), None, "Leap", None, "YEARLY", None), ((2023, 8, 31), 0.999, "Y31", None, "Month", None), ((2028, 2, 29), 0, "Zero time", None, None, None), ((2028, 2, 29), 1.5, "Bad time", None, "never", None), ((2028, 3, 5), .25, "Future weekly", None, "weekly", None),
         ((2028, 2, 22), "9", "Text time", None, "W", None), (None, .5, "No date", None, "Weekly", None), ((2028, 4, 3), None, None, None, "Weekly", None), ((2028, 2, 28), None, "Gone", None, None, None), ((2020, 4, 30), .75, "Apr30", None, "Yearly", None)]
    for m in range(6):
        Z.append(((2028, 4, 10), .9 - m / 10, f"Busy {m}", "Home", None, None))
    d["ev"][:len(Z)] = Z
    d["ev"][149] = ((2028, 2, 29), .01, "Last row", None, "Monthly", None)
    d["ta"][0] = (" x ", " HOME", (2028, 2, 29), "h", None)
    d["ta"][1] = ("y", "h*", (2028, 2, 29), "LOW", False)
    d["ta"][2] = ("z", "?", (2028, 3, 1), None, "x")
    d["ta"][3] = (None, "Home", (2028, 3, 1), "High", None)
    d["ta"][4] = ("t", None, "soon", "urgent", None)
    d["ta"][149] = ("last", "me", (2028, 2, 29), "High", None)
    d["ta"][148] = ("4th", "me", (2028, 2, 29), "Medium", None)
    d["log"][167] = ("x", None, True, False, "x", "yes", None, "✓", 9, "8", 5, None)
    d["log"][166] = ("x", None, "x", "x", "x", "x", None, None, 0, 8, None, None)
    d["cats"][1] = ("side*", "income", 100)
    d["cats"][2] = ("paycheck ", "Spending", -50)
    d["cats"][15] = ("Odd", None, 10.555)
    X = [((2028, 2, 1), "a", "SIDE*", 50.255, None), ((2028, 2, 1), "b", "side income", 10, None), ((2028, 2, 2), "c", "odd ", -4.5, None), ((2028, 2, 3), "d", None, 7, None), (None, "e", "Odd", 7, None), ((2028, 2, 29), "f", "Groceries", 900, None), ((2028, 12, 31), "g", "Savings", 5, None), ((2028, 2, 5), "h", "Odd", "12", None)]
    d["x"][:len(X)] = X
    d["goals"][0] = (" run a 5k", None, (2028, 3, 30), None)
    d["goals"][1] = ("No steps*", None, None, None)
    d["goals"][2] = ("Read 24 books", None, (2028, 2, 28), None)
    d["goals"][3] = ("All done", None, (2020, 1, 1), None)
    d["goals"][9] = ("Open", None, "later", None)
    d["steps"][-3:] = [("ALL DONE ", "s", None, "x"), ("Open", "s", "?", None), ("Nobody", None, (2028, 3, 1), "x")]
    d["steps"][3] = ("Run a 5K", "soon", (2028, 3, 7), False)
    d["me"] = [[None if (i + j) % 5 == 0 else x for j, x in enumerate(r)] for i, r in enumerate(d["me"])]
    d["shop"][39] = ("Tea", None, "x")
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "week starts monday": upd(mon="Monday", rot=1, show=(2027, 8, 1)), "new year's day": upd(today=(2027, 1, 1)), "december": upd(today=(2027, 12, 31), show=(2028, 2, 10)), "before the log": upd(today=(2026, 12, 20)),
             "after the log": upd(today=(2028, 3, 31)), "all clear": upd(ta=[(None,) * 5] * 150, habits=["Make the bed"] + [None] * 7), "over budget": upd(ta=[(None,) * 5] * 150, cats=[(a, b, 10) for a, b, _ in G.DATA["cats"]]), "habits left": upd(ta=[(None,) * 5] * 150)}
