"""Compare our outputs with the paper's printed numbers (targets live only in test/targets.tsv).
usage: python3 -I test/check.py <out folder>   writes <out>/checks.txt"""
import csv, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sig_round(x, digits):
    if x == 0:
        return 0.0
    return round(x, -int(math.floor(math.log10(abs(x)))) + digits - 1)


def passes(value, target, rule):
    ok = True
    if "band4" in rule:
        ok &= abs(value / target - 1) <= 0.04 and (value > 0) == (target > 0)
    for d in (1, 2):
        if f"round{d}" in rule:
            ok &= math.isclose(sig_round(value, d), target, rel_tol=1e-9)
    return ok


def main(out):
    with open(os.path.join(out, "results.tsv")) as fh:
        res = {r["label"]: r for r in csv.DictReader(fh, delimiter="\t")}
    with open(os.path.join(out, "gap-checks.tsv")) as fh:
        gap = {r["item"]: float(r["value"]) for r in csv.DictReader(fh, delimiter="\t")}
    lines, all_ok = [], {}
    with open(os.path.join(HERE, "targets.tsv")) as fh:
        for t in csv.DictReader(fh, delimiter="\t"):
            v = float(res[t["row"]][t["column"]])
            ok = passes(v, float(t["target"]), t["rule"])
            all_ok[(t["row"], t["column"])] = ok
            lines.append(f"{'PASSED' if ok else 'FAILED'}\t{t['row']}.{t['column']}\tours {v:.6g}\tpaper {t['target']}\trule {t['rule']}\t{t['place in the paper (arXiv v3)']}")
    a = gap["alpha"]
    extra = [
        ("optimum f equals alpha (grid)", gap["f_optimal_grid"], a, abs(gap["f_optimal_grid"] - a) < 1e-3),
        ("equation 20 at f=alpha equals closed form", gap["g_balanced_eq20_at_f_alpha_s0.2"], gap["g_closed_form_s0.2"],
         math.isclose(gap["g_balanced_eq20_at_f_alpha_s0.2"], gap["g_closed_form_s0.2"], rel_tol=1e-9)),
        ("simulated long-run growth equals closed form (0.5%)", gap["g_simulated_s0.2_last_year"], gap["g_closed_form_s0.2"],
         abs(gap["g_simulated_s0.2_last_year"] / gap["g_closed_form_s0.2"] - 1) < 0.005),
        ("c = 3e22 / 2e18 equals printed 1.5e4", gap["c_bar_from_parts"], 1.5e4, math.isclose(gap["c_bar_from_parts"], 1.5e4, rel_tol=1e-9)),
    ]
    for name, v, t, ok in extra:
        all_ok[name] = ok
        lines.append(f"{'PASSED' if ok else 'FAILED'}\t{name}\tours {v:.6g}\tcompare {t:.6g}")
    a_ok = all_ok[("A_printed", "C")]
    b_ok = all_ok[("B_public", "C")]
    lines.append(f"MAIN route A (inputs as printed): {'MATCH' if a_ok else 'MISS'}")
    lines.append(f"MAIN route B (public data chain): {'MATCH' if b_ok else 'MISS'}")
    with open(os.path.join(out, "checks.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return all(all_ok.values())


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
