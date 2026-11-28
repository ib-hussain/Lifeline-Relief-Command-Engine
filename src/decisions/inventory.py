"""A: 0/1 knapsack, exact integer-capacity DP and ratio-greedy baseline."""
from functools import cmp_to_key


def _ratio_cmp(a, b):
    z = a['value'] * b['weight'] - b['value'] * a['weight']
    return (-1 if z > 0 else 1) if z else (a['crate_id'] > b['crate_id']) - (a['crate_id'] < b['crate_id'])


def ratio_greedy(crates, capacity):
    selected, used, value = [], 0, 0
    for c in sorted(crates, key=cmp_to_key(_ratio_cmp)):
        if used + c['weight'] <= capacity:
            selected.append(c['crate_id']); used += c['weight']; value += c['value']
    return {'crate_ids': selected, 'weight': used, 'value': value}


def solve(case):
    crates = case['crates']; capacity = case['cases']['capacity']
    if capacity < 0 or any(c['weight'] <= 0 for c in crates):
        raise ValueError('Invalid capacity or crate weight')
    dp = [0] * (capacity + 1)
    # One byte per (item, capacity) permits reconstruction without retaining
    # a full Python-integer DP matrix. A tie never overwrites an earlier choice.
    take = []
    for crate in crates:
        w, v = crate['weight'], crate['value']
        row = bytearray(capacity + 1)
        for cap in range(capacity, w - 1, -1):
            cand = dp[cap - w] + v
            if cand > dp[cap]:
                dp[cap] = cand
                row[cap] = 1
        take.append(row)
    cap = capacity; chosen = []
    for i in range(len(crates) - 1, -1, -1):
        if take[i][cap]:
            chosen.append(crates[i]['crate_id']); cap -= crates[i]['weight']
    chosen.reverse()
    selection = set(chosen)
    weight = sum(c['weight'] for c in crates if c['crate_id'] in selection)
    value = sum(c['value'] for c in crates if c['crate_id'] in selection)
    assert weight <= capacity and value == dp[capacity]
    return {'algorithm': 'exact_01_capacity_dp', 'status': 'optimal',
            'capacity': capacity, 'value': value, 'weight': weight,
            'crate_ids': chosen, 'baseline': ratio_greedy(crates, capacity),
            'complexity': 'O(nW) time and O(nW) decision bits + O(W) DP memory'}
