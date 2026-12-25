"""Checks a mock Google build for things Google rejects or shows badly. usage: mock_check.py mock.json spec.json"""
import json, re, sys
m, s = (json.load(open(p)) for p in sys.argv[1:3])
bad = []
size, names = {}, {t["name"] for t in s["tabs"]}
for i, sh in enumerate(m["create"]["sheets"]):
    p = sh["properties"]
    g = p.get("gridProperties", {})
    size[p.get("sheetId", i)] = (g.get("rowCount", 1000), g.get("columnCount", 26))


def num(c):
    n = 0
    for x in c:
        n = n * 26 + ord(x) - 64
    return n


def walk(o, kind):
    if isinstance(o, dict):
        if "sheetId" in o and "endRowIndex" in o:
            r, c = size.get(o["sheetId"], (0, 0))
            if o["endRowIndex"] > r or o.get("endColumnIndex", 0) > c or o.get("startRowIndex", 0) >= o["endRowIndex"]:
                bad.append((kind, "range outside the grid", o))
        for v in o.values():
            walk(v, kind)
    elif isinstance(o, list):
        for v in o:
            walk(v, kind)


for r in m["requests"]:
    k = next(iter(r))
    walk(r, k)
    if k == "addConditionalFormatRule":
        t = json.dumps(r)
        for f in re.findall(r'"userEnteredValue": "(=.*?)(?<!\\)"', t):
            if "!" in f:
                bad.append(("cross-sheet conditional format", f))
NO = re.compile(r"\b(MAXIFS|MINIFS|UNIQUE|FILTER|XLOOKUP|LET|TEXTJOIN|SORT|QUERY|ARRAYFORMULA|LAMBDA|IFS|SWITCH)\(")
grid = {p["properties"]["title"]: size[p["properties"].get("sheetId", i)] for i, p in enumerate(m["create"]["sheets"])}
for t in s["tabs"]:
    seen = {}
    for f in t["formulas"]:
        x = f["formula"]
        if f["cell"] in seen:
            bad.append((t["name"], f["cell"], "written twice"))
        seen[f["cell"]] = 1
        if not (isinstance(x, str) and x.startswith("=")):
            continue
        if NO.search(x) or len(x) > 8000:
            bad.append((t["name"], f["cell"], "function to avoid or too long"))
        y = re.sub(r'"[^"]*"', '""', x)
        if y.count("(") != y.count(")"):
            bad.append((t["name"], f["cell"], "brackets"))
        for q, c1, r1, c2, r2 in re.findall(r"(?:'([^']+)'!)?\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?", y):
            if q and q not in names:
                bad.append((t["name"], f["cell"], "no such tab " + q))
                continue
            R, C = grid[q or t["name"]]
            if max(int(r1), int(r2 or 0)) > R or max(num(c1), num(c2)) > C:
                bad.append((t["name"], f["cell"], f"points outside the grid: {q} {c1}{r1}"))
for r in m["requests"]:                 # Google rejects the whole build if a dropdown source isn't exactly ='Tab'!$A$1:$A$9
    c = r.get("setDataValidation", {}).get("rule", {}).get("condition", {})
    if c.get("type") == "ONE_OF_RANGE":
        v = c["values"][0]["userEnteredValue"]
        z = re.fullmatch(r"='?([^'!=]+)'?!\$?[A-Z]+\$?\d+:\$?[A-Z]+\$?\d+", v)
        if not z or z.group(1) not in names:
            bad.append(("dropdown", v, "bad source range"))
print("requests", len(m["requests"]), "value ranges", len(m["values"]), "problems", len(bad))
for b in bad[:15]:
    print("   ", b)
