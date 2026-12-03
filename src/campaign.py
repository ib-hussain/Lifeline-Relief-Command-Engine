"""Seven-day relief campaign (Project Statement 7.4) connecting modules A, B, C, D.

    python -m src.campaign                         # five default cases
    python -m src.campaign --cases 18-48 --output results/campaign.json

Every change lasts for its own day only ("change to the world of that day").
Each day: change the world -> is the destination reachable? -> route (B)
-> load (A, only if the trip is made, days 1-6) -> windows (C) -> alarms (D).
Every decision is checked independently and compared with a simple baseline.
"""
import argparse
import json
from bisect import insort
from collections import deque
from pathlib import Path

from src.data_layer import load_cases
from src.decisions import inventory, queue, routes, scheduling

# 18-40 is tier L (its closures cut off a target); 18-47 and 18-48 are traps.
DEFAULT_CASES = ['18-03', '18-25', '18-40', '18-47', '18-48']
ALL_WAVES = 'all'
# day: (event, closed roads, target number, {category: value multiplier}, extra alarm priority)
CALENDAR = {
    1: ('Normal', None, 0, {}, None),
    2: ('Storm', 0, 1, {3: 2}, 9),
    3: ('Food shortage', 1, 2, {0: 2}, None),
    4: ('Dangerous area', 2, 0, {}, None),
    5: ('Medical emergency', 3, 1, {2: 3}, 10),
    6: ('Flood', ALL_WAVES, 2, {}, None),
    7: ('Evacuation', ALL_WAVES, 0, {}, None),
}


