def blank():
    d = copy.deepcopy(G.DATA)
    for k in ("name", "today", "unit", "mon", "days", "card", "goalw", "step", "msets", "pick", "year"):
        d[k] = None
    d.update(week=[None] * 7, works=[None] * 6, mus=[None] * 10, plan=[(None,) * 4] * 48, ex=[(None,) * 5] * 40, log=[(None,) * 6] * 500, car=[(None,) * 6] * 200, acts=[None] * 8, body=[(None,) * 8] * 60)
    return d


def upd(**k):
    def go():
        d = copy.deepcopy(G.DATA)
        d.update(k)
        return d
    return go


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" A ", today=(2028, 2, 29), unit="KG", mon="sunday", days=9, card=None, goalw=60, step=0, msets=2.5, pick=" squat* ", year=2027.9)
    d["week"][1] = " leg*day "
    d["works"] = ["Leg*day", None, "Leg?day", "Upper", " ", "x"]
    d["mus"] = ["Quads ", "Q*", None, "Back", "Core", "Chest", " ", "Biceps", "Arms", "Calves"]
    d["ex"] = [("Squat*", "quads", None, None, None), ("Squat", "Q*", 0, 5, 1.25), ("Pull-up", "Back", 4, 8, None), ("SQUAT ", "Core", 5, 5, 5), (None, "Back", 3, 3, None), ("Never", None, 3, 8, -5)] + [(None,) * 5] * 34
    d["plan"][:10] = [("Leg*day", "squat*", None, None), ("LEG*DAY", "squat", None, None), ("Leg*day", "Mystery", None, None), ("Leg*day", None, None, None), (None, "Squat", None, None)] + [("leg*day", "Pull-up", None, None)] * 5
    d["plan"][47] = ("Leg*day", "Never", None, None)
    L = [((2028, 2, 29), "Squat*", 100, 3, 10, None), ((2028, 2, 20), "SQUAT*", 102.5, 3, 10, "logged late"), ((2028, 2, 29), "Squat", None, 2, 6, None), ((2028, 2, 28), "squat", 60, 2.5, 1, None), ((2028, 2, 29), "squat", 61.25, 1, 5, None), ((2028, 2, 27), "Pull-up", 0, 3, 8, None), ((2028, 2, 28), "Pull-up", 5, 3, 8, None), ((2028, 2, 29), "Pull-up", None, 3, 20, None),
         ((2028, 2, 29), "Unknown", 10, 1, 1, None), (None, "Squat", 10, 1, 1, None), ((2028, 2, 29), "Squat", 10, None, 1, None), ((2028, 2, 29), "Squat", 10, 1, -1, None), ("bad", "Squat", 10, 1, 1, None), ((2028, 2, 29), None, 10, 1, 1, None), ((2028, 3, 4), "Squat", 70, 1, 5, "future"), ((2027, 12, 31), "Squat*", 80, 3, 5, None)]
    d["log"] = L + [(None,) * 6] * 483 + [((2027, 1, 1), "Pull-up", None, 3, 3, None)]
    C_ = [((2028, 2, 29), "run ", 30, 5, 3, None), ((2028, 2, 28), "Run", 29.99, 5, None, None), ((2028, 2, 26), "Run", 12, None, None, None), ((2028, 2, 26), "Walk", 60, 4.2, None, None), ((2028, 2, 25), None, 10, 1, None, None), ((2028, 2, 25), "Run", None, 1, None, None), ((2027, 5, 5), "Run", 10, 5, None, None), ((2028, 1, 1), "Run", 59.999, 1, None, None)]
    d["car"] = C_ + [(None,) * 6] * 192
    b = [(None,) * 8] * 60
    b[0] = ((2028, 2, 1), 80, None, 90, None, None, None, None)
    b[1] = ((2028, 1, 1), 82, .25, None, 100, None, None, None)
    b[2] = (None, 70, .1, 1, 1, 1, 1, 1)
    b[3] = ((2028, 2, 1), 79.5, "x", -4, None, 0, None, 50)
    d["body"] = b
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "rest day": upd(today=(2027, 6, 16)), "goal reached": upd(today=(2027, 6, 13), days=3), "not started": upd(today=(2027, 6, 14 + 7)), "new year": upd(today=(2028, 1, 1), year=2027, mon="Sunday"), "bodyweight pick": upd(pick="Push-up", unit="kg"),
             "gaining weight": upd(goalw=180, pick="Nope"), "streak off the chart": upd(days=1, log=[((2026, 11, 3 + i) if i < 28 else (2026, 12, i - 27) if i < 59 else (2027, 1 + (i - 59) // 28, 1 + (i - 59) % 28), "Squat", 100 + i, 3, 5, None) for i in range(0, 227, 3)] + [(None,) * 6] * 424)}
