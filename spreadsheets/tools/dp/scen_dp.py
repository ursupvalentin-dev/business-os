def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "kwh", "pay", "fail", "mar", "end", "pack"):
        d[k] = None
    for k, w in (("ch", 3), ("printers", 5), ("fil", 6), ("prod", 9), ("log", 6), ("sales", 9)):
        d[k] = [(None,) * w] * len(d[k])
    d["q"] = {k: None for k in d["q"]}
    return d


def upd(q=None, **k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        d["q"].update(q or {})
        return d
    return go


SENT = [s[:8] + ("x",) if s[2] else s for s in G.DATA["sales"]]
BUY = [f[:4] + (9, 100) if f[0] else f for f in G.DATA["fil"]]


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", year=2028.7, kwh=-1, pay=17.77, fail=.95, mar=.333, end=0.5, pack=1.005)
    d["ch"] = [(" Shop* ", .1, None), (None, .5, 5), ("shopx", "x", .3), ("Fair", -1, -1), (None,) * 3, ("Last", .2, 1)]
    d["printers"][:4] = [("P*", 100, 3, 100, None), (None, 50, 100, 10, 1), ("p1", 300, None, 200, .333), ("PX", -5, 4000, "x", .05)]
    d["printers"][7] = ("Last", 1000, 3000, 333, 0)
    d["fil"][:6] = [("F~a?", "PLA", 750, 19.99, 1.5, None), (None, None, 1000, 20, 1, 5), ("fb", None, None, 20, 2, 5), ("fc", None, 1000, -5, 1, 990), ("FD ", None, 1000, 33.33, None, 5), ("F~a?", None, 1, 1, 1, 1)]
    d["fil"][29] = ("zz", None, 333, 10, 3, 5000)
    d["prod"][:9] = [("A*", "f~a?", "p*", 2.9, 100.5, 3.3, 5, None, 5), ("Ab", "fb", "p1", 0, 50, 2, None, 1, None), (None, "fc", "PX", 1, 50, 2, 1, 1, 10), ("C", "nope", "PX", 1, 50, 2, 1, 1, 10), ("D", "fc", "nope", 1, 50, 2, 1, 1, 10), ("E", "fc", "px", 1, "x", 2, 1, 1, 10), ("F", " FC", "last", None, 77, 1.5, -5, -2, .5), ("G", "zz", "Last", 3, 10, .25, 1, .005, 300), ("ab", "zz", "Last", 1, 10, 1, 1, 1, 3)]
    d["prod"][59] = ("End", "zz", "Last", 1, 10, 1, 1, 1, 50)
    d["log"][:9] = [((2028, 1, 1), "a*", 2, 1, None, None), ((2028, 12, 31), "AB", 1.5, None, "last", "zz"), (None, "G", 1, None, "nope", "nope"), ((2028, 2, 29), "nope", 1, None, None, None), ((2028, 2, 29), "G", -1, 2, None, None), ("soon", "end", 1, None, None, None), ((2028, 3, 1), "C", 5, None, None, None), ((2027, 3, 1), "End", 3, None, None, "ZZ "), ((2028, 3, 1), "End", None, None, None, None)]
    d["log"][299] = ((2028, 6, 30), "End", 1, None, None, None)
    d["sales"][:9] = [((2028, 1, 1), None, "A*", 2, None, None, None, "shop*", None), ((2028, 12, 31), 77, "ab", 1, 0, 5, 9, "Shopx", "x"), (None, "n", "G", 1, None, None, None, None, None), ((2028, 2, 2), "n", "nope", 1, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 0, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 2, 9.995, None, None, "nope", False), ((2027, 2, 2), "n", "End", 2, None, None, None, "last", None), ("soon", "n", "C", 1, None, -5, None, "fair", None), ((2028, 4, 1), "n", "E", 1, "x", 5, None, "Fair", True)]
    d["sales"][299] = ((2028, 6, 1), "z", "End", 1.5, None, None, None, "Last", None)
    d["q"] = {"who": None, "what": " ", "fil": "FC", "pr": "p*", "g": 33.3, "h": 2.2, "min": None, "des": -1, "ext": 1.111, "qty": 1.9, "rush": None, "disc": .5, "ship": None}
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "all sent and stocked": upd(sales=SENT, fil=BUY), "all sent, low stock": upd(sales=SENT), "prices too low": upd(prod=[p[:8] + (2,) if p[0] else p for p in G.DATA["prod"]]), "exact prices": upd(end=None), "whole dollar prices": upd(end=0), "fees and profit too high": upd(mar=.9), "other year": upd(year=2026), "no year typed": upd(year=None),
             "free quote": upd(q={"disc": 1}), "one piece quote": upd(q={"qty": 1, "ship": 0, "disc": 0, "who": None}), "quote with wrong filament": upd(q={"fil": "Wood"}), "quote with wrong printer": upd(q={"pr": "Other"}), "quote without hours": upd(q={"h": None})}
