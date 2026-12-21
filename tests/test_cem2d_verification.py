"""Regression tests for C#-checkpoint alignment and padded-domain comparison."""
import gzip
import io
import json
import math
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tools.compare_dem import compare, crop_reference_center, main, read_grid
from tools.run_reference_checkpoints import main as run_checkpoints, parse_counters


class VerificationToolsTests(unittest.TestCase):
    def test_center_crop_odd_width_preserves_rows(self):
        padded = list(range(10)) + list(range(10, 20))
        self.assertEqual(crop_reference_center((10, 2), (5, 2), padded),
                         [2, 3, 4, 5, 6, 12, 13, 14, 15, 16])

    def test_center_crop_rejects_incorrect_dimensions(self):
        with self.assertRaises(ValueError):
            crop_reference_center((10, 2), (5, 3), list(range(20)))

    def test_metrics_are_candidate_minus_reference(self):
        result = compare([1.0, 2.0, 3.0], [1.0, 4.0, 2.0], 100.0)
        self.assertEqual(result["unequal"], 2)
        self.assertEqual(result["maximum_absolute_error"], 2.0)
        self.assertAlmostEqual(result["rmse"], math.sqrt(5 / 3))
        self.assertAlmostEqual(result["net_elevation_volume_difference"], 10000.0)

    def test_reference_read_and_cli_crop(self):
        with tempfile.TemporaryDirectory() as temp:
            padded, python = Path(temp) / "csharp.dat", Path(temp) / "python.asc"
            def grid(path, nx, ny, cells):
                path.write_text(f"ncols {nx}\nnrows {ny}\nxllcorner 0\nyllcorner 0\n"
                                f"cellsize 100\nNODATA_value -9999\n" +
                                "\n".join(" ".join(map(str, cells[y * nx:(y + 1) * nx]))
                                          for y in range(ny)) + "\n")
            grid(padded, 10, 2, list(range(20)))
            grid(python, 5, 2, [2, 3, 4, 5, 6, 12, 13, 14, 15, 16])
            self.assertEqual(read_grid(python)[0], (5, 2))
            capture = io.StringIO()
            with redirect_stdout(capture):
                self.assertEqual(main([str(padded), str(python), "--crop-reference-center"]), 0)
            self.assertIn("Unequal cells (exact): 0", capture.getvalue())
            self.assertIn("RMSE (model elevation units): 0", capture.getvalue())

    def test_counter_parser(self):
        self.assertEqual(parse_counters("30, 0,10,20,10"), [0, 10, 20, 30])
        for text in ("-1", "", "hello", "1.5"):
            with self.assertRaises(Exception):
                parse_counters(text)

    def test_real_benchmark_exports_post_update_checkpoints(self):
        source = Path(__file__).resolve().parents[1] / "data/cem2d-quickstart/DEM_Example.txt.gz"
        with tempfile.TemporaryDirectory() as temp:
            input_path = Path(temp) / "DEM_Example.txt"
            with gzip.open(source, "rb") as compressed:
                input_path.write_bytes(compressed.read())
            out = Path(temp) / "snapshots"
            with redirect_stdout(io.StringIO()):
                result = run_checkpoints([str(input_path), "--height", "0.6",
                                          "--period", "8", "--angle", "15",
                                          "--counters", "0,1", "--seed", "42",
                                          "--output-dir", str(out)])
            self.assertEqual(result, 0)
            self.assertTrue((out / "Python_CSharp_0.asc").exists())
            self.assertTrue((out / "Python_CSharp_1.asc").exists())
            manifest = json.loads((out / "checkpoint_manifest.json").read_text())
            self.assertEqual([s["completed_python_updates"] for s in manifest["snapshots"]],
                             [1, 2])


if __name__ == "__main__":
    unittest.main()
