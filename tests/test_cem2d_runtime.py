"""Test .NET seed replay and remaining original compatibility functions."""
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import tempfile
import unittest
from test_cem2d_core import m
from cem2d_python import runtime, compat

class RuntimeTests(unittest.TestCase):
    def test_seed_reference(self):
        dotnet=shutil.which("dotnet")
        if not dotnet:
            if os.environ.get("REQUIRE_CSHARP")=="1": self.fail("C# SDK required")
            self.skipTest("C# SDK unavailable")
        rng=random.Random(1234)
        seeds=[-2147483648,-2147483647,-1,0,1,2147483646,2147483647]
        seeds += [rng.randint(-2147483648,2147483647) for _ in range(1000)]
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"Rng.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
            (p/"Program.cs").write_text('using System; using System.Globalization; class Program { static void Main(){ CultureInfo.CurrentCulture=CultureInfo.InvariantCulture; string l; while((l=Console.ReadLine())!=null){double n=new Random(int.Parse(l)).Next(0,1000); Console.WriteLine(((n+1)/1000).ToString("R"));}}}')
            subprocess.run([dotnet,"build","--nologo","-v","quiet"],cwd=p,check=True,timeout=120)
            r=subprocess.run([dotnet,str(p/"bin/Debug/net8.0/Rng.dll")],input="\n".join(map(str,seeds))+"\n",capture_output=True,text=True,check=True,timeout=60)
        expected=list(map(float,r.stdout.splitlines()))
        actual=[runtime.framework_draw(s) for s in seeds]
        self.assertEqual(actual,expected)
        replay=runtime.SeedReplay(seeds)
        self.assertEqual([replay() for _ in seeds],expected)
        self.assertEqual(replay.count,len(seeds))
        print(f".NET seeded draw parity: {len(seeds)} exact comparisons")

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
