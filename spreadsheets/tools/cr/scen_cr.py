def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "trip", "ship", "cabin", "sail", "nights", "book", "cred", "tips", "pkg", "svc", "ppl", "payb"):
        d[k] = None
    d.update(trav=[(None, None)] * 8, ports=[(None,) * 5] * 15, exc=[(None,) * 8] * 40, din=[(None,) * 8] * 60, drinks=[(None,) * 3] * 10, other=[(None,) * 5] * 8, cats=[(None, None)] * 8, exp=[(None,) * 4] * 100, pays=[(None,) * 4] * 20, todo=[(None,) * 3] * 40, pack=[(None,) * 4] * 80, groups=[None] * 8)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


PAID = [p[:3] + ("x",) if p[0] else p for p in G.DATA["pays"]]
JOBS = [p[:2] + ("x",) if p[0] else p for p in G.DATA["todo"]]


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A ", trip=" ", today=(2028, 2, 27), sail=(2028, 2, 28), nights=20.5, cred=33.335, tips=15.5, svc=None, pkg=80, ppl=1)
    d["trav"] = [("a", (2028, 9, 13)), ("b", (2028, 9, 12)), ("c", (2028, 3, 12)), (None, (2028, 1, 1)), ("d", (2028, 3, 13)), ("e", "soon"), ("f", None), (None, None)]
    d["ports"][:6] = [(None, None, None, None, None), (" AT SEA ", .3, .3, None, None), (" a  b ", .5, .25, None, None), ("c", "8am", .7, None, None), ("d", .25, .996, None, None), ("e", .333333, .7, None, None)]
    d["ports"][14] = ("Home", .3, .5, None, None)
    d["exc"][:7] = [(15.9, "a", "CRUISE LINE ", .3, .45, 10.005, 1, None), (16, "b", None, None, None, 5, None, "x"), (0.5, "c", "Own", None, None, 5, 0, None), (3, "d", "On our own", None, "x", -5, -2, False), (None, None, "On our own", None, None, 5, 2, "x"), (5.5, "e", "Local company", .9, .95, 7.5, None, "x"), ("x", "f", "zzz", None, None, 5, None, None)]
    d["exc"][39] = (4, "z", "Cruise line", .1, .75, 1, None, "x")
    d["din"][:4] = [(1, "a", "spa ", "x", None, 3.333, 1.5, None), (2, "b", "zzz", None, None, None, None, "x"), (None, "c", "Show", None, None, 9, None, "x"), (99, "d", "Show", None, None, 9, None, None)]
    d["din"][59] = (15, "z", "Drinks", None, None, 4, 2, "x")
    d["drinks"][:5] = [("a", 10, .333), (None, 4, 1), ("c", -4, 2), ("d", 4, None), ("e", "5", 3)]
    d["other"][:5] = [("a", 9.995, "DAYS", None, "x"), ("b", 5, None, 0, "x"), (None, 5, "Day", 2, "x"), ("d", -5, "Trip", 2, "x"), ("e", 7, "trip", 1.5, False)]
    d["cats"] = [("Food*", 5), (None, 50), ("Foody", -4), ("Tips", 10.005)] + [(None, None)] * 4
    d["exp"][:5] = [((2028, 1, 1), "a", "food*", 100), (None, "a", "Foody", 33.335), (None, "a", "Tips", "5"), (None, "a", "Payments", 5), (None, "a", None, 7.77)]
    d["pays"][:6] = [("a", (2028, 2, 27), 100.555, None), ("b", (2028, 2, 28), 5, None), ("c", None, 5, None), (None, (2028, 1, 1), 5, None), ("d", (2028, 2, 26), -5, None), ("e", (2028, 2, 1), 5, "x")]
    d["pays"][19] = ("z", (2028, 3, 1), 5, False)
    d["todo"][:5] = [("a", 2, None), ("b", None, None), (None, 5, None), ("c", -3, None), ("d", 1.5, None)]
    d["todo"][39] = ("z", 0, None)
    d["groups"] = ["CLOTHES ", None, "T*"] + [None] * 4 + ["Beach"]
    d["pack"][79] = ("z", None, "t*", True)
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "all ready": upd(pays=PAID, todo=JOBS), "late payment": upd(today=(2027, 2, 21)), "passport too short": upd(trav=[("Kim", (2027, 8, 1))] + G.DATA["trav"][1:]), "over budget": upd(cats=[(c, 10) for c, _ in G.DATA["cats"]], payb=100), "port day": upd(today=(2027, 3, 8)), "sea day": upd(today=(2027, 3, 11)),
             "home again": upd(today=(2027, 3, 14)), "no sail date": upd(sail=None), "light drinker": upd(drinks=[("Coffee", 5, 1)] + [(None,) * 3] * 9), "tomorrow": upd(today=(2027, 3, 5), pays=PAID, todo=JOBS), "same price": upd(pkg=62.25)}
