# Improvement report: Explosive growth from AI automation

| | |
|---|---|
| Study | Explosive growth from AI automation: A review of the arguments |
| Authors | Ege Erdil and Tamay Besiroglu, 2023 (revised 2024) |
| Version used | arXiv:2309.11690v3, 15 July 2024, https://arxiv.org/abs/2309.11690v3 (v1 and v2 compared: same calculation) |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 6 of 6: the main number runs again from public data and matches; mark "AI worker cost and alpha as printed (assumptions of the authors)" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 4.04 dollars at API list prices: 1.79 for the searches, the code and its checks and 2.25 for the second check and this repository |

## 1. Summary
The authors published no code or data for the calculation behind their digital-worker growth model (section 2.2 and Appendix D). This repository adds a script that runs that calculation from the inputs the paper prints, and again from the three public FRED series the paper links. Both runs give the paper's bound: growth above 30 percent a year when an AI worker costs at most s^(10/7) times about 150,000 dollars.

## 2. What the authors published
The paper only. Searched on 28 December 2026: the arXiv pages of v1, v2 and v3 (no ancillary files), the Epoch AI page of the paper (a link to the organization's GitHub account only), GitHub repository search by title, arXiv number and the Epoch AI account (no results), Zenodo by title (no results). An earlier search (17 November 2026) also found nothing on OSF, Harvard Dataverse or Hugging Face.

The three arXiv versions print the same numbers in section 2.2, Table 2, footnote 3 and Appendix D. They differ in wording only: equation numbers, "half-precision" (v1, v2) against "8-bit precision" (v3) for the H100, and "AGI runtime" against "AI runtime".

## 3. What was improved
A script (folder `code/`) that writes the model of Appendix D: output from labor and capital with alpha 0.7, AI workers bought with a share of savings, no depreciation. It solves for productivity A from US values for 2019, then gives the cost bound C in "cost at most s^(10/7) times C" and the smallest saving rate for 30 percent growth at an AI worker cost of 15,000 dollars.

Route A runs it on the inputs printed in the calibration equation of Appendix D (GDP 2e13 dollars, 180 million workers, capital 7e13 dollars). Route B replaces those three inputs with values computed from public series: the Penn World Table capital stock for the US in 2017 prices (FRED RKNANPUSA666NRUG, release 10.01, the one on FRED when version 3 was posted; the current release 11.0 is in 2021 prices), the mean of the twelve months of 2019 of nonfarm employees (FRED PAYEMS) divided by 0.8, and the mean of the four quarters of 2019 of real GDP in chained 2017 dollars (FRED GDPC1). These are the series of the three FRED links on page 26 of the paper. The 0.8 is the paper's figure, and the FRED notes of PAYEMS say "approximately 80 percent".

The paper states two steps as results without the algebra: the growth equation 20 and the optimal share of investment in AI, f equal to alpha. The script checks both. A grid search over f finds the optimum at 0.7. A simulation of the two growth equations over 150 years reaches the same long-run growth rate as the closed form (0.3029 at s of 0.2).

## 4. How it was checked
The match rule was written down before any result: within 4 percent of the printed number, and rounding to its printed digits (C to 1.5e5, the saving rate to 0.2).

| Check | Ours | Paper |
|---|---|---|
| C, inputs as printed | 151,552 | 150,000 (equation 5, page 5; page 27) |
| Saving-rate threshold, inputs as printed | 0.198 | 0.2 (equation 8, page 6) |
| A | 2,337.8 | 2,337 (page 26) |
| A times 0.54 | 1,262.4 | 1,262 (equation 24) |
| Bound on s times c^-0.7 | 2.376e-4 | 2.38e-4 (page 26) |
| C, public data | 152,951 | 150,000 |
| Saving-rate threshold, public data | 0.197 | 0.2 |
| Capital stock 2019, public data | 69.1 trillion | about 70 trillion (page 26) |
| Real GDP 2019, public data | 20.7 trillion | about 20 trillion (page 26) |
| Workers 2019, public data | 188.6 million | 150 million divided by 0.8 (page 26) |

All pass. Planted errors were caught by the checks: alpha 0.3, a growth target of 3 percent, nonfarm employment left in thousands, a capital stock in 2021 prices, f equal to 0.5, the wrong exponent on C, and a missing input file. A run from a clean copy gave identical outputs.

A second check by a new agent computed C again with its own code from the paper and the FRED series: 151,552 for route A and the same public-data numbers. It found one error in the first run of route B. The current FRED release of the capital stock is in 2021 prices, while the paper and the other inputs use 2017 prices. With that release, C was 147,161. With the 2017-price release it is 152,951. Both match, so the level does not change. The input checks of capital, GDP and workers were added then. One planted error is not caught: employment of 2018 in place of 2019 gives C of 149,149. A one-year slip in one series moves C by about 1 percent, inside the band.

Other fair readings of the public data, as diagnostics: the year 2020 gives C of 150,552; December 2019 employment with the fourth quarter of GDP gives 149,029 (current capital release); the whole release of 15 July 2024 gives 152,701; the current capital release divided by the GDP price index from 2017 to 2021 gives 153,378. Years the paper does not name leave the band (2018: 144,956; 2022: 156,037, both with the current capital release).

Diagnostics, not used for the score: the paper's other printed employment figures give C of 165,330 (Table 2's 165 million) and 145,490 (150 million divided by 0.8). The H100 figures of footnote 3 give an AI worker cost of about 11,900 dollars (read as FLOP per dollar) or 35,600 dollars (read as FLOP per dollar and year). The paper prints 15,000 from 2e18 FLOP per dollar and year. Real GDP from the Penn World Table (release 10.01, 2017 prices) in place of GDPC1 gives C of 151,349.

