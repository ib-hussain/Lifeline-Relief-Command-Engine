"""Read case records directly from the validated 20-sheet workbook.

Input validation is the responsibility of validator/validate.py; callers should
validate before running decisions. Keeping data access here prevents assumptions
about workbook column positions from leaking into algorithms.
"""
from __future__ import annotations
from pathlib import Path
from openpyxl import load_workbook

SHEETS = ('cases', 'crates', 'locations', 'roads', 'waves', 'radio_log',
          'radio_patterns', 'radio_reports', 'windows', 'incidents', 'sites',
          'tour', 'pipeline_dims', 'drum_prices', 'sensor_edges', 'sensor_cover',
          'safety_rules', 'safety_planted', 'rations', 'claims')


def load_cases(path: str | Path = 'cases.xlsx', wanted=None) -> dict[str, dict]:
    """Return case_id -> 20 named sections; read each sheet exactly once.

    Filtering by wanted saves retained memory but not workbook scan time.
    `cases` section is a single dictionary; other sections are lists.
    """
    wanted = set(wanted) if wanted is not None else None
    wb = load_workbook(path, read_only=True, data_only=False)
    try:
        if wb.sheetnames != list(SHEETS):
            raise ValueError('The 20-sheet format is unexpected: run validator first')
        result = {}
        for sheet_name in SHEETS:
            iterator = wb[sheet_name].iter_rows(values_only=True)
            header = next(iterator)
            if not header or header[0] != 'case_id':
                raise ValueError(f'Invalid header for {sheet_name}')
            for values in iterator:
                if values[0] is None:
                    raise ValueError(f'Empty case_id in {sheet_name}')
                cid = values[0]
                if wanted is not None and cid not in wanted:
                    continue
                record = dict(zip(header, values))
                bundle = result.setdefault(cid, {})
                if sheet_name == 'cases':
                    if 'cases' in bundle:
                        raise ValueError(f'Duplicate case {cid}')
                    bundle['cases'] = record
                else:
                    bundle.setdefault(sheet_name, []).append(record)
        missing = wanted - set(result) if wanted is not None else set()
        if missing:
            raise KeyError(f'Missing case ids: {sorted(missing)}')
        for cid, bundle in result.items():
            if 'cases' not in bundle:
                raise ValueError(f'Missing cases entry for {cid}')
            for name in SHEETS[1:]:
                bundle.setdefault(name, [])
        return result
    finally:
        wb.close()


def load_case(path: str | Path, case_id: str) -> dict:
    return load_cases(path, [case_id])[case_id]


def radio_text(case: dict) -> str:
    return ''.join(p['text'] for p in sorted(case['radio_log'], key=lambda p: p['part']))
