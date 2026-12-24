def blank():
    d = copy.deepcopy(G.DATA)
    d.update(name=None, today=None, start=None, low=None, bills=[None] * 6, env=[(None,) * 4] * 20, pay=[(None,) * 4] * 26, over={}, slip=None, log=[], month=None, fund=[(None,) * 3] * 9)
    return d


def edges():
    d = copy.deepcopy(G.DATA)
    v = d["env"]
    v[1] = ("  Gas*  (car?) ", "x", 60.755, -5)
    v[3] = ("groceries", None, 99, 50)
    v[5] = ("House~hold", None, "x", "y")
    v[7] = (None, "Spending", 25, 40)
    v[16] = ("New", "Savings", 0, 12.5)
    v[17] = (2027, None, None, None)
    d["pay"][3] = (None, 1850, 100, "✓")
    d["pay"][8] = ((2027, 4, 30), None, 100, "✓")
    d["pay"][9] = ((2027, 5, 14), 900, None, "x")
    d["pay"][10] = ("soon", 5, 5, "✓")
    d["pay"][11] = ((2027, 6, 11), 500, 100, False)
    d["pay"][12] = ((2027, 6, 11), 1850, -20, None)
    d["over"].update({(0, 0): 0, (2, 0): -8, (4, 1): "x", (1, 2): 33.335, (0, 11): 12.75})
    d["log"] += [((2027, 6, 20), "gas* (CAR?)", 7, 3.337, None), (None, "Pets", "a", 5, None), ((2027, 6, 1), None, "a", 5, None), ((2027, 6, 1), "Nope", "a", 5, None), ((2027, 6, 1), "Pets", "a", -5, None), ((2027, 6, 1), "Pets", "a", 5, "Zzz"),
                 ((2027, 6, 1), "Pets", "a", 5, " pets"), ((2027, 6, 2), "Eating out", None, 5.5, "house~HOLD"), (None, None, "only a note", None, None), ((2027, 6, 3), 2027, None, 1, None), ((2026, 12, 30), "Kids", "early", 2, None)]
    d["fund"] = [("vacation", 100, (2027, 7, 1)), ("Kids", 5000, (2027, 6, 11)), ("Nope", 5, None), ("Pets", "x", None), ("Car repairs", 5000, (2027, 12, 31)), ("gas* (car?)", 50, None), ("New", 13, (2028, 1, 1)), (None, 4, None), ("Medical", 999.99, (2027, 9, 3))]
    d.update(name="  M  J ", low=40, bills=["Yes", " NO ", None, "no", "x", "No"], slip=2.9, month=(2027, 2, 14), start=(2026, 12, 9))
    return d


def ready():
    d = copy.deepcopy(G.DATA)
    d.update(today=(2027, 6, 25), bills=["No"] * 6, slip=99)
    d["log"] = []
    d["env"][2] = ("Eating out", "Spending", 60.5, None)
    return d


def short():
    d = copy.deepcopy(G.DATA)
    d["env"][0] = ("Groceries", "Spending", 300, 15)
    d["log"] = d["log"][:5]
    return d


def over():
    d = copy.deepcopy(G.DATA)
    d["log"].append(((2027, 6, 15), "Fun money", "Concert", 80, None))
    return d


def all_done():
    d = copy.deepcopy(G.DATA)
    d["pay"] = [(a, b, c, "✓") for a, b, c, _ in d["pay"]]
    d.update(today=(2028, 1, 5))
    return d


def day_one():
    d = blank()
    d.update(today=(2027, 1, 1), env=[("Food", None, 100, None)] + [(None,) * 4] * 19, pay=[((2027, 1, 8), 500, 300, None)] + [(None,) * 4] * 25, fund=[("Food", 100, (2027, 1, 8))] + [(None,) * 3] * 8)
    return d


def full():
    d = copy.deepcopy(G.DATA)
    d["env"] = [(f"Env {i}", "Spending", 10 + i, 1000) for i in range(20)]
    d["log"] = [((2027, 1 + i % 6, 1 + i % 28), f"env {i % 20}", f"n{i}", 1 + i % 13 + .25, f"Env {(i + 3) % 20}" if i % 11 == 0 else None) for i in range(300)]
    d["fund"] = [(f"Env {i}", 1500 + i, (2027, 8 + i % 5, 9)) for i in range(9)]
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "stuffing day, no bills": ready, "paycheck short": short, "overspent": over, "all stuffed": all_done, "day one": day_one, "every row full": full}
