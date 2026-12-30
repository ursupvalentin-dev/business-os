def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "year", "pay", "loss", "mar", "end", "pack", "ws", "soon"):
        d[k] = None
    for k, w in (("ch", 3), ("ing", 8), ("rec", 3), ("prod", 8), ("log", 4), ("sales", 9)):
        d[k] = [(None,) * w] * len(d[k])
    d["b"] = {k: None for k in d["b"]}
    return d


def upd(b=None, **k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        d["b"].update(b or {})
        return d
    return go


SENT = [s[:8] + ("x",) if s[2] else s for s in G.DATA["sales"]]
BUY = [f[:5] + (30, 5, None) if f[0] else f for f in G.DATA["ing"]]


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", today=(2028, 3, 1), year=2028.7, pay=17.77, loss=.95, mar=.333, end=0.5, pack=1.005, ws=1.5, soon=30.9)
    d["ch"] = [(" Shop* ", .1, None), (None, .5, 5), ("shopx", "x", .3), ("Fair", -1, -1), (None,) * 3, ("Last", .2, 1)]
    d["ing"][:7] = [("W~a?", "Oil", " OZ ", 75, 19.99, 1.5, None, (2028, 3, 1)), (None, None, None, 10, 20, 1, 5, None), ("wb", None, None, None, 20, 2, 5, None), ("wc", None, "oz", 100, -5, 1, 990, (2028, 2, 29)), ("S1 ", None, "each", 7, 33.33, None, 5, "soon"), ("W~a?", None, None, 1, 1, 1, 1, None), ("j", None, None, 300, 10, 4, 2, (2028, 3, 31))]
    d["ing"][59] = ("zz", None, "oz", 33, 10, 3, 5000, (2028, 4, 1))
    p = lambda n, mk=5, mi=10, dy=None, gf=None, ex=None, pr=None: (n, "Soap", mk, mi, dy, gf, ex, pr)
    d["prod"][:9] = [p("A*", 7, 25, 3.9, 1, .333, 95), p("Ab", 2.5, None, -3, -1), p(None), p("C"), p("D"), p("E", None), p("F", 3, pr=.5), p("G", "x"), p("a*", 1)]
    d["prod"][39] = p("End", 6, 6, 1, 24, .005, 50)
    d["rec"] = [("a*", "w~a?", 7.77), ("A*", "ZZ", 3.33), ("A*", "zz", 1), ("A*", "j", 7), ("Ab", "wb", 20), ("C", "nope", 5), ("nope", "j", 5), ("D", "j", None), ("D", "wc", 4), ("E", "j", 1), ("F", "wc", 5), ("F", "s1", 30), ("G", "j", 1), (None, "j", 1), ("G", None, 1), ("x", None, None), (None, None, 4)] + [("End", "zz", .123)] + [("End", "j", i + .5) for i in range(22)] + [(None,) * 3] * 259 + [("Ab", "wc", 9)]
    d["log"][:14] = [((2028, 1, 31), "a*", 2, 1), ((2028, 2, 27), "AB", 1.5, None), (None, "F", 1, None), ((2028, 2, 29), "nope", 1, None), ((2028, 2, 29), "F", -1, 2), ("soon", "end", 1, None), ((2028, 3, 1), "C", 5, None), ((2026, 2, 28), "End", 3, None), ((2028, 3, 1), "End", None, None), ((2028, 2, 27), "A*", 2, None), ((2028, 2, 27), "a*", 2, None), ((2028, 2, 27), "A*", 3, 1), ((2026, 3, 1), "End", 3, None), ((2024, 1, 1), "D", 3, 0)]
    d["log"][299] = ((2028, 3, 1), "End", 1, None)
    d["sales"][:9] = [((2028, 1, 1), None, "A*", 2, None, None, None, "shop*", None), ((2028, 12, 31), 77, "ab", 1, 0, 5, 9, "Shopx", "x"), (None, "n", "G", 1, None, None, None, None, None), ((2028, 2, 2), "n", "nope", 1, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 0, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 2, 9.995, None, None, "nope", False), ((2027, 2, 2), "n", "End", 2, None, None, None, "last", None), ("soon", "n", "C", 1, None, -5, None, "fair", None), ((2028, 4, 1), "n", "E", 1, "x", 5, None, "Fair", True)]
    d["sales"][299] = ((2028, 6, 1), "z", "End", 1.5, None, None, None, "Last", None)
    d["b"] = {"c": "end", "n": 40.7, "x": .1}
    return d


def edges2():
    d = edges()
    d["b"] = {"c": " a*", "n": 3, "x": None}
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "edge cases, other batch": edges2, "all sent and stocked": upd(sales=SENT, ing=BUY), "all sent, low stock": upd(sales=SENT), "prices too low": upd(prod=[p[:7] + (2,) if p[0] else p for p in G.DATA["prod"]]), "exact prices": upd(end=None), "0.99 prices": upd(end=.99), "fees and profit too high": upd(mar=.9), "other year": upd(year=2026), "no dates typed": upd(year=None, today=None), "a year later": upd(today=(2028, 7, 1)),
             "batch with old oats": upd(b={"c": "Oat and milk bar", "n": 2}), "small batch": upd(b={"c": "Body oil", "n": 3, "x": None}), "no batch size": upd(b={"n": None}), "unknown product": upd(b={"c": "Candle"}), "no recipes yet": upd(rec=[(None,) * 3] * 300)}
