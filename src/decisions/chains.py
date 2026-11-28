"""G: exact matrix-chain parenthesisation and exact unbounded drum cutting."""


def solve(case):
    dimensions = [r['dim'] for r in sorted(case['pipeline_dims'], key=lambda r: r['idx'])]
    n = len(dimensions) - 1
    dp = [[0] * n for _ in range(n)]
    splits = [[-1] * n for _ in range(n)]
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            best, best_k = None, None
            for k in range(i, j):
                trial = dp[i][k] + dp[k+1][j] + dimensions[i] * dimensions[k+1] * dimensions[j+1]
                if best is None or trial < best:
                    best, best_k = trial, k
            dp[i][j], splits[i][j] = best, best_k
    def expression(i, j):
        if i == j: return f'M{i+1}'
        k = splits[i][j]
        return f'({expression(i, k)} x {expression(k+1, j)})'
    prices = {p['length']: p['price'] for p in case['drum_prices']}
    L = max(prices)
    revenue = [0] * (L + 1); first_cut = [0] * (L + 1)
    for length in range(1, L + 1):
        best = -1
        for cut in range(1, length + 1):
            candidate = prices[cut] + revenue[length - cut]
            if candidate > best:
                best, first_cut[length] = candidate, cut
        revenue[length] = best
    cuts = []; remaining = L
    while remaining:
        cuts.append(first_cut[remaining]); remaining -= cuts[-1]
    assert sum(cuts) == L and sum(prices[x] for x in cuts) == revenue[L]
    left_fold = 0; rows = dimensions[0]
    for k in range(1, n):
        left_fold += rows * dimensions[k] * dimensions[k+1]
    return {'algorithm': 'interval_dp_and_unbounded_rod_dp', 'status': 'optimal',
            'matrix_chain': {'stages': n, 'min_scalar_multiplies': dp[0][n-1],
                             'parenthesisation': expression(0, n-1), 'left_fold_baseline': left_fold},
            'drum': {'length': L, 'max_revenue': revenue[L], 'cut_lengths': cuts,
                     'uncut_baseline': prices[L]},
            'complexity': 'O(n^3 + L^2) time; O(n^2 + L) memory'}
