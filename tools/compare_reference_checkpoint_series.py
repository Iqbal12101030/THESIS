"""Verify a sequence of CEM2D.exe DEM_File_K against Python_CSharp_K DEMs.

The original executable outputs a 2*N-column periodic domain. Python's
headless port saves the N central visible columns. K denotes a snapshot
taken *after K+1 completed morphology updates* in both implementations.
This tool reads real full grids, never compares only selected sample cells,
and fails if ANY requested snapshot is missing or outside tolerance.

Example:
 py -3 tools/compare_reference_checkpoint_series.py \\
   --csharp-dir "E:/THESIS/CEM2D_C#/OUTPUT_FILES" \\
   --python-dir "E:/THESIS/Verification/T01_corrected" \\
   --atol 1e-8 --csv "E:/THESIS/Verification/t01_compared.csv"
"""
import argparse
import csv
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.compare_dem import read_grid, crop_reference_center, compare


def parse_labels(value):
    try:
        labels = sorted(set(int(part.strip()) for part in value.split(",")))
    except ValueError as e:
        raise argparse.ArgumentTypeError("Labels must be comma-separated integers") from e
    if not labels or min(labels) < 0:
        raise argparse.ArgumentTypeError("At least one nonnegative label is required")
    return labels


def compare_series(csharp_dir, python_dir, labels, atol):
    rows = []
    for label in labels:
        csharp_path = Path(csharp_dir) / f"DEM_File_{label}.dat"
        python_path = Path(python_dir) / f"Python_CSharp_{label}.asc"
        source_shape, geometry, source_values = read_grid(csharp_path)
        target_shape, other_geometry, target_values = read_grid(python_path)
        if geometry != other_geometry:
            raise ValueError(f"Checkpoint {label}: grid geometry/header mismatch")
        aligned = crop_reference_center(source_shape, target_shape, source_values)
        statistics = compare(aligned, target_values, geometry[2])
        within = sum(abs(x-y) <= atol for x,y in zip(aligned,target_values))
        rows.append({
            "csharp_label": label,
            "completed_updates": label + 1,
            "cells": statistics["cells"],
            "within_tolerance": within,
            "outside_tolerance": statistics["cells"] - within,
            "rmse": statistics["rmse"],
            "max_absolute_error": statistics["maximum_absolute_error"],
            "mean_signed_error": statistics["mean_signed_error"],
            "net_elevation_volume_difference": statistics["net_elevation_volume_difference"],
        })
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csharp-dir", required=True)
    parser.add_argument("--python-dir", required=True)
    parser.add_argument("--labels", type=parse_labels,
                        default=list(range(0, 151, 10)))
    parser.add_argument("--atol", type=float, default=1e-8)
    parser.add_argument("--csv", help="Optional comparison summary CSV path")
    args = parser.parse_args(argv)
    if not math.isfinite(args.atol) or args.atol < 0:
        parser.error("--atol must be a finite nonnegative number")
    try:
        rows = compare_series(args.csharp_dir,args.python_dir,args.labels,args.atol)
        if args.csv:
            path = Path(args.csv)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream,fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)
    except (ValueError, OSError, KeyError) as e:
        parser.exit(2, f"Comparison failed: {e}\n")
    for row in rows:
        print(f"C# label {row['csharp_label']:3} ({row['completed_updates']:3} updates): "
              f"RMSE={row['rmse']:.9g}, max={row['max_absolute_error']:.9g}, "
              f"outside={row['outside_tolerance']}/{row['cells']}")
    failed = sum(row["outside_tolerance"] for row in rows)
    count = sum(row["cells"] for row in rows)
    print(f"TOTAL: {len(rows)} checkpoints, {count} cells, {failed} outside {args.atol:g}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
