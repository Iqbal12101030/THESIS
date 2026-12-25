"""Tests for the source differences recovered from the supplied CEM2D.exe.

These are source-equivalence checks, not evidence that unknown historical .NET
clock seeds or all executable/UI behavior have been reconstructed.
"""
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from test_cem2d_core import ROOT
from test_cem2d_supporting import sample_dem
from cem2d_python import io, model, runtime


class CompiledExecutableSourceTests(unittest.TestCase):
    def test_binary_legacy_dotnet_random_is_on_101_value_grid(self):
        samples = [runtime.framework_draw_executable(seed) for seed in range(100)]
        self.assertTrue(all(0 <= v <= 1 for v in samples))
        self.assertTrue(all(abs(value * 100 - round(value * 100)) < 1e-10 for value in samples))
        self.assertGreater(len(set(samples)), 10)
        self.assertTrue(any(runtime.framework_draw_executable(s) !=
                            runtime.framework_draw(s) for s in range(20)))

    def test_seed_replay_chooses_the_correct_original_revision(self):
        seeds = [0, 1, 2147483647, -2147483648]
        compiled = runtime.SeedReplay(seeds, executable=True)
        archive = runtime.SeedReplay(seeds)
        self.assertEqual([compiled() for _ in seeds],
                         [runtime.framework_draw_executable(seed) for seed in seeds])
        self.assertEqual([archive() for _ in seeds],
                         [runtime.framework_draw(seed) for seed in seeds])

    def test_profile_defaults_to_original_archive_for_backwards_compatibility(self):
        state = model.create_state(6, 7)
        self.assertEqual(state.reference_version, "archive")

    def test_executable_defaults_match_compiled_field_and_gui_values(self):
        state = model.create_state(6, 7, reference_version="executable")
        self.assertEqual((state.Period, state.OffShoreWvHt), (12.0, 0.5))
        self.assertEqual((state.manual_height, state.manual_period, state.manual_angle),
                         (0.9, 7.3, 45.0))
        self.assertEqual((state.WaveIn, state.Wavedata), (0, "n"))
        with self.assertRaises(ValueError):
            model.create_state(6, 7, reference_version="invented")

    def test_breaking_coefficient_from_decompiled_exe_changes_transport(self):
        params = (1, 0.0, "n", 0.7853981635, 7.3, 0.9, 1)
        archive_angle, exe_angle = [0., 0.], [0., 0.]
        archive_volume, exe_volume = [0., 0.], [0., 0.]
        model.sed_trans(*params, archive_angle, archive_volume, k_break=0.4)
        model.sed_trans(*params, exe_angle, exe_volume, k_break=0.5)
        self.assertTrue(all(math.isfinite(x) for x in (archive_volume[1], exe_volume[1])))
        self.assertNotEqual(archive_volume[1], exe_volume[1])

    def test_decompiled_executable_landslides_every_50_not_10_updates(self):
        with patch.object(model, "_landslide_cell") as cell, patch.object(
                model, "depth_elevation") as update:
            state = SimpleNamespace(counter=10, reference_version="executable", pbEnd=8, ymax=5)
            model.oops_im_landsliding(state)
            cell.assert_not_called()
            update.assert_not_called()
            state.reference_version = "archive"
            model.oops_im_landsliding(state)
            cell.assert_called()
            state.reference_version = "executable"
            state.counter = 50
            cell.reset_mock()
            model.oops_im_landsliding(state)
            cell.assert_called()

    def test_cli_matches_direct_model_run_for_both_profiles(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output, direct, ticks = (root / name for name in
                                             ("dem.asc", "out.asc", "direct.asc", "ticks.txt"))
            sample_dem(source)
            seeds = [100, 101, 102, 103, 104, 105]
            ticks.write_text(" ".join(map(str, seeds)))
            dem, header = io.read_dem(source)
            for profile, flags in (("archive", []), ("executable", ["--executable-reference"])):
                with self.subTest(profile=profile):
                    result = subprocess.run(
                        [sys.executable, "-m", "src.cem2d_python", str(source),
                         "--steps", "3", "--height", "0.9", "--period", "7.3",
                         "--angle", "45", "--slr", "2", "--slr-years", "100",
                         "--csharp-ticks", str(ticks), "--output", str(output), *flags],
                        cwd=ROOT, capture_output=True, text=True, timeout=50)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    s = model.create_state(len(dem), len(dem[0]), reference_version=profile)
                    s.WaveIn, s.DoSLR, s.StopAfter = 3, 1, 2
                    s.manual_height, s.manual_period, s.manual_angle = 0.9, 7.3, 45
                    model.configure_water_levels(s, slr=2, slr_years=100)
                    model.load_dem(s, dem)
                    draw = runtime.SeedReplay(seeds, executable=profile == "executable")
                    for _ in range(3):
                        model.advance_wave_cycle(s, draw=draw)
                    io.write_dem(direct, s, header)
                    self.assertEqual(direct.read_bytes(), output.read_bytes())


if __name__ == "__main__":
    unittest.main()
