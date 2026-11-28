"""Verify independently reconstructed decisions against 20 tier-S workbook optima."""
import unittest
from src.data_layer import load_cases
from src.decisions import inventory,scheduling,chains,hard,radio
from src.engine import run_case


class TestTierSClaims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=load_cases('cases.xlsx',[f'18-{i:02d}' for i in range(20)])

    def test_all_s_claims(self):
        for cid, case in self.cases.items():
            with self.subTest(case=cid):
                claim=case['claims'][0]
                a=inventory.solve(case)
                c=scheduling.solve(case)
                g=chains.solve(case)
                h=hard.solve(case)
                self.assertEqual(a['value'],claim['cargo_opt'])
                self.assertEqual(c['max_count'],claim['window_count_opt'])
                self.assertEqual(c['max_value'],claim['window_value_opt'])
                self.assertEqual(g['drum']['max_revenue'],claim['drum_opt'])
                self.assertEqual(h['tour']['length'],claim['tour_opt'])
                self.assertEqual(h['sensor_cover']['count'],claim['cover_min'])
                self.assertTrue(h['sensor_cover']['within_k'])
                self.assertEqual(h['safety_3sat']['status'],'satisfiable')
                self.assertEqual(h['rations_subset']['status'],'optimal')

    def test_radio_patterns_match_counts(self):
        for cid,case in list(self.cases.items())[:5]:
            with self.subTest(case=cid):
                o=radio.solve(case)
                self.assertTrue(all(p['matches_stored_claim'] for p in o['patterns']))
                self.assertTrue(o['edit_bound_respected'])

    def test_full_integration_small(self):
        c=self.cases['18-00']
        o=run_case(c,strict=True)
        self.assertEqual(o['failed_modules'],[])
        self.assertTrue(o['integration_checks']['routing_and_cable_reachability_match'])
        self.assertEqual(len(o['successful_modules']),9)


if __name__=='__main__':unittest.main()
