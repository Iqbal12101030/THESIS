"""test cem2d runtime"""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from test_cem2d_core import m
from cem2d_python import runtime, compat

class RuntimeTests(unittest.TestCase):
    def test_seed_replay(self):
        seeds=[0,1,-1,42,-2147483648,2147483647]
        draws=[runtime.framework_draw(seed) for seed in seeds]
        self.assertEqual(draws[1],draws[2])
        self.assertTrue(all(0.001 <= draw <= 1.0 for draw in draws))
        replay=runtime.SeedReplay(seeds)
        self.assertEqual([replay() for _ in seeds],draws)
        self.assertEqual(replay.count,len(seeds))
        with self.assertRaises(StopIteration): replay()

    def test_original_csharp_random_uses_dotnet_legacy_seed_per_draw(self):
        # C# RandZeroToOne() creates NEW Random(), seeded by Environment.TickCount.
        # An identical tick must yield an identical draw, unlike an advancing PRNG.
        for tick in (0, 1, -1, 42, -2147483648, 2147483647):
            with self.subTest(tick=tick):
                with patch.object(runtime, "csharp_tick_count", return_value=tick):
                    self.assertEqual(m.rand_zero_to_one(), runtime.framework_draw(tick))
                    self.assertEqual(m.rand_zero_to_one(), runtime.framework_draw(tick))

    def test_original_random_does_not_call_python_randrange(self):
        with patch.object(runtime, "csharp_tick_count", return_value=20261221):
            with patch("random.randrange", side_effect=AssertionError("Not C# Random")):
                self.assertEqual(m.rand_zero_to_one(), runtime.framework_draw(20261221))

    def test_dotnet_clock_seed_wrap_semantics(self):
        self.assertEqual(runtime._int32(4294967295), -1)
        self.assertEqual(runtime._int32(2147483648), -2147483648)

    def test_config_round_trip(self):
        data={"DigitalElevationModel":{"DEMTick":"true","DEMTextBox":"DEM_Example.txt"},
              "WaveClimate":{"ManWavTick":"false","WAngleTB":"0.5"},
              "DescripTB":{"DescripTB":"Test & retain settings"}}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"config.xml"
            compat.write_config(path,data)
            self.assertEqual(compat.read_config(path),data)

    def test_inactive_and_legacy_output(self):
        s=m.create_state(8,6)
        self.assertEqual(compat.mass_count(s),0)
        self.assertEqual(compat.init_wiggly(s),0)
        self.assertEqual(compat.init_block(s),0)
        self.assertIsNone(compat.fix_beach(s))
        self.assertEqual(compat.color_hsv_to_rgb(120,1,1),(0,1,0))
        self.assertEqual(compat.color_hsv_to_rgb(360,1,1,(1,2,3)),(1,2,3))
        with tempfile.TemporaryDirectory() as tmp:
            compat.save_data(s,1,0,["ncols 8","nrows 6","xllcorner 0","yllcorner 0","cellsize 100","NODATA_value -9999"],tmp)
            result=(Path(tmp)/"OUTPUT_FILES/DEM.out").read_text()
            self.assertEqual(result.splitlines()[1],"nrows         18")
            self.assertEqual(len(result.splitlines()[6:]),8)
            self.assertTrue(all(not v for v in result.splitlines()[6:]))
