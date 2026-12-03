"""Run the headless CEM2D reference port from the repository root."""
import argparse
from . import model, io


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dem", help="Complete ESRI ASCII DEM, 100 m cells")
    parser.add_argument("--steps", type=int, required=True)
    parser.add_argument("--height", type=float, required=True)
    parser.add_argument("--period", type=float, required=True)
    parser.add_argument("--angle", type=float, required=True, help="Manual offshore angle in degrees")
    parser.add_argument("--output", required=True, help="Output ASCII grid in model datum")
    args = parser.parse_args()
    dem, header = io.read_dem(args.dem)
    if float(header["cellsize"]) != 100:
        parser.error("The archived CEM2D default uses 100 m cells")
    if args.steps < 1 or args.height <= 0 or args.period <= 0:
        parser.error("Steps, wave height and period must be positive")
    s = model.create_state(len(dem), len(dem[0]))
    s.manual_height, s.manual_period, s.manual_angle = args.height, args.period, args.angle
    s.StopAfter = args.steps-1
    model.load_dem(s, dem)
    for _ in range(args.steps):
        old = s.counter
        model.advance_wave_cycle(s)
        if s.counter == old:
            raise RuntimeError("Original shoreline-search termination condition reached")
    io.write_dem(args.output, s, header)
    print(f"Completed {s.counter} numerical iterations")


if __name__ == "__main__":
    main()
