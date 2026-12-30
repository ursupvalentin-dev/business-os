def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "year", "pay", "loss", "mar", "end", "pack", "ws", "cure"):
        d[k] = None
    for k, w in (("ch", 3), ("sup", 7), ("candles", 12), ("log", 5), ("sales", 9)):
        d[k] = [(None,) * w] * len(d[k])
    d["b"] = {k: None for k in d["b"]}
    d["w"] = {"who": None, "disc": None, "ship": None, "min": None, "lines": [(None, None)] * 10}
    return d


def upd(b=None, w=None, **k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        d["b"].update(b or {}); d["w"].update(w or {})
        return d
    return go


SENT = [s[:8] + ("x",) if s[2] else s for s in G.DATA["sales"]]
BUY = [f[:5] + (30, 5) if f[0] else f for f in G.DATA["sup"]]


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", today=(2028, 3, 1), year=2028.7, pay=17.77, loss=.95, mar=.333, end=0.5, pack=1.005, ws=1.5, cure=3.9)
    d["ch"] = [(" Shop* ", .1, None), (None, .5, 5), ("shopx", "x", .3), ("Fair", -1, -1), (None,) * 3, ("Last", .2, 1)]
    d["sup"][:7] = [("W~a?", "Wax", "oz", 75, 19.99, 1.5, None), (None, None, None, 10, 20, 1, 5), ("wb", None, None, None, 20, 2, 5), ("wc", None, None, 100, -5, 1, 990), ("S1 ", None, None, 7, 33.33, None, 5), ("W~a?", None, None, 1, 1, 1, 1), ("j", None, None, 3, 10, 4, 2)]
    d["sup"][39] = ("zz", None, None, 33, 10, 3, 5000)
    d["candles"][:10] = [("A*", "w~a?", "s1", "J", "zz", 2.5, "ZZ", 7.77, .123, 5, None, 25), ("Ab", "wb", None, "zz", None, None, None, 3, .5, None, 1, None), (None, "wc", None, "j", None, 1, None, 5, 0, 2, 1, 10), ("C", "nope", "s1", "j", None, 1, None, 5, 0, 1, 1, 10), ("D", "wc", "nope", "j", None, 1, None, 5, 0, 1, 1, 10), ("E", "wc", "s1", None, None, 1, None, 5, 0, 1, 1, 10), ("F", "wc", "s1", "j", "nope", 1, None, 5, 0, 1, 1, 10), ("G", "wc", "s1", "j", None, 1, "nope", 5, 0, 1, 1, None), ("H", "wc", "s1", "j", None, 1, None, "x", 0, 1, 1, 10), ("I", " WC", "s1", "j", "j", -2, "j", 5, -1, -5, -2, .5)]
    d["candles"][39] = ("End", "zz", "zz", "zz", "zz", None, "zz", 1.5, 2, 1, .005, 50)
    d["log"][:9] = [((2028, 1, 1), "a*", 2, 1, None), ((2028, 2, 27), "AB", 1.5, None, None), (None, "I", 1, None, 9), ((2028, 2, 29), "nope", 1, None, None), ((2028, 2, 29), "I", -1, 2, 30), ("soon", "end", 1, None, None), ((2028, 3, 1), "C", 5, None, 0), ((2027, 3, 1), "End", 3, None, 366), ((2028, 3, 1), "End", None, None, None)]
    d["log"][299] = ((2028, 2, 28), "End", 1, None, 2.9)
    d["sales"][:9] = [((2028, 1, 1), None, "A*", 2, None, None, None, "shop*", None), ((2028, 12, 31), 77, "ab", 1, 0, 5, 9, "Shopx", "x"), (None, "n", "G", 1, None, None, None, None, None), ((2028, 2, 2), "n", "nope", 1, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 0, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 2, 9.995, None, None, "nope", False), ((2027, 2, 2), "n", "End", 2, None, None, None, "last", None), ("soon", "n", "C", 1, None, -5, None, "fair", None), ((2028, 4, 1), "n", "E", 1, "x", 5, None, "Fair", True)]
    d["sales"][299] = ((2028, 6, 1), "z", "End", 1.5, None, None, None, "Last", None)
    d["b"] = {"c": "end", "n": 40.7, "x": .1}
    d["w"] = {"who": " ", "disc": .3, "ship": None, "min": "x", "lines": [("A*", 1.5), ("nope", 4), ("End", None), ("C", 3), (None, 5), ("I", 2)] + [(None, None)] * 3 + [("end", 7)]}
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "all sent and stocked": upd(sales=SENT, sup=BUY), "all sent, low stock": upd(sales=SENT), "prices too low": upd(candles=[p[:11] + (2,) if p[0] else p for p in G.DATA["candles"]]), "exact prices": upd(end=None), "0.99 prices": upd(end=.99), "fees and profit too high": upd(mar=.9), "other year": upd(year=2026), "no dates typed": upd(year=None, today=None),
             "batch too big": upd(b={"n": 90}), "batch at the limit": upd(b={"c": "Lavender Fields", "n": 24}), "plain candle batch": upd(b={"c": "Plain and simple", "x": None}), "batch without a number": upd(b={"n": None}), "one candle for a store": upd(w={"disc": .1, "ship": 0, "min": 0, "lines": [("Vanilla Oak", 1)] + [(None, None)] * 9}), "small store order": upd(w={"min": 900}), "store order loses money": upd(w={"disc": .9})}
