"""Regression: every accepted 2-opt move must not worsen the NN baseline."""
import unittest
from src.data_layer import load_cases
from src.decisions.hard import tsp_heuristic, tour_length

class TestTwoOptMonotonicity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = load_cases('cases.xlsx')

    def test_all_fifty_nearest_neighbour_not_worsened(self):
        for cid, case in self.cases.items():
            with self.subTest(case=cid):
                points = [(site['x'], site['y']) for site in sorted(case['sites'], key=lambda row: row['site_no'])]
                value, order, baseline = tsp_heuristic(points)
                self.assertLessEqual(value, baseline)
                self.assertEqual(order[0], 0)
                self.assertEqual(len(order), len(set(order)))
                self.assertEqual(value, tour_length(points, order))

    def test_documented_case_18_49(self):
        case = self.cases['18-49']
        points = [(site['x'], site['y']) for site in sorted(case['sites'], key=lambda row: row['site_no'])]
        value, _, baseline = tsp_heuristic(points)
        self.assertEqual(baseline, 19658)
        self.assertLessEqual(value, baseline)

if __name__=='__main__':
    unittest.main()
