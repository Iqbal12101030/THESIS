"""Headless timestep and initialization parity using original CEM2D methods.

GUI/output methods are stubbed only in the C# test harness. Both engines
receive identical deterministic random draws, so this does not compare RNGs.
"""
import copy
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
import unittest

from test_cem2d_core import ROOT, SCALARS, harness_source, m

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
EXTRA_RANGES = [(3413,3641),(3836,4313),(4421,4441),(4442,4473),
                (4891,5000),(5001,5089),(13843,13883),(19990,20047),(21055,21100)]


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
    # Short arrays exercise original water-level wrap behaviour.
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


def simulation_source():
    lines = (ROOT / "references/cem2d-v1.1/CEM2D_v1-1_CODE.cs").read_text(encoding="utf-8").splitlines()
    extra = "\n".join(t+" "+", ".join(names.split())+";" for t,names in EXTRA.items())
    methods = "\n".join("\n".join(lines[a-1:b]) for a,b in EXTRA_RANGES)
    stubs = '''
    class Control { public string Text = ""; public bool Checked; }
    Control InfoStatusPanel = new Control(), IterationStatusPanel = new Control(),
        TimeStatusPanel = new Control(), WaveFileTB = new Control(),
        ColumnTB = new Control(), RowsTB = new Control(),
        WAngleTB = new Control(), WPeriodTB = new Control(), WHeightTB = new Control(),
        DoTidesTick = new Control(), DoSLRTick = new Control();
    int input_type_flag, AgeUpdate = 10, SaveAge = 0, SaveImage = 0,
        SaveDEM = 0, SaveFrequency = 3650, StartSavingAt = 0, maxRuns = 1;
    char Wavedata = 'n';
    double TotalVolumeEnd, TotalVolAboveEnd;
    TimeSpan startTime, endTime, speed;
    enum DialogResult { Yes, No }
    enum MessageBoxButtons { YesNo }
    enum MessageBoxDefaultButton { Button1 }
    enum MessageBoxOptions { DefaultDesktopOnly }
    static class MessageBox {
        public static DialogResult Show(string a,string b,MessageBoxButtons c,
            object d,MessageBoxDefaultButton e,MessageBoxOptions f)
            { throw new Exception("Unexpected GUI stop branch"); }
    }
    static class Application {
        public static void Restart() { throw new Exception("Unexpected restart"); }
        public static void Exit() { throw new Exception("Unexpected exit"); }
    }
    class MessageBoxIcon { public static object Warning; }
    void ResultsData() { }
    void SaveImageFunct() { }
    void WaveOutFile() { }
    double RandZeroToOne() { return draws[drawIndex++]; }
'''
    source = harness_source().replace("using System.IO;", "using System.IO;\nusing System.Text.RegularExpressions;")
    source = source.replace("    static object ReadValue(JsonElement j, Type t) {",
                            extra+"\n"+stubs+"\n"+methods+"\n    static object ReadValue(JsonElement j, Type t) {")
    source = source.replace("if(t==typeof(bool)) return j.GetBoolean();",
                            "if(t==typeof(bool)) return j.GetBoolean();\n        if(t==typeof(string)) return j.GetString();")
    start = source.index("            foreach(var op in doc.RootElement.GetProperty(\"ops\").EnumerateArray())")
    end = source.index("            var output=", start)
    source = source[:start]+'''
            h.DoTidesTick.Checked = h.DoTides == 1;
            h.DoSLRTick.Checked = h.DoSLR == 1;
            h.WAngleTB.Text = h.manual_angle.ToString("R");
            h.WPeriodTB.Text = h.manual_period.ToString("R");
            h.WHeightTB.Text = h.manual_height.ToString("R");
            h.WaveFileTB.Text = "test.dat";
            Directory.CreateDirectory("INPUT_FILES/WaveClimate");
            File.WriteAllText("INPUT_FILES/WaveClimate/test.dat","10 8 0.6\\n-10 9 0.7\\n");
            var dem=doc.RootElement.GetProperty("dem");
            using(var f=new StreamWriter("INPUT_FILES/Paper_coast_4.txt")) {
                f.WriteLine("ncols "+h.xmax+"\\nnrows "+h.ymax+"\\nxllcorner 0\\nyllcorner 0\\ncellsize 100\\nNODATA_value -9999");
                for(int y=h.ymax-1;y>=0;y--) {
                    for(int x=0;x<h.xmax;x++) f.Write(dem[x][y].GetDouble().ToString("R")+" ");
                    f.WriteLine();
                }
            }
            h.load_DEM();
            int cycles=doc.RootElement.GetProperty("cycles").GetInt32();
            for(int j=0;j<cycles;j++) h.CEMmain(null,EventArgs.Empty);
'''+source[end:]
    return source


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
    def test_water_levels(self):
        s=m.create_state(12,12)
        s.DoTides=s.DoSLR=1
        s.StopAfter=730
        m.configure_water_levels(s,-0.2,0.8,0.5,1,True)
        self.assertEqual(len(s.WLArray),8761)
        self.assertAlmostEqual(s.WLArray[4380],0.6,places=10)
        self.assertEqual(s.WLArray[-1],-0.2)
        self.assertEqual((s.SLRArray[364],s.SLRArray[365],s.SLRArray[730]),(0,0.5,1.0))

    def test_headless_manual_smoke(self):
        case=make_case(3,0,0,1,3)
        actual=python_simulate(case)
        self.assertEqual(actual["counter"],3)
        self.assertTrue(all(math.isfinite(v) for col in actual["Volume"] for v in col))

    def test_timestep_reference_parity(self):
        dotnet=shutil.which("dotnet")
        if not dotnet:
            if os.environ.get("REQUIRE_CSHARP")=="1":
                self.fail("C# SDK required")
            self.skipTest("C# SDK unavailable")
        data=list(cases())
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"Sim.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
            (p/"Program.cs").write_text(simulation_source(),encoding="utf-8")
            subprocess.run([dotnet,"build","--nologo","-v","quiet"],cwd=p,check=True,timeout=120)
            wave_path=p/"INPUT_FILES/WaveClimate"
            wave_path.mkdir(parents=True)
            (wave_path/"test.dat").write_text("10 8 0.6\n-10 9 0.7\n")
            before=Path.cwd()
            try:
                os.chdir(p)
                expected=[python_simulate(c) for c in data]
            finally:
                os.chdir(before)
            result=subprocess.run([dotnet,str(p/"bin/Debug/net8.0/Sim.dll")],cwd=p,
                input="\n".join(json.dumps(c) for c in data)+"\n",
                capture_output=True,text=True,timeout=120)
            self.assertEqual(result.returncode,0,result.stderr)
        rows=result.stdout.splitlines()
        self.assertEqual(len(rows),len(data))
        compared=0
        def compare(a,b,path):
            nonlocal compared
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys(),path)
                for k in a: compare(a[k],b[k],path+"."+k)
            elif isinstance(a,list):
                self.assertEqual(len(a),len(b),path)
                for i,(x,y) in enumerate(zip(a,b)): compare(x,y,path+f"[{i}]")
            else:
                compared+=1
                if isinstance(a,(int,float)) and not isinstance(a,bool):
                    self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(path,a,b))
                else:
                    self.assertEqual(a,b,path)
        for i,(a,row) in enumerate(zip(expected,rows)):
            compare(a,json.loads(row),f"case {i}")
        print(f"Simulation C# parity: {len(data)} cases, {compared} scalar comparisons")
        self.assertTrue(any(a["counter"]>=3 for a in expected))


if __name__=="__main__":
    unittest.main()
