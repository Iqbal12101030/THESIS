"""Differential tests for CEM2D core routines, using the archived C# source."""
import copy
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cem2d_python import model as m

# Exact inclusive source line ranges; original source is never modified.
RANGES = [
    (4318, 4420), (5118, 5138), (5139, 5912), (7545, 8496),
    (8497, 9265), (9266, 9949), (9950, 10567), (10568, 11098),
    (12222, 12718), (12719, 12821), (12822, 12994), (12995, 13039),
    (13040, 13131), (13132, 13244), (13245, 13379), (13381, 13454),
    (13455, 13842), (18240, 19989), (20266, 20979), (21101, 21158),
    (21159, 21325), (21326, 21501), (22014, 22038), (22050, 22075),
]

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


def harness_source():
    lines = (ROOT / "references/cem2d-v1.1/CEM2D_v1-1_CODE.cs").read_text(encoding="utf-8").splitlines()
    assert lines[69].strip() == "const Single g = 9.81F;"
    assert lines[112].strip() == "const double pi = 3.141592654;"
    constants = "\n".join(lines[n-1] for n in (70,81,113,114))
    fields = "\n".join(t + " " + ", ".join(names.split()) + ";" for t,names in SCALARS.items())
    methods = "\n".join("\n".join(lines[a-1:b]) for a,b in RANGES)
    return '''using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Reflection;
using System.Globalization;
using System.Text.Json;
class Harness {
''' + constants + "\n" + fields + '''
    void PauseRun(int x,int y,int z) { throw new Exception("Unsupported PauseRun"); }
''' + methods + '''
    static object ReadValue(JsonElement j, Type t) {
        if (t.IsArray) {
            Type et = t.GetElementType();
            if (t.GetArrayRank() == 1) {
                var a = Array.CreateInstance(et, j.GetArrayLength());
                int i = 0;
                foreach(var v in j.EnumerateArray()) a.SetValue(ReadValue(v,et),i++);
                return a;
            }
            int nx = j.GetArrayLength(), ny = j[0].GetArrayLength();
            var grid = Array.CreateInstance(et,nx,ny);
            for(int x=0;x<nx;x++) for(int y=0;y<ny;y++)
                grid.SetValue(ReadValue(j[x][y],et),x,y);
            return grid;
        }
        if(t==typeof(int)) return j.GetInt32();
        if(t==typeof(double)) return j.GetDouble();
        if(t==typeof(char)) return j.GetString()[0];
        if(t==typeof(bool)) return j.GetBoolean();
        throw new Exception("Unsupported type "+t);
    }
    static object WriteValue(object v) {
        if(v is Array a) {
            if(a.Rank==1) return a.Cast<object>().ToArray();
            var rows = new object[a.GetLength(0)][];
            for(int x=0;x<rows.Length;x++) {
                rows[x] = new object[a.GetLength(1)];
                for(int y=0;y<rows[x].Length;y++) rows[x][y]=a.GetValue(x,y);
            }
            return rows;
        }
        return v;
    }
    static void Main() {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        Directory.CreateDirectory("OUTPUT_FILES");
        string line;
        var flags=BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public;
        while((line=Console.ReadLine())!=null) {
            using var doc=JsonDocument.Parse(line);
            var h=new Harness();
            var state=doc.RootElement.GetProperty("state");
            foreach(var kv in state.EnumerateObject()) {
                var f=typeof(Harness).GetField(kv.Name,flags);
                f.SetValue(h,ReadValue(kv.Value,f.FieldType));
            }
            foreach(var op in doc.RootElement.GetProperty("ops").EnumerateArray()) {
                var method=typeof(Harness).GetMethod(op[0].GetString(),flags);
                var args=op.EnumerateArray().Skip(1).Select(v=>(object)v.GetInt32()).ToArray();
                method.Invoke(h,args);
            }
            var output=new Dictionary<string,object>();
            foreach(var kv in state.EnumerateObject())
                output[kv.Name]=WriteValue(typeof(Harness).GetField(kv.Name,flags).GetValue(h));
            Console.WriteLine(JsonSerializer.Serialize(output));
        }
    }
}
'''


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

    def test_reference_parity(self):
        dotnet = shutil.which("dotnet")
        if dotnet is None:
            if os.environ.get("REQUIRE_CSHARP") == "1":
                self.fail("C# SDK required")
            self.skipTest("C# SDK unavailable")
        data = list(cases())
        expected = [python_run(s, ops) for s,ops in data]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/"Core.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
            (p/"Program.cs").write_text(harness_source(), encoding="utf-8")
            subprocess.run([dotnet,"build","--nologo","-v","quiet"],cwd=p,check=True,timeout=120)
            result = subprocess.run([dotnet,str(p/"bin/Debug/net8.0/Core.dll")],cwd=p,
                input="\n".join(json.dumps(dict(state=s,ops=ops)) for s,ops in data)+"\n",
                capture_output=True,text=True,timeout=120)
            self.assertEqual(result.returncode,0,result.stderr)
        rows = result.stdout.splitlines()
        self.assertEqual(len(rows),len(data))
        compared = 0
        def compare(a,b,path):
            nonlocal compared
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys(),path)
                for key in a: compare(a[key],b[key],path+"."+key)
            elif isinstance(a,list):
                self.assertEqual(len(a),len(b),path)
                for i,(x,y) in enumerate(zip(a,b)): compare(x,y,path+f"[{i}]")
            else:
                compared += 1
                if isinstance(a,(int,float)) and not isinstance(a,bool):
                    self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(path,a,b))
                else:
                    self.assertEqual(a,b,path)
        for i,(a,row) in enumerate(zip(expected,rows)):
            compare(a,json.loads(row),f"case {i} {data[i][1]}")
        print(f"Core C# parity: {len(data)} cases, {compared} scalar comparisons")


if __name__ == "__main__":
    unittest.main()
