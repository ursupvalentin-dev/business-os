#!/bin/bash
# One picture per tab. usage: render.sh spec.json outdir  (makes outdir/p-1.png ... and outdir/all.png)
D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"; O=$(cd "$2" && pwd); rm -f "$O"/p-*.png
python3 -B - "$1" "$O/fit.xlsx" "$D/../../.claude/skills/sheetsmith/scripts" <<'PY'
import sys, json; sys.path.insert(0, sys.argv[3])
import openpyxl, build_xlsx
from openpyxl.worksheet.properties import PageSetupProperties as P
from openpyxl.utils import get_column_letter as L, column_index_from_string as I
s = json.load(open(sys.argv[1])); build_xlsx.build(s, sys.argv[2]); wb = openpyxl.load_workbook(sys.argv[2])
for ws, t in zip(wb, s["tabs"]):
    ws.sheet_properties.pageSetUpPr = P(fitToPage=True); ws.page_setup.fitToWidth = ws.page_setup.fitToHeight = 1; ws.page_setup.paperSize = 8
    hid = set(t.get("hidden_columns", [])); last = max(I(c) for c in t["column_widths"] if c not in hid)
    ws.print_area = f"A1:{L(last)}{min(t['grid_rows'], t.get('shot_rows', 60))}"
wb.save(sys.argv[2])
PY
cd "$O" && soffice -env:UserInstallation=file://$O/lo --headless --convert-to pdf fit.xlsx >/dev/null 2>&1
pdftoppm -png -r 110 fit.pdf p 2>/dev/null; for f in p-*.png; do convert "$f" -trim -bordercolor white -border 12 "$f"; done
montage p-*.png -tile 3x -geometry 900x+10+10 -gravity north all.png; ls p-*.png | wc -l
