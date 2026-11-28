"""Fault injection should reject invalid input or return unambiguous statuses."""
import unittest
from src.decisions import inventory,radio,hard,routes,network


class TestFaults(unittest.TestCase):
    def test_bad_weight_rejected(self):
        with self.assertRaises(ValueError):
            inventory.solve({'cases':{'capacity':5},'crates':[{'crate_id':1,'weight':0,'value':9}]})

    def test_sat_infeasible_not_unknown(self):
        rules=[{'lit_1':s,'lit_2':s,'lit_3':s} for s in (1,-1)]
        self.assertEqual(hard.sat_solver(rules,1)['status'],'unsatisfiable')

    def test_unattainable_subset(self):
        self.assertEqual(hard.ration_subset([{'item':0,'value':4}],3)['status'],'infeasible')

    def test_missing_destination(self):
        c={'cases':{'target_0':1,'target_1':2,'target_2':3},
           'locations':[{'loc_id':i,'penalty':0} for i in range(4)],
           'roads':[{'road_no':0,'u':0,'v':1,'minutes':5,'cable':5}], 'waves':[]}
        o=routes.solve(c,None)
        self.assertEqual(o['targets']['2']['status'],'unreachable')
        self.assertEqual(network.solve(c,None)['reachable_count'],2)

    def test_kmp_near_miss_overlaps(self):
        self.assertEqual(radio.kmp('AAAAAAA','AAA'),[0,1,2,3,4])
        self.assertEqual(radio.kmp('AAAAAAA','AAAB'),[])


if __name__=='__main__':unittest.main()
