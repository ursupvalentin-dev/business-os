# Spreadsheet tools

Used to design and test the specs in `spreadsheets/`. One folder per product (`ec` = 100 Envelope Challenge).

1. `X/gen_X.py out.json` writes the spec (uses `common.py`).
2. `qa.py X` recalculates every scenario in LibreOffice and compares it with the independent model in `X/model_X.py`.
3. `node mock_build.js spec.json out.mock` then `mock_check.py out.mock spec.json` catches things Google rejects.
4. `render.sh spec.json outdir` makes a picture of each tab.
5. `X/list_X.py` writes the Etsy listing (uses `listing.py`).
6. After the user builds it: `python3 -I check_google.py spec.json export.xlsx workdir`.
