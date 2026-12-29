def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "trip", "start", "days", "mpg", "price", "tank", "max", "odo", "fuelb"):
        d[k] = None
    d.update(trav=[None] * 8, legs=[(None,) * 7] * 40, stays=[(None,) * 8] * 20, things=[(None,) * 7] * 60, fuel=[(None,) * 6] * 40, cats=[(None, None)] * 8, exp=[(None,) * 6] * 200, pack=[(None,) * 4] * 80, car=[(None, None)] * 20, groups=[None] * 8)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A ", trip=" ", today=(2028, 2, 29), start=(2028, 2, 28), days=21.7, mpg=27.3, price=3.459, tank=None, max=4.5, odo=1000)
    d["trav"] = [None, "Bo*", " Al ", None, "al", "Cy", "Di", "Ed"]
    d["legs"][:9] = [(1.9, None, None, 100.5, 4.5, 2.255, None), (1, "a", "b", -5, .01, -3, None), (21, "a", "Home", 10, 5, None, None), (22, "a", "c", 10, 5, 9, None), ("x", "a", "c", 10, 5, 9, None), (0.5, "a", "c", 10, 5, 9, None), (2, None, "Far", "10", "2", None, None), (3, "z", None, 33.3, 2, 1, None), (3, "z", "End", 1, 1, None, None)]
    d["legs"][39] = (2, "l", "Last row", 7, None, None, None)
    d["stays"][:7] = [("a", None, (2028, 2, 28), 2, 10.005, "x", None, None), ("overlap", None, (2028, 2, 29), 3, None, None, None, None), (None, "t", (2028, 3, 5), 2, 50, "x", None, None), ("nod", None, None, 2, 50, "x", None, None), ("neg", None, (2028, 3, 5), 0.5, 50, "x", None, None), ("frac", None, (2028, 3, 6), 2.9, -50, "x", None, None), ("long", None, (2028, 3, 10), 60, 1, "x", None, None)]
    d["things"][:7] = [("a", None, 2, "FOOD ", 9.995, None, None), ("b", None, 1, "zzz", 5, None, None), ("c", None, 25, "Fun", 5, None, None), (None, None, 3, "Fun", 5, None, "x"), ("d", None, 3.7, None, -5, None, False), ("e", None, 21, "Town", "x", None, None), ("f", None, None, "Town", 4, None, "x")]
    d["things"][59] = ("z", None, 2, "Town", 4, None, None)
    d["fuel"][:7] = [((2028, 3, 1), None, 1500, 10.1, 3.333, "BO*"), (None, None, 1200, 6, None, None), (None, None, 900, 5, 3, "Al"), (None, None, None, 5, 3, "Zed"), (None, None, 2000, None, 3, "Cy"), (None, None, 1500, 1, 1, "cy"), (None, None, -5, -5, 3, "Ed")]
    d["cats"] = [("Food*", 5), (None, 50), ("Foody", -4), ("Stays", 10.005)] + [(None, None)] * 4
    d["exp"][:10] = [((2028, 1, 1), "a", "food*", 100, "bo*", None), (None, "a", "Foody", 33.335, "AL", "everyone "), (None, "a", "Stays", 10, "Zed", None), (None, "a", "Stays", 10, "Cy", "Zed"), (None, "a", None, -20, "Cy", None), (None, "a", "Stays", "5", "Cy", None), (None, "a", "Stays", 77.77, "Di", "Ed"), (None, "a", "Stays", 5, "al", "Al"), (None, "a", "Stays", 5, None, "Al"), (None, "a", "Other", .01, "Ed", None)]
    d["groups"] = ["CLOTHES ", None, "T*"] + [None] * 4 + ["Fun"]
    d["pack"][79] = ("z", None, "t*", True)
    d["car"][19] = ("z", False)
    return d


NOX = [(None,) * 6] * 200
SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "before the trip": upd(today=(2027, 9, 10)), "missing nights": upd(today=(2027, 8, 1), stays=G.DATA["stays"][:2] + [(None,) * 8] * 18), "after the trip": upd(today=(2027, 9, 25)), "no start date": upd(start=None), "long drives": upd(max=3), "rest day": upd(today=(2027, 9, 12)),
             "over budget": upd(cats=[(c, 20) for c, _ in G.DATA["cats"]]), "solo traveler": upd(trav=["Sam"] + [None] * 7), "eight people": upd(trav=["Sam", "Jordan", "Casey", "Riley", "Al", "Bo", "Cy", "Di"]), "nothing spent": upd(exp=NOX, fuel=[(None,) * 6] * 40), "last night missing": upd(stays=G.DATA["stays"][:4] + [(None,) * 8] * 16)}
