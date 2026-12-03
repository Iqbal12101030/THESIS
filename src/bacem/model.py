"""Conservative one-line shoreline baseline (not a calibrated 2D coastal model).

Sign convention: x increases alongshore; y increases seaward. The simplified
closure and sign convention are defined here, not inferred from field data.
"""

from dataclasses import dataclass
from math import isfinite, pi

import numpy as np
from numpy.typing import ArrayLike, NDArray


@dataclass(frozen=True)
class ModelConfig:
    dx_m: float
    active_height_m: float
    transport_scale_m3_s: float
    wave_angle_deg: float = 0.0

    def __post_init__(self) -> None:
        for name in ("dx_m", "active_height_m", "transport_scale_m3_s", "wave_angle_deg"):
            if not isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if self.dx_m <= 0 or self.active_height_m <= 0:
            raise ValueError("dx_m and active_height_m must be positive")
        if self.transport_scale_m3_s < 0:
            raise ValueError("transport_scale_m3_s cannot be negative")


def _shoreline(shoreline_m: ArrayLike) -> NDArray[np.float64]:
    values = np.asarray(shoreline_m, dtype=np.float64)
    if values.ndim != 1 or values.size < 3 or not np.isfinite(values).all():
        raise ValueError("shoreline_m must be a finite 1-D array of at least 3 points")
    return values


def stable_timestep_seconds(config: ModelConfig) -> float:
    """Conservative explicit stability screening bound; not a universal guarantee."""
    if config.transport_scale_m3_s == 0:
        return float("inf")
    return (config.dx_m**2 * config.active_height_m) / (4 * config.transport_scale_m3_s)


def step(shoreline_m: ArrayLike, config: ModelConfig, dt_s: float) -> NDArray[np.float64]:
    """Advance one explicit finite-volume step with closed alongshore boundaries."""
    y = _shoreline(shoreline_m)
    if not isfinite(dt_s) or dt_s <= 0:
        raise ValueError("dt_s must be finite and positive")
    if dt_s > stable_timestep_seconds(config) * (1 + 1e-12):
        raise ValueError("dt_s exceeds the conservative explicit timestep limit")

    q_faces = np.zeros(y.size + 1, dtype=np.float64)
    if config.transport_scale_m3_s:
        dy_dx_faces = np.diff(y) / config.dx_m
        relative_angle = config.wave_angle_deg * (pi / 180) - np.arctan(dy_dx_faces)
        q_faces[1:-1] = config.transport_scale_m3_s * np.sin(2 * relative_angle)

    y_new = y - (dt_s / (config.active_height_m * config.dx_m)) * np.diff(q_faces)
    if not np.isfinite(y_new).all():
        raise FloatingPointError("Non-finite shoreline displacement")
    return y_new


def evolve(shoreline_m: ArrayLike, config: ModelConfig, duration_s: float, dt_s: float) -> NDArray[np.float64]:
    """Run fixed explicit timesteps, with a shorter final step if required."""
    y = _shoreline(shoreline_m).copy()
    if not isfinite(duration_s) or duration_s < 0:
        raise ValueError("duration_s must be finite and nonnegative")
    if not isfinite(dt_s) or dt_s <= 0:
        raise ValueError("dt_s must be finite and positive")
    if dt_s > stable_timestep_seconds(config) * (1 + 1e-12):
        raise ValueError("dt_s exceeds the conservative explicit timestep limit")
    elapsed = 0.0
    while elapsed < duration_s:
        delta = min(dt_s, duration_s - elapsed)
        y = step(y, config, delta)
        elapsed += delta
    return y


def sediment_volume_change_m3(before_m: ArrayLike, after_m: ArrayLike, config: ModelConfig) -> float:
    """Net signed active-profile sediment volume change in a closed domain."""
    before = _shoreline(before_m)
    after = _shoreline(after_m)
    if before.shape != after.shape:
        raise ValueError("before_m and after_m must have identical shapes")
    return float(np.sum(after - before) * config.dx_m * config.active_height_m)
