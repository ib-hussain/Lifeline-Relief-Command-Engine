# LIFELINE Phase II - implementation, validation and experimental protocol

## Prerequisites

- Run commands from the repository root with Python 3.12 or 3.13.
- `python -m pip install -r requirements-phase2.txt` and `python -m pip install matplotlib and psutil` for plots and memory sampling.
- `cases.xlsx` is the read-only generated seed-18 dataset. Never edit it for experiments.

## Validation and execution

```powershell
python validator/validate.py cases.xlsx
python -m unittest discover -s tests_phase2 -p "test_*.py" -v
python -m src.cli run --case 18-00 --wave 0 --strict --output results/phase2/sample_18-00.json
python -m src.cli run --case 18-47 --modules ABDFHI --strict --output results/phase2/sample_18-47.json
```

Module identifiers are A inventory, B road route, C rescue windows, D alarm queue, E radio, F cable network, G pipeline/drum, H hard feasibility/tour/cover, I closest sites/serial product. `--wave 0` excludes only roads closed in the first disjoint wave, `--wave -1` means no closure.

## Experiments

```powershell
python -m src.experiments --cases 18-00 18-20 18-40 18-47 18-49 --repeats 3 --out results/phase2
python -m src.plots --csv results/phase2/results.csv --out results/phase2
python docs/make_final_report.py --results results/phase2/results.csv --out docs/Final_Report_Phase_II.pdf
```

For the **complete 50-case study**, additionally run:

```powershell
python -m src.experiments --all --repeats 3 --out results/phase2-full
python -m src.plots --csv results/phase2-full/results.csv --out results/phase2-full
python docs/make_final_report.py --results results/phase2-full/results.csv --out docs/Final_Report_Phase_II.pdf
```

The experiment driver excludes Excel parsing from timed sections. For a different computer, keep its independent measurements and commit its environment metadata with the corresponding experiment. The default sample is **not** equivalent to a full 50-case study.

## Important model limitations

1. The Phase-II CLI validates the complete workbook through Phase-I V1-V8 by default; use `--skip-validation` only for trusted prevalidated inputs. The Phase-I workbook stores a fixed crate value. It does **not** encode day-dependent value multipliers or a storm penalty factor.
2. The cost of traversing an active road from u to v is `minutes + penalty(v)`; reverse travel can cost differently.
3. Weighted rescue-window planning assumes one staff team, with touching windows compatible.
4. Queue processing handles idle ticks and releases at most one available alarm per tick.
5. Cable planning minimises `cable`, not travel minutes, on the HQ component after closures.
6. Small TSP and vertex cover are exact; M/L/X tour and cover may be heuristic only. The validator's planted cover and tour are **not** silently used as the solver output.
7. Closest sites uses squared Euclidean distance; tours use Manhattan distance.
8. Long-number construction is unambiguous in this implementation: concatenate 8-digit serials in `crate_id` order, first `floor(n/2)` serials into factor A, remaining serials into factor B. Alternative interpretation should be discussed with the instructor.
9. Unit tests and exact claims validate correctness, but do not demonstrate production-scale reliability or prove general SAT tractability.

## Output contract

- `python -m src.cli run` produces a machine-readable integrated JSON response and a separate explainable logistics recommendation. The recommendation selects the cheapest currently reachable specified target, **not** a medically prioritised casualty.
- `results.csv`: per-case/per-module/per-repeat actual seconds and sampled RSS bytes, objective, baseline where defined, and status.
- `environment.json`: OS, Python version and benchmarking boundaries.
- Plots: runtime and process RSS memory with explicit units and figure captions.
- Report: derived from actual CSV, includes scope, prediction comparison, references, and limitations.
