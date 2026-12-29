def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "garden", "lf", "ff", "unit"):
        d[k] = None
    d.update(plants=[(None,) * 9] * 40, garden_rows=[(None,) * 5] * 60, beds=[(None,) * 3] * 8, jobs=[(None,) * 3] * 20, months=[(None,) * 3] * 48, map=[[None] * 20 for _ in range(16)], harv=[(None,) * 4] * 250, exp=[(None,) * 4] * 150, cats=[(None, None)] * 8)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A ", garden=None, today=(2028, 3, 1), lf=(2028, 4, 15), ff=(2028, 9, 10), unit="KG")
    d["plants"][:9] = [("Tom*", "HERB", 6.43, 2.5, 75.9, None, 24, 3, None), ("Tomato", "Fruit ", 6.5, 2, 75, 0.05, 18, None, None), ("tomato ", "Herb", 1, 1, 10, 1, 12, 9, None), ("Long", "Vegetable", -4, 5, 150, 60, 12, 1, None), ("NoWeeks", "Tree", 2, None, 50, 2, None, 2, None), ("NoDays", None, None, -7, None, 2, 6, 2, None), (None, "Herb", 1, 1, 1, 1, 1, 1, None), ("Just", "Flower", None, 10, 70, 3, 12, 1, None), ("Early", "Vegetable", 3, -6, 20, 2, 12, 1, None)]
    d["plants"][39] = ("Last", "Fruit", 45, -5, 300, 80, 12, 1, "Need")
    b = [("TOMATO", " sunny BED", 3, None, None), ("tom*", "Sunny*", 4, None, None), ("Nope", None, 1, None, None), ("NoWeeks", "Long bed", 5, None, None), ("NoWeeks", "Long bed", 5, (2028, 1, 1), None), ("NoDays", "Long bed", 10, (2028, 2, 1), None), ("NoDays", None, None, None, None), ("Early", None, 2, (2028, 3, 1), None), ("Early", None, 2, (2028, 2, 10), None), ("Early", None, 2, (2028, 2, 9), "x"), ("Early", "x", -3, (2028, 5, 1), False), ("Just", None, 1, "soon", None), (None, "Long bed", 9, None, None)]
    d["garden_rows"][:13] = b
    d["garden_rows"][59] = ("Long", "Long bed", 1.5, (2027, 10, 3), None)
    d["beds"] = [("Sunny*", 2, 2), ("Sunny bed", 8.25, 4), (None, 5, 5), ("Long bed", None, 4)] + [(None,) * 3] * 3 + [("x", 0, 4)]
    d["jobs"][:6] = [("a", 0, None), ("b", 2.9, None), ("c", 1, (2028, 2, 29)), ("d", 1, (2028, 3, 1)), (None, 5, (2028, 3, 1)), ("e", "x", None)]
    d["harv"][:9] = [((2028, 2, 29), "tom*", 1.255, None), ((2028, 2, 29), "TOMATO", 2, 5.555), ((2028, 12, 31), "Tomato", 1, -4), ((2027, 12, 31), "Tomato", 9, 1), ((2028, 1, 1), "Unknown", 3, None), ((2028, 1, 1), "Unknown", 3, 2), (None, "Tomato", 3, 2), ((2028, 1, 1), "Early", -3, 2), ((2028, 1, 1), None, 3, 2)]
    d["exp"][:6] = [((2028, 1, 1), "a", "TOOLS ", 10.005), ((2027, 1, 1), "a", "Tools", 99), ((2028, 1, 1), "a", "Mystery", 5), (None, "a", "Tools", 5), ((2028, 1, 1), "a", "Tools", "5"), ((2028, 1, 1), "a", "Wat*", 7)]
    d["cats"] = [("Tools", 5), ("Wat*", -4), (None, 50), ("Water", 10)] + [(None, None)] * 4
    d["map"][0][:6] = ["TOM*", "tomato", "NoWeeks", " ", "Shed", "Just"]
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "early spring": upd(today=(2027, 3, 1), garden_rows=[(a, b, c, None, None) for a, b, c, _, _ in G.DATA["garden_rows"]]), "late fall": upd(today=(2027, 11, 5)), "no frost dates": upd(lf=None), "paid for itself": upd(exp=[(None,) * 4] * 150),
             "all caught up": upd(garden_rows=[(None,) * 5] * 60, jobs=[(None,) * 3] * 20), "jobs only": upd(garden_rows=[(None,) * 5] * 60), "winter garden south": upd(lf=(2027, 10, 1), ff=(2028, 4, 20), today=(2027, 12, 31))}
