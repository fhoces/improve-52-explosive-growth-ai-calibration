"""Run every step: python3 code/run_all.py <inputs folder> [<out folder>]

Route A: the model on the inputs as printed in Appendix D. Route B: the same model with US capital, employment and GDP
for 2019 computed from the three FRED series the paper links. Diagnostics: the paper's other printed variants.
The comparison with the paper's printed numbers is in test/check.py, run at the end.
"""
import csv, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

SECONDS_PER_YEAR = 365.25 * 86400


def need(path):
    if not os.path.exists(path):
        sys.exit(f"STOP: input missing: {os.path.basename(path)} (see inputs/SOURCES.tsv for its address)")
    return path


def read_printed(folder):
    with open(need(os.path.join(folder, "printed.tsv")), newline="") as fh:
        return {r["name"]: float(r["value"]) for r in csv.DictReader(fh, delimiter="\t")}


def read_fred(folder, series):
    """series is the file name without .csv; it is also the value column (FRED and ALFRED csv)."""
    out = {}
    with open(need(os.path.join(folder, series + ".csv")), newline="") as fh:
        for r in csv.DictReader(fh):
            v = r[series].strip()
            if v and v != ".":
                out[r["observation_date"]] = float(v)
    return out


def year_mean(obs, year, expected):
    vals = [v for d, v in obs.items() if d.startswith(str(year))]
    if len(vals) != expected:
        sys.exit(f"STOP: expected {expected} observations in {year}, found {len(vals)}")
    return sum(vals) / len(vals)


