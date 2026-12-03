"""Parity for all three historical shoreline-adjustment variants."""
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
from test_cem2d_core import ROOT, harness_source
from cem2d_python import legacy_adjustment as l

METHODS={
    "AdjustShore_1234":l.adjust_shore_1234,
    "AdjustShore_Part2":l.adjust_shore_part2,
    "AdjustShore_reducePertcent1":l.adjust_shore_reduce_pertcent1,
}

def state(direction, n, flow, wet, edge=False, sink=False):
    width=height=64
    s=dict(pbEnd=width,ymax=height,CellWidth=100,MaxDist=30,
           counter=0,hit=0,lost=0.0,HaveSinks=int(sink),SinkX=[32],
           X=[30,1 if edge else 32,34],Y=[32,2 if edge else 32,32],
           numCells=[0,n,0],direction=[0,direction,0],
           FlowThroughCell=["?",flow,"?"],DirectionAcrossBorder=["r"]*3,
           ActualVolumeAcross=[150000.0,85000.0,0.0],
           VolumeAcrossBorder=[150000.0,85000.0,0.0],
           VolumeIn=[0.0]*3,VolumeOut=[0.0]*3)
    s["AboveWater"]=[[0]*height for _ in range(width)]
    if wet:
        x,y=s["X"][1],s["Y"][1]
        s["AboveWater"][x][y]=1
    s["Volume"]=[[100000.0]*height for _ in range(width)]
    s["VolumeChange"]=[[0.0]*height for _ in range(width)]
    s["TElevationDomain"]=[[5.0]*height for _ in range(width)]
    return s

def cases():
    for name in METHODS:
        for direction in (1,3,5,7):
            for n in (8,24):
                for flow in ("C","D"):
                    yield state(direction,n,flow,False),name
                    yield state(direction,n,flow,True),name
        for direction in (2,4,6,8):
            yield state(direction,24,"C",True),name
        yield state(1,8,"C",True,sink=True),name
        # Trigger the oldest routine's actual forward jumps at a domain edge.
        yield state(5,8,"C",False,edge=True),name

def run_python(state,name):
    s=SimpleNamespace(**copy.deepcopy(state))
    error = None
    try:
        METHODS[name](s,1)
    except IndexError:
        error = 'IndexOutOfRange'
    return dict(vars(s), __error=error)

def source():
    lines=(ROOT/"references/cem2d-v1.1/CEM2D_v1-1_CODE.cs").read_text(encoding="utf-8").splitlines()
    methods="\n".join("\n".join(lines[a-1:b]) for a,b in [(13889,16680),(16681,17617),(17618,18239)])
    code = harness_source().replace("    static object ReadValue(JsonElement j, Type t) {",
        "int HaveSinks, hit; int[] SinkX; double lost;\n"+methods+
        "\n    static object ReadValue(JsonElement j, Type t) {")
    code = code.replace("            foreach(var op in doc.RootElement.GetProperty(\"ops\").EnumerateArray()) {", "            string error=null;\n            foreach(var op in doc.RootElement.GetProperty(\"ops\").EnumerateArray()) {")
    code = code.replace("                method.Invoke(h,args);", "                try { method.Invoke(h,args); } catch(TargetInvocationException e) when(e.InnerException is IndexOutOfRangeException) { error=\"IndexOutOfRange\"; }")
    code = code.replace("            Console.WriteLine(JsonSerializer.Serialize(output));", "            output[\"__error\"]=error;\n            Console.WriteLine(JsonSerializer.Serialize(output));")
    return code

class HistoricalAdjustmentTests(unittest.TestCase):
    def test_python_cases(self):
        for i,(s,name) in enumerate(cases()):
            with self.subTest(case=i,name=name):
                result=run_python(s,name)
                expected_error = 'IndexOutOfRange' if s['Y'][1]==2 and name!='AdjustShore_1234' else None
                self.assertEqual(result['__error'],expected_error)

    def test_reference_parity(self):
        dotnet=shutil.which("dotnet")
        if not dotnet:
            if os.environ.get("REQUIRE_CSHARP")=="1":
                self.fail("C# SDK required")
            self.skipTest("C# SDK unavailable")
        data=list(cases())
        expected=[run_python(s,name) for s,name in data]
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"Historical.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
            (p/"Program.cs").write_text(source(),encoding="utf-8")
            subprocess.run([dotnet,"build","--nologo","-v","quiet"],cwd=p,check=True,timeout=120)
            result=subprocess.run([dotnet,str(p/"bin/Debug/net8.0/Historical.dll")],cwd=p,
                input="\n".join(json.dumps(dict(state=s,ops=[[name,1]])) for s,name in data)+"\n",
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
        print(f"Historical shoreline adjustment C# parity: {len(data)} cases, {count} scalar comparisons")

if __name__=="__main__":
    unittest.main()
