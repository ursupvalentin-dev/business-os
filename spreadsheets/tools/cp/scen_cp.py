def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "trip", "arr", "nights", "water", "wood", "ice", "map", "phone"):
        d[k] = None
    d.update(camp=[(None, None)] * 8, sites=[(None,) * 11] * 15, gear=[(None,) * 7] * 100, groups=[None] * 8, meals=[(None,) * 5] * 10, shop=[(None,) * 7] * 100, jobs=[(None,) * 4] * 60, cats=[(None, None)] * 8, exp=[(None,) * 4] * 100, log=[(None,) * 8] * 40)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


ALLG = [g[:4] + ("x", "x") + g[6:] if g[0] else g for g in G.DATA["gear"]]
ALLS = [s[:6] + ("x",) if s[0] else s for s in G.DATA["shop"]]
FULL = [(None, "a", "b", "c", "d")] + [("a", "b", "c", "d", "e")] * 3 + [(None,) * 5] * 6


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A ", trip=" ", today=(2028, 2, 29), arr=(2028, 3, 1), nights=12.5, water=1.25, wood=.7, ice=-2)
    d["camp"] = [(None, "Kid"), ("Bo*", "KID "), (" Al ", None), ("al", "Adult"), (None, None), ("Cy", "kid"), (None, None), ("Zed", "x")]
    d["sites"][:7] = [("a", None, 1, 33.335, "x", False, None, None, "x", 7, None), (None, "s", 1, 5, "x", "x", "x", "x", "x", 5, "x"), ("b", None, 1, None, None, None, None, None, None, -3, None), ("c", None, 1, -5, None, None, None, None, None, 2.5, None), ("d", None, 1, "x", "x", "x", "x", "x", "x", "5", "x"), ("e", None, 1, 12, "x", "x", "x", "x", "x", 5, "x"), ("f", None, 1, 12, "x", "x", "x", "x", "x", 5, None)]
    d["gear"][:6] = [("a", "sleep*", None, None, None, None, 3.335), ("b", "SLEEPING ", None, 2.5, False, None, 3.333), (None, "Fun", None, 2, None, None, 5), ("c", None, None, -2, None, "x", 5), ("d", "Fun", None, 2, None, None, -5), ("e", "Nope", None, 2, "x", None, 5)]
    d["gear"][99] = ("z", "Fun", None, 1, None, None, 1)
    d["groups"] = ["Sleep*", "Sleeping", None, "fun", "Fun "] + [None] * 3
    d["meals"] = [("x", None, None, None, None), (None, None, None, None, None), (" ", "b", "c", None, None)] + [("a", "b", "c", None, None)] * 7
    d["shop"][:7] = [("a", "COOLER ", 1.1, None, None, 3.335, None), ("b", "zzz", .25, None, "lb", -4, None), (None, "Cooler", 1, None, "x", 4, None), ("c", None, 1, 2.5, "cups", 4, "x"), ("d", "Drinks", None, None, "x", None, None), ("e", "Drinks", -1, -2, "x", "y", None), ("f", "Dry box", 1, 0, " ", 1, False)]
    d["shop"][99] = ("z", "Supplies", 1, None, "u", 1, None)
    d["jobs"][:6] = [("LEAVING", "a", "bo*", None), (None, "b", "AL", None), ("Before", None, "Zed", "x"), ("Every day", "c", "Everyone", None), ("before ", "d", None, False), ("Nope", "e", "Nobody", "x")]
    d["cats"] = [("Food*", 5), (None, 50), ("Foody", -4), ("Gear", 10.005)] + [(None, None)] * 4
    d["exp"][:6] = [((2028, 1, 1), "a", "food*", 100), (None, "a", "Foody", 33.335), (None, "a", "Gear", "5"), (None, "a", "Gear", -5), (None, "a", None, 7.77), (None, "a", "Other", .01)]
    d["log"][:8] = [((2028, 1, 1), "a", None, 2.5, 1, 10.005, 9, None), ((2023, 12, 31), "b", None, 1, 1, 5, 4.4, None), ((2022, 12, 31), "c", None, 3, 1, 5, 5, None), (None, "d", None, 3, 1, 5, 5, None), ((2028, 1, 1), None, None, 3, 1, 5, 5, None), ((2028, 1, 1), "e", None, -3, 1, -5, .2, None), ((2028, 1, 1), "f", None, "x", 1, "x", "x", None), ((2028, 1, 1), "g", None, 0, 1, None, None, None)]
    d["log"][39] = ((2028, 2, 1), "z", None, 3, 1, 5, 5, None)
    return d


OVER = [(c, 10) for c, _ in G.DATA["cats"]]
SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "at camp": upd(today=(2027, 7, 17)), "at camp, no dinner planned": upd(today=(2027, 7, 18)), "last day": upd(today=(2027, 7, 19)), "back home": upd(today=(2027, 7, 20)), "no dates": upd(arr=None), "over budget": upd(cats=OVER), "all bought, meal missing": upd(gear=ALLG, shop=ALLS),
             "still to pack": upd(gear=[g[:4] + ("x", None) + g[6:] if g[0] else g for g in G.DATA["gear"]], shop=ALLS, meals=FULL), "all packed, one day to go": upd(today=(2027, 7, 15), gear=ALLG, shop=ALLS, meals=FULL), "just me": upd(camp=[("Dana", "Adult")] + [(None, None)] * 7, nights=1)}
