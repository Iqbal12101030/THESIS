"""Differential tests for inactive optional and historical scientific routines."""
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

from test_cem2d_core import ROOT, SCALARS, harness_source, make_state, m
from cem2d_python import optional as o, legacy as l

EXTRA = {
    "int": "MaxFillCell TimeToSweepFullBeach LookDist OWType OWflag drawIndex",
    "double": "CurrentPercentFine BigDistanceToBeach NoWeathering CliffHeight CritBWidth MaxOver OWMinDepth OverwashLimit SlowWeatherCoeff FastWeatherCoeff PercentFineFast PercentFineSlow",
    "int[]": "ClosestBeach",
    "double[]": "MinDistanceToBeach DistanceToBeach AmountWeathered draws",
    "int[,]": "AllBeach",
}
RANGES = [(11099,11345),(11346,11493),(21502,22013),
          (5914,6594),(6595,7544),(11798,12221)]


def state(seed):
    s=make_state(seed)
    s.update(MaxFillCell=1,TimeToSweepFullBeach=50,LookDist=10,OWType=0,
             OWflag=0,drawIndex=0,CurrentPercentFine=0.0,
             BigDistanceToBeach=100000.0,NoWeathering=10.0,CliffHeight=2.0,
             CritBWidth=350.0,MaxOver=0.01,OWMinDepth=0.01,OverwashLimit=60.0,
             SlowWeatherCoeff=0.8,FastWeatherCoeff=1.2,PercentFineFast=0.1,PercentFineSlow=0.2)
    n=s["MaxBeachLength"]
    s["ClosestBeach"]=[3]*n
    s["MinDistanceToBeach"]=[0.0]*n
    s["DistanceToBeach"]=[0.0]*n
    s["AmountWeathered"]=[0.0]*n
    s["draws"]=[0.2,0.8]*20
    s["AllBeach"]=[[0]*s["ymax"] for _ in range(s["pbEnd"])]
    s["TotalRockCells"]=3
    s["XRock"][:4]=[2,3,4,5]
    s["YRock"][:4]=[2,2,2,2]
    s["XRockBehind"][:4]=[2,3,4,5]
    s["YRockBehind"][:4]=[1,1,1,1]
    for j in range(4):
        x,y=s["XRock"][j],s["YRock"][j]
        s["TypeOfRock"][x][y]="f" if j%2 else "s"
        s["PercentFullRock"][x][y]=0.9
        s["PercentFullRock"][x][y-1]=0.8
    return s


def cases():
    for seed in range(12):
        s=state(seed)
        yield s,[["RockCalculations"]]
        yield state(seed),[["OopsImDiffusing_old"]]
        s=state(seed)
        s["PercentFullRock"][2][2]=1e-8
        yield s,[["RockCalculations"]]
    for dx,dy in [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]:
        for k in range(4):
            s=state(k)
            s["X"][:2],s["Y"][:2]=[4-dx,4],[4-dy,4]
            s["AboveWater"]=[[1]*10 for _ in range(10)]
            for x,y in [(4,5),(5,5),(5,4),(5,3)][:k]:
                s["AboveWater"][x][y]=0
            yield s,[["FindNextTideCell_1",4,4,1],["FindNextTideCell_Jan23",4,4,1]]
    for ow in (0,1):
        for angle in (-0.2,0.0,0.2):
            s=state(0)
            s["OWType"]=ow
            s["SurroundingAngle"]=[angle]*s["MaxBeachLength"]
            s["AboveWater"]=[[int(y in (2,5,6)) for y in range(10)] for x in range(10)]
            s["AllBeach"]=copy.deepcopy(s["AboveWater"])
            s["X"][:7]=[2,3,4,5,6,7,8]
            s["Y"][:7]=[6]*7
            s["TElevationCS"]=[[3.0]*10 for _ in range(10)]
            yield s,[["DoOverwash",4,6,4,4,4.5,5.0,200.0,2]]
            yield copy.deepcopy(s),[["CheckOverwash",2]]
            s["InShadow"]=["n"]*s["MaxBeachLength"]
            yield s,[["CheckOverwashSweep"]]


