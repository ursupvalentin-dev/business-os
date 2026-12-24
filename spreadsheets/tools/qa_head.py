"""QA for the Habit Tracker: LibreOffice recalc vs an independent Python model.
usage: python3 -I qa_ht.py [scenario ...]"""
import copy, math, os, re, subprocess, sys
from datetime import date, datetime, timedelta
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/user/business-os/.claude/skills/sheetsmith/scripts")
import openpyxl  # noqa: E402
import build_xlsx  # noqa: E402
import gen_ht as G  # noqa: E402

ERR = re.compile(r"^(#(REF!|DIV/0!|VALUE!|NAME\?|N/A|NUM!|NULL!)|Err:\d+)")
EPOCH = date(1899, 12, 30)
TODAY = date.today()


def isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def N(v):
    return v if isnum(v) else 0


def xround(x, n=0):
    q = abs(x) * 10 ** n
    r = math.floor(q + 0.5 + 1e-9) / 10 ** n
    return r if x >= 0 else -r


def serial(d):
    return (d - EPOCH).days


def from_serial(s):
    return EPOCH + timedelta(days=int(s))


def lit(v):
    return serial(date(*v)) if isinstance(v, tuple) else v


def tx(v):
    return "" if v is None else (str(int(v)) if isnum(v) and float(v).is_integer() else str(v))


def same(a, b):
    """criteria "="&x against a cell: case-insensitive exact text match; '=' + '' matches empty cells."""
    sa, sb = tx(a), tx(b)
    return sa.lower() == sb.lower()


def bar10(p):
    n = int(xround(min(1, max(0, p)) * 10, 0))
    return "█" * n + "░" * (10 - n)


def days_in(y, m):
    return (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)).day


from decimal import Decimal as _D, ROUND_HALF_UP as _HU


def r2(x):
    return float(_D(f"{x:.15g}").quantize(_D("0.01"), rounding=_HU))


def u2(x):
    from decimal import ROUND_UP
    return float(_D(f"{x:.15g}").quantize(_D("0.01"), rounding=ROUND_UP))


def blankish(v):
    return tx(v).strip() == ""


def tkey(v):
    return " ".join(tx(v).split()).lower()


def trim(v):
    return " ".join(tx(v).split())


def pct0(x):
    return f"{int(xround(x * 100, 0))}%"


def money0(x):
    v = int(xround(x, 0))
    return ("-" if v < 0 else "") + f"${abs(v):,}"


def money2(x):
    return ("-" if x < 0 else "") + f"${abs(x):,.2f}"


def pctin(v):
    x = N(v)
    return max(0, x / 100 if x >= 1 else x)


def ymd(s):
    return from_serial(int(s))


def edate(s, n):
    d = ymd(s)
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    return serial(date(y, m, min(d.day, days_in(y, m))))


def fmt_d(s):
    d = ymd(s)
    return f"{d:%b} {d.day}, {d.year}"


def nper(r, p, L):
    if r == 0:
        return L / p
    return -math.log(1 - L * r / p) / math.log(1 + r)


def ceil_(x):
    return math.ceil(x - 1e-9)


def numtxt(v):
    try:
        return float(trim(v))
    except ValueError:
        return None


def vdate(v):
    x = lit(v)
    return int(x) if (isnum(x) and x >= 1) else ""




