# LIFELINE: Algorithmic Relief-Command Engine (Group 18)

Group 18 · Saneed Ullah (23i-2568), Hasnat Ahmed (23i-2652), Hussain Muhammad Ibrahim (23i-2626), section AI-B.

## Reproduce everything (from this folder)

```
pip install -r requirements.txt
python generator/generate.py --seed 18 --out cases.xlsx
python validator/validate.py cases.xlsx
python validator/tests/make_broken.py cases.xlsx
python validator/make_report.py cases.xlsx validation_report.txt
```

## Reproducibility fingerprint

Seed 18 expected **content SHA-256** (all workbook cells; not raw XLSX ZIP bytes):
`4c569e38aaedf5feec1b53c0898f5ff3fe3a61304ac70e67a11a9f6655a6ceb0`.

CSV export (one file per sheet): `python data/populate.py`. These are **derived artifacts**, not input data.

Build the two-page approach PDF with `python docs/make_approach.py approach_note.pdf`; build the two-page proposal with `python docs/make_proposal.py proposal.pdf`.

## Contents
| Item | Where |
|---|---|
| 50 cases | `cases.xlsx` (written by the generator, never edited by hand) |
| Generator | `generator/` (see `generator/README.md`) |
| Validator | `validator/`, with test workbooks in `validator/tests/` |
| Validator output | `validation_report.txt` (all 50 valid; 25 deliberate mutants of three cases rejected) |
| Approach note | `APPROACH.md` (source) and `approach_note.pdf` (two-page export) |
| Proposal (2 pages) | `proposal.pdf`, built by `python docs/make_proposal.py proposal.pdf` (all A-I modules proposed) |
| Repository link | `repository.txt` |
| Members | `members.txt` |

## Conventions we fixed where the document leaves a choice
- `case_id` = `18-kk`; `wave_no` starts at 0, `part` at 1, tour `step` at 0, `rule_no` at 1.
- Crate serials are distinct across the whole workbook, not only within a case.
- Study 3 "overlap" = strict intersection. Touching windows are compatible, so they do not overlap.
- Nearest-neighbour tour: distance ties go to the lower `site_no`.
- The M/L alarm-rate and priority rules are also applied to tier X.
- All percentage, degree and ratio rules use exact integer or fraction arithmetic.

## Requirement → construction → check
| Requirement (Iteration 1 doc) | How the generator meets it | Validator |
|---|---|---|
| 20 sheets, headers, order, sorted rows, int/text cells | `writer.py` | V1 |
| case_id, tier, scenario | `generate.py` | V1 |
| Tier ranges (+ trap overrides) | `spec.ranges_for` | V2 |
| Capacity 10 to 70% | `choose_capacity` clamps with integers | V2 |
| Connected network, waves disjoint and ≤ ⌊E/4⌋ | spanning tree first; waves drawn without replacement, ≤ ⌊E/12⌋ | V4 |
| Pattern counts, ≥2 occur, ≥1 absent | patterns cut from the log, or random strings proven absent | V5 |
| edit_bound | exact DP edit distance | V5 |
| Touching windows ≥ 2 pairs | planted (window j starts at window i's finish) | V2 |
| Alarm rate 1.2 to 1.8, ≥ 6 priorities including 1 | tick count solved from the rate; missing priorities inserted | V2 |
| Planted tour ≤ NN on L/X | NN tour + 2-opt (only shortens) | V6 |
| Planted cover / assignment / rations | cover first / assignment first / subset first | V6 |
| Tier S claims | exhaustive search (`claims.py`) | V5 (different methods) |
| Signature rules of the 6 studies | quotas and degree ranges, plus a self-check and retry | V7 |
| Variety 1 and 2 (≥ 5 tier-S cases each) | 8 cases planned for each, regenerated until true | V7 |
| Variety 3 (safety ratio bins over M+L) | 7 low / 11 mid / 8 high planned | V7 |
| Variety 4 (no equal modules) | independent random streams per case and module | V7 |
| Traps 46 to 49 | `traps.py` (each asserts its own rule) | V8 |
| Reject bad data | 25 broken copies of 3 valid cases | `validation_report.txt` |

<!-- LIFELINE PHASE II -->
## Phase II - integrated relief-command engine

All nine decisions A-I are implemented under `src/decisions/`. Core data loading, validation,
coordinator, CLI, real benchmark and report utilities are under `src/`.

```powershell
python -m pip install -r requirements-phase2.txt
python -m pip install matplotlib
python validator/validate.py cases.xlsx
python -m unittest discover -s tests_phase2 -p "test_*.py" -v
python -m src.cli run --case 18-00 --strict --output results/phase2/sample_18-00.json
python -m src.experiments --cases 18-00 18-20 18-40 18-47 18-49 --repeats 3 --out results/phase2
python -m src.plots --csv results/phase2/results.csv --out results/phase2
python docs/make_final_report.py --results results/phase2/results.csv --out docs/Phase_II_Measurement_Summary.pdf
```

For complete experimental coverage, use `python -m src.experiments --all --repeats 3 --out results/phase2-full`.
The sample is not a complete 50-case evaluation. See `docs/PHASE2_RUNBOOK.md`,
`prediction_log.md` and the generated final report. Large TSP/cover solutions
are labelled heuristic, and the operational recommendation is logistics-only.

## Phase II final evaluation (29 November 2026)

- Final five-page report: `docs/Final_Report_Phase_II.pdf` (editable LaTeX: `.tex`).
- Source benchmark: `results/phase2_final/results.csv`, 50 cases x nine modules x three repeats, plus `environment.json`, plots and a selected case output. The recorded timings are from a reconstructed sandbox; rerun on group machines for independent verification.
- The corrected TSP 2-opt implementation is `src/decisions/hard.py`; regression test: `tests_phase2/test_tsp_2opt_regression.py`.
- Final submission and audit steps: `docs/FINAL_SUBMISSION_CHECKLIST.md`.
- See the report for actual prediction-to-measurement comparisons, cases 18-47 to 18-49 and limitations.
