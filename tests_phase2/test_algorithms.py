"""Independent module checks against hand-computable instances and invariants."""
import unittest
from src.decisions import inventory, routes, scheduling, queue, radio, network, chains, geometry, hard


class TestExamples(unittest.TestCase):
    def test_inventory_knapsack_and_greedy_trap(self):
        c={'cases': {'capacity': 6}, 'crates': [
           {'crate_id': 1, 'weight': 4, 'value': 7},
           {'crate_id': 2, 'weight': 3, 'value': 6},
           {'crate_id': 3, 'weight': 3, 'value': 6}]}
        out=inventory.solve(c)
        self.assertEqual(out['value'],12)
        self.assertEqual(out['weight'],6)

    def test_route_hops_are_not_cheapest(self):
        c={'cases':{'target_0':2,'target_1':1,'target_2':3},
           'locations':[{'loc_id':i,'penalty':(6 if i==2 else 0)} for i in range(4)],
           'roads':[{'road_no':0,'u':0,'v':2,'minutes':50},
                    {'road_no':1,'u':0,'v':1,'minutes':1},
                    {'road_no':2,'u':1,'v':2,'minutes':1},
                    {'road_no':3,'u':0,'v':3,'minutes':1}], 'waves':[]}
        out=routes.solve(c,None)
        self.assertEqual(out['targets']['2']['fewest_hops'],1)
        self.assertEqual(out['targets']['2']['cheapest_path'],[0,1,2])
        self.assertEqual(out['targets']['2']['cost'],8)

    def test_weighted_intervals_touch(self):
        c={'windows':[{'window_id':1,'start':0,'finish':2,'value':4},
                      {'window_id':2,'start':2,'finish':4,'value':7},
                      {'window_id':3,'start':0,'finish':4,'value':10}]}
        o=scheduling.solve(c)
        self.assertEqual(o['max_count'],2)
        self.assertEqual(o['max_value'],11)

    def test_queue_stable_and_idle(self):
        c={'incidents':[{'alarm_id':1,'tick':0,'priority':2},
                        {'alarm_id':2,'tick':0,'priority':3},
                        {'alarm_id':3,'tick':9,'priority':5}]}
        o=queue.solve(c)
        self.assertEqual([x['alarm_id'] for x in o['releases']],[2,1,3])
        self.assertEqual([x['tick'] for x in o['releases']],[0,1,9])

    def test_kmp_overlap_edit_and_huffman(self):
        self.assertEqual(radio.kmp('ABABA','ABA'),[0,2])
        d,steps=radio.edit_distance_script('kitten','sitting')
        self.assertEqual(d,3)
        self.assertEqual(''.join(x['to'] for x in steps),'sitting')
        codes,bits=radio.huffman_codes('AAAABBBCC')
        self.assertEqual(bits,sum('AAAABBBCC'.count(s)*len(v) for s,v in codes.items()))
        self.assertTrue(all(not a.startswith(b) for k,a in codes.items() for j,b in codes.items() if k!=j))

    def test_cable_mst_uses_cable_not_minutes(self):
        c={'locations':[{'loc_id':i} for i in range(3)], 'waves':[],
           'roads':[{'road_no':0,'u':0,'v':1,'cable':1,'minutes':100},
                    {'road_no':1,'u':1,'v':2,'cable':1,'minutes':100},
                    {'road_no':2,'u':0,'v':2,'cable':8,'minutes':1}]}
        o=network.solve(c,None)
        self.assertEqual(o['cable_total'],2)
        self.assertEqual(len(o['road_nos']),2)

    def test_matrix_chain_and_rod_cutting(self):
        c={'pipeline_dims':[{'idx':i,'dim':x} for i,x in enumerate([10,30,5,60])],
           'drum_prices':[{'length':i,'price':x} for i,x in enumerate([2,5,7,8],1)]}
        o=chains.solve(c)
        self.assertEqual(o['matrix_chain']['min_scalar_multiplies'],4500)
        self.assertEqual(o['drum']['max_revenue'],10)

    def test_closest_pair_and_karatsuba(self):
        pts=[(0,0,0),(20,20,1),(0,1,2),(20,24,3)]
        self.assertEqual(geometry.closest_pair(pts),(1,(0,2)))
        for x in (0,1,9999,12345678912345,2**256+123):
            for y in (0,1,56789,2**128+111):
                self.assertEqual(geometry.karatsuba(x,y),x*y)

    def test_hard_exact_and_unsat(self):
        self.assertEqual(hard.sat_solver([{'lit_1':1,'lit_2':1,'lit_3':1},
                          {'lit_1':-1,'lit_2':-1,'lit_3':-1}],1)['status'],'unsatisfiable')
        self.assertEqual(hard.ration_subset([{'item':0,'value':3},{'item':1,'value':5}],8)['item_ids'],[0,1])
        self.assertEqual(hard.tsp_exact([(0,0),(0,1),(1,1),(1,0)])[0],4)
        self.assertEqual(len(hard.vertex_cover_exact(3,[(0,1),(1,2)])),1)


if __name__=='__main__':unittest.main()
