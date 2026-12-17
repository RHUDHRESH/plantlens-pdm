import unittest
from pdm import assess, demo


class TestMonitor(unittest.TestCase):
    def setUp(self):
        self.rows = demo()

    def result(self):
        return assess(self.rows[:20], self.rows[20:])

    def test_drift(self):
        self.assertEqual(self.result()['alerts'], ['vibration_mm_s'])
        self.assertEqual(self.result()['evidence']['vibration_mm_s']['hours_to_6z'], .71)
        self.assertIsNone(self.result()['rul_hours'])

    def test_spike(self):
        for row in self.rows[:-1]:
            row['vibration_mm_s'] = 1
        self.assertEqual(self.result()['status'], 'monitor')

    def test_bad_data(self):
        for key, value in [('asset','other'), ('temp_c',float('nan')),
                           ('hour',26), ('load_pct',90)]:
            self.rows = demo()
            self.rows[-1][key] = value
            self.assertEqual(self.result()['status'], 'unknown')
