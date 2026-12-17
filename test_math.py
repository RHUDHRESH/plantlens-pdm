import unittest
from pdm import assess, demo


class MathContract(unittest.TestCase):
    def score(self, offsets):
        rows = demo()
        for row, offset in zip(rows[20:], offsets):
            row['temp_c'] += offset
            row['vibration_mm_s'] = 1
        return assess(rows[:20], rows[20:])

    def test_demo_arithmetic(self):
        rows = demo()
        scores = [(r['vibration_mm_s'] - 1) / .1 for r in rows[20:]]
        for actual, expected in zip(scores, [1.05, 2.1, 3.15, 4.2, 5.25]):
            self.assertAlmostEqual(actual, expected)
        slope = sum((i-2)*z for i, z in enumerate(scores))/10
        self.assertAlmostEqual(slope, 1.05)
        result = assess(rows[:20], rows[20:])
        evidence = result['evidence']['vibration_mm_s']
        self.assertEqual(evidence['z'], 5.25)
        self.assertEqual(evidence['hours_to_6z'], round((6-scores[-1])/slope, 2))

    def test_no_projection_despite_review(self):
        for offsets in ([1,2,3,3,4], [2,3,4,5,6], [3,3.1,3.2,3.3,3.4]):
            with self.subTest(offsets=offsets):
                result = self.score(offsets)
                self.assertEqual(result['status'], 'review')
                self.assertIsNone(result['evidence']['temp_c']['hours_to_6z'])

    def test_observed_anchor(self):
        result = self.score([0,1,3,4,4.5])
        self.assertEqual(result['evidence']['temp_c']['hours_to_6z'], round(1.5/1.2, 2))

    def test_mad_dominates_floor(self):
        rows = demo()
        for i, row in enumerate(rows[:20]):
            row['temp_c'] = 48 if i % 2 else 52
        for row in rows[20:]:
            row['temp_c'] = 56
        result = assess(rows[:20], rows[20:])
        self.assertEqual(result['evidence']['temp_c']['z'], round(6/2.9652, 2))
        self.assertNotIn('temp_c', result['alerts'])

    def test_rounding_after_decision(self):
        result = self.score([0,1,3,3,2.999])
        self.assertEqual(result['evidence']['temp_c']['z'], 3)
        self.assertEqual(result['alerts'], [])
