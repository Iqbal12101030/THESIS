"""Python-only regression checks for CEM2D core."""
import copy
import math
from pathlib import Path
import random
import sys
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cem2d_python import model as m

METHODS = {
    "DetermineAngles": m.determine_angles,
    "DetermineSedTransport": m.determine_sed_transport,
    "FlowInCell": m.flow_in_cell, "FixFlow": m.fix_flow,
    "AdjustShore": m.adjust_shore, "FindTideBeach": m.find_tide_beach,
    "VolumeRecal": m.volume_recal, "DepthElevation": m.depth_elevation,
    "OopsImLandsliding": m.oops_im_landsliding,
    "ShorelineLandslide": m.shoreline_landslide,
    "PeriodicBoundaryCopy": m.periodic_boundary_copy, "ZeroVars": m.zero_vars,
    "ShadowSweep": m.shadow_sweep, "ShadowSweep_domain": m.shadow_sweep_domain,
    "FindAverageShoreface": m.find_average_shoreface, "DoSource": m.do_source,
    "FindNextCell": m.find_next_cell, "FindNextTideCell": m.find_next_tide_cell,
    "FindNextRockCell": m.find_next_rock_cell, "FindBeachCells": m.find_beach_cells,
    "FindTideBeachCells": m.find_tide_beach_cells, "FindRockCells": m.find_rock_cells,
}

# Types match fields in the original C# source. Static scalar fields become
# instance fields here solely to isolate test cases.
SCALARS = {
    "int": "TotalBeachCells TotalRockCells MaxBeachLength xmax ymax pbEnd xDisplayStart xDisplayEnd CellWidth InitialDepth InitBeach DepthShoreface MaxDist counter FlowZeroCount Resuldata_freq autorestart Restart_count NextX NextY BehindX BehindY NextRockX NextRockY BehindRockX BehindRockY ShadowYMax NumSources ColumnSources TimeStepValue",
    "double": "WaveAngle Period OffShoreWvHt WaterLevel maxDomainDepth WDThreshold ShelfSlope ShorefaceSlope Depth Distance Yintercept DepthEffective ShadowStepDistance",
    "char": "FellOffArray FellOffRockArray",
    "int[]": "X Y XBehind YBehind XRock YRock XRockBehind YRockBehind initialX initialY direction numCells SourceX SourceY",
    "double[]": "ShorelineAngle SurroundingAngle VolumeAcrossBorder ActualVolumeAcross VolumeIn VolumeOut Angle_1",
    "char[]": "UpWind InShadow DirectionAcrossBorder FlowThroughCell",
    "int[,]": "AllRock AboveWater ShorelineCell Linear_Shoreline Age",
    "bool[,]": "AboveTideOLD",
    "char[,]": "TypeOfRock",
    "double[,]": "PercentFullSand PercentFullRock Elevation Volume PreviousVolume VolumeChange DepthShelf DepthShelfMaterial WaterDepth0 DomainDepthCS TElevationCS TElevationDomain SedimentChange InShadow_domain",
}


def make_state(seed):
    r = random.Random(seed)
    width, height, length = 10, 10, 24
    s = dict(TotalBeachCells=6, TotalRockCells=0, MaxBeachLength=length,
             xmax=5, ymax=height, pbEnd=width, xDisplayStart=2, xDisplayEnd=7,
             CellWidth=100, InitialDepth=10, InitBeach=3, DepthShoreface=10,
             MaxDist=12, counter=seed % 3, FlowZeroCount=3, Resuldata_freq=3650,
             autorestart=0, Restart_count=1, NextX=-2, NextY=-2, BehindX=-2,
             BehindY=-2, NextRockX=-2, NextRockY=-2, BehindRockX=-2,
             BehindRockY=-2, ShadowYMax=8, NumSources=2, ColumnSources=seed % 2,
             TimeStepValue=1 + seed % 3, WaveAngle=r.choice([-0.8, -0.3, 0.0, 0.3, 0.8]),
             Period=r.choice([4.0, 8.0, 14.0]), OffShoreWvHt=r.choice([0.5, 1.7, 4.0]),
             WaterLevel=r.choice([-0.5, 0.0, 0.5]), maxDomainDepth=10.0,
             WDThreshold=0.005, ShelfSlope=0.1, ShorefaceSlope=0.01,
             Depth=0.0, Distance=0.0, Yintercept=0.0, DepthEffective=0.0,
             ShadowStepDistance=0.2, FellOffArray="n", FellOffRockArray="n")
    for name in SCALARS["int[]"].split():
        s[name] = [r.randrange(2, 8) for _ in range(length)]
    s["X"][:8] = [1, 2, 3, 4, 5, 6, 7, 8]
    s["Y"][:8] = [3, 3, 4, 4, 3, 3, 4, 4]
    for name in SCALARS["double[]"].split():
        s[name] = [r.uniform(0, 150000) for _ in range(length)]
    s["ShorelineAngle"] = [r.choice([-1.2, -0.7, -0.2, 0.0, 0.3, 0.9, 2.9])
                          for _ in range(length)]
    s["ShorelineAngle"][0] = 0.0
    s["UpWind"] = [r.choice("ud?") for _ in range(length)]
    s["InShadow"] = [r.choice("nny") for _ in range(length)]
    s["DirectionAcrossBorder"] = [r.choice("rl?") for _ in range(length)]
    s["FlowThroughCell"] = [r.choice("RCLD?") for _ in range(length)]
    for name in SCALARS["int[,]"].split():
        s[name] = [[r.randrange(2) for y in range(height)] for x in range(width)]
    s["AboveTideOLD"] = [[bool(r.randrange(2)) for y in range(height)] for x in range(width)]
    s["TypeOfRock"] = [[r.choice("fs") for y in range(height)] for x in range(width)]
    for name in SCALARS["double[,]"].split():
        s[name] = [[r.uniform(0, 15) for y in range(height)] for x in range(width)]
    s["DomainDepthCS"] = [[2.0 for y in range(height)] for x in range(width)]
    s["TElevationCS"] = [[r.uniform(5, 18) for y in range(height)] for x in range(width)]
    s["TElevationDomain"] = [[s["TElevationCS"][x][y] + 2 for y in range(height)] for x in range(width)]
    s["Volume"] = [[s["TElevationCS"][x][y] * 10000 for y in range(height)] for x in range(width)]
    s["VolumeChange"] = [[r.uniform(-2, 2) for y in range(height)] for x in range(width)]
    s["SedimentChange"] = [[r.uniform(-1, 1) for y in range(height)] for x in range(width)]
    return s


