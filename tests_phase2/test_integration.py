"""Independent cross-module and reference properties on the real 50-case workbook."""
import heapq
import unittest
from math import inf
from src.data_layer import load_cases
from src.decisions import routes, network, geometry, radio, inventory
from src.engine import run_case
from src.validation import validate_workbook


def reference_prim(case, wave=0):
    n=len(case['locations'])
    excluded={w['road_no'] for w in case['waves'] if w['wave_no']==wave}
    adj=[[] for _ in range(n)]
    for r in case['roads']:
        if r['road_no'] in excluded:continue
        u,v=r['u'],r['v']
        adj[u].append((r['cable'],v)); adj[v].append((r['cable'],u))
    seen=set(); pq=[(0,0)];total=0
    while pq:
        cost,u=heapq.heappop(pq)
        if u in seen:continue
        seen.add(u);total+=cost
        for wt,v in adj[u]:
            if v not in seen:heapq.heappush(pq,(wt,v))
    return total,len(seen)


class TestIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_cases('cases.xlsx')

    def test_all_cases_mst_matches_independent_prim(self):
        for cid,case in self.data.items():
            with self.subTest(case=cid):
                got=network.solve(case,0); cost,n=reference_prim(case)
                self.assertEqual(got['cable_total'],cost)
                self.assertEqual(got['reachable_count'],n)
                self.assertEqual(got['reachable_locations'],routes.solve(case,0)['reachable_locations'])

    def test_all_cases_closest_pair_matches_brute_force(self):
        for cid,case in self.data.items():
            with self.subTest(case=cid):
                pts=[(s['x'],s['y'],s['site_no']) for s in case['sites']]
                distance,pair=geometry.closest_pair(pts)
                expected=min(((geometry.distance_sq(a,b),tuple(sorted((a[2],b[2]))))
                             for i,a in enumerate(pts) for b in pts[i+1:]))
                self.assertEqual((distance,pair),expected)

    def test_queue_recommendation_output(self):
        for cid in ('18-00','18-20','18-47'):
            with self.subTest(case=cid):
                c=self.data[cid]; record=run_case(c,modules='ABCDF',wave=0,strict=True)
                self.assertEqual(record['failed_modules'],[])
                self.assertTrue(record['integration_checks']['routing_and_cable_reachability_match'])
                recommendation=record['operational_recommendation']['recommendations']
                self.assertLessEqual(recommendation['load']['weight'],c['cases']['capacity'])
                self.assertIn('first_target',recommendation)

    def test_validation_layer(self):
        passed = validate_workbook('cases.xlsx')
        self.assertTrue(passed['valid'])
        with self.assertRaises(ValueError):
            validate_workbook('validator/tests/broken_18-03_1_V1.xlsx', partial=True)

    def test_invalid_module_rejected(self):
        with self.assertRaises(ValueError):
            run_case({'cases':{'case_id':'18-00','tier':'S','scenario':1}},modules='Z')

    def test_kmp_counts_all_patterns_small_cases(self):
        for cid in ('18-00','18-01','18-02'):
            with self.subTest(case=cid):
                out=radio.solve(self.data[cid]);self.assertTrue(all(p['matches_stored_claim'] for p in out['patterns']))
                self.assertEqual(out['edit_distance'],sum(x['op']!='equal' for x in out['edit_script']))

if __name__=='__main__':unittest.main()
