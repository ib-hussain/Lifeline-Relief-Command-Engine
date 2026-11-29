"""H: SAT, ration subset sum, Manhattan TSP, sensor vertex cover.

Exact S-tier TSP and vertex cover. Larger instances use explicit heuristics;
no heuristic is labelled optimal, and failure to find a witness is 'unknown'.
"""
from __future__ import annotations
from math import inf
from time import monotonic


def sat_solver(rules, nvars, node_limit=120000, time_limit=5.0):
    clauses = [tuple(r[k] for k in ('lit_1', 'lit_2', 'lit_3')) for r in rules]
    nodes = 0; deadline = monotonic() + time_limit
    def search(assignment):
        nonlocal nodes
        nodes += 1
        if nodes > node_limit or monotonic() > deadline:
            raise TimeoutError('DPLL node or time budget exceeded')
        pending = clauses
        while True:
            changed = False; remain = []
            for clause in pending:
                unsettled = []
                satisfied = False
                for lit in clause:
                    var = abs(lit)
                    if var in assignment:
                        if bool(assignment[var]) == (lit > 0):
                            satisfied = True; break
                    else: unsettled.append(lit)
                if satisfied: continue
                if not unsettled: return None
                if len(unsettled) == 1:
                    lit = unsettled[0]; var, val = abs(lit), int(lit > 0)
                    if var in assignment and assignment[var] != val: return None
                    if var not in assignment: assignment[var] = val; changed = True
                remain.append(clause)
            pending = remain
            if not changed: break
        if not pending:
            solution = {i: assignment.get(i, 0) for i in range(1, nvars+1)}
            return solution
        scores = {}
        for clause in pending:
            for lit in clause:
                var = abs(lit)
                if var not in assignment:
                    scores[var] = scores.get(var, 0) + 1
        chosen = max(scores, key=lambda var: (scores[var], -var))
        for choice in (1, 0):
            branch = assignment.copy(); branch[chosen] = choice
            solution = search(branch)
            if solution is not None: return solution
        return None
    try:
        found = search({})
        status = 'satisfiable' if found is not None else 'unsatisfiable'
    except TimeoutError:
        found, status = None, 'unknown_budget_exceeded'
    if found is not None:
        assert all(any((found[abs(lit)] == int(lit > 0)) for lit in clause) for clause in clauses)
    return {'status': status, 'nodes': nodes,
            'assignment': [{'switch': i, 'value': found[i]} for i in range(1, nvars+1)] if found is not None else None}


def ration_subset(items, target):
    """Exact 0/1 subset sum with parent reconstruction, O(nT) worst time/memory."""
    previous = {0: None}
    for item in items:
        value, ix = item['value'], item['item']
        # Snapshot guarantees that each ration is selected at most once.
        updates = {}
        for subtotal in list(previous):
            new = subtotal + value
            if new <= target and new not in previous and new not in updates:
                updates[new] = (subtotal, ix)
        previous.update(updates)
        if target in previous: break
    if target not in previous:
        return {'status': 'infeasible', 'item_ids': None}
    selected = []; cur = target
    while cur:
        cur, item_id = previous[cur][0], previous[cur][1]
        selected.append(item_id)
    selected.reverse()
    return {'status': 'optimal', 'item_ids': selected, 'total': target}


def mdist(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])


def tour_length(points, route):
    return sum(mdist(points[route[i]], points[route[(i+1) % len(route)]]) for i in range(len(route)))


def tsp_exact(points):
    """Held-Karp with parent links. Exponential: only run for n <= 11."""
    n = len(points)
    if n > 11: raise ValueError('TSP exact method restricted to at most 11 sites')
    distance = [[mdist(a, b) for b in points] for a in points]
    dp = {}; parent = {}
    for j in range(1, n): dp[(1 << (j-1), j)] = distance[0][j]
    for mask in range(1, 1 << (n-1)):
        for j in range(1, n):
            if not mask & (1 << (j-1)) or (mask, j) not in dp: continue
            available = ((1 << (n-1))-1) ^ mask
            k = 1
            while available:
                if available & 1:
                    newmask = mask | (1 << (k-1))
                    cand = dp[(mask, j)] + distance[j][k]
                    if cand < dp.get((newmask, k), inf):
                        dp[(newmask, k)] = cand; parent[(newmask, k)] = j
                k += 1; available >>= 1
    mask = (1 << (n-1)) - 1
    last = min(range(1, n), key=lambda j: dp.get((mask, j), inf) + distance[j][0])
    best = dp[(mask, last)] + distance[last][0]
    reverse = []
    while mask:
        reverse.append(last)
        prev = parent.get((mask, last))
        mask ^= (1 << (last-1))
        if prev is None: break
        last = prev
    return best, [0] + reverse[::-1]


