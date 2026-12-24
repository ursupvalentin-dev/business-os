"""Shared building blocks for the spreadsheet generators. Each gen_X.py calls configure() with its palette, then builds a sheetsmith spec."""
import re

INK, DARK, MAIN, SUBC, BORDER, CALC = "222222", (), "222222", "EEEEEE", "DDDDDD", "FAFAFA"
WARN, GOOD, WHITE = "F6CACA", "D7EFDD", "FFFFFF"
DATE_FMT, MONEY = "mmm d, yyyy", "$#,##0.00"


def configure(**k):
    """INK text, DARK fills that take white text, MAIN title bar, SUBC default section bar, BORDER, CALC formula-cell tint."""
    globals().update(k)


def col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def colnum(s):
    n = 0
    for c in s:
        n = n * 26 + ord(c) - 64
    return n


def on(fill):
    return WHITE if fill in DARK else INK


def first(r):
    return r.split(":")[0]


def cell(a, v, fmt=None):
    d = {"cell": a, "formula": v}
    if fmt:
        d["number_format"] = fmt
    return d


def put(f, r, cols, vals):
    for c, v in zip(cols, vals):
        if v is not None:
            f.append(cell(f"{c}{r}", date_of(v)))


def date_of(v):
    return f"=DATE({v[0]},{v[1]},{v[2]})" if isinstance(v, tuple) else v


def bold(r, size=11, color=None, align=None):
    d = {"range": r, "bold": True, "size": size, "color": color or INK}
    if align:
        d["align"] = align
    return d


def note(r, size=10):
    return {"range": r, "italic": True, "size": size, "color": INK}


def head(r, size=9, color=WHITE):
    return {"range": r, "wrap": True, "bold": True, "size": size, "color": color, "align": "center"}


def title(r, label):
    return {"range": r, "label": label, "size": 16, "color": MAIN, "font_color": on(MAIN)}


def sub(r, label, align="left", color=None):
    c = color or SUBC
    return {"range": r, "label": label, "color": c, "font_color": on(c), "align": align}


def cf(r, formula, fill):
    return {"range": r, "type": "formula", "formula": [formula], "fill": fill}


def bad_input(r):
    c = first(r)
    return cf(r, f'OR(AND({c}<>"",NOT(ISNUMBER({c}))),N({c})<0)', WARN)


def bad_date(r):
    c = first(r)
    return cf(r, f'AND({c}<>"",OR(NOT(ISNUMBER({c})),N({c})<1))', WARN)


def eq(r, text, fill):
    m = re.match(r"([A-Z]+)(\d+)", r)
    return cf(r, f'${m[1]}{m[2]}="{text}"', fill)


def kpi(anchor, label, value, fmt, fill, size=16, w=2):
    d = {"anchor": anchor, "span": [3, w], "label": label, "value": value, "fill": fill, "font_color": on(fill), "value_size": size}
    if fmt:
        d["number_format"] = fmt
    return d


def card_border(k):
    m = re.match(r"([A-Z]+)(\d+)", k["anchor"])
    h, w = k["span"]
    return {"range": f"{k['anchor']}:{col(colnum(m[1]) + w - 1)}{int(m[2]) + h - 1}", "color": WHITE, "style": "medium"}


def bar10(p):
    return f'REPT("█",ROUND(MIN(1,MAX(0,{p}))*10,0))&REPT("░",10-ROUND(MIN(1,MAX(0,{p}))*10,0))'


def esc(x):
    """a lower-case key made safe for MATCH / COUNTIF wildcards"""
    return f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE({x},"~","~~"),"*","~*"),"?","~?")'


def key(x):
    return f'LOWER(TRIM({x}&""))'


def okd(x):
    return f"AND(ISNUMBER({x}),N({x})>=1)"


def pct_in(x):
    return f"MAX(0,IF(N({x})>=1,N({x})/100,N({x})))"


def start_tab(name, title_text, intro, steps, tips, colors, thanks, main, tip_color, tip_fill, tab_color):
    a = 6 + len(steps) + 1
    b = a + len(tips) + 2
    z = b + len(colors) + 2
    f = [cell("B3", intro)] + [cell(f"B{6 + i}", s) for i, s in enumerate(steps)]
    for i, (h, t) in enumerate(tips):
        f += [cell(f"B{a + 1 + i}", h), cell(f"C{a + 1 + i}", t)]
    f += [cell(f"C{b + 1 + i}", t) for i, (_, t) in enumerate(colors)] + [cell(f"B{z}", thanks)]
    t = title("B2:C2", title_text)
    t.update(size=18, color=main, font_color=on(main))
    return {"name": name, "columns": [], "hide_gridlines": True, "tab_color": tab_color, "grid_rows": z + 4, "column_widths": {"A": 2.5, "B": 22, "C": 100, "D": 2.5},
            "section_bars": [t, sub("B5:C5", "HOW TO USE IT"), sub(f"B{a}:C{a}", "GOOD TO KNOW", "left", tip_color), sub(f"B{b}:C{b}", "COLOR GUIDE")], "formulas": f,
            "fills": [{"range": f"B{a + 1}:C{a + len(tips)}", "color": tip_fill}] + [{"range": f"B{b + 1 + i}", "color": c} for i, (c, _) in enumerate(colors)],
            "borders": [{"range": f"B{b + 1 + i}", "color": BORDER} for i in range(len(colors))],
            "text_styles": [note("B3", 11), bold(f"B{a + 1}:B{a + len(tips)}", 11), {"range": f"B{z}", "italic": True, "bold": True, "size": 11, "color": INK}]}
