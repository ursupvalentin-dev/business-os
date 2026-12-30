def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "year", "fee", "mile", "pack", "goal", "want", "soon"):
        d[k] = None
    for k, w in (("prod", 7), ("fairs", 9), ("sales", 5), ("pack_", 4), ("box", 4)):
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


FULL = [p[:4] + (900,) + p[5:] if p[0] else p for p in G.DATA["prod"]]
APPL = [f[:3] + ("Applied",) + f[4:] if f[3] == "To apply" else f for f in G.DATA["fairs"]]


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", today=(2028, 3, 1), year=2028.7, fee=.0299, mile=.655, pack=.333, goal=777.7, want=12.5, soon=9.9)
    d["prod"][:9] = [("P*", "x", 1.005, 9.995, 20, 1.5, 3), ("pa", None, None, None, 5, None, None), (None, None, 5, 5, 5, 5, 5), ("pc", None, 20, 10, 5, None, 1), ("p*", None, 1, 1, 1, 1, 1), ("pd", None, -4, 8, None, 3, -2), ("pe", None, 2, "x", 9, None, None), ("pf", None, 1, 5, 2, None, None), ("pg", None, 1, 5, 2, -7, 2)]
    d["prod"][59] = ("last", None, 2, 11, 40, None, 50)
    d["fairs"][:20] = [((2028, 1, 5), "F~1?", "x", " DONE ", 5, 50, 5, 9, None), ((2028, 2, 29), "fb", None, None, 6, 40, None, None, None), ((2028, 3, 1), "fc", None, "Booked", 6, 40, None, None, None), ((2028, 3, 2), "fd", None, "booked", 6, -40, 5, "x", None), (None, "fe", None, "Done", 3, 10, None, None, None), ("soon", "ff", None, "Booked", 3, 10, None, None, None), ((2028, 2, 1), "fg", None, "Done", None, 3, None, None, None), ((2028, 2, 2), "fh", None, "Done", 4, 3000, None, None, None), ((2028, 2, 3), "fi", None, "Done", 4, 3, None, None, None), ((2028, 5, 1), "fj", None, "To apply", 4, 3, None, None, (2028, 3, 1)), ((2028, 5, 1), "fk", None, "To apply", 4, 3, None, None, (2028, 2, 29)), (None, "fl", None, "To apply", 4, 3, None, None, (2028, 3, 10)), ((2028, 5, 1), "fm", None, "To apply", 4, 3, None, None, (2028, 3, 11)), ((2028, 5, 1), "fn", None, "To apply", 4, 3, None, None, None), ((2028, 5, 1), "fo", None, "Perhaps", 4, 3, None, None, None), ((2028, 5, 1), None, None, "Done", 4, 3, None, None, None), ((2028, 4, 1), "fp", None, "Not going", 4, 99, None, None, None), ((2027, 12, 31), "fq", None, "Done", 40, 9, None, None, None), ((2028, 12, 31), "fr", None, "Applied", 4, 9, None, None, None), ((2028, 1, 9), "f~1?", None, "Done", 4, 9, None, None, None)]
    d["fairs"][59] = ((2028, 1, 31), "zed", None, "Done", 7, 9, None, None, None)
    d["sales"][:20] = [("f~1?", "P*", 3, None, None), ("F~1?", "last", 2, 7.777, " card "), ("fd", "pc", 2, None, "Check"), ("fe", "pd", 4, None, "Card"), ("fg", "pd", 4, None, "app"), ("fh", "pf", 1, 0, "Cash"), ("fi", "pa", 2, None, "Cash"), ("fi", "pa", 2, 6, "Cash"), ("fj", "pf", 2, 6, "Cash"), ("fp", "pf", 2, 6, "Cash"), ("nope", "pf", 2, 6, "Cash"), ("fi", "nope", 2, 6, "Cash"), ("fi", "pf", None, 6, "Cash"), ("fi", "pf", -2, 6, "Cash"), (None, "pf", 2, 6, "Cash"), ("fi", None, 2, 6, "Cash"), (None, None, 5, 5, "Card"), ("fq", "last", 5, "x", "Card"), ("zed", "last", 2.5, -5, "Card"), ("fi", "pe", 3, None, None)]
    d["sales"][399] = ("zed", "last", 9, None, "App")
    d["pack_"][:6] = [("booth", "a", 1, "x"), ("Other", "b", 1, False), (None, "c", 1, True), ("Money", None, 1, "x"), ("Weather", " ", 1, "x"), ("Comfort", "d", -1, None)]
    d["pack_"][59] = ("Food", "z", None, "y")
    d["box"][:7] = [("F~1?", 50.5, 3, 77), ("fi", None, None, None), ("nope", 5, 5, 5), ("zed", -5, -5, 1.005), ("ZED", 5, 5, "x"), (None, 5, 5, 5), ("fh", 5, 99, -94)]
    d["b"] = {"fair": " ZED", "goal": 44.4, "x": -.5}
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "stock is full": upd(prod=FULL), "nothing to do": upd(prod=FULL, fairs=APPL), "no sales yet": upd(sales=[(None,) * 5] * 400), "fair too expensive": upd(b={"goal": 150}), "use the average": upd(b={"goal": None, "x": None}), "no fair picked": upd(b={"fair": None}), "fair not on the list": upd(b={"fair": "Moon Fair"}), "costs above prices": upd(prod=[p[:3] + (.5,) + p[4:] if p[0] else p for p in G.DATA["prod"]]),
             "everything packed": upd(pack_=[p[:3] + ("x",) if p[1] else p for p in G.DATA["pack_"]]), "after the next fair": upd(today=(2027, 6, 20)), "fair day": upd(today=(2027, 6, 19)), "day before": upd(today=(2027, 6, 18)), "high standard": upd(want=60), "no goal": upd(goal=None), "other year": upd(year=2026), "no dates typed": upd(year=None, today=None)}
