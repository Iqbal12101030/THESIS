"""Broader executable-profile numerical smoke, forcing and invariance suite.

These tests exercise the decompiled-executable profile across valid input
combinations. Except for the separate T_01 gold-standard suite, these are
Python tests, not claimed to be independent Windows-executable comparisons.
"""
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from test_cem2d_core import ROOT
from test_cem2d_supporting import sample_dem
from cem2d_python import io, model


def synthetic_dem(nx=12, ny=12):
    return [[(2.0 if y <= 4 + int(x % 6 in (2, 3)) else
              -(y - 4) * 0.5) for y in range(ny)] for x in range(nx)]


def run_executable_case(dem, height, period, angle, steps=4,
                        tide=False, slr=False, stepped=False, mode=3, wave_file=None):
    nx, ny = len(dem), len(dem[0])
    s = model.create_state(nx, ny, reference_version="executable")
    s.WaveIn = mode
    s.manual_height, s.manual_period, s.manual_angle = height, period, angle
    s.Period, s.OffShoreWvHt = period, height
    s.Asym, s.Highness = 0.6, 0.6
    s.StopAfter = steps - 1
    s.DoTides, s.DoSLR = int(tide), int(slr)
    if mode == 1:
        s.WaveProb[1:3] = [0.5, 1.1]
        s.WaveMax[:3] = [-20.0, 0.0, 20.0]
    if mode == 2:
        s.wave_filename = str(wave_file)
    if tide or slr:
        model.configure_water_levels(s, low_tide=-0.2, high_water_height=0.4,
                                     slr=0.2, slr_years=1, step_slr=stepped)
    model.load_dem(s, dem)
    rng = random.Random(20261221)
    def draw():
        return rng.randrange(0, 101) / 100.0
    for _ in range(steps):
        before = s.counter
        model.advance_wave_cycle(s, draw=draw)
        if s.counter != before + 1:
            raise AssertionError("Model failed to complete a requested update")
    return s


class BroaderExecutableMatrixTests(unittest.TestCase):
    def test_manual_waves_over_height_period_angle_matrix(self):
        dem = synthetic_dem()
        count = 0
        for height in (0.3, 0.6, 0.9):
            for period in (5.0, 7.3, 12.0):
                for angle in (-60.0, -30.0, 0.0, 30.0, 60.0):
                    with self.subTest(height=height, period=period, angle=angle):
                        state = run_executable_case(dem, height, period, angle)
                        self.assertEqual(state.counter, 4)
                        self.assertTrue(all(math.isfinite(v)
                                            for col in state.TElevationDomain for v in col))
                        count += 1
        self.assertEqual(count, 45)

    def test_tides_and_slr_combinations(self):
        dem = synthetic_dem()
        for tide, slr, stepped in (
                (False, False, False), (True, False, False),
                (False, True, False), (True, True, False),
                (False, True, True), (True, True, True)):
            with self.subTest(tide=tide, slr=slr, stepped=stepped):
                state = run_executable_case(dem, 0.9, 7.3, 45,
                                             tide=tide, slr=slr, stepped=stepped)
                self.assertEqual(state.counter, 4)
                self.assertTrue(math.isfinite(state.WaterLevel))
                if slr and not tide and not stepped:
                    self.assertAlmostEqual(state.WaterLevel, 3 * 0.2/365)
                if not slr and not tide:
                    self.assertEqual(state.WaterLevel, 0.0)

    def test_source_csharp_wave_modes_zero_one_two_three(self):
        dem = synthetic_dem()
        with tempfile.TemporaryDirectory() as tmp:
            wave_file = Path(tmp) / "waves.dat"
            wave_file.write_text("-20 5 0.3\n30 7.3 0.9\n")
            for wave_mode in (0, 1, 2, 3):
                with self.subTest(mode=wave_mode):
                    state = run_executable_case(
                        dem, 0.9, 7.3, 45, mode=wave_mode, wave_file=wave_file)
                    self.assertEqual(state.counter, 4)
                    self.assertTrue(math.isfinite(state.WaveAngle))
                    self.assertTrue(all(math.isfinite(v)
                                        for col in state.TElevationDomain for v in col))

    def test_observed_constant_waves_match_manual_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp)
            dem, wave, manual, recorded = (p / name for name in
                                           ("dem.asc", "waves.dat", "manual.asc", "observed.asc"))
            sample_dem(dem)
            wave.write_text("45 7.3 0.9\n")
            common = ["--steps", "3", "--executable-reference",
                      "--seed", "2396"]
            for extra, output in [
                (["--height", "0.9", "--period", "7.3", "--angle", "45"], manual),
                (["--wave-file", str(wave)], recorded),
            ]:
                cmd = [sys.executable, "-m", "src.cem2d_python", str(dem),
                       *common, *extra, "--output", str(output)]
                result = subprocess.run(cmd, cwd=ROOT, capture_output=True,
                                        text=True, timeout=80)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(manual.read_bytes(), recorded.read_bytes())

    def test_original_csharp_wave_modes_direct_formula(self):
        s = model.create_state(12, 12, reference_version="executable")
        s.WaveIn, s.Asym, s.Highness = 0, 0.6, 0.5
        values = iter([0.25, 0.75, 0.75])
        theta = model.find_wave_angle(s, lambda: next(values))
        expected = - (0.25 * model.PI / 4 + model.PI / 4)
        self.assertAlmostEqual(theta, expected, places=12)
        s.WaveIn, s.WaveProb[1:3] = 1, [0.5, 1.1]
        s.WaveMax[:3] = [-20, 0, 20]
        values = iter([0.8, 0.25])
        self.assertAlmostEqual(
            model.find_wave_angle(s, lambda: next(values)),
            -5 * model.PI / 180, places=12)


if __name__ == "__main__":
    unittest.main()
