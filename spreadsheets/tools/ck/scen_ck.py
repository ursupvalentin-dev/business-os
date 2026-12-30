def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "year", "pay", "ovh", "loss", "mar", "end", "dep", "fee", "mile", "cap"):
        d[k] = None
    for k, w in (("ing", 5), ("rec", 3), ("fla", 4), ("size", 4), ("style", 6), ("orders", 10)):
        d[k] = [(None,) * w] * len(d[k])
    d["q"] = {"who": None, "date": None, "need": None, "miles": None, "disc": None, "extra": None, "tiers": [(None,) * 4] * 5, "decor": [(None,) * 4] * 10}
    return d


def upd(q=None, **k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        d["q"].update(q or {})
        return d
    return go


ORD = G.DATA["orders"]
PAID = [o[:8] + ("x", o[9]) if o[1] else o for o in ORD]
N4 = (None,) * 4


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", today=(2028, 3, 1), year=2028.7, pay=17.77, ovh=1.111, loss=.95, mar=.333, end=.5, dep=1.5, fee=.0299, mile=.655, cap=1.9)
    d["ing"][:7] = [("W~a?", "Dry", " oz ", 75, 19.99), (None, None, None, 10, 20), ("wb", None, None, None, 20), ("wc", None, "oz", 100, -5), ("S1 ", None, "each", 7, 33.33), ("W~a?", None, None, 1, 1), ("j", None, None, 300, 10)]
    d["ing"][59] = ("zz", None, "oz", 33, 10)
    d["fla"][:9] = [("A*", "Cake", 7, 25), ("Ab", "Filling", 2.5, None), (None, "Cake", 5, 5), ("C", None, 5, 5), ("D", None, 5, 5), ("E", None, None, 5), ("F", None, 3, -5), ("G", None, "x", 5), ("a*", None, 1, 1)]
    d["fla"][39] = ("End", "Frosting", 6, 6)
    d["rec"] = [("a*", "w~a?", 7.77), ("A*", "ZZ", 3.33), ("A*", "zz", 1), ("A*", "j", 7), ("Ab", "wb", 20), ("C", "nope", 5), ("nope", "j", 5), ("D", "j", None), ("D", "wc", 4), ("E", "j", 1), ("F", "wc", 5), ("F", "s1", 30), ("G", "j", 1), (None, "j", 1), ("G", None, 1), ("x", None, None), (None, None, 4), ("End", "zz", .123)] + [(None,) * 3] * 281 + [("Ab", "wc", 9)]
    d["size"][:6] = [("s*", 10.5, 1.005, 7), ("sb", None, 3, 3), (None, 5, 5, 5), ("sc", 3, None, None), ("S*", 99, 1, 1), ("sd", 5, -3, "x")]
    d["size"][19] = ("last", 1, 0, 0)
    d["style"] = [("a", "a*", "ab", "end", 1.5, .333), ("b", "nope", None, None, 1, 1), (None, "A*", None, None, None, None), ("d", "f", "c", None, None, None)]
    d["orders"][:18] = [((2028, 3, 1), "a", "c1", 10, 100.005, 50, 2, None, None, None), ((2028, 3, 2), "b", None, None, 50, 90, 1.5, 60, None, " BOOKED "), ((2028, 2, 29), "c", "x", 5, 80, None, None, 20, None, "Booked"), ((2028, 2, 1), "d", "x", 5, 80, 10, 1, 20, False, "done"), ((2028, 2, 1), None, None, 5, None, 10, 1, None, None, "Done"), ("soon", "e", "x", 5, 80, 10, 1, None, None, "Booked"), (None, "f", "x", 5, 80, 10, 1, None, None, "Quote"), ((2028, 1, 1), "g", "x", 5, 80, 10, 1, None, None, "Quote"), ((2028, 4, 1), "h", "x", 5, 80, 10, 1, None, None, "quote"), ((2028, 4, 1), "i", "x", 5, 80, 10, 1, 40, None, "Cancelled"), ((2028, 4, 1), "j", "x", 5, 80, 10, 1, None, None, "Maybe"), ((2027, 12, 31), "k", "x", -5, 80, -10, -1, -5, True, "Done"), ((2028, 12, 31), "l", "x", 5, 80.005, 10, .333, 80, None, "Booked"), ((2028, 3, 5), "m", None, None, None, 10, 1, None, None, None), ((2028, 3, 6), "n", None, 3, "x", 10, 1, None, None, None), ((2028, 3, 4), "o", None, 3, 20, 25, 1, None, "x", None), (None, None, None, 5, None, None, None, None, None, None), ((2028, 3, 20), None, "cake", 3, 20, 5, 1, None, None, "Done")]
    d["orders"][299] = ((2028, 3, 1), "z", "last", 5, 70, 5, 1, None, None, "Booked")
    d["q"] = {"who": "  Jo  B ", "date": (2028, 3, 5), "need": 900, "miles": 3.3, "disc": .125, "extra": 12.345, "tiers": [("S*", "a*", "ab", "end"), ("sb", "a*", None, None), ("sc", "nope", None, None), ("sd", "A*", "c", None), (None, "a*", None, "zz")], "decor": [("x", 1.5, 2.333, 3.3), ("y", None, 5, 5), ("z", -1, 5, 5), (None, 2, -5, None), ("w", 2, "x", 7)] + [N4] * 4 + [("v", 1, 1, 1)]}
    return d


def edges2():
    d = edges()
    d["q"].update(tiers=[("last", "f", None, None)] + [N4] * 4, decor=[N4] * 10, need=None, disc=0, who=None, date=(2028, 3, 1))
    return d


T1 = [("8 inch round", "Vanilla cake", None, None)] + [N4] * 4
SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "edge cases, small quote": edges2, "all paid": upd(orders=PAID), "all paid, nothing this week": upd(orders=PAID, today=(2027, 6, 1)), "over the weekly limit": upd(orders=PAID, today=(2027, 6, 22), cap=1), "no limit": upd(cap=None), "quote in a full week": upd(q={"date": (2027, 6, 24)}), "cake too small": upd(q={"need": 100}), "big discount": upd(q={"disc": .5}), "free cake": upd(q={"disc": 1}),
             "one plain tier": upd(q={"tiers": T1, "decor": [N4] * 10, "who": None, "date": None, "miles": None, "need": None}), "no deposit": upd(dep=0), "full deposit, rush fee": upd(dep=1, q={"extra": 40}), "exact prices": upd(end=None), "0.99 prices": upd(end=.99), "fees and profit too high": upd(mar=.95), "other year": upd(year=2026), "no dates typed": upd(year=None, today=None), "no recipes yet": upd(rec=[(None,) * 3] * 300)}
