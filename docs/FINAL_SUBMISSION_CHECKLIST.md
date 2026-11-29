# LIFELINE Phase II — Final submission checklist (Group 18)

This package is a **report-plus-fix overlay**, not a Git checkout. Its evidence was measured from the group's prior supplied Phase-I snapshot plus the Phase-II overlay, with live GitHub raw-file spot checks. The sandbox could not clone the Git endpoint. Apply this overlay to a clean **up-to-date local clone**, review differences before committing, and rerun on your own machines.

## Verified in the reconstructed sandbox

- Dataset V1–V8: 50/50 PASS; 25 corrupted workbooks rejected.
- Phase-II Python tests: 25/25 PASS after adding the 2-opt regression tests.
- Complete experiment: 50 cases × nine modules × three repeats = 1,350 module records with zero execution errors.
- H constraints: all 50 SAT instances satisfiable, exact ration sums found, and sensor covers within requested `k`. 22 tours exact; 28 heuristic.
- TSP defect: old 18-49 tour 20,104 exceeded nearest-neighbour 19,658. Fixed tour 17,186.
- The PDF is five A4 pages. Tables derive from actual `results/phase2_final/results.csv` values; detailed environment is in `results/phase2_final/environment.json`.

## Known remaining tasks before submission

1. **Merge the TSP fix:** `src/decisions/hard.py` plus `tests_phase2/test_tsp_2opt_regression.py`. Do not overwrite unrelated teammate changes without reviewing `git diff`.
2. **Verify your GitHub HEAD:** This sandbox was unable to clone `https://github.com/ib-hussain/Lifeline-Relief-Command-Engine`, so review and test the overlay on the actual local clone.
3. **Rerun your team's own benchmarks** if hardware-local measurements are expected. The shipped three-repeat CSV was measured in Linux/Python 3.13.5, not on the group's computers. If you replace it, update report tables, graphs and the manually stated narrative measurements, then recompile the PDF.
4. **Protect submission inputs:** `members.txt`, `repository.txt`, `APPROACH.md` and `validation_report.txt` may be ignored by `.gitignore` but **must exist** in the final submission ZIP. `repository.txt` must contain the real GitHub URL; it was a TODO in the earlier supplied snapshot.
5. **Final report:** retain `docs/Final_Report_Phase_II.pdf`, LaTeX source, tables, both plots, `prediction_log.md`, experiment CSV, environment metadata, tests and representative CLI output.
6. **GitHub and course staff:** check that your instructors have collaborator access as required by the course. Never give out SSH private keys, PATs, passwords, or Git credentials. The public repository should be made private if the original course requirement remains in force.
7. **Review authorship and CI:** all three members should be able to explain their modules, and the GitHub Actions test matrix should pass on the final commit.

## Windows PowerShell — verification and packaging

From your up-to-date repository root, after extracting the overlay ZIP there:

```powershell
git status
python -m pip install -r requirements-phase2.txt
python validator/validate.py cases.xlsx
python validator/make_report.py cases.xlsx validation_report.txt
python -m unittest discover -s tests_phase2 -p 'test_*.py' -v
python -m src.cli run --case 18-49 --modules H --strict --output results/phase2_final/sample_18-49.json
python tools/build_submission.py --check-only
python tools/build_submission.py --out ..\23I-2568-B_23I-2652-B_23I-2626-B.zip
```

If remeasuring on your own machine, run:

```powershell
python -m src.experiments --all --repeats 3 --out results/phase2-full
python -m src.plots --csv results/phase2-full/results.csv --out results/phase2-full
```

Those results are machine-specific; the included final PDF currently describes the **provided sandbox** measurements. Replacing them in `results/phase2_final/results.csv` without updating the report's narrative would make it inconsistent. Generate table data again with `python tools/create_report_tables.py`, regenerate plots for the corresponding results directory, then edit and compile the LaTeX source (TeX Live required).

## Suggested substantive Git commits

One contributor reviews and commits the **actual algorithm fix and regression test**:

```powershell
git add -- src/decisions/hard.py tests_phase2/test_tsp_2opt_regression.py
git commit -m "Fix 2-opt stale endpoint and add all-case monotonicity regression"
git push origin main
```

After pulling that fix, another contributor reviews and integrates the **measured report and evidence**:

```powershell
git pull --ff-only origin main
git add -- docs/Final_Report_Phase_II.pdf docs/Final_Report_Phase_II.tex docs/final_report_tables.tex docs/final_report_baselines.tex docs/FINAL_SUBMISSION_CHECKLIST.md tools/create_report_tables.py results/phase2_final
git commit -m "Add measured Phase II report and three-repeat evaluation evidence"
git push origin main
```

Then review remaining README, runbook, prediction log, and submission-builder refinements before a separate verified documentation commit. Stage only files the member genuinely reviewed and contributed to. All final checks must be rerun on the merged `main` branch.
