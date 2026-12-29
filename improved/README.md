# The improvement's files

What was done and how it was checked: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/`: the model of Appendix D (`model.py`), the run of both routes (`run_all.py`), the download of the public series (`fetch_inputs.py`).
- `inputs/`: `printed.tsv`, the values the paper prints, with their places; `SOURCES.tsv`, the address and checksum of each public file.
- `test/`: the printed targets (`targets.tsv`), the checks (`check.py`) and the planted errors (`planted.py`).
- `out/`: results, choices, checks and the planted-error results of the run of 28 December 2026.
