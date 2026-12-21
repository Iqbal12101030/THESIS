"""Continuous tide/SLR checkpoint parity against the normal Python CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_cem2d_core import ROOT
from test_cem2d_supporting import sample_dem


class CheckpointForcingTests(unittest.TestCase):
    def test_t01_slr_checkpoints_match_continuous_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dem = root / "dem.asc"
            ticks = root / "ticks.txt"
            snapshots = root / "snapshots"
            final = root / "final.asc"
            waves = root / "waves.csv"
            sample_dem(dem)
            ticks.write_text("100 101 102 103 104 105\n")
            settings = [
                "--height", "0.9", "--period", "7.3", "--angle", "45",
                "--slr", "2", "--slr-years", "100",
                "--csharp-ticks", str(ticks),
            ]
            checkpoint_cmd = [
                sys.executable, "tools/run_reference_checkpoints.py", str(dem),
                "--output-dir", str(snapshots), "--counters", "0,1,2",
                "--wave-log", str(waves), *settings,
            ]
            cli_cmd = [
                sys.executable, "-m", "src.cem2d_python", str(dem),
                "--steps", "3", "--output", str(final), *settings,
            ]
            for command in (checkpoint_cmd, cli_cmd):
                result = subprocess.run(command, cwd=ROOT, capture_output=True,
                                        text=True, timeout=50)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((snapshots / "Python_CSharp_2.asc").read_bytes(),
                             final.read_bytes())
            manifest = json.loads((snapshots / "checkpoint_manifest.json").read_text())
            self.assertEqual(manifest["slr_m"], 2)
            self.assertEqual(manifest["slr_years"], 100)
            self.assertIsNone(manifest["low_tide_m"])
            self.assertEqual([item["completed_python_updates"]
                              for item in manifest["snapshots"]], [1, 2, 3])
            self.assertEqual(len(waves.read_text().splitlines()), 4)

    def test_checkpoint_rejects_incomplete_tide_and_slr_settings(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dem = root / "dem.asc"
            sample_dem(dem)
            command = [
                sys.executable, "tools/run_reference_checkpoints.py", str(dem),
                "--output-dir", str(root / "snapshots"), "--height", "0.9",
                "--period", "7.3", "--angle", "45",
            ]
            for arguments, expected in [
                (["--low-tide", "0"], "required together"),
                (["--step-slr"], "requires --slr"),
                (["--slr", "1", "--slr-years", "0"], "positive"),
            ]:
                run = subprocess.run(command + arguments, cwd=ROOT,
                                     capture_output=True, text=True, timeout=50)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn(expected, run.stderr)


if __name__ == "__main__":
    unittest.main()
