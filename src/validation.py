"""Validation layer bridging the Phase-I V1-V8 validator to Phase-II commands.

The existing validator remains the source of truth; this adapter avoids
maintaining divergent validation rules in src/ and preserves the full report.
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def validate_workbook(workbook: str | Path, partial=False) -> dict:
    """Run the original eight-check validator; reject any non-PASS workbook.

    Returns a short structured record. Bad data raises ValueError with the
    validator report, not a silent warning or a blank decision response.
    """
    path = Path(workbook).resolve()
    cmd = [sys.executable, str(ROOT/'validator'/'validate.py'), str(path)]
    if partial: cmd.append('--partial')
    proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=180)
    output=(proc.stdout+'\n'+proc.stderr).strip()
    if proc.returncode != 0 or 'RESULT: PASS' not in output:
        raise ValueError('Workbook failed LIFELINE V1-V8 validation:\n'+output[-4000:])
    return {'valid': True, 'workbook': str(path), 'summary': output.splitlines()[-2]}
