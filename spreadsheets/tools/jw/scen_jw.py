def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "year", "pay", "mar", "end", "pack", "ws", "keep"):
        d[k] = None
    for k, w in (("ch", 3), ("mats", 7), ("items", 12), ("cust", 9), ("log", 4), ("sales", 9)):
        d[k] = [(None,) * w] * len(d[k])
    d["me"] = {"spot": [None] * 3, "metals": [(None,) * 3] * 8, "rows": [(None,) * 4] * 12}
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


SENT = [s[:8] + ("x",) if s[2] else s for s in G.DATA["sales"]]
BUY = [f[:5] + (30, 5) if f[0] else f for f in G.DATA["mats"]]
PAID = [(a, b, c, (s or 0) + (t or 0), s, t, p, q, (2027, 6, 1)) if b else (None,) * 9 for a, b, c, _, s, t, p, q, _x in G.DATA["cust"]]


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", today=(2028, 3, 1), year=2028.7, pay=17.77, mar=.333, end=0.5, pack=1.005, ws=1.4, keep=.333)
    d["ch"] = [(" Shop* ", .1, None), (None, .5, 5), ("shopx", "x", .3), ("Fair", -1, -1), (None,) * 3, ("Last", .2, 1)]
    d["mats"][:6] = [("Y~a?", "Bead", "each", 75, 19.99, 1.5, None), (None, None, None, 10, 20, 1, 5), ("yb", None, None, None, 20, 2, 5), ("yc", None, None, 100, -5, 1, 990), ("S1 ", None, None, 7, 33.33, None, 5), ("Y~a?", None, None, 1, 1, 1, 1)]
    d["mats"][59] = ("zz", None, None, 33, 10, 3, 5000)
    z = (None, None)
    q = lambda n, a, b=z, c=z, e=z, mi=10, ex=1, p=10: (n, *a, *b, *c, *e, mi, ex, p)
    d["items"][:11] = [q("A*", ("y~a?", 7.7), ("ZZ", 3.3), ("zz", 1), ("S1", .25), 25, .333, 95), q("Ab", ("yb", 20), (None, 50), mi=.33, ex=None, p=None), q(None, ("yc", 5)), q("C", ("nope", 5)), q("D", ("yc", 5), ("nope", 5)), q("E", ("yc", None)), q("F", ("YC", 50), ("s1", -5), mi=30, ex=-5, p=8), q("G", ("s1", 30), p=3), q("H", ("yc", 10), mi="x"), q("I", ("yc", 1), z, ("nope", 1)), q("J", ("yc", 1), z, z, ("nope", None))]
    d["items"][49] = q("End", ("zz", 12), ("zz", 2), mi=6, ex=.005, p=50)
    d["cust"][:12] = [("a", "a*", (2028, 1, 1), 5, None, None, None, None, None), ("a", "a*", (2028, 1, 2), 5, None, None, None, None, None), (None, "nope", None, 5, 1, None, None, None, (2028, 1, 1)), ("x", None, None, None, None, None, None, None, None), ("b", "End", (2028, 2, 1), 5, 3, 1, 33.335, .15, None), ("b", "End", None, 5, 3, 2, None, 2, (2028, 2, 29)), ("c", "End", None, 5, 3, 1, 20, 0, (2028, 1, 29)), ("c", "End", None, 5, 4, 3, 20, 0, None), ("d", "Ab", (2027, 1, 1), 5, None, 5, None, None, None), ("d", "C", "soon", 5, 1.5, None, None, None, None), (" ", "G", None, 2, 2, None, None, -1, (2027, 12, 31)), ("e", "G", (2027, 12, 1), 2, None, None, None, None, None)]
    d["cust"][59] = ("z", "End", (2028, 2, 28), 2, 1, None, None, None, None)
    d["log"][:8] = [((2028, 1, 1), "a*", 2, 56), ((2028, 2, 27), "AB", 1.5, .4), (None, "G", 1, 10), ((2028, 2, 29), "nope", 1, 4), ((2028, 2, 29), "F", -1, 3), ("soon", "end", 1, None), ((2028, 3, 1), "C", 5, 2), ((2027, 3, 1), "End", 3, 30)]
    d["log"][299] = ((2028, 2, 28), "End", 2, 9)
    d["sales"][:9] = [((2028, 1, 1), None, "A*", 2, None, None, None, "shop*", None), ((2028, 12, 31), 77, "ab", 1, 0, 5, 9, "Shopx", "x"), (None, "n", "G", 1, None, None, None, None, None), ((2028, 2, 2), "n", "nope", 1, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 0, 5, None, None, None, None), ((2028, 2, 2), "n", "G", 2, 9.995, None, None, "nope", False), ((2027, 2, 2), "n", "End", 2, None, None, None, "last", None), ("soon", "n", "C", 1, None, -5, None, "fair", None), ((2028, 4, 1), "n", "E", 1, "x", 5, None, "Fair", True)]
    d["sales"][299] = ((2028, 6, 1), "z", "End", 1.5, None, None, None, "Last", None)
    d["me"] = {"spot": [3333.33, -5, "x"], "metals": [(" 14k* ", .585, "GOLD "), ("b", 1.5, "gold"), ("c", .9, "silver"), ("d", .9, "Tin"), (None, .5, "gold"), ("e", None, "gold"), ("f", .95, "Platinum"), ("14k*", 1, "Gold")], "rows": [("a", "14K*", 2.345, None), ("b", "B", 1, -2), ("c", "c", 5, .1), ("d", "zz", 5, .1), (None, "b", -1, .1), ("e", "b", "x", .1)] + [(None,) * 4] * 5 + [("l", "b", 3.3, "x")]}
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "all caught up": upd(sales=SENT, mats=BUY, cust=PAID), "stores owe money": upd(sales=SENT), "low materials only": upd(sales=SENT, cust=PAID), "prices too low": upd(items=[p[:11] + (2,) if p[0] else p for p in G.DATA["items"]]), "exact prices": upd(end=None), "0.99 prices": upd(end=.99), "fees and profit too high": upd(mar=.9), "other year": upd(year=2026), "no dates typed": upd(year=None, today=None),
             "no hourly pay": upd(pay=None), "stores keep nothing": upd(keep=0, ws=0), "no pieces yet": upd(items=[(None,) * 12] * 50)}
