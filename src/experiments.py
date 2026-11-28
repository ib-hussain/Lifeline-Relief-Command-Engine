"""Actual per-module time and process RSS memory experiments.

python -m src.experiments --cases 18-00 18-20 18-40 18-47 --out results/phase2
python -m src.experiments --all --out results/phase2-full

CPU and OS memory, caches, and machine characteristics affect timings.
RSS is sampled at 10ms intervals and includes workbook memory.
"""
import argparse
import csv
import gc
import json
import platform
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns
import threading
import psutil
from src.data_layer import load_cases
from src.engine import MODULES

FIELDS = ['case_id','tier','scenario','module','run','seconds','peak_rss_bytes','status','objective','baseline','gap_percent']


def compact_result(letter, output):
    """Summarise numerical objective and documented baseline; never invent a gap."""
    objective = baseline = None
    if letter == 'A': objective, baseline = output['value'], output['baseline']['value']
    if letter == 'B':
        reach = [x for x in output['targets'].values() if x['status']=='reachable']
        objective = sum(x['cost'] for x in reach) if reach else None
        baseline = sum(x['fewest_hops_cost'] for x in reach) if reach else None
    if letter == 'C': objective, baseline = output['max_value'], output['baseline_value_greedy']
    if letter == 'D': objective = output['mean_wait_ticks']
    if letter == 'E': objective = output['huffman']['encoded_bits']; baseline = output['huffman']['fixed_width_bits']
    if letter == 'F': objective = output['cable_total']
    if letter == 'G': objective, baseline = output['matrix_chain']['min_scalar_multiplies'], output['matrix_chain']['left_fold_baseline']
    if letter == 'H': objective, baseline = output['tour']['length'], output['tour']['nearest_neighbour_baseline']
    if letter == 'I': objective = output['closest_pair_squared_distance']
    # Meaning depends on metric's direction; percentage of baseline improvement.
    gap = None
    if baseline is not None and baseline > 0 and objective is not None:
        gap = round(100 * abs(objective - baseline) / baseline, 6)
    return objective, baseline, gap


def benchmark(cases, outdir, modules='ABCDEFGHI', repeats=1, resume=False):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    target = outdir / 'results.csv'
    rows = []
    if resume and target.is_file():
        with target.open(newline='', encoding='utf-8') as f:
            rows = list(csv.DictReader(f))
    else:
        with target.open('w', newline='', encoding='utf-8') as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()
    seen = {(r['case_id'], r['module'], int(r['run'])) for r in rows}
    for cid, case in sorted(cases.items()):
        for letter in modules:
            for run in range(1, repeats+1):
                if (cid, letter, run) in seen: continue
                gc.collect()
                # Read resident set size (RSS) by sampling in a parallel thread;
                # sampling has low overhead and is available on Windows and Linux.
                proc = psutil.Process()
                baseline_rss = proc.memory_info().rss
                peak_rss = [baseline_rss]
                stop = threading.Event()
                def sample_rss():
                    while not stop.wait(0.01):
                        try:
                            peak_rss[0] = max(peak_rss[0], proc.memory_info().rss)
                        except (psutil.NoSuchProcess, psutil.AccessDenied): break
                watcher = threading.Thread(target=sample_rss, daemon=True)
                watcher.start()
                start = perf_counter_ns()
                try:
                    res = MODULES[letter](case, wave=0) if letter in 'BF' else MODULES[letter](case)
                    status = res.get('status', 'completed')
                    objective, baseline, gap = compact_result(letter, res)
                except Exception as error:
                    status = 'ERROR: ' + type(error).__name__ + ': ' + str(error)
                    objective = baseline = gap = None
                duration = (perf_counter_ns()-start)/1e9
                peak_rss[0] = max(peak_rss[0], proc.memory_info().rss)
                stop.set(); watcher.join(timeout=1)
                peak = peak_rss[0]
                row = dict(case_id=cid, tier=case['cases']['tier'], scenario=case['cases']['scenario'],
                           module=letter, run=run, seconds=round(duration, 8), peak_rss_bytes=peak,
                           status=status, objective=objective, baseline=baseline, gap_percent=gap)
                rows.append(row)
                with target.open('a', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=FIELDS); writer.writerow(row)
                print(f'{cid} {letter} {duration:.4f}s {status}', flush=True)
    meta = {'python': sys.version, 'platform': platform.platform(), 'repeats': repeats,
            'cases': sorted(cases), 'modules': modules,
            'timing': 'perf_counter_ns; untraced first algorithm execution, workbook loading excluded',
            'memory': 'sampled process resident set size (RSS), 10ms polling; includes loaded workbook; coarse for fast calls'}
    (outdir / 'environment.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workbook', default='cases.xlsx')
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--cases', nargs='+')
    group.add_argument('--all', action='store_true')
    p.add_argument('--modules', default='ABCDEFGHI')
    p.add_argument('--repeats', type=int, default=1)
    p.add_argument('--out', default='results/phase2')
    p.add_argument('--resume', action='store_true', help='Skip existing case/module/run records in results.csv')
    args = p.parse_args()
    if args.repeats < 1: p.error('--repeats must be positive')
    cases = load_cases(args.workbook, args.cases)
    rows = benchmark(cases, args.out, args.modules.upper(), args.repeats, args.resume)
    print(f'Wrote {len(rows)} rows to {Path(args.out) / "results.csv"}')
    if any(str(r['status']).startswith('ERROR') for r in rows): raise SystemExit(1)

if __name__ == '__main__': main()
