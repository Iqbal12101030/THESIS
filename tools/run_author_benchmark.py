"""Verify the author-supplied DEM and compare C# with Python on that grid.

Not a replay of the old binary's unknown wall-clock random sequence.
Pass --steps 3651 for the uploaded day-3650 output horizon.
"""
import argparse
import hashlib
import gzip
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from test_cem2d_simulation import KEYS, simulation_source, python_simulate, m
from cem2d_python import io

DEM_MD5="a40ff9bc80990109457dd23b89369409"
ARCHIVE_MD5="99ba3d2cb2fd04cb90c5460794c7e394"
UPLOADED={"DEM_File_0.dat":"e164a7543038816ef5c172646a1cb3a1",
          "DEM_File_3650.dat":"077eff76c6fb4205a4b80e4a98d09671",
          "CEM2D.exe":"90242c6869640d9ddf19efee1a2e2a6e"}

def md5(path):
    digest=hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            digest.update(chunk)
    return digest.hexdigest()

def compare(a,b,path="state"):
    if isinstance(a,dict):
        if a.keys()!=b.keys(): raise AssertionError(path+" field mismatch")
        return sum(compare(v,b[k],path+"."+k) for k,v in a.items())
    if isinstance(a,list):
        if len(a)!=len(b): raise AssertionError(path+" length mismatch")
        return sum(compare(x,y,path+f"[{i}]") for i,(x,y) in enumerate(zip(a,b)))
    if isinstance(a,(int,float)) and not isinstance(a,bool):
        if not math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12):
            raise AssertionError((path,a,b))
    elif a!=b:
        raise AssertionError((path,a,b))
    return 1

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path,help="Official ZIP or uploaded DEM_Example.txt")
    parser.add_argument("--steps",type=int,default=30)
    args=parser.parse_args()
    if args.steps<1: parser.error("steps must be positive")
    with tempfile.TemporaryDirectory() as folder:
        p=Path(folder)
        if zipfile.is_zipfile(args.input):
            assert md5(args.input)==ARCHIVE_MD5, "Archive checksum mismatch"
            with zipfile.ZipFile(args.input) as z:
                matches=[n for n in z.namelist() if n.endswith("/INPUT_FILES/Paper_coast_4.txt")]
                assert len(matches)==1,matches
                dem_bytes=z.read(matches[0])
                for name,digest in UPLOADED.items():
                    candidates=[n for n in z.namelist() if n.rsplit("/",1)[-1].lower()==name.lower()]
                    exact=[n for n in candidates if hashlib.md5(z.read(n)).hexdigest()==digest]
                    print(f"Uploaded {name}: {len(exact)} byte-identical archive entries",flush=True)
        elif args.input.suffix=='.gz':
            dem_bytes=gzip.decompress(args.input.read_bytes())
        else:
            dem_bytes=args.input.read_bytes()
        assert hashlib.md5(dem_bytes).hexdigest()==DEM_MD5,"Not the uploaded benchmark DEM"
        path=p/"dem.asc"
        path.write_bytes(dem_bytes)
        dem,_=io.read_dem(path)
        assert (len(dem),len(dem[0]))==(53,200)
        print("Author DEM confirmed byte-identical (53 x 200, 100 m)",flush=True)

        s=m.create_state(53,200)
        s.WaveIn=0
        s.OffShoreWvHt,s.Period,s.Asym,s.Highness=0.5,12.0,0.75,0.2
        s.Duration=1.0
        s.StopAfter=float(args.steps+1)
        # Reproducible test forcing: not claimed to be the authors' actual draws.
        rng=random.Random(20261203)
        s.draws=[rng.randrange(1,1001)/1000.0 for _ in range(5*args.steps+10)]
        s.drawIndex=0
        state={k:v for k,v in vars(s).items() if k in KEYS}
        cases=[dict(state=state,dem=dem,cycles=n) for n in sorted({0,1,min(10,args.steps),args.steps})]
        (p/"Sim.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
        (p/"Program.cs").write_text(simulation_source(),encoding="utf-8")
        subprocess.run(["dotnet","build","--nologo","-v","quiet"],cwd=p,check=True,timeout=120)
        result=subprocess.run(["dotnet",str(p/"bin/Debug/net8.0/Sim.dll")],cwd=p,
            input="\n".join(json.dumps(c) for c in cases)+"\n",capture_output=True,text=True,timeout=900)
        if result.returncode: raise RuntimeError(result.stderr)
        rows=result.stdout.splitlines()
        assert len(rows)==len(cases)
        total=0
        for c,row in zip(cases,rows):
            py=python_simulate(c)
            cs=json.loads(row)
            assert py["counter"]==c["cycles"],("Premature termination",py["counter"],c["cycles"])
            total+=compare(py,cs)
            print(f"PASS: {c['cycles']} steps; {py['drawIndex']} shared random draws; datum {py['maxDomainDepth']}",flush=True)
        print(f"Author DEM parity passed: {len(cases)} checkpoints, {total} scalar comparisons",flush=True)

if __name__=="__main__":
    main()
