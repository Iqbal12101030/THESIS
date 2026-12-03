"""Python-only regression checks for CEM2D runtime."""
from pathlib import Path
import tempfile
import unittest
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
