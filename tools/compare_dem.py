"""Compare two aligned ESRI ASCII elevation grids."""
import argparse
import math
from pathlib import Path


def read_grid(path):
    with Path(path).open() as f:
        header = dict(line.lower().split() for line in (f.readline() for _ in range(6)))
        values = [float(v) for v in f.read().split()]
    shape = int(header["ncols"]), int(header["nrows"])
    if len(values) != math.prod(shape):
        raise ValueError("Grid size does not match header")
    if any(not math.isfinite(v) or v == float(header["nodata_value"]) for v in values):
        raise ValueError("Grid contains missing or non-finite values")
    geometry = tuple(float(header[k]) for k in ("xllcorner", "yllcorner", "cellsize"))
    return shape, geometry, values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference")
    parser.add_argument("candidate")
    args = parser.parse_args()
    shape, geometry, ref = read_grid(args.reference)
    other_shape, other_geometry, candidate = read_grid(args.candidate)
    if shape != other_shape or geometry != other_geometry:
        parser.error("Grid dimensions or geometry differ; align explicitly before comparison")
    errors = [b - a for a, b in zip(ref, candidate)]
    print("Cells:", len(errors))
    print("Exactly equal:", all(e == 0 for e in errors))
    print("Unequal cells:", sum(e != 0 for e in errors))
    print("Maximum absolute error (m):", max(map(abs, errors)))
    print("RMSE (m):", math.sqrt(math.fsum(e*e for e in errors)/len(errors)))
    print("Net elevation-volume difference (m3):", math.fsum(errors)*geometry[2]**2)


if __name__ == "__main__":
    main()
