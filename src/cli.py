"""Run: python -m src.cli run --case 18-00 --wave 0 --output results/sample.json"""
import argparse
import json
from pathlib import Path
from src.data_layer import load_case
from src.engine import run_case
from src.validation import validate_workbook


def main(argv=None):
    p = argparse.ArgumentParser(description='LIFELINE Phase II relief-command coordinator')
    sub = p.add_subparsers(dest='command', required=True)
    r = sub.add_parser('run', help='Execute all or selected A-I modules on one case')
    r.add_argument('--workbook', default='cases.xlsx')
    r.add_argument('--case', required=True)
    r.add_argument('--wave', type=int, default=0, help='0-based blocked-road wave; -1=none')
    r.add_argument('--modules', default='ABCDEFGHI', help='Letters A through I')
    r.add_argument('--output', help='Write full JSON response to this path')
    r.add_argument('--strict', action='store_true', help='Exit on first module error')
    r.add_argument('--skip-validation', action='store_true', help='Skip the Phase-I V1-V8 validator (only for trusted prevalidated data)')
    args = p.parse_args(argv)
    wave = None if args.wave == -1 else args.wave
    if not args.skip_validation:
        validate_workbook(args.workbook)
    case = load_case(args.workbook, args.case)
    record = run_case(case, modules=args.modules.upper(), wave=wave, strict=args.strict)
    if args.output:
        path = Path(args.output); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=2, ensure_ascii=True) + '\n', encoding='utf-8')
        print(f'Wrote {path}; passed {len(record["successful_modules"])} modules; failed {record["failed_modules"]}')
    else:
        print(json.dumps(record, indent=2, ensure_ascii=True))
    if record['failed_modules'] or any(not x for x in record.get('integration_checks', {}).values()):
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
