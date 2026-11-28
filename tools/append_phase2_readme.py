"""Append Phase II documentation to an existing README without overwriting history."""
from pathlib import Path

MARKER = '<!-- LIFELINE PHASE II -->'
TEXT = '''\n\n<!-- LIFELINE PHASE II -->\n## Phase II - integrated relief-command engine\n\nAll nine decisions A-I are implemented under `src/decisions/`. Core data loading, validation,\ncoordinator, CLI, real benchmark and report utilities are under `src/`.\n\n```powershell\npython -m pip install -r requirements-phase2.txt\npython -m pip install matplotlib\npython validator/validate.py cases.xlsx\npython -m unittest discover -s tests_phase2 -p "test_*.py" -v\npython -m src.cli run --case 18-00 --strict --output results/phase2/sample_18-00.json\npython -m src.experiments --cases 18-00 18-20 18-40 18-47 18-49 --repeats 3 --out results/phase2\npython -m src.plots --csv results/phase2/results.csv --out results/phase2\npython docs/make_final_report.py --results results/phase2/results.csv --out docs/Final_Report_Phase_II.pdf\n```\n\nFor complete experimental coverage, use `python -m src.experiments --all --repeats 3 --out results/phase2-full`.\nThe sample is not a complete 50-case evaluation. See `docs/PHASE2_RUNBOOK.md`,\n`prediction_log.md` and the generated final report. Large TSP/cover solutions\nare labelled heuristic, and the operational recommendation is logistics-only.\n'''


def main():
    file=Path('README.md')
    old=file.read_text(encoding='utf-8')
    if MARKER in old:
        print('README already contains Phase II section; no change')
    else:
        file.write_text(old.rstrip() + TEXT,encoding='utf-8')
        print('Added Phase II section to README.md')

if __name__=='__main__':main()
