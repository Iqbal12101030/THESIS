"""Compare model-datum ESRI ASCII DEMs, optionally cropping CEM2D's padded domain."""
import argparse
import math
from pathlib import Path


def read_grid(path):
    """Return ((columns, rows), (x origin, y origin, cell size), row-major values)."""
    with Path(path).open(encoding="utf-8-sig") as file:
        header = dict(line.lower().split() for line in (file.readline() for _ in range(6)))
        values = [float(value) for value in file.read().split()]
    shape = (int(header["ncols"]), int(header["nrows"]))
    if min(shape) < 1 or len(values) != math.prod(shape):
        raise ValueError(f"{path}: grid cell count does not match the header")
    nodata = float(header["nodata_value"])
    if any(not math.isfinite(value) or value == nodata for value in values):
        raise ValueError(f"{path}: grid contains NoData/non-finite values")
    geometry = tuple(float(header[key]) for key in ("xllcorner", "yllcorner", "cellsize"))
    if not all(math.isfinite(item) for item in geometry) or geometry[2] <= 0:
        raise ValueError(f"{path}: invalid grid geometry")
    return shape, geometry, values


def crop_reference_center(reference_shape, candidate_shape, values):
    """Crop C#'s 2*N-column periodic domain to the central N display columns.

    For odd N, original CEM2D sets xDisplayStart=N//2 and
    xDisplayEnd=(3*N)//2. Never interpret this computational crop as
    changing the georeferencing of a spatial dataset.
    """
    width, rows = reference_shape
    target_width, target_rows = candidate_shape
    if width != 2 * target_width or rows != target_rows:
        raise ValueError("Expected C# padded grid (2*N columns, same rows) and Python N-column grid")
    start = target_width // 2
    return [value for row in range(rows)
            for value in values[row * width + start:row * width + start + target_width]]


def compare(reference, candidate, cellsize):
    """Calculate signed candidate-minus-reference errors in the model datum."""
    if len(reference) != len(candidate) or not reference:
        raise ValueError("The grids must have the same nonzero number of cells")
    errors = [b - a for a, b in zip(reference, candidate)]
    n = len(errors)
    return {
        "cells": n,
        "unequal": sum(error != 0 for error in errors),
        "maximum_absolute_error": max(abs(error) for error in errors),
        "rmse": math.sqrt(math.fsum(error * error for error in errors) / n),
        "mean_signed_error": math.fsum(errors) / n,
        "net_elevation_volume_difference": math.fsum(errors) * cellsize ** 2,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", help="Original C# model-datum DEM")
    parser.add_argument("candidate", help="Python model-datum DEM")
    parser.add_argument("--crop-reference-center", action="store_true",
                        help="Crop original 2*N-column periodic grid to Python's central N columns")
    parser.add_argument("--atol", type=float, default=0.0,
                        help="Absolute cell tolerance (model elevation units); default exact equality")
    args = parser.parse_args(argv)
    if not math.isfinite(args.atol) or args.atol < 0:
        parser.error("--atol must be finite and nonnegative")
    try:
        shape, geometry, reference = read_grid(args.reference)
        other_shape, other_geometry, candidate = read_grid(args.candidate)
        if geometry != other_geometry:
            raise ValueError("Grid origins/cell sizes differ; investigate before comparing")
        if args.crop_reference_center:
            reference = crop_reference_center(shape, other_shape, reference)
            shape = other_shape
        if shape != other_shape:
            raise ValueError("Grid dimensions differ; use --crop-reference-center for padded C# DEMs")
        metrics = compare(reference, candidate, geometry[2])
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
    within = sum(abs(b - a) <= args.atol for a, b in zip(reference, candidate))
    print(f"Compared cells: {metrics['cells']}")
    print(f"Unequal cells (exact): {metrics['unequal']}")
    print(f"Within absolute tolerance {args.atol:g}: {within}/{metrics['cells']}")
    print(f"Maximum absolute error (model elevation units): {metrics['maximum_absolute_error']:.12g}")
    print(f"RMSE (model elevation units): {metrics['rmse']:.12g}")
    print(f"Mean signed error (Python minus C#): {metrics['mean_signed_error']:.12g}")
    print(f"Net elevation-volume difference (m3): {metrics['net_elevation_volume_difference']:.12g}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
