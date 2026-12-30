def norm(v):
    if type(v).__name__ == "time":
        return (v.hour * 3600 + v.minute * 60 + v.second + v.microsecond / 1e6) / 86400
    if isinstance(v, datetime):
        return v.date()
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return v


def compare(exp, forms, vals):
    cells = [(ws.title, c.coordinate, c.value) for ws in forms for row in ws.iter_rows() for c in row
             if isinstance(c.value, str) and c.value.startswith("=")]
    errors, mism, missing, n = [], [], [], 0
    for tab, coord, f in cells:
        got = norm(vals[tab][coord].value)
        want = exp.get((tab, coord), "<none>")
        if isinstance(got, str) and ERR.match(got):
            errors.append((tab, coord, f[:90], got))
            continue
        if want == "<none>":
            missing.append((tab, coord, f[:90]))
            continue
        if isinstance(got, date) and isnum(want):
            got = serial(got)
        ok = abs(got - want) < 1e-6 * max(1, abs(want)) if (isnum(want) and isnum(got)) else got == want
        n += 1
        if not ok:
            mism.append((tab, coord, f[:90], got, want))
    return cells, n, errors, mism, missing


def run(name, data, work):
    os.makedirs(work, exist_ok=True)
    xl = os.path.join(work, "s.xlsx")
    build_xlsx.build(G.build_spec(data), xl)
    subprocess.run(["soffice", "-env:UserInstallation=file:///tmp/lo_qa_XX", "--headless", "--calc", "--convert-to",
                    "xlsx", "--outdir", os.path.join(work, "r"), xl], check=True, capture_output=True, timeout=900)
    vals = openpyxl.load_workbook(os.path.join(work, "r", "s.xlsx"), data_only=True)
    forms = openpyxl.load_workbook(xl)
    cells, n, errors, mism, missing = compare(model(data), forms, vals)
    ok = not errors and not mism and not missing
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {len(cells)} formula cells, {n} compared | errors {len(errors)} | "
          f"mismatches {len(mism)} | no expectation {len(missing)}", flush=True)
    for x in errors[:8] + mism[:14] + missing[:8]:
        print("     ", x, flush=True)
    return ok


