def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "move", "old", "new"):
        d[k] = None
    d.update(rooms=[None] * 12, tasks=[(None,) * 4] * 80, exp=[(None,) * 6] * 150, cats=[(None, None)] * 14, q={k: [None] * 5 for k in d["q"]}, diy=[(None,) * 3] * 6, boxes=[(None,) * 6] * 150, tell=[(None,) * 3] * 45, util=[(None,) * 6] * 12, home=[(None,) * 6] * 60, size=[(None, None)] * 12, day=[(None,) * 4] * 20, bag=[(None, None)] * 24, phone=[(None, None)] * 6)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A ", new="  ", today=(2028, 2, 29), move=(2028, 3, 1))
    d["rooms"][1], d["rooms"][8] = "Den*", " kitchen "
    d["tasks"][:9] = [("a", 1.5, None, None), ("b", -0.5, "X", None), ("c", "soon", None, None), ("d", None, None, False), (None, 5, None, None), ("e", 7.5, None, "x"), ("f", 0, None, None), ("g", 1, None, None), ("h", 8, None, None)]
    d["tasks"][79] = ("last", 400, 5, None)
    d["cats"] = [("Movers*", 100), (None, 500), ("Food ", -5), ("Extra", 10.555), ("food", 20)] + [(None, None)] * 8 + [("End", 33)]
    d["exp"][:8] = [(None, "x", "MOVERS*", 50.255, "x", None), ((2028, 1, 1), "y", "Movers", 9, None, None), ((2028, 1, 1), "y", "FOOD", 9.99, False, None), ((2028, 1, 1), "y", "Extra", -4, True, None), ((2028, 1, 1), "y", None, 3, None, None), ((2028, 1, 1), "y", "End", "20", None, None), ((2028, 1, 1), "y", "End", 40, None, None), ("?", "y", "End", 1, "x", None)]
    d["q"] = {"name": ["A", None, "C", "D", "E"], "phone": [None] * 5, "lic": [None] * 5, "type": ["hourly", None, "Flat", "Hourly", "FLAT"], "flat": [999, 500, 545, 700, None], "rate": [50.55, None, None, 100, None], "hours": [9.5, None, None, None, None], "fees": [-5, None, 5, 80, 50], "ins": [19.775, None, None, None, None], "dep": [-9, 600, None, None, None], "stars": [None] * 5, "pick": [None] * 5}
    d["diy"][0] = ("x", 5000, 1.5)
    d["boxes"][:6] = [("KITCHEN", None, "x", False, None, "x"), (None, "loose", None, "x", "x", None), ("den*", "a", None, None, None, None), ("Den", "b", None, None, "x", False), (" ", " ", "x", "x", "x", "x"), ("Attic", "c", True, None, None, None)]
    d["boxes"][149] = ("Kitchen", "last", None, None, "x", "x")
    d["tell"][44] = ("Z", None, "x")
    d["util"][:4] = [("a", None, (2028, 2, 28), None, None, None), ("b", None, None, (2028, 2, 29), None, None), ("c", None, None, None, None, None), (None, None, (2028, 3, 1), None, None, "x")]
    d["home"][:5] = [("a", None, "later", 10.005, None, "x"), ("b", None, None, -5, None, None), (None, None, "Later", 50, 50, "x"), ("c", None, "Need now", 20, 0, "x"), ("d", None, "Later", None, 7.5, "x")]
    d["size"][0], d["size"][1] = (10.5, 9.5), (10, -2)
    d["bag"][23] = ("Z", False)
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "moving day": upd(today=(2027, 7, 10)), "after the move": upd(today=(2027, 7, 20)), "late tasks": upd(today=(2027, 6, 25)), "no date yet": upd(move=None),
             "over budget": upd(cats=[(c, 10) for c, _ in G.DATA["cats"]]), "one day to go": upd(today=(2027, 7, 9), tasks=[(a, b, c, "x") for a, b, c, _ in G.DATA["tasks"]])}
