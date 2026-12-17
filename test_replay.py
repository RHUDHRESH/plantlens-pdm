import unittest
from copy import deepcopy
from pathlib import Path
from pdm import assess
from replay import fixture, replay, report, summarize
from shadow import assess_shadow


class ReplayTests(unittest.TestCase):
    def setUp(self):
        rows = fixture('healthy', 1)
        self.ref, self.series = rows[:24], rows[24:]

    def predict(self):
        return assess_shadow(self.ref, self.series)

    def test_deterministic_report(self):
        self.assertEqual(report()+'\n', Path(__file__).with_name('RESULTS.md').read_text())

    def test_prefix_invariance(self):
        for detector in (assess, assess_shadow):
            healthy = replay(fixture('healthy', 0), detector)
            drift = replay(fixture('drift', 0), detector)
            self.assertEqual(healthy[:8], drift[:8])

    def test_immutable(self):
        saved = deepcopy((self.ref, self.series))
        self.predict()
        self.assertEqual(saved, (self.ref, self.series))

    def test_hour_order(self):
        self.series[-1]['hour'] -= 1
        self.assertEqual(self.predict()['reason'], 'time_order')

    def test_asset_boundary(self):
        self.series[0]['asset'] = 'other'
        self.assertEqual(self.predict()['reason'], 'mixed_assets')

    def test_bool_rejected(self):
        self.series[0]['current_a'] = True
        self.assertEqual(self.predict()['reason'], 'invalid_sample')

    def test_missing_recovery(self):
        rows = fixture('missing', 5)
        trace = dict(replay(rows, assess_shadow))
        self.assertTrue(all(trace[h]['status']=='unknown' for h in range(41,46)))
        self.assertEqual(trace[46]['status'], 'review')
        self.assertEqual(dict(replay(rows))[60]['status'], 'unknown')

    def test_negative_direction(self):
        result = replay(fixture('drop', 1), assess_shadow)[-1][1]
        self.assertEqual(result['alerts'], ['current_a'])
        self.assertGreater(result['evidence']['current_a']['down'], 8)
        self.assertIsNone(result['rul_hours'])

    def test_load(self):
        self.series[-1]['load_pct'] = 75
        self.assertEqual(self.predict()['status'], 'monitor')
        self.series[-1]['load_pct'] = 75.01
        self.assertEqual(self.predict()['reason'], 'load_mismatch')

    def test_reference(self):
        self.ref = fixture('contamination', 3)[:24]
        self.assertEqual(self.predict()['reason'], 'reference_shift')

    def test_constant(self):
        self.series = fixture('quantized', 0)[24:]
        self.assertEqual(self.predict()['reason'], 'constant_temp_c')

    def test_isolated_spike(self):
        for detector in (assess, assess_shadow):
            counts, delay, _ = summarize(replay(fixture('spike', 2), detector))
            self.assertIsNone(delay)
            self.assertEqual(counts['monitor'], 25)

    def test_hand_calculated_accumulation(self):
        for i,r in enumerate(self.series):
            r['temp_c'] = 50 + (10 if i >= len(self.series)-4 else 0) + i*.001
        for i,r in enumerate(self.ref):
            r['temp_c'] = 50
        # Four clipped readings each add 3 - 0.5.
        self.assertEqual(self.predict()['evidence']['temp_c']['up'], 10)
