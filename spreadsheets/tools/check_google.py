"""Compares a Google Sheets export with a local recalculation of the same spec. usage: python3 -I check_google.py spec.json export.xlsx workdir"""
import json, os, subprocess, sys
from datetime import datetime
import openpyxl
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.claude/skills/sheetsmith/scripts"))
import build_xlsx  # noqa: E402
spec, gx, W = json.load(open(sys.argv[1])), sys.argv[2], os.path.abspath(sys.argv[3])
os.makedirs(W, exist_ok=True)
build_xlsx.build(spec, W + "/s.xlsx")
subprocess.run(["soffice", "-env:UserInstallation=file://" + W + "/lo", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", W + "/r", W + "/s.xlsx"], check=True, capture_output=True)
L = openpyxl.load_workbook
lo, go, fo = L(W + "/r/s.xlsx", data_only=True), L(gx, data_only=True), L(W + "/s.xlsx")


def n(v):
    if v is None:
        return ""
    if type(v).__name__ == "time":
        return (v.hour * 3600 + v.minute * 60 + v.second + v.microsecond / 1e6) / 86400
    if isinstance(v, datetime):
        return (v - datetime(1899, 12, 30)).total_seconds() / 86400
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v


c = f = e = 0
bad = []
for ws in fo:
    for x in (x for row in ws.iter_rows() for x in row if x.value is not None):
        a, b = n(lo[ws.title][x.coordinate].value), n(go[ws.title][x.coordinate].value)
        c += 1
        f += isinstance(x.value, str) and x.value.startswith("=")
        e += isinstance(b, str) and b.startswith(("#N/A", "#REF!", "#VALUE!", "#NAME?", "#DIV/0!", "#NUM!", "#NULL!", "#ERROR!", "#SPILL!"))
        if not (abs(a - b) < 1e-6 * max(1, abs(a)) if isinstance(a, float) and isinstance(b, float) else a == b):
            bad.append((ws.title, x.coordinate, a, b))
ch = lambda w: {s.title: len(s._charts) for s in w if s._charts}
print("tabs match", go.sheetnames == fo.sheetnames, "| charts match", ch(go) == {t["name"]: len(t["charts"]) for t in spec["tabs"] if t.get("charts")})
print("cells", c, "| formulas", f, "| errors", e, "| mismatches", len(bad))
for b in bad[:10]:
    print("   ", b)
