"""Planted errors that must fail. usage: python3 -I test/planted.py <inputs folder>   (exit 0 when every planted error is caught)"""
import csv, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))
sys.path.insert(0, os.path.join(ROOT, "test"))
import model  # noqa: E402
from check import passes  # noqa: E402

C_TARGET, RULE = 1.5e5, "band4+round2"


def run(inp, out):
    return subprocess.run([sys.executable, "-I", os.path.join(ROOT, "code", "run_all.py"), inp, out], capture_output=True, text=True)


def result(out, label):
    with open(os.path.join(out, "results.tsv")) as fh:
        return {r["label"]: r for r in csv.DictReader(fh, delimiter="\t")}[label]


def edit_printed(folder, name, value):
    p = os.path.join(folder, "printed.tsv")
    rows = list(csv.reader(open(p), delimiter="\t"))
    for r in rows:
        if r[0] == name:
            r[1] = value
    csv.writer(open(p, "w", newline=""), delimiter="\t").writerows(rows)


def main(inputs):
    caught = []
    tmp = tempfile.mkdtemp()
    try:
        cases = [("alpha 0.3 in place of 0.7", "printed", ("alpha", "0.3"), "A_printed"),
                 ("growth threshold 0.03 in place of 0.3", "printed", ("growth_threshold", "0.03"), "A_printed"),
                 ("PAYEMS left in thousands", "payems", None, "B_public")]
        for name, kind, arg, label in cases:
            d = os.path.join(tmp, name.replace(" ", "_"))
            shutil.copytree(inputs, d + "_in")
            if kind == "printed":
                edit_printed(d + "_in", *arg)
            else:
                p = os.path.join(d + "_in", "PAYEMS.csv")
                rows = list(csv.reader(open(p)))
                for r in rows[1:]:
                    r[1] = str(float(r[1]) / 1e3) if r[1] not in ("", ".") else r[1]
                csv.writer(open(p, "w", newline="")).writerows(rows)
            run(d + "_in", d + "_out")
            C = float(result(d + "_out", label)["C"])
            caught.append((name, C, not passes(C, C_TARGET, RULE)))
        # Capital stock of the current release (Penn World Table 11.0, 2021 dollars) put in place of the 2017-dollar
        # release: the input check of K against the paper's 70 trillion must fail (added by the second check).
        d = os.path.join(tmp, "K_2021_dollars")
        shutil.copytree(inputs, d + "_in")
        cur = list(csv.reader(open(os.path.join(inputs, "RKNANPUSA666NRUG.csv"))))
        cur[0][1] = "RKNANPUSA666NRUG_20240715"
        csv.writer(open(os.path.join(d + "_in", "RKNANPUSA666NRUG_20240715.csv"), "w", newline="")).writerows(cur)
        run(d + "_in", d + "_out")
        Kv = float(result(d + "_out", "B_public")["K"])
        caught.append(("capital stock in 2021 dollars (input check of K)", Kv, not passes(Kv, 7e13, "band4")))
        # Errors in the algebra, computed on the route A values.
        base = os.path.join(tmp, "base")
        run(inputs, base)
        r = result(base, "A_printed")
        A, a = float(r["A"]), float(r["alpha"])
        B_half = model.balanced_growth(A, 1.0, 1.0, a, 0.5) / A
        C = model.coefficient(A, a, 0.3, B_half)
        caught.append(("f = 0.5 in place of alpha", C, not passes(C, C_TARGET, RULE)))
        C = (A * model.B_factor(a) / 0.3) ** a
        caught.append(("exponent alpha in place of 1/alpha", C, not passes(C, C_TARGET, RULE)))
        # A missing input must stop with a clear message.
        d = os.path.join(tmp, "missing_in")
        shutil.copytree(inputs, d)
        os.remove(os.path.join(d, "GDPC1.csv"))
        pr = run(d, os.path.join(tmp, "missing_out"))
        caught.append(("missing GDPC1.csv stops", pr.returncode, pr.returncode != 0 and "STOP: input missing: GDPC1.csv" in pr.stderr))
    finally:
        shutil.rmtree(tmp)
    for name, v, ok in caught:
        print(f"{'CAUGHT' if ok else 'NOT CAUGHT'}\t{name}\tvalue {v:.6g}")
    return all(ok for _, _, ok in caught)


if __name__ == "__main__":
    sys.exit(0 if main(os.path.abspath(sys.argv[1])) else 1)
