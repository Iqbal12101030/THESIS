"""Python checks and parity against extracted, unedited CEM2D C# routines."""
import itertools
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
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

    def test_reference_parity(self):
        dotnet = shutil.which("dotnet")
        if dotnet is None:
            if os.environ.get("REQUIRE_CSHARP") == "1":
                self.fail("C# SDK required but not installed")
            self.skipTest("C# SDK not installed; parity not verified")
        source = ROOT / "references/cem2d-v1.1/CEM2D_v1-1_CODE.cs"
        lines = source.read_text(encoding="utf-8").splitlines()
        assert lines[69].strip() == "const Single g = 9.81F;"
        assert lines[80].strip() == "const int TRUE = 1;"
        assert lines[112].strip() == "const double pi = 3.141592654;"
        assert lines[13244].strip().startswith("void SedTrans(")
        assert lines[22023].strip() == "double Raise(double b, double e)"
        constants = "\n".join(lines[n - 1] for n in (70, 81, 113, 122))
        original = "\n".join(lines[13244:13379] + lines[22023:22038])
        harness = '''using System;
using System.Globalization;
using System.Linq;
class Harness {
''' + constants + '''
    double WaveAngle, Period, OffShoreWvHt;
    double[] Angle_1, VolumeAcrossBorder;
    void PauseRun(int x, int y, int z) { throw new Exception("Outside tested domain"); }
''' + original + '''
    static void Main() {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        string line;
        while ((line = Console.ReadLine()) != null) {
            var a = line.Split(' ');
            var h = new Harness();
            h.WaveAngle = double.Parse(a[3]);
            h.Period = double.Parse(a[4]);
            h.OffShoreWvHt = double.Parse(a[5]);
            h.TimeStepValue = int.Parse(a[6]);
            h.Angle_1 = new double[] {-11, -12, -13};
            h.VolumeAcrossBorder = new double[] {21, 22, 23};
            h.SedTrans(int.Parse(a[0]), double.Parse(a[1]), a[2][0]);
            Console.WriteLine(string.Join(" ", h.Angle_1.Concat(h.VolumeAcrossBorder).Select(v => v.ToString("R"))));
        }
    }
}
'''
        limit = 0.995 * PI / 2.0
        cases = [(i, 0.0, flag, angle, period, height, step)
                 for i, flag, angle, period, height, step in itertools.product(
                     (0, 1, 2), ("n", "y"),
                     (-1.7, -limit - 1e-9, -limit, -0.8, -0.1, 0.0, 0.1,
                      0.8, limit, limit + 1e-9, 1.7),
                     (2.0, 8.0, 14.0), (0.1, 1.7, 6.0), (1, 3))]
        cases += [(2, 0.3, "n", 0.8, 8.0, 1.7, 1)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "Parity.csproj").write_text(
                '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup>'
                '<OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework>'
                '</PropertyGroup></Project>', encoding="utf-8")
            (path / "Program.cs").write_text(harness, encoding="utf-8")
            subprocess.run([dotnet, "build", "--nologo", "-v", "quiet"], cwd=path,
                           check=True, timeout=120)
            result = subprocess.run([dotnet, str(path / "bin/Debug/net8.0/Parity.dll")],
                                    input="\n".join(" ".join(map(str, c)) for c in cases) + "\n",
                                    capture_output=True, text=True, check=True, timeout=60)
        rows = result.stdout.splitlines()
        self.assertEqual(len(rows), len(cases))
        for case, row in zip(cases, rows):
            expected = list(map(float, row.split()))
            self.assertEqual(len(expected), 6)
            actual = run_python(case)
            for a, b in zip(actual, expected):
                self.assertTrue(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12),
                                (case, actual, expected))
        print(f"C# parity passed: {len(cases)} cases, {len(cases) * 6} values")


if __name__ == "__main__":
    unittest.main()