def build_day(case, day):
    """Copy of the case as the world looks on `day`; the original is never modified."""
    event, wave, target_no, multipliers, extra_priority = CALENDAR[day]
    world = dict(case)
    if wave is None:
        closed = set()
    elif wave == ALL_WAVES:
        closed = {w['road_no'] for w in case['waves']}
    else:
        number = wave % len({w['wave_no'] for w in case['waves']})
        closed = {w['road_no'] for w in case['waves'] if w['wave_no'] == number}
    world['waves'] = [{'wave_no': 0, 'road_no': r} for r in sorted(closed)]   # today's closures
    # Multipliers are whole numbers, so floor(base * multiplier) is exact.
    world['crates'] = [dict(c, value=c['value'] * multipliers.get(c['cat'], 1)) for c in case['crates']]
    if event == 'Storm':                                # ceil(1.5 * minutes) with integers
        world['roads'] = [dict(r, minutes=(3 * r['minutes'] + 1) // 2) for r in case['roads']]
    if event == 'Dangerous area':
        world['locations'] = [dict(p, penalty=p['penalty'] * 2 if p['penalty'] >= 2 else p['penalty'])
                              for p in case['locations']]
    if extra_priority is not None:
        new_id = max(a['alarm_id'] for a in case['incidents']) + 1
        world['incidents'] = case['incidents'] + [
            {'alarm_id': new_id, 'tick': 0, 'priority': extra_priority}]
    world['windows'] = [w for w in case['windows'] if (w['window_id'] + day) % 5 != 0]
    return world, closed, case['cases'][f'target_{target_no}']


# ------------------------------------------------------------------ baselines

def open_roads(world, closed):
    return {(min(r['u'], r['v']), max(r['u'], r['v'])): r['minutes']
            for r in world['roads'] if r['road_no'] not in closed}


def route_cost(world, closed, path):
    """Cost recomputed from the roads; None if a step uses a closed or missing road."""
    roads = open_roads(world, closed)
    penalty = {p['loc_id']: p['penalty'] for p in world['locations']}
    total = 0
    for u, v in zip(path, path[1:]):
        minutes = roads.get((min(u, v), max(u, v)))
        if minutes is None:
            return None
        total += minutes + penalty[v]
    return total


def bfs_route(world, closed, target):
    """The statement's fewest-roads route: level by level, neighbours in ascending id."""
    adj = [[] for _ in world['locations']]
    for u, v in open_roads(world, closed):
        adj[u].append(v)
        adj[v].append(u)
    parent = {0: None}
    pending = deque([0])
    while pending:
        u = pending.popleft()
        for v in sorted(adj[u]):
            if v not in parent:
                parent[v] = u
                pending.append(v)
    if target not in parent:
        return None
    path = [target]
    while path[-1] != 0:
        path.append(parent[path[-1]])
    return path[::-1]


def sorted_list_queue(alarms):
    """Baseline D: sorted list with insertion. Also the reference for the release order."""
    alarms = sorted(alarms, key=lambda a: (a['tick'], a['alarm_id']))
    pending, released, shifts, i, t = [], [], 0, 0, 0
    while i < len(alarms) or pending:
        while i < len(alarms) and alarms[i]['tick'] <= t:
            key = (-alarms[i]['priority'], alarms[i]['tick'], alarms[i]['alarm_id'])
            insort(pending, key)
            shifts += len(pending) - 1 - pending.index(key)
            i += 1
        if pending:
            released.append((t, pending.pop(0)[2]))
            shifts += len(pending)
        t += 1
    return released, shifts


def urgent_wait(alarms, releases):
    """Mean wait of priority 9-10 alarms. releases: [(tick, alarm_id)]."""
    info = {a['alarm_id']: a for a in alarms}
    waits = [t - info[i]['tick'] for t, i in releases if info[i]['priority'] >= 9]
    return round(sum(waits) / len(waits), 2) if waits else 0


def fifo_queue(alarms):
    """Rule of thumb: answer alarms in arrival order."""
    t, out = 0, []
    for a in sorted(alarms, key=lambda a: (a['tick'], a['alarm_id'])):
        t = max(t, a['tick'])
        out.append((t, a['alarm_id']))
        t += 1
    return out


# ------------------------------------------------------------------ one day

def run_day(case, day):
    world, closed, target = build_day(case, day)
    out = {'day': day, 'event': CALENDAR[day][0], 'checks': {}, 'decisions': {}, 'baseline': {}}
    out['input'] = {'destination': target, 'closed_roads': len(closed),
                    'open_roads': len(world['roads']) - len(closed), 'capacity': case['cases']['capacity'],
                    'crates': len(world['crates']), 'windows_available': len(world['windows']),
                    'alarms': len(world['incidents'])}
    checks, made, base = out['checks'], out['decisions'], out['baseline']

    # B: is the destination reachable, and by which route?
    trip = routes.solve(world, wave=0)['targets'][str(target)]
    reachable = trip['status'] == 'reachable'
    simple = bfs_route(world, closed, target)
    checks['reachability_agrees_with_bfs'] = reachable == (simple is not None)
    if reachable:
        path, cost = trip['cheapest_path'], trip['cost']
        made['route'] = {'status': 'made', 'path': path, 'cost': cost}
        if day != 7:                                    # day 7 is one-way
            made['route']['return_cost'] = route_cost(world, closed, path[::-1])
        base['bfs_route_cost'] = route_cost(world, closed, simple) if simple else None
        checks['route_ends_correct'] = path[0] == 0 and path[-1] == target
        checks['route_uses_open_roads_and_cost_matches'] = route_cost(world, closed, path) == cost
        checks['route_not_worse_than_bfs'] = simple is not None and cost <= base['bfs_route_cost']
    else:
        made['route'] = {'status': 'skipped', 'reason': 'destination unreachable'}

    # A: load only if the trip is made, and never on day 7
    if reachable and day != 7:
        load = inventory.solve(world)
        crates = {c['crate_id']: c for c in world['crates']}
        ids = load['crate_ids']
        made['load'] = {'crate_ids': ids, 'weight': load['weight'], 'value': load['value']}
        base['greedy_load_value'] = load['baseline']['value']
        checks['load_distinct_and_within_capacity'] = (
            len(set(ids)) == len(ids) and sum(crates[i]['weight'] for i in ids) <= case['cases']['capacity'])
        checks['load_value_matches'] = sum(crates[i]['value'] for i in ids) == load['value']
        checks['load_not_worse_than_greedy'] = load['value'] >= load['baseline']['value']
    else:
        made['load'] = {'status': 'no loading', 'reason': 'evacuation' if day == 7 else 'trip skipped'}

    # C: rescue windows
    plan = scheduling.solve(world)
    windows = {w['window_id']: w for w in world['windows']}
    made['windows'] = {'ids': plan['value_window_ids'], 'value': plan['max_value'],
                       'max_count': plan['max_count']}
    base['greedy_window_value'] = plan['baseline_value_greedy']

    def compatible(ids):
        if not all(i in windows for i in ids):
            return False
        spans = sorted((windows[i]['start'], windows[i]['finish']) for i in ids)
        return all(a[1] <= b[0] for a, b in zip(spans, spans[1:]))
    checks['windows_available_and_compatible'] = (compatible(plan['value_window_ids'])
                                                  and compatible(plan['count_window_ids']))
    checks['windows_value_matches'] = (
        sum(windows[i]['value'] for i in plan['value_window_ids'] if i in windows) == plan['max_value'])
    checks['windows_not_worse_than_greedy'] = plan['max_value'] >= plan['baseline_value_greedy']

    # D: alarms
    service = queue.solve(world)
    releases = [(r['tick'], r['alarm_id']) for r in service['releases']]
    reference, shifts = sorted_list_queue(world['incidents'])
    made['alarms'] = {'released': len(releases), 'first_ten': [i for _, i in releases[:10]],
                      'max_waiting': service['max_pending_before_service'],
                      'urgent_mean_wait': urgent_wait(world['incidents'], releases)}
    base['fifo_urgent_mean_wait'] = urgent_wait(world['incidents'], fifo_queue(world['incidents']))
    base['sorted_list_shifts'] = shifts
    checks['release_order_matches_reference'] = releases == reference

    out['outcome'] = 'trip made' if reachable else 'trip skipped'
    out['all_checks_pass'] = all(checks.values())
    return out


def run_campaign(case):
    days = [run_day(case, d) for d in CALENDAR]
    made = [d for d in days if d['outcome'] == 'trip made']
    loaded = [d for d in days if 'value' in d['decisions']['load']]
    return {'case_id': case['cases']['case_id'], 'tier': case['cases']['tier'], 'days': days,
            'totals': {
                'trips_made': len(made), 'trips_skipped': len(days) - len(made),
                'route_cost': sum(d['decisions']['route']['cost'] for d in made),
                'baseline_route_cost': sum(d['baseline']['bfs_route_cost'] for d in made),
                'load_value': sum(d['decisions']['load']['value'] for d in loaded),
                'baseline_load_value': sum(d['baseline']['greedy_load_value'] for d in loaded),
                'window_value': sum(d['decisions']['windows']['value'] for d in days),
                'baseline_window_value': sum(d['baseline']['greedy_window_value'] for d in days)},
            'all_checks_pass': all(d['all_checks_pass'] for d in days)}


# ------------------------------------------------------------------ output

def short(ids, limit=12):
    return f'{ids}' if len(ids) <= limit else f'{ids[:limit]} ... ({len(ids)} in all)'


def show(result):
    print(f"\n===== Campaign on {result['case_id']} (tier {result['tier']}) =====")
    for d in result['days']:
        i, m, b = d['input'], d['decisions'], d['baseline']
        print(f"\nDay {d['day']}: {d['event']}")
        print(f"  Input    destination {i['destination']}, {i['closed_roads']} closed / {i['open_roads']} open roads, "
              f"capacity {i['capacity']}, {i['crates']} crates, {i['windows_available']} windows, {i['alarms']} alarms")
        if 'path' in m['route']:
            back = f", return {m['route']['return_cost']}" if 'return_cost' in m['route'] else ' (one-way)'
            print(f"  Route    cost {m['route']['cost']}{back} | BFS baseline {b['bfs_route_cost']} | {short(m['route']['path'])}")
        else:
            print(f"  Route    skipped: {m['route']['reason']}")
        if 'value' in m['load']:
            print(f"  Load     value {m['load']['value']}, weight {m['load']['weight']} | greedy baseline "
                  f"{b['greedy_load_value']} | crates {short(m['load']['crate_ids'])}")
        else:
            print(f"  Load     none: {m['load']['reason']}")
        print(f"  Windows  value {m['windows']['value']} | greedy baseline {b['greedy_window_value']} | "
              f"most windows {m['windows']['max_count']} | {short(m['windows']['ids'])}")
        print(f"  Alarms   {m['alarms']['released']} released, up to {m['alarms']['max_waiting']} waiting, urgent wait "
              f"{m['alarms']['urgent_mean_wait']} | FIFO {b['fifo_urgent_mean_wait']} | "
              f"sorted-list shifts {b['sorted_list_shifts']}")
        failed = [k for k, ok in d['checks'].items() if not ok]
        print(f"  Checks   {len(d['checks']) - len(failed)}/{len(d['checks'])} pass"
              + (f"  FAILED: {failed}" if failed else '') + f"  ->  {d['outcome']}")
    t = result['totals']
    print(f"\n  Total    trips {t['trips_made']} made, {t['trips_skipped']} skipped | route {t['route_cost']} vs "
          f"{t['baseline_route_cost']} | load {t['load_value']} vs {t['baseline_load_value']} | windows "
          f"{t['window_value']} vs {t['baseline_window_value']}")


def main(argv=None):
    p = argparse.ArgumentParser(description='LIFELINE seven-day campaign')
    p.add_argument('--workbook', default='cases.xlsx')
    p.add_argument('--cases', nargs='+', default=DEFAULT_CASES)
    p.add_argument('--output', help='Write the full JSON record to this path')
    args = p.parse_args(argv)
    cases = load_cases(args.workbook)
    unknown = [c for c in args.cases if c not in cases]
    if unknown:
        p.error(f"unknown case: {unknown}")
    results = []
    for cid in args.cases:
        result = run_campaign(cases[cid])
        show(result)
        results.append(result)
    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
        print(f'\nWrote {path}')
    return 0 if all(r['all_checks_pass'] for r in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
