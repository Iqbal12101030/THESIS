"""Isolate the CEM2D sweep-direction random choice at the first C# checkpoint.

Compare the same original C# DEM_File_0.dat against two Python first updates
that differ ONLY in the direction of TransportSedimentSweep. Do not assume that
a seed in Python can reconstruct original C# System.Random() draws.
"""
import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.cem2d_python import io, model
from tools.compare_dem import compare, crop_reference_center, read_grid


def compute_first_update(dem, height, period, angle, sweep_draw):
    s = model.create_state(len(dem), len(dem[0]))
    model.load_dem(s, dem)
    s.manual_height, s.manual_period, s.manual_angle = height, period, angle
    s.StopAfter = 0
    draws = iter((0.5, sweep_draw))  # CEMmain discards the first draw.
    model.advance_wave_cycle(s, draw=lambda: next(draws))
    if s.counter != 1:
        raise RuntimeError("First CEM2D update did not complete")
    return [s.TElevationDomain[x][y]
            for y in range(s.ymax - 1, -1, -1)
            for x in range(s.xDisplayStart, s.xDisplayEnd)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dem", help="The same unmodified input DEM used by both programs")
    parser.add_argument("csharp_first", help="Original C# DEM_File_0.dat (after first update)")
    parser.add_argument("--height", type=float, default=0.6)
    parser.add_argument("--period", type=float, default=8.0)
    parser.add_argument("--angle", type=float, default=15.0)
    args = parser.parse_args(argv)
    if not all(math.isfinite(v) for v in (args.height,args.period,args.angle)):
        parser.error("Wave forcing must be finite")
    if args.height <= 0 or args.period <= 0:
        parser.error("Wave height and period must be positive")
    dem, header = io.read_dem(args.dem)
    shape, geometry, values = read_grid(args.csharp_first)
    if float(header["cellsize"]) != geometry[2] or float(header["cellsize"]) != 100:
        parser.error("Both outputs must describe the same 100 m cell size")
    nshape = (len(dem),len(dem[0]))
    if shape == (2*nshape[0], nshape[1]):
        values = crop_reference_center(shape, nshape, values)
    elif shape != nshape:
        parser.error("Original grid dimensions do not match the source DEM")
    results = {}
    for name, sample in (("forward", 0.75), ("reverse", 0.25)):
        candidate = compute_first_update(dem, args.height, args.period,
                                         args.angle, sample)
        metrics = compare(values, candidate, geometry[2])
        results[name] = candidate
        print(f"{name}: unequal={metrics['unequal']}; "
              f"max_abs_error={metrics['maximum_absolute_error']:.12g}; "
              f"rmse={metrics['rmse']:.12g}")
    cross = compare(results["forward"], results["reverse"], geometry[2])
    print("Sweep-direction-only sensitivity:",
          f"max_abs={cross['maximum_absolute_error']:.12g},",
          f"RMSE={cross['rmse']:.12g}")
    if cross["maximum_absolute_error"] < 1e-9:
        print("First-step discrepancy is NOT explained by sweep direction alone.")
    else:
        print("Sweep direction affects first-step output; inspect both error rows.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