def run_model(label, Y, L, K, p, c=None, B=None):
    a, g = p["alpha"], p["growth_threshold"]
    c = p["c_bar"] if c is None else c
    A = model.solve_A(Y, L, K, a)
    Bv = model.B_factor(a) if B is None else B
    return {"label": label, "Y": Y, "L": L, "K": K, "alpha": a, "c_bar": c, "A": A, "B": Bv, "A_times_B": A * Bv,
            "bound_s_c": g / (A * Bv), "C": model.coefficient(A, a, g, Bv), "s_star": model.s_threshold(A, a, g, c, Bv)}


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>]")
    inp = os.path.abspath(sys.argv[1])
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "out")
    os.makedirs(out, exist_ok=True)
    p = read_printed(inp)
    rows = []

    # Route A: inputs as printed (Appendix D calibration equation; c from section 2.2).
    rows.append(run_model("A_printed", p["Y_2019"], p["L_2019"], p["K_2019"], p))
    rows.append(run_model("A_printed_B_rounded_2_digits", p["Y_2019"], p["L_2019"], p["K_2019"], p, B=round(model.B_factor(p["alpha"]), 2)))
    c_from_parts = p["brain_flop_per_year"] / p["flop_per_dollar_year"]

    # Route B: public data chain. K and Y in 2017 prices, as the paper (page 26). The current FRED release of the
    # capital stock is Penn World Table 11.0 in 2021 dollars, so K is read from the release of 15 July 2024
    # (Penn World Table 10.01, 2017 dollars; ALFRED vintage), the one on FRED when version 3 was posted.
    K = year_mean(read_fred(inp, "RKNANPUSA666NRUG_20240715"), 2019, 1) * 1e6
    payems = year_mean(read_fred(inp, "PAYEMS"), 2019, 12) * 1e3
    L = payems / p["nonfarm_share"]
    Y = year_mean(read_fred(inp, "GDPC1"), 2019, 4) * 1e9
    rows.append(run_model("B_public", Y, L, K, p))
    Y_pwt = year_mean(read_fred(inp, "RGDPNAUSA666NRUG_20240715"), 2019, 1) * 1e6
    K_pwt11 = year_mean(read_fred(inp, "RKNANPUSA666NRUG"), 2019, 1) * 1e6

    # Diagnostics (never the level).
    rows.append(run_model("diag_L_table2_165M", p["Y_2019"], p["L_table2"], p["K_2019"], p))
    rows.append(run_model("diag_L_150M_over_0.8", p["Y_2019"], p["L_nonfarm_text"] / p["nonfarm_share"], p["K_2019"], p))
    flop_3y = p["h100_flop_per_s"] * p["h100_utilization"] * p["h100_years"] * SECONDS_PER_YEAR
    per_dollar = flop_3y / (p["h100_price"] + p["h100_energy"])
    rows.append(run_model("diag_c_footnote_per_dollar", p["Y_2019"], p["L_2019"], p["K_2019"], p, c=p["brain_flop_per_year"] / per_dollar))
    rows.append(run_model("diag_c_footnote_per_dollar_year", p["Y_2019"], p["L_2019"], p["K_2019"], p,
                          c=p["brain_flop_per_year"] / (per_dollar / p["h100_years"])))
    rows.append(run_model("diag_B_Y_from_PWT", Y_pwt, L, K, p))
    rows.append(run_model("diag_B_K_PWT11_2021_dollars", Y, L, K_pwt11, p))

    cols = ["label", "Y", "L", "K", "alpha", "c_bar", "A", "B", "A_times_B", "bound_s_c", "C", "s_star"]
    with open(os.path.join(out, "results.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] if isinstance(r[c], str) else f"{r[c]:.6g}" for c in cols])

    # Gap checks: the optimum f and the long-run growth of a simulation (route A values, s = 0.2).
    a, ra = p["alpha"], rows[0]
    f_opt = model.best_f(ra["A"], 0.2, p["c_bar"], a)
    g_formula = model.balanced_growth(ra["A"], 0.2, p["c_bar"], a, a)
    g_closed = ra["A"] * ra["B"] * 0.2 * p["c_bar"] ** (-a)
    g_sim = model.simulate_growth(ra["A"], 0.2, p["c_bar"], a, a, p["L_2019"], p["K_2019"])
    with open(os.path.join(out, "gap-checks.tsv"), "w") as fh:
        fh.write("item\tvalue\n")
        fh.write(f"c_bar_from_parts\t{c_from_parts:.6g}\n")
        fh.write(f"f_optimal_grid\t{f_opt:.6g}\nalpha\t{a}\n")
        fh.write(f"g_balanced_eq20_at_f_alpha_s0.2\t{g_formula:.6g}\ng_closed_form_s0.2\t{g_closed:.6g}\n")
        fh.write(f"g_simulated_s0.2_last_year\t{g_sim:.6g}\n")
        fh.write(f"K_public_PWT11_2021_dollars\t{K_pwt11:.6g}\n")
        fh.write(f"payems_2019_mean\t{payems:.6g}\nL_public\t{L:.6g}\nK_public\t{K:.6g}\nY_public_GDPC1\t{Y:.6g}\nY_public_PWT\t{Y_pwt:.6g}\n")

    with open(os.path.join(out, "choices.tsv"), "w") as fh:
        fh.write("choice\toption taken\tplace in the paper\n")
        for line in [
            "depreciation\tzero\tAppendix D, simplification delta << g_y, PDF page 26; footnote 4, PDF page 6",
            "share of investment in AI f\talpha (the paper's optimum, checked by grid search)\tAppendix D, PDF page 26",
            "employment L, route A\t1.8e8 from the calibration equation (not Table 2's 165M, not 150M/0.8)\tAppendix D, PDF page 26; Table 2, PDF page 6",
            "AI worker cost c\t1.5e4 as printed (3e22 / 2e18)\tSection 2.2, PDF page 6",
            "rounding of the factor 0.54\tnone in the main number; the paper's rounding run beside it\tAppendix D, equation 23, PDF page 26",
            "K, route B\tRKNANPUSA666NRUG, 2019, release of 15 July 2024 (Penn World Table 10.01, millions of 2017 USD); the current release is in 2021 USD\tFRED link and '2017 prices', PDF page 26",
            "L, route B\tPAYEMS mean of the 12 months of 2019, divided by 0.8\tAppendix D text and FRED link, PDF page 26",
            "Y, route B\tGDPC1 mean of the 4 quarters of 2019, chained 2017 dollars, current vintage\tFRED link on PDF page 26",
            "alpha, threshold 0.3\tas printed (assumption, definition)\tTable 2, section 2.2",
        ]:
            fh.write(line + "\n")

    check = os.path.join(os.path.dirname(HERE), "test", "check.py")
    if os.path.exists(check):
        subprocess.run([sys.executable, "-I", check, out], check=False)
    print(f"wrote {out}/results.tsv, gap-checks.tsv, choices.tsv")


if __name__ == "__main__":
    main()
