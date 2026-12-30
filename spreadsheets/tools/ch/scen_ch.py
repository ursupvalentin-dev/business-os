def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "year", "pay", "mar", "end", "pack"):
        d[k] = None
    for k, w in (("ch", 3), ("yarn", 7), ("items", 8), ("cust", 10), ("log", 4), ("sales", 9)):
        d[k] = [(None,) * w] * len(d[k])
    d["p"] = {k: None for k in d["p"]}
    return d


def upd(p=None, **k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        d["p"].update(p or {})
        return d
    return go


SENT = [s[:8] + ("x",) if s[2] else s for s in G.DATA["sales"]]
BUY = [f[:5] + (30, 5) if f[0] else f for f in G.DATA["yarn"]]
DONE = [c[:7] + (100, 100, (2027, 6, 1)) if c[0] else c for c in G.DATA["cust"]]


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", today=(2028, 3, 1), year=2028.7, pay=17.77, mar=.333, end=0.5, pack=1.005)
    d["ch"] = [(" Shop* ", .1, None), (None, .5, 5), ("shopx", "x", .3), ("Fair", -1, -1), (None,) * 3, ("Last", .2, 1)]
    d["yarn"][:6] = [("Y~a?", "Wool", "DK", 75, 19.99, 1.5, None), (None, None, None, 10, 20, 1, 5), ("yb", None, None, None, 20, 2, 5), ("yc", None, None, 100, -5, 1, 990), ("S1 ", None, None, 7, 33.33, None, 5), ("Y~a?", None, None, 1, 1, 1, 1)]
    d["yarn"][59] = ("zz", None, None, 33, 10, 3, 5000)
    d["items"][:9] = [("A*", "y~a?", 7.7, "ZZ", 3.3, 2.5, .333, 95), ("Ab", "yb", 20, None, 50, .33, None, None), (None, "yc", 5, None, None, 1, 1, 10), ("C", "nope", 5, None, None, 1, 1, 10), ("D", "yc", 5, "nope", 5, 1, 1, 10), ("E", "yc", None, None, None, 1, 1, 10), ("F", " YC", 50, "s1", -5, 3, -5, 8), ("G", "s1", 30, None, None, 1, 2, 3), ("H", "yc", 10, None, None, "x", 1, 10)]
    d["items"][49] = ("End", "zz", 12, "zz", 2, .1, .005, 50)
    d["cust"][:9] = [("a", None, (2028, 2, 29), "Y~A?", 10, 1.5, .333, 40, None, None), (None, "b", (2028, 3, 1), "nope", 10, 1, None, 9.995, 5, None), (" ", None, (2028, 3, 1), "zz", 5, 5, 5, 5, 5, (2028, 1, 1)), ("c", "c", (2028, 3, 8), "zz", 5, None, None, None, 5, None), ("d", "d", (2028, 3, 9), None, None, None, None, -5, None, None), ("e", "e", "soon", "zz", 7.5, 2, 1, 30, 40, (2028, 12, 31)), ("f", "f", None, "zz", 7, 2.25, 1, None, None, (2028, 2, 29)), ("g", "g", None, "s1", 3, 1, None, 5, 2, (2027, 12, 31)), ("h", 7, None, None, None, None, 4, 60, 10, (2028, 2, 1))]
    d["cust"][59] = ("z", "z", (2028, 1, 1), "zz", 5, 1, 1, 20, None, None)
    d["log"][:8] = [((2028, 1, 1), "a*", 2, 5.6), ((2028, 2, 27), "AB", 1.5, .4), (None, "G", 1, 1), ((2028, 2, 29), "nope", 1, 4), ((2028, 2, 29), "F", -1, 3), ("soon", "end", 1, None), ((2028, 3, 1), "C", 5, 2), ((2027, 3, 1), "End", 3, .3)]
    d["log"][299] = ((2028, 2, 28), "End", 2, .18)
    d["sales"][:9] = [((2028, 1, 1), None, "A*", 2, None, None, None, "shop*", None), ((2028, 12, 31), 77, "ab", 1, 0, 5, 9, "Shopx", "x"), (None, "n", "G", 1, None, None, None, None, None), ((2028, 2, 2), "n", "nope", 1, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 0, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 2, 9.995, None, None, "nope", False), ((2027, 2, 2), "n", "End", 2, None, None, None, "last", None), ("soon", "n", "C", 1, None, -5, None, "fair", None), ((2028, 4, 1), "n", "E", 1, "x", 5, None, "Fair", True)]
    d["sales"][299] = ((2028, 6, 1), "z", "End", 1.5, None, None, None, "Last", None)
    d["p"] = {"i": "a*", "o": "x", "y": -1, "m": 2.5}
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "all caught up": upd(sales=SENT, yarn=BUY, cust=DONE), "orders to send": upd(cust=DONE), "low yarn only": upd(sales=SENT, cust=DONE), "prices too low": upd(items=[p[:7] + (2,) if p[0] else p for p in G.DATA["items"]], p={"i": "Scrunchie"}), "exact prices": upd(end=None), "0.99 prices": upd(end=.99), "fees and profit too high": upd(mar=.9), "other year": upd(year=2026), "no dates typed": upd(year=None, today=None),
             "no hourly pay": upd(pay=None), "check a good price": upd(p={"i": "Chunky beanie", "o": 28}), "check a two-yarn item": upd(p={"i": "Bucket hat", "o": None, "y": None, "m": None}), "check a wrong name": upd(p={"i": "Sock"}), "only custom orders": upd(items=[(None,) * 8] * 50)}
