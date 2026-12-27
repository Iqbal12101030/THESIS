"""Quick NumPy forms: same results as the line-by-line model code."""
import subprocess
import sys
import unittest

from test_core import ROOT, m
from bcem import io, state

try:
    from bcem import fast
except ImportError:
    fast = None

RUNS = (  # height type, angle (None = random waves), tides, reference
    ("significant", 20.0, 0, "executable"), ("rms", -60.0, 0, "executable"),
    ("significant", 89.1, 0, "executable"), ("komar", 45.0, 0, "archive"),
    ("rms", None, 1, "executable"),
)


@unittest.skipIf(fast is None, "NumPy is not installed")
class QuickFormTests(unittest.TestCase):
    def test_every_quick_form_matches_the_model_code(self):
        self.assertEqual(fast.LEFT_OUT, [])

    def test_quick_and_line_by_line_runs_are_identical(self):
        dem, _ = io.read_dem(ROOT / "data/example/DEM_Example.txt.gz")
        for height_type, angle, tides, version in RUNS:
            with self.subTest(height_type=height_type, angle=angle, tides=tides):
                runs = []
                for quick in (False, True):
                    s = m.create_state(53, 200, reference_version=version)
                    if quick:
                        self.assertTrue(state.prepare(s))
                    s.HeightType, s.StopAfter = height_type, 10 ** 9
                    s.WaveIn = 0 if angle is None else 3
                    s.Asym, s.Highness, s.OffShoreWvHt, s.Period = 0.6, 0.6, 0.9, 7.3
                    s.manual_height, s.manual_period, s.manual_angle = 0.9, 7.3, angle
                    s.DoTides = tides
                    if tides:
                        m.configure_water_levels(s, low_tide=-1.0, high_water_height=2.0)
                    m.load_dem(s, dem)
                    draws = iter([0.2, 0.7, 0.4, 0.9, 0.3, 0.6, 0.1] * 1000)
                    for _ in range(12):
                        m.advance_wave_cycle(s, draw=lambda: next(draws))
                    runs.append(s)
                slow, quick = runs
                self.assertEqual((slow.counter, quick.counter), (12, 12))
                for name, value in vars(slow).items():
                    other = getattr(quick, name)
                    other = other.tolist() if hasattr(other, "tolist") else other
                    self.assertTrue(value == other, name)


class WithoutNumpyTests(unittest.TestCase):
    def test_bcem_runs_without_numpy(self):
        code = """
import sys
sys.modules["numpy"] = None
sys.path.insert(0, "src")
from bcem import session
s = session.Session()
s.load({"dem_path": "data/example/DEM_Example.txt.gz"})
assert "NumPy is not installed" in s.message, s.message
s.run({"days": "1"})
s._worker.join(60)
assert s.state.counter == 1
assert isinstance(s.state.Volume, list)
"""
        subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True, timeout=120)


if __name__ == "__main__":
    unittest.main()