def tsp_heuristic(points, max_passes=4):
    n = len(points); remaining = set(range(1, n)); route = [0]
    while remaining:
        u = route[-1]
        nxt = min(remaining, key=lambda j: (mdist(points[u], points[j]), j))
        route.append(nxt); remaining.remove(nxt)
    original = tour_length(points, route)
    # 2-opt: only improve; do not claim global optimality.
    for _ in range(max_passes):
        improved = False
        for i in range(1, n - 1):
            for j in range(i+1, n):
                # Recalculate both endpoints after each reversal: route[i]
                # can change during this inner loop. Keeping it cached can
                # accept a worsening move based on a stale edge length.
                a, b = route[i-1], route[i]
                c, d = route[j], route[(j+1) % n]
                if mdist(points[a], points[c]) + mdist(points[b], points[d]) < mdist(points[a], points[b]) + mdist(points[c], points[d]):
                    route[i:j+1] = reversed(route[i:j+1]); improved = True
        if not improved: break
    return tour_length(points, route), route, original


def vertex_cover_exact(n, edges):
    """Exhaustive minimum cover, restricted to small sensor graphs."""
    if n > 17: raise ValueError('exact cover restricted to <=17 nodes')
    best = list(range(n))
    for mask in range(1 << n):
        if mask.bit_count() >= len(best): continue
        if all((mask >> u & 1) or (mask >> v & 1) for u, v in edges):
            best = [i for i in range(n) if mask >> i & 1]
    return best


def vertex_cover_greedy(n, edges):
    remaining = set(tuple(sorted(e)) for e in edges)
    selected = set()
    while remaining:
        counts = [0] * n
        for u, v in remaining: counts[u] += 1; counts[v] += 1
        pick = max(range(n), key=lambda i: (counts[i], -i))
        if counts[pick] == 0: break
        selected.add(pick)
        remaining = {e for e in remaining if pick not in e}
    for node in sorted(selected, reverse=True):
        if all(u in selected-{node} or v in selected-{node} for u, v in edges):
            selected.remove(node)
    return sorted(selected)



def cover_at_most_k(edges, k, max_nodes=150000, time_limit=3.0):
    """Bounded edge-branching search for a size-k vertex cover witness.

    Returns a valid witness or None; None means *unknown*, not infeasible,
    if the node/time budget expires. Only used when greedy exceeds k.
    """
    remaining=frozenset(tuple(sorted(e)) for e in edges)
    deadline=monotonic()+time_limit; explored=[0]
    def dfs(uncovered,slots):
        explored[0]+=1
        if explored[0]>max_nodes or monotonic()>deadline: raise TimeoutError
        if not uncovered:return []
        if not slots:return None
        counts={}
        for u,v in uncovered:
            counts[u]=counts.get(u,0)+1;counts[v]=counts.get(v,0)+1
        top=max((counts[u]+counts[v],u,v) for u,v in uncovered)
        _,u,v=top
        for selected in sorted((u,v),key=lambda i:(-counts[i],i)):
            subset=frozenset(e for e in uncovered if selected not in e)
            found=dfs(subset,slots-1)
            if found is not None:return [selected]+found
        return None
    try:return dfs(remaining,k)
    except TimeoutError:return None


def solve(case):
    meta = case['cases']; tier = meta['tier']
    sat = sat_solver(case['safety_rules'], meta['safety_vars'])
    rations = ration_subset(case['rations'], meta['rations_target'])
    pts = [(r['x'], r['y']) for r in sorted(case['sites'], key=lambda r: r['site_no'])]
    if len(pts) <= 11:
        length, route = tsp_exact(pts); opt = True; nearest = tsp_heuristic(pts, 0)[2]
    else:
        length, route, nearest = tsp_heuristic(pts); opt = False
    edges = [(r['u'], r['v']) for r in case['sensor_edges']]
    exact_cover = meta['sensor_nodes'] <= 17
    cover = (vertex_cover_exact(meta['sensor_nodes'], edges) if exact_cover else
             vertex_cover_greedy(meta['sensor_nodes'], edges))
    if len(cover)>meta['sensor_k']:
        improved=cover_at_most_k(edges,meta['sensor_k'])
        if improved is not None:
            cover=sorted(improved)
    valid_cover = all(u in cover or v in cover for u, v in edges)
    assert valid_cover and len(route) == len(pts) and len(set(route)) == len(pts)
    return {'algorithm': 'dpll_subset_sum_held_karp_or_2opt_vertex_cover',
            'status': 'completed_with_explicit_heuristics' if not opt else 'completed',
            'safety_3sat': sat, 'rations_subset': rations,
            'tour': {'status': 'optimal' if opt else 'heuristic_upper_bound',
                     'length': length, 'site_order': route, 'nearest_neighbour_baseline': nearest},
            'sensor_cover': {'status': 'optimal' if exact_cover else 'valid_witness_not_proven_minimum',
                             'nodes': cover, 'count': len(cover), 'requested_k': meta['sensor_k'],
                             'within_k': len(cover) <= meta['sensor_k'],
                             'conclusion': 'feasible_witness' if len(cover) <= meta['sensor_k'] else 'unknown_no_witness_found'}}
