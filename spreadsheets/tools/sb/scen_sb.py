def blank():
    d = copy.deepcopy(G.DATA)
    d.update(name=None, today=None, own=None, goal=None, join=[None] * 7, start=[None] * 7, first=[None] * 7, adds=[None] * 7, order=[None] * 7, what=[None] * 7, rew=[None] * 5, tick=[set() for _ in range(7)], bingo=[(None, None)] * 25, notes={})
    return d


def edges():
    d = copy.deepcopy(G.DATA)
    d.update(name=" J  R ", own=" New  car ", goal=1234.56, join=["Yes", " NO ", "x", None, "Yes", "yes", "Yes"], start=[(2027, 3, 3), None, None, "soon", (2027, 7, 1), None, None], first=[2.5, 3, -1, .05, "x", None, None], adds=[.75, 3, 0, None, -2, None, None],
             order=["BIG to small", None, None, "big to small", "Big to small", None, None])
    d["tick"] = [{1, 3, 30, 52}, {2}, set(range(1, 101)) - {55}, {365, 2}, {30}, {1, 2, 3, 4, 5, 6, 11, 16, 21, 9}, {40}]
    d["bingo"][0], d["bingo"][1], d["bingo"][8] = (None, 7.25), ("Text only", None), (None, None)
    d["bingo"][2] = ("Bad", -5)
    return d


def done():
    d = copy.deepcopy(G.DATA)
    d["tick"] = [set(range(1, c[2] + 1)) for c in G.CH]
    d.update(today=(2028, 1, 10))
    return d


def none():
    d = copy.deepcopy(G.DATA)
    d["join"] = ["No"] * 7
    return d


def before():
    d = copy.deepcopy(G.DATA)
    d.update(today=(2026, 12, 24), tick=[{1, 2}] + [set() for _ in range(6)], goal=30)
    return d


def reverse():
    d = copy.deepcopy(G.DATA)
    d.update(order=["Big to small", "Big to small", None] + ["Big to small"] * 4, today=(2027, 12, 31), goal=1005)
    return d


SCENARIOS = {"sample as shipped": lambda: copy.deepcopy(G.DATA), "blank template": blank, "edge cases": edges, "all complete": done, "none joined": none, "before start": before, "big to small": reverse}
