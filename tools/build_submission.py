"""Build the Phase-II group submission ZIP, including locally ignored required files.

Usage: python tools/build_submission.py --check-only
       python tools/build_submission.py --out ../23I-2568-B_23I-2652-B_23I-2626-B.zip

Unlike `git archive`, reads the working directory, so ignored members.txt,
APPROACH.md, repository.txt, validation_report.txt are explicitly included.
No passwords, private keys or .git metadata are ever packaged.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse

ROOT=Path(__file__).resolve().parent.parent
REQUIRED=(
    'README.md','requirements.txt','requirements-phase2.txt','cases.xlsx',
    'members.txt','repository.txt','validation_report.txt','APPROACH.md',
    'approach_note.pdf','proposal.pdf','prediction_log.md',
    'src/cli.py','src/validation.py','src/engine.py','src/experiments.py',
    'docs/PHASE2_RUNBOOK.md','docs/make_final_report.py',
    'results/phase2_reference/results.csv',
    'results/phase2_reference/Final_Report_Phase_II.pdf',
    'docs/Final_Report_Phase_II.pdf',
    'docs/Final_Report_Phase_II.tex',
    'tests_phase2/test_tsp_2opt_regression.py',
    'results/phase2_final/results.csv',
    'results/phase2_final/environment.json',
    'results/phase2_final/runtime_log_ms.png',
    'results/phase2_final/memory_by_tier.png',
)
EXCLUDE_DIRS={'.git','.venv','venv','__pycache__','.pytest_cache','.mypy_cache','.idea','.vscode'}
EXCLUDE_FILES={'ProjectPhase1.pdf','ProjectPhase1(1).pdf','temp.txt'}


def examine(root):
    missing=[p for p in REQUIRED if not (root/p).is_file()]
    if missing:raise FileNotFoundError('Required files missing from local working tree:\n'+'\n'.join(missing))
    link=(root/'repository.txt').read_text(encoding='utf-8').strip()
    if not link.startswith('https://github.com/') or 'TODO' in link or 'YOUR_' in link:
        raise ValueError('repository.txt must contain the group\'s real GitHub URL')
    # Protect against submitting an incomplete or silently failing final benchmark.
    import csv
    with (root / 'results/phase2_final/results.csv').open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    expected = {(f'18-{i:02d}', module, run)
                for i in range(50) for module in 'ABCDEFGHI' for run in ('1', '2', '3')}
    observed = {(r['case_id'], r['module'], r['run']) for r in rows}
    if len(rows) != 1350 or observed != expected:
        raise ValueError('Final benchmark is incomplete: expected 1,350 distinct case/module/repeat rows')
    failures = [r for r in rows if r['status'].startswith('ERROR')]
    if failures:
        raise ValueError(f'Final benchmark contains {len(failures)} failed module measurements')
    return link


def collect(root):
    files=[]
    for file in sorted(root.rglob('*')):
        if not file.is_file():continue
        rel=file.relative_to(root)
        if any(part in EXCLUDE_DIRS for part in rel.parts):continue
        if rel.name in EXCLUDE_FILES or rel.suffix in ('.pyc','.pyo','.zip','.tmp'):
            continue
        if 'phase2-smoke' in rel.parts or 'results_phase2' in rel.parts:
            continue
        files.append((file,rel))
    return files


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--out',type=Path,default=None)
    p.add_argument('--check-only',action='store_true')
    args=p.parse_args();root=args.root.resolve()
    link=examine(root)
    files=collect(root)
    print(f'Validated required files and GitHub URL: {link}')
    print(f'Files selected for submission: {len(files)}')
    if args.check_only:return
    out=args.out or root.parent/'23I-2568-B_23I-2652-B_23I-2626-B.zip'
    out=out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(out,'w',ZIP_DEFLATED,compresslevel=6) as z:
        for source,relative in files:
            if source.resolve()!=out:z.write(source,relative.as_posix())
    with ZipFile(out) as z:
        error=z.testzip()
        if error:raise RuntimeError(f'Archive CRC verification failed at {error}')
    print(f'Submission ZIP verified: {out}')

if __name__=='__main__':main()
