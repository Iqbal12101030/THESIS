"""test cem2d simulation"""
import copy
import math
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from test_cem2d_core import ROOT, SCALARS, m
from cem2d_python import grid, io

EXTRA = {
    "int": "WaveIn Wavecount DoTides DoSLR WLCount SLRCount SLRrate FindStart FindRockStart FindCellError seed hit HaveSinks NumSinks ColumnSinks drawIndex",
    "double": "coastrotation Duration Asym Highness waveperiodchange waveheightchange WaveAngleIn WavePeriodIn WaveHeightIn SLR HighWaterHeight StopAfter cycle time_factor save_time saveinterval TotalSediment Sinkiness manual_angle manual_period manual_height",
    "char": "StartFromFile",
    "double[]": "WaveProb WaveMax WLArray SLRArray draws",
    "int[]": "SinkX SinkY",
    "string": "realWave_Content readwavename wavesavename wave_filename",
    "string[]": "realWave_Split",
}
KEYS = {key for group in (*SCALARS.values(), *EXTRA.values()) for key in group.split()}
def make_case(mode, tides, slr, duration, n_cycles, variant=0):
    nx, ny = 12, 12
    dem = [[2.0 if y <= 4 + (1 if variant and 3 <= x <= 5 else 0)
            else -(y-4)*0.5 for y in range(ny)] for x in range(nx)]
    s = m.create_state(nx, ny, init_beach=5)
    s.WaveIn, s.DoTides, s.DoSLR = mode, tides, slr
    s.Duration, s.StopAfter = duration, 10000.0
    s.manual_angle, s.manual_period, s.manual_height = 15.0, 8.0, 0.6
    s.coastrotation, s.Asym, s.Highness = 0.0, 0.7, 0.7
    s.WaveProb[1:3], s.WaveMax[:3] = [0.5, 1.1], [-20, 0, 20]
    s.wave_filename = "INPUT_FILES/WaveClimate/test.dat"
    s.draws = [0.2,0.1,0.7,0.4,0.9,0.3,0.6,0.2]*20
    s.drawIndex = 0
    m.configure_water_levels(s, low_tide=-0.1, high_water_height=0.2,
                             slr=0.01, slr_years=1)
    if tides:
        s.WLArray = [-0.1, 0.1]
    if slr:
        s.SLRArray = [0.0, 0.002]
    state = {key:value for key,value in vars(s).items() if key in KEYS}
    return dict(state=state, dem=dem, cycles=n_cycles)


def cases():
    yield make_case(3,0,0,1,0)
    yield make_case(3,0,0,1,0,1)
    for mode in (0,1,2,3):
        for tides,slr in ((0,0),(1,0),(1,1)):
            yield make_case(mode,tides,slr,1,3)
    yield make_case(3,0,0,2,2)
    yield make_case(3,1,1,1.5,2)
    yield make_case(2,0,0,1,4,1)
    yield make_case(3,0,1,1,3)
    yield make_case(3,0,0,1,4,1)


def python_simulate(case):
    s = SimpleNamespace(**copy.deepcopy(case["state"]))
    def draw():
        v = s.draws[s.drawIndex]
        s.drawIndex += 1
        return v
    m.load_dem(s,case["dem"])
    for _ in range(case["cycles"]):
        m.advance_wave_cycle(s,draw)
    return {key:vars(s)[key] for key in case["state"]}


class SimulationTests(unittest.TestCase):
    def test_wave_modes_and_timesteps(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"INPUT_FILES/WaveClimate"
            path.mkdir(parents=True)
            (path/"test.dat").write_text("10 8 0.6\n-10 9 0.7\n")
            old=Path.cwd()
            try:
                os.chdir(tmp)
                for i,case in enumerate(cases()):
                    with self.subTest(case=i):
                        result=python_simulate(case)
                        self.assertEqual(result["counter"],math.ceil(case["state"]["Duration"])*case["cycles"])
                        self.assertTrue(all(math.isfinite(v) for col in result["Volume"] for v in col))
            finally:
                os.chdir(old)


    def test_water_levels(self):
        s=m.create_state(12,12)
        s.DoTides=s.DoSLR=1
        s.StopAfter=730
        m.configure_water_levels(s,-0.2,0.8,0.5,1,True)
        self.assertEqual(len(s.WLArray),8761)
        self.assertAlmostEqual(s.WLArray[4380],0.6,places=10)
        self.assertEqual(s.WLArray[-1],-0.2)
        self.assertEqual((s.SLRArray[364],s.SLRArray[365],s.SLRArray[730]),(0,0.5,1.0))

    def test_sand_balance_with_waves_almost_parallel_to_the_coast(self):
        def gained(height_type, angle):
            dem, _ = io.read_dem(ROOT / "data/cem2d-quickstart/DEM_Example.txt.gz")
            s = m.create_state(53, 200, reference_version="executable")
            s.HeightType, s.WaveIn, s.StopAfter = height_type, 3, 9
            s.manual_height, s.manual_period, s.manual_angle = 0.9, 7.3, angle
            m.load_dem(s, dem)
            columns = range(s.xDisplayStart, s.xDisplayEnd)
            total = lambda: math.fsum(z for x in columns for z in s.TElevationDomain[x]) * 1e4
            before = total()
            for _ in range(3):
                m.advance_wave_cycle(s, draw=lambda: 0.75)
            return total() - before
        for height_type, angle in (("significant", 89.1), ("rms", -89.1)):
            self.assertAlmostEqual(gained(height_type, angle), 0, delta=0.01)
        # The original formula keeps the original CEM2D shadow search.
        self.assertGreater(abs(gained("original", 89.1)), 1)

    def test_run_continues_past_a_one_cell_wide_spit(self):
        # Land two cells high and one cell wide: the original search stops there.
        dem = [[2.0 if y <= (6 if x == 5 else 4) else -(y - 4) * 0.5
                for y in range(14)] for x in range(12)]
        s = m.create_state(12, 14, init_beach=5)
        s.WaveIn, s.StopAfter = 3, 9
        s.manual_angle, s.manual_period, s.manual_height = 15.0, 8.0, 0.6
        m.load_dem(s, dem)
        m.periodic_boundary_copy(s)
        s.TurnBack = False
        grid.find_beach_cells(s, 1)
        self.assertEqual(s.FellOffArray, "y")
        self.assertIsNot(m.advance_morphology(s, lambda: 0.75), False)
        self.assertTrue(s.TurnBack)
        self.assertEqual((s.FellOffArray, s.X[s.TotalBeachCells]), ("n", s.pbEnd - 1))
        self.assertIn((11, 6), list(zip(s.X, s.Y)))

    def test_headless_manual_smoke(self):
        case=make_case(3,0,0,1,3)
        actual=python_simulate(case)
        self.assertEqual(actual["counter"],3)
        self.assertTrue(all(math.isfinite(v) for col in actual["Volume"] for v in col))

if __name__=="__main__":
    unittest.main()
