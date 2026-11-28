"""B: active-road reachability/BFS and directed-destination-cost Dijkstra."""
from collections import deque
import heapq
from math import inf


def solve(case, wave=0):
    locations, roads = case['locations'], case['roads']
    n = len(locations)
    if not n: raise ValueError('No locations')
    penalties = {p['loc_id']: p['penalty'] for p in locations}
    blocked = {w['road_no'] for w in case['waves'] if w['wave_no'] == wave} if wave is not None else set()
    adj = [[] for _ in range(n)]
    for road in roads:
        if road['road_no'] in blocked: continue
        u, v = road['u'], road['v']
        adj[u].append((v, road['minutes'])); adj[v].append((u, road['minutes']))
    for a in adj: a.sort()
    hops = [-1] * n; hops[0] = 0
    q = deque([0]); bfs_order = [0]; bfs_parent = [-1] * n
    while q:
        u = q.popleft()
        for v, m in adj[u]:
            if hops[v] == -1:
                hops[v] = hops[u] + 1; bfs_parent[v] = u
                bfs_order.append(v); q.append(v)
    costs = [inf] * n; costs[0] = 0; parent = [-1] * n; heap = [(0, 0)]
    while heap:
        cost, u = heapq.heappop(heap)
        if cost != costs[u]: continue
        for v, minutes in adj[u]:
            trial = cost + minutes + penalties[v]
            if trial < costs[v]:
                costs[v] = trial; parent[v] = u; heapq.heappush(heap, (trial, v))
    # Compare among *all* fewest-hop routes, not merely first BFS parent.
    fewest_cost = [inf] * n; fewest_cost[0] = 0; fewest_parent = [-1] * n
    for u in bfs_order:
        for v, m in adj[u]:
            if hops[v] == hops[u] + 1 and fewest_cost[u] + m + penalties[v] < fewest_cost[v]:
                fewest_cost[v] = fewest_cost[u] + m + penalties[v]; fewest_parent[v] = u

    def path(previous, target):
        if target != 0 and previous[target] == -1: return None
        out = [target]
        while out[-1] != 0:
            out.append(previous[out[-1]])
        return list(reversed(out))

    targets = [case['cases'][f'target_{i}'] for i in range(3)]
    routes = {}
    for target in targets:
        if hops[target] == -1:
            routes[str(target)] = {'status': 'unreachable', 'cheapest_path': None, 'fewest_hops_path': None}
        else:
            routes[str(target)] = {'status': 'reachable', 'cheapest_path': path(parent, target),
                 'cost': costs[target], 'fewest_hops_path': path(fewest_parent, target),
                 'fewest_hops': hops[target], 'fewest_hops_cost': fewest_cost[target]}
    return {'algorithm': 'bfs_plus_heap_dijkstra', 'status': 'optimal', 'wave': wave,
            'blocked_road_count': len(blocked), 'reachable_count': sum(h >= 0 for h in hops),
            'reachable_locations': [i for i, h in enumerate(hops) if h >= 0], 'targets': routes}
