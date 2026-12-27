"""test cem2d wave transport"""
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cem2d_python.model import G, PI, sed_trans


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

    def test_original_formula_is_the_default(self):
        case = (2, 0.0, "n", 0.5, 8.0, 1.7, 1)
        volumes = [0.0] * 3
        sed_trans(*case, [0.0] * 3, volumes, height_type="original",
                  sand_density=2000.0, water_density=1000.0, porosity=0.1)
        self.assertEqual(volumes[2], run_python(case)[5])

    def test_shore_protection_manual_formulas(self):
        # Expected values follow the printed equations, from the breaking wave.
        def breaking_wave():
            depth, period, height = 5.1, 8.0, 1.7
            c0 = G * period / (2 * PI)
            while True:
                length = c0 * period * math.tanh(
                    ((2 * PI / period) ** 2 * depth / G) ** 0.75) ** (2 / 3)
                kh = 2 * PI * depth / length
                group = length / period * 0.5 * (1 + 2 * kh / math.sinh(2 * kh))
                angle = math.asin(length / period / c0 * math.sin(0.5))
                h = height * math.sqrt(c0 / 2 * math.cos(0.5) / (group * math.cos(angle)))
                if h > 0.4 * depth:
                    return h, angle, group
                depth -= 0.2
        h, angle, group = breaking_wave()
        for sand, water, porosity in ((2650.0, 1025.0, 0.4), (2700.0, 1010.0, 0.35)):
            weight = (sand - water) * G * (1 - porosity)
            flux = {"significant": 0.39 * 0.0884 * water * G ** 1.5 * h ** 2.5,
                    "rms": 0.77 * water * G * h ** 2 / 16 * group}
            for kind, value in flux.items():
                for sign in (1, -1):
                    volumes = [0.0] * 3
                    sed_trans(2, 0.0, "n", sign * 0.5, 8.0, 1.7, 3, [0.0] * 3, volumes,
                              height_type=kind, sand_density=sand,
                              water_density=water, porosity=porosity)
                    expected = value * math.sin(2 * angle) / weight * 86400 * 3
                    self.assertTrue(math.isclose(volumes[2], expected, rel_tol=1e-12))

    def test_calibrated_k_scales_only_its_own_height_type(self):
        def volume(kind, **k):
            volumes = [0.0] * 3
            sed_trans(2, 0.0, "n", 0.5, 8.0, 1.7, 1, [0.0] * 3, volumes,
                      height_type=kind, **k)
            return volumes[2]
        for kind, name, standard in (("significant", "k_significant", 0.39),
                                     ("rms", "k_rms", 0.77)):
            other = "k_rms" if kind == "significant" else "k_significant"
            self.assertAlmostEqual(volume(kind, **{name: 0.2}) / volume(kind),
                                   0.2 / standard, places=12)
            self.assertEqual(volume(kind, **{other: 0.2}), volume(kind))
            self.assertEqual(volume("original", **{name: 0.2}), volume("original"))

    def test_unknown_height_type_is_refused(self):
        with self.assertRaisesRegex(ValueError, "height type"):
            sed_trans(2, 0.0, "n", 0.5, 8.0, 1.7, 1, [0.0] * 3, [0.0] * 3,
                      height_type="mean")

    def test_reject_outside_supported_domain(self):
        for period, height in [(0, 1), (8, 0), (8, -1), (math.nan, 1)]:
            with self.assertRaises(ValueError):
                run_python((2, 0.0, "n", 0.5, period, height, 1))

if __name__ == "__main__":
    unittest.main()
