"""Validate executed manual wave forcing using original CEM2D OUTPUT_FILES/wavedata.out.

Original C# WaveOutFile() writes angle in radians in its FIRST line, then
writes NEGATED angles in degrees on subsequent lines. This utility normalizes
that historical inconsistency and checks the requested height/period/angle.
The startup metaFile.out is not proof of the executed manual wave inputs.
"""
import argparse
import math
from pathlib import Path


def read_executed_csharp_waves(path):
    results = []
    for line_number, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        fields = line.replace(",", " ").split()
        if len(fields) != 3:
            raise ValueError(f"Line {line_number}: expected angle period height")
        angle, period, height = map(float, fields)
        if not all(math.isfinite(value) for value in (angle, period, height)):
            raise ValueError(f"Line {line_number}: non-finite wave forcing")
        # Original WaveOutFile: first line angle in radians; later -angle in degrees.
        angle_deg = angle * 180 / 3.141592654 if not results else -angle
        results.append((angle_deg, period, height))
    if not results:
        raise ValueError("Original CEM2D wave log is empty")
    return results


def check_forcing(waves, angle, period, height, tolerance=1e-6):
    """Return (count, mismatches). Check ALL cycles, not just the initial row."""
    mismatches = [(index, record) for index, record in enumerate(waves)
                  if any(abs(actual - expected) > tolerance
                         for actual, expected in zip(record, (angle, period, height)))]
    return len(waves), mismatches


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_wave_log", help="Original OUTPUT_FILES/wavedata.out")
    parser.add_argument("--height", type=float, default=0.6)
    parser.add_argument("--period", type=float, default=8.0)
    parser.add_argument("--angle", type=float, default=15.0)
    parser.add_argument("--tolerance", type=float, default=1e-6)
    args = parser.parse_args(argv)
    if (not all(math.isfinite(value) for value in
                (args.height, args.period, args.angle, args.tolerance))
            or args.height <= 0 or args.period <= 0 or args.tolerance < 0):
        parser.error("Height and period must be positive; all values finite")
    try:
        records = read_executed_csharp_waves(args.original_wave_log)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    count, mismatches = check_forcing(records, args.angle, args.period,
                                      args.height, args.tolerance)
    print(f"Executed C# wave cycles examined: {count}")
    print(f"First cycle (degrees, seconds, metres): {records[0]}")
    print(f"Last cycle  (degrees, seconds, metres): {records[-1]}")
    print(f"Cycles disagreeing with requested manual inputs: {len(mismatches)}")
    if mismatches:
        print("First mismatches:")
        for index, record in mismatches[:5]:
            print(f"  wave record {index}: {record}")
        return 1
    print("PASS: logged C# forcing matches the specified inputs in all records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
