"""Tests one product: recalculates every scenario in LibreOffice and compares it with the product's own Python model.
usage: python3 qa.py <product folder> [scenario ...]    e.g. python3 qa.py ec
A product folder holds gen_X.py (spec), model_X.py (independent model), scen_X.py (SCENARIOS)."""
import os, re, subprocess, sys, tempfile
D = os.path.dirname(os.path.abspath(__file__))
p, names = sys.argv[1], sys.argv[2:]
W = os.path.join(tempfile.gettempdir(), "qa_" + p)
os.makedirs(W, exist_ok=True)
rd = lambda f: open(os.path.join(D, f)).read()
src = (rd("qa_head.py").replace("gen_ht", "gen_" + p).replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {os.path.join(D, p)!r}")
       + rd(f"{p}/model_{p}.py") + rd("qa_tail.py").replace('file:///tmp/lo_qa_XX"', f'file://{W}/lo_"+re.sub(r"\\W","",name)') + rd(f"{p}/scen_{p}.py").split("if __name__")[0]
       + f'''
if __name__ == "__main__":
    if sys.argv[1:] == ["--list"]:
        print("\\n".join(SCENARIOS))
    else:
        res = [run(n, SCENARIOS[n](), os.path.join({W!r}, re.sub(r"\\W+", "_", n))) for n in sys.argv[1:]]
        sys.exit(not all(res))
''')
q = os.path.join(W, "qa_run.py")
open(q, "w").write(src)
names = names or subprocess.run([sys.executable, "-I", "-B", q, "--list"], capture_output=True, text=True, check=True).stdout.split("\n")[:-1]
run = []
fail = 0
for n in names + [None] * 4:
    if len(run) == 4 or n is None:
        if run:
            fail += run.pop(0).wait() != 0
    if n:
        run.append(subprocess.Popen([sys.executable, "-I", "-B", q, n]))
for r in run:
    fail += r.wait() != 0
print("ALL PASS" if not fail else f"{fail} FAILED", f"({len(names)} scenarios)")
sys.exit(bool(fail))
