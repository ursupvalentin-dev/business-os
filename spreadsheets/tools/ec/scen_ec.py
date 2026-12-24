def blank():
    d = copy.deepcopy(G.DATA)
    d.update(name=None, today=None, beg=None, first=None, step=None, freq=None, per=None, env={}, spare=None, goals=[(None, None)] * 8, rew=[None] * 6, cash=[None] * 8)
    return d


def edges():
    d = copy.deepcopy(G.DATA)
    v = d["env"]
    free = [n for n in range(1, 101) if n not in v]
    v[free[0]] = ("x", None, None, "bank ", "no date")
    v[free[1]] = (None, (2027, 6, 20), 0, None, "date only, future")
    v[free[2]] = ("✓", "soon", "x", "Jar", None)
    v[free[3]] = (False, None, 20, "Bank", "not ticked")
    v[free[4]] = ("✓", (2026, 12, 25), -5, "Cash", "before start")
    v[free[5]] = (1, (2027, 6, 14), 12.75, None, None)
    d.update(first=.5, step=.5, freq=" once a week ", per=2.6, spare=33.75, name="  R  J ", cash=[1, None, "x", -3, 2, 0, 9, .3])
    d["goals"] = [("a", 100.5), (None, 50), ("c", "x"), ("  d  e ", 2000), ("f", -4), ("g", 424.5), (None, None), (None, None)]
    return d


def full():
    d = copy.deepcopy(G.DATA)
    d.update(env={n: ("✓", (2027, 1 + (n - 1) // 10, 1 + n % 28), None, "Cash", None) for n in range(1, 101)}, today=(2027, 11, 3), cash=[50, 0, 0, 5, 0, 0, 0, 0])
    d["goals"][5] = ("Extra", 50)
    return d


def before():
    d = copy.deepcopy(G.DATA)
    d.update(today=(2026, 12, 22), freq="Every day", spare=.4)
    return d


def flat():
    d = blank()
    d.update(first=20, step=0, freq="Every 2 weeks", per=1, today=(2028, 2, 29), beg=(2027, 1, 31), spare=1000, env={n: ("✓", (2027, 2 + n % 11, 28), None, None, None) for n in (1, 5, 99)})
    return d


def day_one():
    d = copy.deepcopy(G.DATA)
    d.update(today=(2027, 1, 1), freq="Every day", spare=5000, env={7: ("✓", (2027, 1, 1), None, None, None)}, cash=[0, 0, 0, 0, 1, 1, 0, 0], step="x")
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "all 100 done": full, "before start": before, "flat amounts": flat, "day one": day_one}

if __name__ == "__main__":
    names = sys.argv[1:] or list(SCENARIOS)
    res = [run(n, SCENARIOS[n](), os.path.join(HERE, "qa", re.sub(r"\W+", "_", n))) for n in names]
    print("ALL PASS" if all(res) else "SOME FAILED", flush=True)
