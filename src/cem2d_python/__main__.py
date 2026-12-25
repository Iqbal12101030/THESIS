"""Run the original CEM2D numerical reference without the Windows GUI."""
import argparse
import math
import random
from pathlib import Path

from . import io, model
from .runtime import SeedReplay


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dem", help="Complete ESRI ASCII DEM with 100 m cells")
    parser.add_argument("--steps", type=int, required=True, help="Number of morphology updates")
    parser.add_argument("--executable-reference", action="store_true",
                        help="Use the decompiled CEM2D.exe physics/RNG revision instead of archived 2019 source")
    parser.add_argument("--height", type=float, help="Offshore wave height (m)")
    parser.add_argument("--period", type=float, help="Wave period (s)")
    parser.add_argument("--angle", type=float, help="Fixed offshore wave angle (degrees)")
    parser.add_argument("--wave-file", help="Observed wave triples: angle(deg) period(s) height(m)")
    parser.add_argument("--stochastic", action="store_true",
                        help="Use the archived CEM2D high/low angle probability distribution")
    parser.add_argument("--asym", type=float, default=0.5, help="Stochastic directional asymmetry 0–1")
    parser.add_argument("--high-angle-fraction", type=float, default=0.5,
                        help="Fraction of high-angle stochastic waves, 0–1")
    parser.add_argument("--low-tide", type=float, help="Tidal minimum (m), requires --tidal-range")
    parser.add_argument("--tidal-range", type=float, help="Height above the tidal minimum (m)")
    parser.add_argument("--slr", type=float, help="Sea level increment (m) over --slr-years")
    parser.add_argument("--slr-years", type=int, default=1)
    parser.add_argument("--step-slr", action="store_true", help="Apply SLR as a jump after each --slr-years period")
    parser.add_argument("--seed", type=int,
                        help="Python-only testing seed; omitted by default to preserve original C# draws")
    parser.add_argument("--csharp-ticks",
                        help="Recorded signed .NET Environment.TickCount seed for EVERY C# Random() call")
    parser.add_argument("--wave-log", help="Save executed forcing as counter,angle_deg,period_s,height_m")
    parser.add_argument("--output", required=True, help="Output ASCII DEM in CEM2D model datum")
    args = parser.parse_args(argv)

    if args.steps < 1:
        parser.error("--steps must be positive")
    if args.seed is not None and args.csharp_ticks:
        parser.error("--seed and --csharp-ticks are mutually exclusive")
    if args.wave_file:
        if args.stochastic or any(v is not None for v in (args.height, args.period, args.angle)):
            parser.error("--wave-file cannot be combined with manual or stochastic wave inputs")
    else:
        if args.height is None or args.period is None:
            parser.error("--height and --period are required without --wave-file")
        if not all(math.isfinite(v) for v in (args.height, args.period)) or args.height <= 0 or args.period <= 0:
            parser.error("Wave height and period must be finite and positive")
        if args.stochastic:
            if args.angle is not None:
                parser.error("--angle is not used with --stochastic")
        elif args.angle is None or not math.isfinite(args.angle):
            parser.error("Manual wave mode requires a finite --angle")
    if not (0 <= args.asym <= 1 and 0 <= args.high_angle_fraction <= 1):
        parser.error("--asym and --high-angle-fraction must each lie in [0,1]")
    if (args.low_tide is None) != (args.tidal_range is None):
        parser.error("--low-tide and --tidal-range must be supplied together")
    if args.low_tide is not None and (not all(math.isfinite(v) for v in (args.low_tide, args.tidal_range))
                                     or args.tidal_range < 0):
        parser.error("Tidal minimum and range must be finite, and range nonnegative")
    if args.slr is not None and (not math.isfinite(args.slr) or args.slr_years < 1):
        parser.error("SLR increment must be finite and --slr-years positive")
    if args.step_slr and args.slr is None:
        parser.error("--step-slr requires --slr")

    try:
        dem, header = io.read_dem(args.dem)
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
    if float(header["cellsize"]) != 100:
        parser.error("The archived CEM2D default requires 100 m cells")
    s = model.create_state(len(dem), len(dem[0]),
                           reference_version="executable" if args.executable_reference else "archive")
    s.StopAfter = args.steps - 1
    if args.wave_log:
        # Explicit CLI instrumentation is independent of the historical GUI default.
        s.Wavedata = "y"
    if args.wave_file:
        s.WaveIn, s.wave_filename = 2, args.wave_file
    elif args.stochastic:
        s.WaveIn = 0
        s.Period, s.OffShoreWvHt = args.period, args.height
        s.Asym, s.Highness = args.asym, 1.0 - args.high_angle_fraction
    else:
        s.WaveIn = 3
        s.manual_height, s.manual_period, s.manual_angle = args.height, args.period, args.angle

    if args.low_tide is not None:
        s.DoTides = 1
    if args.slr is not None:
        s.DoSLR = 1
    if s.DoTides or s.DoSLR:
        model.configure_water_levels(s,
            low_tide=args.low_tide if s.DoTides else 0.0,
            high_water_height=args.tidal_range if s.DoTides else 0.0,
            slr=args.slr if s.DoSLR else 0.0,
            slr_years=args.slr_years, step_slr=args.step_slr)
    model.load_dem(s, dem)
    if args.csharp_ticks:
        try:
            seeds = [int(v) for v in Path(args.csharp_ticks).read_text().replace(",", " ").split()]
            if not seeds:
                raise ValueError("C# seed log is empty")
            replay = SeedReplay(seeds, executable=args.executable_reference)
            def draw():
                try:
                    return replay()
                except StopIteration as exc:
                    raise ValueError("Recorded C# tick seeds exhausted during simulation") from exc
        except (OSError, ValueError) as exc:
            parser.error(f"Invalid --csharp-ticks input: {exc}")
    elif args.seed is None:
        draw = (model.rand_zero_to_one_executable if args.executable_reference
                else model.rand_zero_to_one)
    else:
        # Opt-in testing mode only: Python's RNG does not reproduce .NET seeds.
        rng = random.Random(args.seed)
        draw = (lambda: rng.randrange(0, 101) / 100.0) if args.executable_reference else (
            lambda: rng.randrange(1, 1001) / 1000.0)

    forcing_rows = []
    def recorder(event, state):
        if event == "wave":
            forcing_rows.append((state.counter, state.WaveAngle * 180.0 / model.PI,
                                 state.Period, state.OffShoreWvHt))

    try:
        while s.counter < args.steps:
            before = s.counter
            model.advance_wave_cycle(s, draw=draw,
                                     report=recorder if args.wave_log else None)
            if s.counter == before:
                raise RuntimeError(f"Shoreline search stopped at iteration {before}")
        io.write_dem(args.output, s, header)
        if args.wave_log:
            with Path(args.wave_log).open("w") as file:
                file.write("counter,angle_deg,period_s,height_m\n")
                for row in forcing_rows:
                    file.write(",".join(str(value) for value in row) + "\n")
    except (ValueError, OSError, IndexError, OverflowError, RuntimeError) as exc:
        parser.exit(1, f"Simulation failed: {exc}\n")
    print(f"Completed {s.counter} numerical iterations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
