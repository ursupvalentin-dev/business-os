W_ = (("crew", 2), ("jobs", 11), ("time", 5), ("costs", 6), ("chg", 6), ("inv", 6))


def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "year", "ovh", "mar", "tax", "due", "watch"):
        d[k] = None
    for k, w in W_:
        d[k] = [(None,) * w] * len(d[k])
    d["es"] = {k: None for k in d["es"]}
    d["es"]["lines"] = [(None,) * 5] * G.NE
    return d


def upd(b=None, **k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        d["es"].update(b or {})
        return d
    return go


JOBS, INV, LN = G.DATA["jobs"], G.DATA["inv"], G.DATA["es"]["lines"]
NC_ = [(None,) * 6] * G.NH
PAID = [x[:5] + ((2027, 6, 12),) if x[4] else x for x in INV]
done = lambda name, v, jobs=JOBS: [j[:10] + (v,) if j[0] == name else j for j in jobs]
OK = done("Grant basement", .5)


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name="  A  B ", today=(2028, 3, 1), year=2028.7, ovh=.125, mar=2, tax=.0765, due=14.9, watch=None)
    d["crew"][:6] = [("A*", 20.555), ("ab", None), ("a*", 99), (None, 50), ("c~d?", -5), ("ef", "x")]
    d["crew"][14] = ("last", 33.33)
    d["jobs"][:18] = [("J*", None, " DONE ", None, (2028, 2, 29), 1000.555, 10, 20, None, None, 1), ("ja", None, None, None, None, 100, 50, None, None, None, None), ("j*", None, "Done", None, None, 5, 5, None, None, None, None), ("jb", "c", "Won", None, None, 500, 100, "x", -5, 20, .5), ("jc", None, "In progress", None, (2028, 3, 1), 1000, 100, None, None, None, .19), ("jd", None, "In progress", None, (2028, 2, 28), 1000, 500, None, None, None, .2), ("je", None, "In progress", None, "soon", 100, 400, None, None, None, 2), ("jf", None, "Maybe", None, None, 100, 400, None, None, None, None), ("jg", None, "Won", None, None, None, 400, None, None, None, None), ("jh", None, "Won", None, None, 400, None, None, None, None, None), ("ji", None, "Lost", None, None, 400, None, None, None, None, None), (None, "zz", "Won", None, None, 400, 5, None, None, None, None), ("jj", None, "Done", None, (2027, 12, 31), 400, 1, None, None, None, None), ("jk", None, "In progress", None, (2028, 5, 1), 1000, 100, None, None, None, -1), ("jl", None, "Done", None, (2028, 1, 1), None, 5, None, None, None, None), ("jm", None, "Won", None, (2028, 4, 1), 1000, 100, None, None, None, None), ("jn", None, "In progress", None, (2028, 4, 1), 1000, 100, None, None, None, .95), ("jo", None, "In progress", None, (2028, 4, 1), 1000, 100, None, None, None, .1)]
    d["jobs"][59] = ("zed", "Zoe", "Done", None, (2028, 12, 31), 900, 300, None, None, None, None)
    d["time"][:12] = [((2028, 1, 5), "a*", "J*", 3.333, None), ((2028, 2, 29), "last", " ZED ", 7.25, None), (None, "last", "jc", 2, None), ((2028, 2, 1), "nope", "jc", 2, None), ((2028, 2, 1), "last", "nope", 2, None), ((2028, 2, 1), "last", "jc", -2, None), ((2028, 2, 1), None, "jc", 2, None), ((2028, 2, 1), "c~d?", "jc", 2, None), ((2028, 2, 1), None, None, 4, None), ((2028, 2, 1), None, None, None, "x"), ((2027, 12, 31), "last", "jj", 20, None), ("x", "ef", "ji", 1, None)]
    d["time"][399] = ((2028, 12, 31), "last", "zed", 1, None)
    d["costs"][:14] = [((2028, 1, 5), "j*", " materials ", None, None, 10.005), ((2028, 1, 6), "jd", "Subs", None, None, 300), ((2028, 1, 6), "je", "weird", None, None, 80), ((2028, 1, 6), "jk", None, None, None, 90), (None, "jk", None, None, None, 30), ((2028, 1, 6), "nope", None, None, None, 30), ((2028, 1, 6), "jk", None, None, None, None), ((2028, 1, 6), None, None, None, None, 5), ((2028, 1, 6), "jm", "Subs", None, None, 100), ((2028, 1, 6), "jn", "Subs", None, None, 95), ((2028, 1, 7), "jb", "Materials", None, None, -50), ((2028, 1, 7), "jc", "Materials", None, None, "x"), ((2028, 1, 7), "jo", "Permits", None, None, 100), ((2028, 1, 7), "jl", "Permits", None, None, 10)]
    d["costs"][399] = ((2028, 12, 1), "zed", "Other", None, None, 1.115)
    d["chg"][:9] = [((2028, 1, 1), "j*", "a", 100.5, 40.25, "x"), (None, "jb", "b", 50, None, False), (None, "jb", None, -50, 10, True), (None, "nope", "c", 5, 5, "x"), (None, "jb", "d", None, 5, "x"), (None, None, "e", None, None, "x"), (None, None, None, 5, 5, None), (None, "jc", None, 70, 90, None), (None, None, None, None, 7, "x")]
    d["chg"][99] = (None, "zed", "z", 9.995, 1, None)
    d["inv"][:12] = [((2028, 2, 15), "j*", "1", None, 100.55, None), ((2028, 2, 16), "jb", "1", None, 100, None), ((2028, 2, 17), "jb", "1", None, 100, None), ((2028, 2, 18), "jb", "1", None, 100, None), ((2028, 2, 10), "jb", "1", None, 100, "x"), (None, "jb", "1", None, 100, None), (None, "jb", "1", None, 100, (2028, 1, 31)), ((2028, 2, 1), "nope", "1", None, 100, None), ((2028, 2, 1), "jb", "1", None, -100, (2028, 2, 3)), ((2028, 2, 1), None, "1", None, 100, (2028, 2, 3)), ((2028, 2, 1), None, "1", None, None, (2028, 2, 3)), ((2027, 12, 31), "zed", "1", None, 77, (2028, 1, 1))]
    d["inv"][199] = ((2028, 12, 31), "zed", "9", None, 88, None)
    d["es"].update(job="  Big  one ", who=None, ovh=0, mar=-1, days=2.9)
    d["es"]["lines"][:8] = [("a", " LABOR ", 3, "x", 9.995), (None, None, 1, None, 7), ("b", "Nope", 1, None, 7), ("c", "Subs", None, None, 7), ("d", "Subs", 2, None, -7), ("e", None, None, None, None), (None, "Labor", None, None, None), (None, None, -1, None, None)]
    d["es"]["lines"][24] = ("z", "Materials", 1.5, None, 3.33)
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "invoice late only": upd(jobs=OK), "changes waiting only": upd(jobs=OK, inv=PAID), "all on track": upd(jobs=OK, inv=PAID, chg=NC_), "running late": upd(jobs=OK, inv=PAID, today=(2027, 6, 26)), "budget nearly spent": upd(jobs=done("Hill porch", .5, OK), inv=PAID, watch=.5), "job losing money": upd(jobs=done("Grant basement", .3)), "no price on a job": upd(jobs=[j[:5] + (None,) + j[6:] if j[0] == "Cole siding" else j for j in JOBS]), "just started": upd(jobs=done("Grant basement", .1)), "no overhead": upd(ovh=None, mar=None, tax=None), "own overhead and profit": upd(b={"ovh": .2, "mar": .25, "days": None, "who": None}), "empty estimate": upd(b={"lines": [(None,) * 5] * G.NE}), "bad estimate row": upd(b={"lines": LN[:11] + [("Extra", "Labour", 1, None, 5)] + LN[12:]}), "all changes approved": upd(chg=[c[:5] + ("x",) if c[1] else c for c in G.DATA["chg"]]), "other year": upd(year=2026), "no dates typed": upd(year=None, today=None), "pay right away": upd(due=None)}
