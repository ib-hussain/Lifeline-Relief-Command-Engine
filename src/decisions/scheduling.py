"""C: unweighted interval scheduling and weighted interval DP; touch is allowed."""
from bisect import bisect_right


def solve(case):
    intervals = sorted(case['windows'], key=lambda r: (r['finish'], r['start'], r['window_id']))
    chosen_count, last = [], -1
    for w in intervals:
        if w['start'] >= last:
            chosen_count.append(w['window_id']); last = w['finish']
    finish = [w['finish'] for w in intervals]
    dp = [0] * (len(intervals) + 1); pred = [0] * len(intervals)
    for i, w in enumerate(intervals, 1):
        pred[i - 1] = bisect_right(finish, w['start'], 0, i - 1)
        dp[i] = max(dp[i - 1], w['value'] + dp[pred[i - 1]])
    chosen_value, i = [], len(intervals)
    while i:
        if dp[i - 1] >= intervals[i-1]['value'] + dp[pred[i-1]]:
            i -= 1
        else:
            chosen_value.append(intervals[i-1]['window_id']); i = pred[i-1]
    chosen_value.reverse()
    # Baseline: choose the highest-value compatible window next; value-greedy
    # is feasible but does not guarantee an optimum.
    from bisect import bisect_left
    baseline_starts = []; baseline_finish = []; baseline_total = 0
    for w in sorted(intervals, key=lambda x: (-x['value'], x['finish'], x['window_id'])):
        k = bisect_left(baseline_starts, w['start'])
        before_ok = k == 0 or baseline_finish[k-1] <= w['start']
        after_ok = k == len(baseline_starts) or w['finish'] <= baseline_starts[k]
        if before_ok and after_ok:
            baseline_starts.insert(k, w['start'])
            baseline_finish.insert(k, w['finish'])
            baseline_total += w['value']
    return {'algorithm': 'earliest_finish_and_weighted_interval_dp', 'status': 'optimal',
            'max_count': len(chosen_count), 'count_window_ids': chosen_count,
            'max_value': dp[-1], 'value_window_ids': chosen_value,
            'baseline_value_greedy': baseline_total,
            'complexity': 'O(n log n) time, O(n) space'}
