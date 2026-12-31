W_ = (("rates", 4), ("places", 4), ("trips", 9), ("cars", 5), ("costs", 6), ("who", 2), ("paid", 4))


def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "year", "tax", "quiet", "soon"):
        d[k] = None
    for k, w in W_:
        if k != "rates": d[k] = [(None,) * w] * len(d[k])
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


CARS, TRIPS, PAID = G.DATA["cars"], G.DATA["trips"], G.DATA["paid"]
OK = [CARS[0][:4] + (51000,)] + CARS[1:]
ALL = PAID[:4] + [((2027, 6, 13), "kinetic labs", 103.52, None), ((2027, 6, 13), "Maple & Co", 144.4, None)] + PAID[6:]
TWO = [((2025 + (i % 3 + 1) // 2, 5 + i % 4, 28 + i % 3),) + t[1:] if t[0] else t for i, t in enumerate(TRIPS)]


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", today=(2028, 3, 1), year=2028.7, tax=.2222, quiet=1.9, soon=99.5)
    d["rates"][:8] = [((2028, 2, 1), .8, .3, .2), ((2028, 1, 10), .7, None, -.1), ("x", 9, 9, 9), ((2028, 2, 1), .1, .1, .1), (None, 5, 5, 5), ((2028, 2, 29), .905, .333, .14), ((2030, 1, 1), 2, 2, 2), ((2028, 2, 20), "x", .3, .2)]
    d["places"][:8] = [("P*", 3.25, "business", "Go"), ("pa", None, "Medical", None), ("p*", 99, "Charity", None), ("pb", 5, None, None), ("pc", 5, "Nope", None), ("pd", -5, "Charity", None), ("pe", 6.6, " PERSONAL ", None), ("pf", 7, "Business", " ")]
    d["places"][39] = ("last", 1.05, "Business", "z")
    d["cars"] = [("C1", 100, 90, 10, 50), ("c~2?", 100, 200.55, 50, 150.55), ("C1", 0, 50, 50, 0), ("c3", None, 100, 5, 5), ("c4", 10, 5000, 1000, 4100)]
    d["who"][:5] = [("W*", 0), ("w1", None), ("w2", -5), (None, 7), ("w3", .555)]
    d["who"][14] = ("w9", "x")
    t = lambda *a: a + (None,) * (9 - len(a))
    d["trips"][:34] = [t((2028, 1, 9), None, "P*"), t((2028, 1, 10), None, "p*", None, None, None, "x", 1.005), t((2028, 1, 31), "c~2?", "PA", None, None, 3, None, 4), t((2028, 2, 1), "c~2?", "pb", "Medical"), t((2028, 2, 1), "c~2?", "pb"), t((2028, 2, 1), "c~2?", "pc"), t((2028, 2, 1), "c~2?", "pd"), t((2028, 2, 1), "c~2?", "pe", None, None, None, True, 5), t((2028, 2, 19), "c~2?", "pf"), t((2028, 2, 20), "c~2?", "pf", None, "why"), t((2028, 2, 29), "c4", "new", "Charity", None, 12.345, False, -4), t((2028, 2, 29), "zz", "last"), t(None, "c4", "last"), t("soon", "c4", "last"), t((2028, 2, 29), "c4", None, "Business", "q", 10), t((2028, 2, 29), "c4", "last", "What"), t((2028, 2, 29), "c4", "new", None, None, 4), t((2028, 2, 29), "c4", "new", "Business", "q"),
                        ((2028, 2, 2), "c4", "last", None, None, None, "x", 5, "w*"), ((2028, 2, 2), "c4", "last", None, None, None, "x", 5, "w1"), ((2028, 2, 2), "c4", "last", None, None, None, None, 5, "w2"), ((2028, 2, 2), "c4", "pe", None, None, None, None, 5, "w3"), ((2028, 2, 2), "c4", "pe", None, None, None, None, 5, "w1"), ((2028, 2, 2), "c4", "last", None, None, 40, None, 5, "who"), ((2027, 12, 31), "c4", "last", None, None, 40, None, 5, "w9"), ((2028, 12, 31), "c4", "last", None, None, 40, None, 5, " W9 "), t(None, "c4"), t(None, None, "pa"), t((2028, 5, 5)), t((2027, 5, 5), "c4", "last"), t((2028, 7, 4), "c3", "last"), t((2028, 2, 5), "c4", "pd", None, None, 2), t((2028, 2, 5), "c4", "pd", None, None, "x"), t((2028, 2, 5), "c4", "new", "Medical", None, 200, "x")]
    d["trips"][599] = t((2028, 11, 30), "c4", "last", None, None, 1500, "x")
    d["costs"][:10] = [((2028, 1, 1), None, "Gas", None, 10, 33.335), ((2028, 1, 1), "zz", "Gas", None, 10, 30), (None, "c4", None, None, 10, 30), ((2028, 1, 1), "c4", None, None, None, None), ((2028, 1, 1), "c4", "Gas", None, -2, 50), ((2028, 3, 1), "c4", "Gas", None, 7.123, -5), ((2027, 3, 1), "c4", "Gas", None, 7, 5), ((2028, 2, 1), "c~2?", "x", None, "x", 99.99), (None, None, "Gas", None, None, None), ((2028, 12, 1), "c4", "Lease", None, None, 5000)]
    d["paid"][:7] = [((2028, 1, 1), "w*", 99, None), (None, "w1", 1.1, None), ((2028, 1, 1), "nope", 5, None), ((2028, 1, 1), "w3", None, None), ((2028, 1, 1), None, 5, None), ((2028, 1, 1), "w9", 10, None), ((2028, 1, 1), "w2", 5, None)]
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "owed only": upd(cars=OK), "all up to date": upd(cars=OK, paid=ALL), "quiet week": upd(cars=OK, today=(2027, 6, 18)), "one day off": upd(cars=OK, quiet=1, today=(2027, 6, 12)), "service late": upd(cars=[CARS[0][:2] + (52200,) + CARS[0][3:]] + CARS[1:]), "service due now": upd(cars=[CARS[0][:2] + (52100,) + CARS[0][3:]] + CARS[1:]), "too many miles": upd(cars=[CARS[0][:2] + (48900,) + CARS[0][3:]] + CARS[1:]), "no odometer": upd(cars=[(c[0], None, None, None, None) for c in CARS]),
             "trips across 2025 and 2026": upd(trips=TWO, year=2026), "no rates": upd(rates=[(None,) * 4] * G.NR), "no places": upd(places=[(None,) * 4] * G.NP), "no costs": upd(costs=[(None,) * 6] * G.NK), "other year": upd(year=2026), "no dates typed": upd(year=None, today=None), "nobody pays back": upd(trips=[t[:8] + (None,) for t in TRIPS]), "no tax rate": upd(tax=None)}
