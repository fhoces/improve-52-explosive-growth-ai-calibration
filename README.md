# Improvement of "Explosive growth from AI automation: A review of the arguments" (Erdil and Besiroglu)

arXiv:2309.11690, version 3 (15 July 2024).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, for the calculation of section 2.2 and Appendix D. It computes the cost bound of equation 5 (growth above 30 percent a
year when an AI worker costs at most s^(10/7) times about 150,000 dollars), once from the inputs the paper prints and once from the public
series the paper links. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2309.11690v3. The authors published no code and no data for this calculation. Section 2 of the report
  lists the places searched.
- **US nonfarm employees** (FRED PAYEMS, public): https://fred.stlouisfed.org/series/PAYEMS
- **US real GDP** (FRED GDPC1, public): https://fred.stlouisfed.org/series/GDPC1
- **US capital stock** (Penn World Table on FRED, RKNANPUSA666NRUG, public; cite Feenstra, Inklaar and Timmer 2015): the release of 15 July
  2024 in 2017 prices, https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=RKNANPUSA666NRUG&vintage_date=2024-07-15

## Running

Python 3, standard library only. From `improved/`:

    python3 code/fetch_inputs.py inputs    # downloads the six public series into inputs/
    python3 code/run_all.py inputs         # results, choices and checks in out/
    python3 test/planted.py inputs         # planted errors that the checks must catch
