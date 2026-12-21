"""Check early morphology against T_01 output of the actual decompiled CEM2D.exe.

The 45 sampled cells were transcribed from the user's ORIGINAL OUTPUT_FILES/DEM_File_0.dat
after cropping its doubled domain to central 53 columns. The actual binary
random clock ticks were not recorded. Since sweep order can vary, this is
a calibration-free numerical diagnostic, not proof of exact trajectory parity.
"""
import csv
import gzip
import math
from pathlib import Path
import tempfile
import unittest

from test_cem2d_core import ROOT
from cem2d_python import io, model


class ExecutableT01FirstCheckpoint(unittest.TestCase):
    def test_compiled_profile_first_step_against_original_executable(self):
        fixture = ROOT / "tests/fixtures/t01_executable_csharp_first_checkpoint.csv"
        with fixture.open(newline="") as f:
            points = [(int(r["row"]), int(r["col"]), float(r["expected"]))
                      for r in csv.DictReader(f)]
        self.assertEqual(len(points), 45)
        source = ROOT / "data/cem2d-quickstart/DEM_Example.txt.gz"
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "DEM_Example.txt"
            with gzip.open(source, "rb") as f:
                path.write_bytes(f.read())
            dem, _ = io.read_dem(path)
        self.assertEqual((len(dem), len(dem[0])), (53, 200))

        def error(profile):
            state = model.create_state(53, 200, reference_version=profile)
            state.WaveIn = 3
            state.manual_height, state.manual_period, state.manual_angle = 0.9, 7.3, 45
            state.DoSLR = 1
            state.StopAfter = 0
            model.configure_water_levels(state, slr=2.0, slr_years=100)
            model.load_dem(state, dem)
            model.advance_wave_cycle(state, draw=lambda: 0.75)
            self.assertEqual(state.counter, 1)
            deltas = [state.TElevationDomain[state.xDisplayStart+col][199-row]-expected
                      for row, col, expected in points]
            return math.sqrt(sum(d*d for d in deltas)/len(deltas)), max(abs(d) for d in deltas)

        older = error("archive")
        compiled = error("executable")
        print("T_01 original-C# first checkpoint, 45 active cells:",
              "archive RMSE/MAX=", older, "executable RMSE/MAX=", compiled)
        self.assertTrue(math.isfinite(compiled[0]))
        # This source-derived test establishes an actual improvement, not just
        # that the two versions differ in an artificially chosen parameter.
        self.assertLess(compiled[0], older[0])


if __name__ == "__main__":
    unittest.main()
