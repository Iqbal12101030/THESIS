"""Regression tests for strict raw-file C# / Python DEM series comparison."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_cem2d_core import ROOT


def write_dem(path, values):
    nrows = len(values)
    ncols = len(values[0])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"ncols {ncols}\nnrows {nrows}\nxllcorner 0\nyllcorner 0\n"
        "cellsize 100\nNODATA_value -9999\n"
        + "\n".join(" ".join(str(x) for x in row) for row in values) + "\n"
    )


class StrictSeriesComparatorTests(unittest.TestCase):
    def test_all_complete_grids_and_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cs, py = root / "cs", root / "py"
            base = [[500.0+i*10+j for j in range(6)] for i in range(3)]
            for label in [0, 10, 20]:
                candidate = [[v+label*0.1 for v in row] for row in base]
                reference = [[-4.0]*3 + row + [-4.0]*3 for row in candidate]
                write_dem(cs / f"DEM_File_{label}.dat", reference)
                write_dem(py / f"Python_CSharp_{label}.asc", candidate)
            cmd = [sys.executable, "tools/compare_reference_checkpoint_series.py",
                   "--csharp-dir", str(cs), "--python-dir", str(py),
                   "--labels", "0,10,20", "--atol", "1e-8",
                   "--csv", str(root / "compared.csv")]
            p = subprocess.run(cmd, cwd=ROOT, text=True,capture_output=True,timeout=50)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("54 cells, 0 outside", p.stdout)
            self.assertEqual(len((root / "compared.csv").read_text().splitlines()), 4)
            values = [[v+1.0 for v in row] for row in base]
            values[1][3] += 0.01
            write_dem(py / "Python_CSharp_10.asc", values)
            p = subprocess.run(cmd, cwd=ROOT, text=True,capture_output=True,timeout=50)
            self.assertEqual(p.returncode, 1)
            self.assertIn("54 cells, 1 outside", p.stdout)
            (cs / "DEM_File_20.dat").unlink()
            p = subprocess.run(cmd, cwd=ROOT, text=True,capture_output=True,timeout=50)
            self.assertEqual(p.returncode, 2)
            self.assertIn("Comparison failed:", p.stderr)


if __name__ == "__main__":
    unittest.main()
