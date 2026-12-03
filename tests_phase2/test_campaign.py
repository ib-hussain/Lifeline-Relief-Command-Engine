"""Seven-day campaign: calendar rules, infeasible trips and fault injection."""
import copy
import unittest
from unittest.mock import patch
from src import campaign
from src.data_layer import load_cases


class TestCampaign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = load_cases('cases.xlsx')

    def test_calendar_changes(self):
        case = self.cases['18-03']
        before = copy.deepcopy(case)
        worlds = {d: campaign.build_day(case, d) for d in range(1, 8)}
        self.assertEqual(case, before)                                   # original untouched
        self.assertEqual(worlds[1][1], set())
        for old, new in zip(case['roads'], worlds[2][0]['roads']):
            self.assertEqual(new['minutes'], -(-old['minutes'] * 3 // 2))
        self.assertEqual(worlds[3][0]['roads'], case['roads'])           # the storm does not persist
        for old, new in zip(case['locations'], worlds[4][0]['locations']):
            self.assertEqual(new['penalty'], old['penalty'] * (2 if old['penalty'] >= 2 else 1))
        for day, cat, mult in ((2, 3, 2), (3, 0, 2), (5, 2, 3)):
            for old, new in zip(case['crates'], worlds[day][0]['crates']):
                self.assertEqual(new['value'], old['value'] * (mult if old['cat'] == cat else 1))
        for day, priority in ((2, 9), (5, 10)):
            added = worlds[day][0]['incidents'][-1]
            self.assertEqual((added['tick'], added['priority']), (0, priority))
        union = {w['road_no'] for w in case['waves']}
        self.assertEqual((worlds[6][1], worlds[7][1]), (union, union))
        waves = len({w['wave_no'] for w in case['waves']})
        for day in (2, 3, 4, 5):
            self.assertEqual(worlds[day][1], {w['road_no'] for w in case['waves']
                                              if w['wave_no'] == (day - 2) % waves})
        for day, (world, _, target) in worlds.items():
            self.assertTrue(all((w['window_id'] + day) % 5 for w in world['windows']))
            self.assertEqual(target, case['cases'][f'target_{(day - 1) % 3}'])

    def test_default_cases_pass_every_check(self):
        for cid in campaign.DEFAULT_CASES:
            with self.subTest(case=cid):
                result = campaign.run_campaign(self.cases[cid])
                self.assertEqual(len(result['days']), 7)
                self.assertTrue(result['all_checks_pass'])
                self.assertNotIn('value', result['days'][6]['decisions']['load'])

    def test_landslide_trip_is_skipped(self):
        for k in range(4, 46, 6):                          # study 5: a target is cut off
            days = campaign.run_campaign(self.cases[f'18-{k:02d}'])['days']
            for d in days:
                if d['outcome'] == 'trip skipped':
                    self.assertNotIn('value', d['decisions']['load'])
        cut = campaign.run_campaign(self.cases['18-40'])['days']
        self.assertTrue(any(d['outcome'] == 'trip skipped' for d in cut))

    def fault(self, target, broken, check, cid='18-03', day=1):
        with patch(target, broken):
            self.assertFalse(campaign.run_day(self.cases[cid], day)['checks'][check])

    def test_fault_overloaded_truck(self):
        real = campaign.inventory.solve
        def broken(world):
            out = real(world)
            return dict(out, crate_ids=[c['crate_id'] for c in world['crates']])
        self.fault('src.campaign.inventory.solve', broken, 'load_distinct_and_within_capacity')

    def test_fault_ignored_closures(self):
        real = campaign.routes.solve
        day = next(d for d in campaign.run_campaign(self.cases['18-40'])['days']
                   if d['outcome'] == 'trip skipped')['day']
        self.fault('src.campaign.routes.solve', lambda world, wave=0: real(world, wave=None),
                   'reachability_agrees_with_bfs', '18-40', day)

    def test_fault_reversed_urgency(self):
        real = campaign.queue.solve
        def broken(world):                                   # least urgent first
            flipped = dict(world, incidents=[dict(a, priority=11 - a['priority']) for a in world['incidents']])
            return real(flipped)
        self.fault('src.campaign.queue.solve', broken, 'release_order_matches_reference')

    def test_fault_unavailable_window(self):
        real = campaign.scheduling.solve
        self.fault('src.campaign.scheduling.solve',
                   lambda world: dict(real(world), value_window_ids=[4]), 'windows_available_and_compatible')


if __name__ == '__main__':
    unittest.main()