def run_python(state,ops):
    s=SimpleNamespace(**copy.deepcopy(state))
    def draw():
        value=s.draws[s.drawIndex]
        s.drawIndex+=1
        return value
    methods={"RockCalculations":o.rock_calculations,
             "OopsImDiffusing_old":l.oops_im_diffusing_old,
             "FindNextTideCell_1":l.find_next_tide_cell_1,
             "FindNextTideCell_Jan23":l.find_next_tide_cell_jan23,
             "DoOverwash":o.do_overwash,"CheckOverwash":o.check_overwash,
             "CheckOverwashSweep":lambda s:o.check_overwash_sweep(s,draw)}
    for name,*args in ops:
        methods[name](s,*args)
    return vars(s)


def source():
    lines=(ROOT/"references/cem2d-v1.1/CEM2D_v1-1_CODE.cs").read_text(encoding="utf-8").splitlines()
    fields="\n".join(t+" "+", ".join(names.split())+";" for t,names in EXTRA.items())
    methods="\n".join("\n".join(lines[a-1:b]) for a,b in RANGES)
    code=harness_source()
    code=code.replace("    static object ReadValue(JsonElement j, Type t) {",
        fields+"\n"+'''    static class MessageBox {
        public static void Show(string message) { throw new Exception(message); }
    }
    double RandZeroToOne() { return draws[drawIndex++]; }
'''+methods+"\n    static object ReadValue(JsonElement j, Type t) {")
    code=code.replace('var args=op.EnumerateArray().Skip(1).Select(v=>(object)v.GetInt32()).ToArray();',
        'var parameters=method.GetParameters(); var args=op.EnumerateArray().Skip(1).Select((v,i)=>ReadValue(v,parameters[i].ParameterType)).ToArray();')
    return code


class OptionalTests(unittest.TestCase):
    def test_python_cases(self):
        for i,(s,ops) in enumerate(cases()):
            with self.subTest(case=i,ops=ops):
                run_python(s,ops)

    def test_reference_parity(self):
        dotnet=shutil.which("dotnet")
        if not dotnet:
            if os.environ.get("REQUIRE_CSHARP")=="1":
                self.fail("C# SDK required")
            self.skipTest("C# SDK unavailable")
        data=list(cases())
        expected=[run_python(s,ops) for s,ops in data]
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"Optional.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
            (p/"Program.cs").write_text(source(),encoding="utf-8")
            subprocess.run([dotnet,"build","--nologo","-v","quiet"],cwd=p,check=True,timeout=120)
            result=subprocess.run([dotnet,str(p/"bin/Debug/net8.0/Optional.dll")],cwd=p,
                input="\n".join(json.dumps(dict(state=s,ops=ops)) for s,ops in data)+"\n",
                capture_output=True,text=True,timeout=120)
            self.assertEqual(result.returncode,0,result.stderr)
        rows=result.stdout.splitlines()
        self.assertEqual(len(rows),len(data))
        count=0
        def compare(a,b,path):
            nonlocal count
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys(),path)
                for k in a: compare(a[k],b[k],path+"."+k)
            elif isinstance(a,list):
                self.assertEqual(len(a),len(b),path)
                for i,(x,y) in enumerate(zip(a,b)): compare(x,y,path+f"[{i}]")
            else:
                count+=1
                if isinstance(a,(int,float)) and not isinstance(a,bool):
                    self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(path,a,b))
                else:
                    self.assertEqual(a,b,path)
        for i,(a,row) in enumerate(zip(expected,rows)):
            compare(a,json.loads(row),f"case {i}: {data[i][1]}")
        print(f"Optional/legacy C# parity: {len(data)} cases, {count} scalar comparisons")

if __name__=="__main__":
    unittest.main()
