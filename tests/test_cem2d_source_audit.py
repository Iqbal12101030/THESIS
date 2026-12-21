"""Source-audit tests: recorded waves, safe inputs and stochastic sweep isolation."""
import gzip
import io as textio
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

from test_cem2d_core import ROOT, m
from test_cem2d_supporting import sample_dem
from cem2d_python import io
from tools.probe_sweep_order import compute_first_update
from tools.validate_csharp_waves import check_forcing, read_executed_csharp_waves


class SourceAuditTests(unittest.TestCase):
    def test_reject_nonfinite_dem(self):
        with tempfile.TemporaryDirectory() as tmp:
            for invalid in ("nan", "inf", "-inf", "-9999"):
                path = Path(tmp) / "grid.asc"
                path.write_text("ncols 1\nnrows 1\nxllcorner 0\nyllcorner 0\n"
                                "cellsize 100\nNODATA_value -9999\n" + invalid + "\n")
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    io.read_dem(path)

    def test_wave_triples_wrap_without_discarding_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "waves.dat"
            path.write_text("15\t8 0.6\n-20 9 0.7\n")
            s = m.create_state(12, 12)
            s.WaveIn, s.wave_filename = 2, str(path)
            got = []
            for counter in range(3):
                s.counter = counter
                io.real_wave_in(s)
                got.append((s.WaveAngleIn, s.WavePeriodIn, s.WaveHeightIn))
            self.assertEqual(got, [(15.0, 8.0, 0.6), (-20.0, 9.0, 0.7),
                                   (15.0, 8.0, 0.6)])

    def test_wave_triples_fail_early_when_incomplete_or_nonfinite(self):
        with tempfile.TemporaryDirectory() as tmp:
            for content in ("15 8", "15 8 nan", "15 0 0.6", "", "15 8 0.6 30"):
                path = Path(tmp) / "bad.dat"
                path.write_text(content)
                s = m.create_state(12, 12)
                s.wave_filename = str(path)
                with self.subTest(content=content), self.assertRaises(ValueError):
                    io.real_wave_in(s)

    def test_binned_wave_mode_explicit_missing_distribution_failure(self):
        s = m.create_state(12, 12)
        s.WaveIn = 1
        with self.assertRaisesRegex(ValueError, "unimplemented"):
            m.find_wave_angle(s, draw=lambda: 0.5)
        s.WaveIn = 9
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            m.find_wave_angle(s, draw=lambda: 0.5)

    def test_python_seeded_manual_cli_reproduces_its_own_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            dem = folder / "dem.asc"
            sample_dem(dem)
            outputs = [folder / "a.asc", folder / "b.asc"]
            for path in outputs:
                command = [sys.executable, "-m", "src.cem2d_python", str(dem),
                           "--steps", "2", "--height", "0.6", "--period", "8",
                           "--angle", "15", "--seed", "1234", "--output", str(path)]
                run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=50)
                self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(outputs[0].read_bytes(), outputs[1].read_bytes())

    def test_recorded_dotnet_ticks_replay_exactly(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            dem, ticks = folder / "dem.asc", folder / "ticks.txt"
            sample_dem(dem)
            # Each original C# RandZeroToOne constructs NEW System.Random(tick).
            ticks.write_text("100 100 101 101 102 102\n")
            outputs = [folder / "replay1.asc", folder / "replay2.asc"]
            for output in outputs:
                run = subprocess.run(
                    [sys.executable, "-m", "src.cem2d_python", str(dem),
                     "--steps", "2", "--height", "0.6", "--period", "8",
                     "--angle", "15", "--csharp-ticks", str(ticks),
                     "--output", str(output)],
                    cwd=ROOT, capture_output=True, text=True, timeout=50)
                self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(outputs[0].read_bytes(), outputs[1].read_bytes())
            ticks.write_text("42\n")
            failed = subprocess.run(
                [sys.executable, "-m", "src.cem2d_python", str(dem),
                 "--steps", "2", "--height", "0.6", "--period", "8",
                 "--angle", "15", "--csharp-ticks", str(ticks),
                 "--output", str(folder / "incomplete.asc")],
                cwd=ROOT, capture_output=True, text=True, timeout=50)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("tick seeds exhausted", failed.stderr)

    def test_recorded_wave_cli_and_optional_tides_slr(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            dem, wave, output, trace = (folder / file for file in
                ("dem.asc", "waves.dat", "output.asc", "wave_log.csv"))
            sample_dem(dem)
            wave.write_text("15 8 0.6\n-10 9 0.7\n")
            run = subprocess.run(
                [sys.executable, "-m", "src.cem2d_python", str(dem),
                 "--steps", "3", "--wave-file", str(wave),
                 "--low-tide", "-0.1", "--tidal-range", "0.2",
                 "--slr", "0.05", "--slr-years", "1", "--seed", "1234",
                 "--wave-log", str(trace), "--output", str(output)],
                cwd=ROOT, capture_output=True, text=True, timeout=50)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(len(trace.read_text().splitlines()), 4)
            self.assertEqual(len(io.read_dem(output)[0]), 12)
            recorded = [float(line.split(",")[1]) for line in
                        trace.read_text().splitlines()[1:]]
            for found, expected in zip(recorded, [15.0, -10.0, 15.0]):
                self.assertAlmostEqual(found, expected, places=10)

    def test_first_step_sweep_direction_makes_no_significant_difference(self):
        fixture = ROOT / "data/cem2d-quickstart/DEM_Example.txt.gz"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dem.txt"
            with gzip.open(fixture, "rb") as file:
                path.write_bytes(file.read())
            dem, _ = io.read_dem(path)
            forward = compute_first_update(dem, 0.6, 8, 15, 0.75)
            reverse = compute_first_update(dem, 0.6, 8, 15, 0.25)
            self.assertEqual(len(forward), 53 * 200)
            self.assertLess(max(abs(a - b) for a, b in zip(forward, reverse)), 1e-8)

    def test_original_csharp_wave_log_is_normalized(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wavedata.out"
            path.write_text(f"{15 * 3.141592654 / 180} 8 0.6\n"
                            "-15 8 0.6\n-10 9 0.7\n")
            records = read_executed_csharp_waves(path)
            self.assertAlmostEqual(records[0][0], 15.0)
            self.assertEqual(records[1], (15.0, 8.0, 0.6))
            self.assertEqual(check_forcing(records, 15, 8, 0.6)[0], 3)
            self.assertEqual(len(check_forcing(records, 15, 8, 0.6)[1]), 1)
            path.write_text("0.261799387833333 8 0.6\n-15 8 0.6\n")
            self.assertFalse(check_forcing(read_executed_csharp_waves(path), 15, 8, 0.6)[1])


if __name__ == "__main__":
    unittest.main()