## 5. What it does not do
It does not check the AI worker cost of 15,000 dollars against any market data. The hardware price and the brain compute (from Carlsmith 2020) stand as printed. It does not rebuild the other models of the paper (section 2.1, section 2.3, Table 3) or its overall judgment, which is argued in words. It does not test whether the model's assumptions hold.

## 6. Choices the paper does not state
Depreciation is set to zero, as the paper's simplification. The share f is set to alpha, the paper's optimum. In route A the 180 million workers of the calibration equation are used, not Table 2's 165 million. The factor 0.54 is not rounded in the main number; the paper's rounding is run beside it. In route B, monthly and quarterly values are averaged over 2019 (the paper gives the year, not the method). GDPC1 and PAYEMS are taken in their current releases. The capital stock is taken from the release of 15 July 2024, in 2017 prices as the paper states. The list with places in the paper is in `out/choices.tsv`.

## 7. How to get the data
All inputs are public. FRED series in CSV, downloaded on 28 December 2026: PAYEMS and GDPC1 from https://fred.stlouisfed.org/graph/fredgraph.csv?id= followed by the series name; the capital stock and real GDP of the Penn World Table, release 10.01, from https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=RKNANPUSA666NRUG&vintage_date=2024-07-15 (and the same with RGDPNAUSA666NRUG, for a diagnostic); the current release of the capital stock (fredgraph.csv?id=RKNANPUSA666NRUG, 2021 prices) for a diagnostic. Later revisions of PAYEMS and GDPC1 may move the public-data result slightly. The values printed in the paper are typed in one table, with pages.

## 8. How to run it
Python 3, standard library only. From the folder `improved/`: `python3 code/fetch_inputs.py inputs` downloads the six public series; `python3 code/run_all.py inputs` writes the results and the checks to `out/`; `python3 test/planted.py inputs` runs the planted errors.

## 9. Files
`improved/code/`: the model, the script that runs both routes, and the download of the public series. `improved/test/`: the printed targets, the checks and the planted errors. `improved/inputs/`: the list of sources with addresses and checksums, and the table of values printed in the paper. `improved/out/`: results, checks, choices and planted errors. The repository holds no data file.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.
