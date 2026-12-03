"""Verify reporting files against the original C# source; smoke-test CLI and UI."""
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_cem2d_core import ROOT, harness_source, m
from cem2d_python import io, reporting

FIELDS = {
    "int": "counter autorestart Restart_count TotalBeachCells pbEnd ymax CellWidth SLRrate SaveFrequency SaveDEM",
    "double": "Asym Highness WaterLevel HighWaterHeight SLR maxDomainDepth WDThreshold Vol_Dry Cells_Dry Vol_Wet Cells_Wet Start_Vol_Wet Start_Cells_Wet Start_Vol_Dry Start_Cells_Dry WaveAngle Period OffShoreWvHt Duration SlowWeatherCoeff FastWeatherCoeff PercentFineFast PercentFineSlow ErosionRatePerYear coastrotation waveheightchange waveperiodchange",
    "int[,]": "AboveWater",
    "double[,]": "Volume TElevationDomain TElevationCS",
    "int[]": "X Y",
    "string": "wavesavename",
}
KEYS={k for group in FIELDS.values() for k in group.split()}


def sample_dem(path):
    nx=ny=12
    rows=[[2.0 if y<=4 else -(y-4)*0.5 for x in range(nx)] for y in range(ny-1,-1,-1)]
    path.write_text("ncols 12\nnrows 12\nxllcorner 0\nyllcorner 0\ncellsize 100\nNODATA_value -9999\n"+
                    "\n".join(" ".join(map(str,row)) for row in rows)+"\n")


def report_source():
    lines=(ROOT/"references/cem2d-v1.1/CEM2D_v1-1_CODE.cs").read_text(encoding="utf-8").splitlines()
    fields="\n".join(t+" "+", ".join(names.split())+";" for t,names in FIELDS.items())
    methods="\n".join("\n".join(lines[a-1:b]) for a,b in [(22256,22280),(22281,22299),(22300,22324),(22325,22733)])
    snapshot="\n".join(lines[4156:4217])
    common=harness_source()
    common=common[common.index("    static object ReadValue"):].replace(
        "if(t==typeof(bool)) return j.GetBoolean();",
        "if(t==typeof(bool)) return j.GetBoolean();\n        if(t==typeof(string)) return j.GetString();")
    return '''using System;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Globalization;
using System.Text.Json;
using System.Collections.Generic;
class Harness {
const double pi=3.141592654;
double radtodeg=180/pi;
'''+fields+"\n"+methods+"\nvoid Snapshot(){\n"+snapshot+"\n}\n"+'''
void ReportAll() {
    for(counter=0;counter<3;counter++) {
        ResultsData(); WaveOutFile(); SandOutput(); MetaFile(); Snapshot();
    }
}
'''+common


def make_report_state(dem, batch):
    s=m.create_state(12,12,init_beach=5)
    s.autorestart=batch
    m.load_dem(s,dem)
    s.TotalBeachCells=8
    s.X[:8]=list(range(2,10))
    s.Y[:8]=[4]*8
    s.WaveAngle=0.3
    s.Asym,s.Highness=0.7,0.4
    s.SaveFrequency,s.SaveDEM=1,1
    return s


class SupportingTests(unittest.TestCase):
    def test_cli_and_dem(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            sample_dem(p/"in.asc")
            dem,header=io.read_dem(p/"in.asc")
            self.assertEqual(dem[0][0],2)
            self.assertEqual(dem[0][11],-3.5)
            result=subprocess.run([sys.executable,"-m","src.cem2d_python",str(p/"in.asc"),
                "--steps","3","--height","0.6","--period","8","--angle","15","--output",str(p/"out.asc")],
                cwd=ROOT,capture_output=True,text=True,timeout=45)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn("Completed 3 numerical iterations",result.stdout)
            output,header=io.read_dem(p/"out.asc")
            self.assertEqual((len(output),len(output[0])),(12,12))

    def test_reporting_against_csharp(self):
        dotnet=shutil.which("dotnet")
        if dotnet is None:
            if os.environ.get("REQUIRE_CSHARP")=="1":
                self.fail("C# SDK required")
            self.skipTest("C# SDK unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            sample_dem(p/"in.asc")
            dem,_=io.read_dem(p/"in.asc")
            (p/"Reports.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
            (p/"Program.cs").write_text(report_source(),encoding="utf-8")
            subprocess.run([dotnet,"build","--nologo","-v","quiet"],cwd=p,check=True,timeout=120)
            compared=0
            for batch in (0,1):
                s=make_report_state(dem,batch)
                state={k:v for k,v in vars(s).items() if k in KEYS}
                pyroot=p/f"py{batch}"/"OUTPUT_FILES"
                csroot=p/f"cs{batch}"
                csroot.mkdir()
                result=subprocess.run([dotnet,str(p/"bin/Debug/net8.0/Reports.dll")],cwd=csroot,
                    input=json.dumps(dict(state=state,ops=[["ReportAll"]]))+"\n",
                    capture_output=True,text=True,timeout=60)
                self.assertEqual(result.returncode,0,result.stderr)
                for counter in range(3):
                    s.counter=counter
                    reporting.results_data(s,pyroot)
                    reporting.wave_out_file(s,pyroot)
                    reporting.sand_output(s,pyroot)
                    reporting.meta_file(s,pyroot)
                    reporting.dem_snapshot(s,pyroot)
                csroot=csroot/"OUTPUT_FILES"
                names=sorted(f.relative_to(pyroot) for f in pyroot.rglob("*") if f.is_file())
                self.assertEqual(names,sorted(f.relative_to(csroot) for f in csroot.rglob("*") if f.is_file()))
                for name in names:
                    a=(pyroot/name).read_text().split()
                    b=(csroot/name).read_text().split()
                    self.assertEqual(len(a),len(b),name)
                    for x,y in zip(a,b):
                        compared+=1
                        try:
                            v,w=float(x),float(y)
                        except ValueError:
                            self.assertEqual(x,y,name)
                            continue
                        self.assertTrue((math.isnan(v) and math.isnan(w)) or
                            math.isclose(v,w,rel_tol=1e-12,abs_tol=1e-12),(name,x,y))
            print(f"Reporting C# parity: 2 runs, {compared} output tokens")

    def test_gui_smoke(self):
        xvfb=shutil.which("xvfb-run")
        if xvfb is None or importlib.util.find_spec("tkinter") is None:
            self.skipTest("Tkinter or virtual display unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"in.asc"
            sample_dem(path)
            code='''import tkinter as tk
import sys,time
from src.cem2d_python import gui
def fail(title,message): raise RuntimeError(message)
gui.messagebox.showerror=fail
root=tk.Tk()
app=gui.CEM2DApp(root)
app.dem_path.set(sys.argv[1])
app.load()
app.steps.set("2")
app.height.set("0.6")
app.angle.set("15")
app.run()
until=time.monotonic()+15
while app.running and time.monotonic()<until: root.update()
assert app.state.counter==2, app.state.counter
root.destroy()
'''
            result=subprocess.run([xvfb,"-a",sys.executable,"-c",code,str(path)],
                cwd=ROOT,capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr)


if __name__=="__main__":
    unittest.main()
