"""One-time exact regression against the pre-reorganization Python model.

Run from the root with its baseline commit available in Git:
    python tools/verify_model_reorganization.py
No external compiler or data download required.
"""
import copy
import gzip
import hashlib
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
from types import ModuleType, SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import test_cem2d_core as core
import test_cem2d_simulation as simulation
from cem2d_python import model, io

BASE = "00339ec04308f7b3cdcc2c2361333ad4e7d782d2"


def baseline():
    source = subprocess.check_output(
        ["git", "show", BASE + ":src/cem2d_python/model.py"], cwd=ROOT, text=True)
    old = ModuleType("baseline_model")
    exec(compile(source, "baseline_model.py", "exec"), old.__dict__)
    return old


def compare(a, b, path="state"):
    if isinstance(a, dict):
        assert a.keys() == b.keys(), path
        return sum(compare(a[k], b[k], path + "." + k) for k in a)
    if isinstance(a, (list, tuple)):
        assert len(a) == len(b), path
        return sum(compare(x, y, f"{path}[{i}]") for i, (x, y) in enumerate(zip(a,b)))
    assert a == b or (isinstance(a, float) and isinstance(b, float) and
                      math.isnan(a) and math.isnan(b)), (path, a, b)
    return 1


def run_case(module, case):
    s = SimpleNamespace(**copy.deepcopy(case["state"]))
    def draw():
        v = s.draws[s.drawIndex]
        s.drawIndex += 1
        return v
    module.load_dem(s, case["dem"])
    flags = [module.advance_wave_cycle(s, draw) for _ in range(case["cycles"])]
    return vars(s), flags


def main():
    old = baseline()
    count = comparisons = 0
    for state, ops in core.cases():
        a, b = SimpleNamespace(**copy.deepcopy(state)), SimpleNamespace(**copy.deepcopy(state))
        for name, *args in ops:
            fn = core.METHODS[name]
            fn(a, *args)
            getattr(old, fn.__name__)(b, *args)
        comparisons += compare(vars(a), vars(b))
        count += 1
    print(f"Exact core state equivalence: {count} cases", flush=True)

    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        wave = p/"INPUT_FILES/WaveClimate"
        wave.mkdir(parents=True)
        (wave/"test.dat").write_text("10 8 0.6\n-10 9 0.7\n")
        before = Path.cwd()
        try:
            os.chdir(p)
            n = 0
            for case in simulation.cases():
                comparisons += compare(run_case(model, case), run_case(old, case))
                n += 1
            print(f"Exact simulation equivalence: {n} cases", flush=True)
        finally:
            os.chdir(before)

        raw = gzip.decompress((ROOT/"data/cem2d-quickstart/DEM_Example.txt.gz").read_bytes())
        assert hashlib.md5(raw).hexdigest()=="a40ff9bc80990109457dd23b89369409"
        dem_file = p/"dem.asc"
        dem_file.write_bytes(raw)
        dem, _ = io.read_dem(dem_file)
        a, b = model.create_state(53,200), old.create_state(53,200)
        for s in (a,b):
            s.WaveIn=0
            s.OffShoreWvHt,s.Period,s.Asym,s.Highness=0.5,12.0,0.75,0.2
            s.StopAfter=31
        model.load_dem(a,dem)
        old.load_dem(b,dem)
        comparisons += compare(vars(a),vars(b),"author initialization")
        ra,rb=random.Random(20261203),random.Random(20261203)
        def da(): return ra.randrange(1,1001)/1000.0
        def db(): return rb.randrange(1,1001)/1000.0
        ea,eb=[],[]
        def report_a(event,state): ea.append((event,state.counter))
        def report_b(event,state): eb.append((event,state.counter))
        for i in range(1,31):
            assert model.advance_wave_cycle(a,da,report_a)==old.advance_wave_cycle(b,db,report_b)
            if i in (1,10,30):
                comparisons += compare(vars(a),vars(b),f"author step {i}")
        comparisons += compare(ea,eb,"report schedule")
        assert a.counter==b.counter==30
        print("Exact author-grid equivalence: initial state, steps 1, 10, 30 and report schedule", flush=True)
    print(f"PASS: {comparisons} scalar comparisons with exact equality (matching NaNs allowed).")


if __name__=="__main__":
    main()