def cases():
    # Numerical unit cases and a chained transport/elevation sequence.
    for seed in range(12):
        for ops in [
            [["DetermineAngles"]], [["DetermineSedTransport"]],
            [["FlowInCell"], ["FixFlow"]], [["FindTideBeach"]],
            [["VolumeRecal"]], [["DepthElevation"]], [["OopsImLandsliding"]],
            [["ShorelineLandslide"]], [["PeriodicBoundaryCopy"]], [["ZeroVars"]],
            [["ShadowSweep"], ["ShadowSweep_domain"]],
            [["FindAverageShoreface"]], [["DoSource"]],
            [["DetermineAngles"], ["ShadowSweep"], ["DetermineSedTransport"],
             ["FlowInCell"], ["FixFlow"]] + [["AdjustShore", i] for i in range(6)] +
            [["VolumeRecal"], ["OopsImLandsliding"]],
        ]:
            s = make_state(seed)
            if ops[0][0] in ("OopsImLandsliding", "DetermineAngles"):
                s["counter"] = 0 if seed % 2 == 0 else 1
            if ops[0][0] == "VolumeRecal" and seed == 0:
                s["counter"] = 365
            yield s, ops
        # Independent inflow/outflow classification at each shoreline cell.
        s = make_state(seed)
        s["FlowThroughCell"][:6] = list("?LCDR?")
        yield s, [["AdjustShore", i] for i in range(6)]

    # Probe all incoming directions and different solid-neighbour positions.
    for dx, dy in [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]:
        for k in range(4):
            s = make_state(k)
            s["X"][:2], s["Y"][:2] = [4-dx, 4], [4-dy, 4]
            s["XRock"][:2], s["YRock"][:2] = [4-dx, 4], [4-dy, 4]
            # Multiple occupied cells guarantee bounded tidal search.
            s["AboveWater"] = [[1 for _ in range(10)] for _ in range(10)]
            for px, py in [(4,5),(5,5),(5,4),(5,3)][:k]:
                s["AboveWater"][px][py] = 0
            s["PercentFullRock"] = [[float(v) for v in col] for col in s["AboveWater"]]
            yield s, [["FindNextCell",4,4,1], ["FindNextTideCell",4,4,1],
                      ["FindNextRockCell",4,4,1]]

    # Straight and gently varying shoreline traces; enough padding for searches.
    for coast in [[3]*10, [3,3,3,4,4,4,3,3,3,3]]:
        for method in ["FindBeachCells", "FindTideBeachCells", "FindRockCells"]:
            s = make_state(0)
            s["AboveWater"] = [[int(y <= coast[x]) for y in range(10)] for x in range(10)]
            s["AllRock"] = copy.deepcopy(s["AboveWater"])
            s["PercentFullRock"] = [[float(v) for v in col] for col in s["AllRock"]]
            s["counter"] = 0
            yield s, [[method, 0]]


def python_run(state, ops):
    s = SimpleNamespace(**copy.deepcopy(state))
    for name, *args in ops:
        METHODS[name](s, *args)
    return vars(s)


class CoreTests(unittest.TestCase):
    def test_conservation_and_clear(self):
        s = SimpleNamespace(**make_state(0))
        initial = sum(sum(col) for col in s.Volume)
        change = sum(sum(col) for col in s.VolumeChange) * s.CellWidth**2
        m.volume_recal(s)
        self.assertTrue(math.isclose(sum(sum(col) for col in s.Volume), initial+change, rel_tol=1e-12))
        self.assertTrue(all(v==0 for col in s.VolumeChange for v in col))
        s.SedimentChange = [[0.0]*s.ymax for _ in range(s.pbEnd)]
        before = sum(sum(col) for col in s.Volume)
        m.oops_im_landsliding(s)
        self.assertTrue(math.isclose(sum(sum(col) for col in s.Volume), before, rel_tol=1e-12))

    def test_python_cases(self):
        for idx,(state,ops) in enumerate(cases()):
            with self.subTest(case=idx, ops=ops):
                python_run(state, ops)

if __name__ == "__main__":
    unittest.main()
