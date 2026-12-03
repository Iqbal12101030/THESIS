"""Python-only regression checks for CEM2D wave transport."""
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cem2d_python.model import PI, sed_trans


def run_python(case):
    angles = [-11.0, -12.0, -13.0]
    volumes = [21.0, 22.0, 23.0]
    sed_trans(*case, angles, volumes)
    return angles + volumes


class WaveTransportTests(unittest.TestCase):
    def test_high_precision_formula_benchmark(self):
        result = run_python((2, 0.0, "n", 0.5, 8.0, 1.7, 1))
        self.assertAlmostEqual(result[2], 0.2389169900535277, places=14)
        self.assertTrue(math.isclose(result[5], 29684.82693856226, rel_tol=1e-13))

    def test_normal_incidence(self):
        result = run_python((2, 0.5, "n", 0.5, 8.0, 1.7, 1))
        self.assertEqual(result, [-11.0, -12.0, 0.0, 21.0, 22.0, 0.0])

    def test_mirrored_wave(self):
        left = run_python((2, 0.0, "n", -0.5, 8.0, 1.7, 1))
        right = run_python((2, 0.0, "n", 0.5, 8.0, 1.7, 1))
        self.assertEqual(left[2], -right[2])
        self.assertEqual(left[5], right[5])

    def test_shadow_preserves_arrays(self):
        limit = 0.995 * PI / 2.0
        for angle in (-limit - 1e-9, limit + 1e-9):
            self.assertEqual(run_python((1, 0.0, "n", angle, 8.0, 1.7, 1)),
                             [-11.0, -12.0, -13.0, 21.0, 22.0, 23.0])
        for angle in (-limit, limit):
            self.assertNotEqual(run_python((1, 0.0, "n", angle, 8.0, 1.7, 1))[1], -12.0)

    def test_maximum_override_and_first_border(self):
        actual = run_python((1, 0.3, "y", 3.0, 8.0, 1.7, 1))
        expected = run_python((1, 0.0, "n", PI / 4.0, 8.0, 1.7, 1))
        self.assertEqual(actual, expected)
        self.assertEqual(actual[3], actual[4])
        self.assertEqual(actual[0], -11.0)
        self.assertEqual(actual[5], 23.0)

    def test_timestep_scaling(self):
        a = run_python((2, 0.0, "n", 0.5, 8.0, 1.7, 1))
        b = run_python((2, 0.0, "n", 0.5, 8.0, 1.7, 3))
        self.assertEqual(a[2], b[2])
        self.assertEqual(3 * a[5], b[5])

    def test_reject_outside_supported_domain(self):
        for period, height in [(0, 1), (8, 0), (8, -1), (math.nan, 1)]:
            with self.assertRaises(ValueError):
                run_python((2, 0.0, "n", 0.5, period, height, 1))

if __name__ == "__main__":
    unittest.main()
