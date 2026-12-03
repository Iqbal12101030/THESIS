"""Reproducible idealized BaCEM baseline experiment."""

import argparse
from pathlib import Path

import numpy as np

from .model import ModelConfig, evolve, sediment_volume_change_m3, stable_timestep_seconds


def main() -> None:
    parser = argparse.ArgumentParser(description="Run BaCEM's synthetic one-line shoreline baseline")
    parser.add_argument("--days", type=float, default=365.0, help="Model duration in days")
    parser.add_argument("--output", type=Path, default=Path("outputs/idealized_shoreline.csv"))
    args = parser.parse_args()

    config = ModelConfig(dx_m=50.0, active_height_m=8.0, transport_scale_m3_s=0.01)
    x = np.arange(201, dtype=np.float64) * config.dx_m
    initial = 30.0 * np.exp(-0.5 * ((x - 5000.0) / 450.0) ** 2)
    final = evolve(initial, config, duration_s=args.days * 86400.0, dt_s=86400.0)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    np.savetxt(
        args.output, np.column_stack((x, initial, final)),
        delimiter=",", comments="", header="x_m,initial_y_m,final_y_m", fmt="%.9f",
    )
    error = sediment_volume_change_m3(initial, final, config)
    print(f"Saved synthetic experiment: {args.output}")
    print(f"Volume conservation residual: {error:.6e} m^3")
    print(f"Explicit timestep screening bound: {stable_timestep_seconds(config):.1f} s")
    print("WARNING: Idealized experiment only; not a Bangladesh coastline prediction.")


if __name__ == "__main__":
    main()
