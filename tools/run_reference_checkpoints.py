"""Export Python CEM2D after the same update counts as C#'s DEM_File_K.dat."""
import argparse
import hashlib
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.cem2d_python import io, model
from src.cem2d_python.runtime import SeedReplay


def parse_counters(text):
    try:
        counters = sorted({int(part.strip()) for part in text.split(",")})
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Counters must be comma-separated integers") from exc
    if not counters or any(counter < 0 for counter in counters):
        raise argparse.ArgumentTypeError("Counters must be nonnegative integers")
    return counters


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dem", help="Original complete 100 m DEM_Example.txt")
    parser.add_argument("--output-dir", required=True, help="Directory for aligned Python snapshots")
    parser.add_argument("--executable-reference", action="store_true",
                        help="Reproduce decompiled CEM2D.exe rather than archived 2019 C# source")
    parser.add_argument("--height", type=float, required=True)
    parser.add_argument("--period", type=float, required=True)
    parser.add_argument("--angle", type=float, required=True)
    parser.add_argument("--low-tide", type=float, help="Tidal minimum (m), requires --tidal-range")
    parser.add_argument("--tidal-range", type=float, help="Tidal height above minimum (m)")
    parser.add_argument("--slr", type=float, help="Sea-level increment (m) over --slr-years")
    parser.add_argument("--slr-years", type=int, default=1)
    parser.add_argument("--step-slr", action="store_true")
    parser.add_argument("--wave-log", help="Optional CSV recording the applied wave inputs")
    parser.add_argument("--counters", type=parse_counters, default=[0, 10, 20, 30],
                        help="C# output labels; e.g. 0,10,20,30 (default)")
    parser.add_argument("--seed", type=int, default=None,
                        help="Optional Python-only test seed; omit to use the original C# draw routine")
    parser.add_argument("--csharp-ticks",
                        help="Recorded tick seed for EACH original C# RandZeroToOne() invocation")
    args = parser.parse_args(argv)
    if args.csharp_ticks and args.seed is not None:
        parser.error("--seed and --csharp-ticks cannot be combined")
    if not all(math.isfinite(v) for v in (args.height, args.period, args.angle)):
        parser.error("Wave inputs must be finite")
    if args.height <= 0 or args.period <= 0:
        parser.error("Height and period must be positive")
    if (args.low_tide is None) != (args.tidal_range is None):
        parser.error("--low-tide and --tidal-range are required together")
    if args.low_tide is not None and (
            not all(math.isfinite(v) for v in (args.low_tide, args.tidal_range))
            or args.tidal_range < 0):
        parser.error("Tidal minimum/range must be finite, and range nonnegative")
    if args.slr is not None and (not math.isfinite(args.slr) or args.slr_years < 1):
        parser.error("SLR increment must be finite; --slr-years must be positive")
    if args.step_slr and args.slr is None:
        parser.error("--step-slr requires --slr")
    dem_path = Path(args.dem)
    try:
        dem, header = io.read_dem(dem_path)
        if float(header["cellsize"]) != 100:
            raise ValueError("CEM2D reference requires 100 m grid cells")
        out_dir = Path(args.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        state = model.create_state(
            len(dem), len(dem[0]),
            reference_version="executable" if args.executable_reference else "archive")
        if args.wave_log:
            state.Wavedata = "y"
        state.WaveIn = 3
        state.manual_height = args.height
        state.manual_period = args.period
        state.manual_angle = args.angle
        state.StopAfter = max(args.counters)
        state.DoTides = int(args.low_tide is not None)
        state.DoSLR = int(args.slr is not None)
        if state.DoTides or state.DoSLR:
            model.configure_water_levels(
                state, low_tide=args.low_tide if state.DoTides else 0.0,
                high_water_height=args.tidal_range if state.DoTides else 0.0,
                slr=args.slr if state.DoSLR else 0.0,
                slr_years=args.slr_years, step_slr=args.step_slr)
        model.load_dem(state, dem)
        if args.csharp_ticks:
            seeds = [int(v) for v in Path(args.csharp_ticks).read_text().replace(",", " ").split()]
            if not seeds:
                raise ValueError("C# tick seed log is empty")
            replay = SeedReplay(seeds, executable=args.executable_reference)
            def draw():
                try:
                    return replay()
                except StopIteration as exc:
                    raise ValueError("Recorded C# tick seeds exhausted") from exc
        elif args.seed is None:
            # Both source revisions construct a NEW legacy System.Random for each draw,
            # but the sampled range and scaling differ.
            draw = (model.rand_zero_to_one_executable if args.executable_reference
                    else model.rand_zero_to_one)
        else:
            # Explicit reproducibility mode only; not the original C# clock seed.
            rng = random.Random(args.seed)
            def draw():
                return (rng.randrange(0, 101) / 100.0 if args.executable_reference
                        else rng.randrange(1, 1001) / 1000.0)
        snapshots = []
        waves = []
        def record(event, current):
            if event == "wave":
                waves.append((current.counter,
                              current.WaveAngle * 180.0 / model.PI,
                              current.Period, current.OffShoreWvHt))
        requested = set(args.counters)
        # C# writes label 0 *after* update 1 and label K *after* update K+1.
        for csharp_counter in range(max(args.counters) + 1):
            previous = state.counter
            model.advance_wave_cycle(
                state, draw=draw, report=record if args.wave_log else None)
            if state.counter != previous + 1:
                raise RuntimeError(f"Shoreline search stopped at update {previous}; checkpoint incomplete")
            if csharp_counter in requested:
                filename = f"Python_CSharp_{csharp_counter}.asc"
                io.write_dem(out_dir / filename, state, header)
                snapshots.append({"csharp_counter": csharp_counter,
                                  "completed_python_updates": state.counter,
                                  "filename": filename})
                print(f"C# label {csharp_counter} -> Python update {state.counter}: {filename}")
        if args.wave_log:
            wave_path = Path(args.wave_log)
            with wave_path.open("w", encoding="utf-8") as file:
                file.write("counter,angle_deg,period_s,height_m\n")
                for record_row in waves:
                    file.write(",".join(str(value) for value in record_row) + "\n")
        metadata = {
            "source_dem": str(dem_path),
            "source_sha256": hashlib.sha256(dem_path.read_bytes()).hexdigest(),
            "reference_version": state.reference_version,
            "height_m": args.height,
            "period_s": args.period,
            "angle_deg": args.angle,
            "low_tide_m": args.low_tide,
            "tidal_range_m": args.tidal_range,
            "slr_m": args.slr,
            "slr_years": args.slr_years if state.DoSLR else None,
            "stepped_slr": args.step_slr,
            "wave_log": args.wave_log,
            "python_random_seed": args.seed,
            "original_csharp_random_stream_matched": None,
            "csharp_tick_trace_supplied": bool(args.csharp_ticks),
            "rng_mode": ("recorded_dotnet_tick_replay" if args.csharp_ticks else
                         "original_legacy_dotnet_clock" if args.seed is None else "python_testing_seed"),
            "seed_trace": args.csharp_ticks,
            "explanation": ("C# DEM_File_K is emitted after K+1 updates. "
                            "Exact stochastic replay requires the original seed trace."),
            "snapshots": snapshots,
        }
        (out_dir / "checkpoint_manifest.json").write_text(
            json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    except (ValueError, OSError, IndexError, OverflowError, RuntimeError) as exc:
        parser.exit(1, f"Benchmark failed: {exc}\n")
    print(f"Finished {state.counter} Python updates. C# checkpoint counts aligned; "
          f"original RNG trace {'supplied' if args.csharp_ticks else 'not supplied'}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
