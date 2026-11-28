"""F: Kruskal minimum spanning tree on the HQ-reachable active-road component."""
from collections import deque


def solve(case, wave=0):
    n = len(case['locations'])
    closed = {x['road_no'] for x in case['waves'] if x['wave_no'] == wave} if wave is not None else set()
    roads = [r for r in case['roads'] if r['road_no'] not in closed]
    adj = [[] for _ in range(n)]
    for r in roads:
        adj[r['u']].append(r['v']); adj[r['v']].append(r['u'])
    reachable = {0}; queue = deque([0])
    while queue:
        for v in adj[queue.popleft()]:
            if v not in reachable:
                reachable.add(v); queue.append(v)
    parent = list(range(n)); size = [1] * n
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def join(u, v):
        ru, rv = find(u), find(v)
        if ru == rv: return False
        if size[ru] < size[rv]: ru, rv = rv, ru
        parent[rv] = ru; size[ru] += size[rv]
        return True
    picked = []; cost = 0
    for r in sorted(roads, key=lambda x: (x['cable'], x['road_no'])):
        if r['u'] in reachable and r['v'] in reachable and join(r['u'], r['v']):
            picked.append(r['road_no']); cost += r['cable']
    assert len(picked) == len(reachable) - 1
    return {'algorithm': 'kruskal_dsu_hq_component', 'status': 'optimal', 'wave': wave,
            'reachable_count': len(reachable), 'reachable_locations': sorted(reachable),
            'cable_total': cost, 'road_nos': picked, 'excluded_closed': len(closed)}
