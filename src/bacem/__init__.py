"""BaCEM research package: initial idealized one-line numerical baseline."""

from .model import ModelConfig, evolve, sediment_volume_change_m3, stable_timestep_seconds, step

__all__ = ["ModelConfig", "evolve", "sediment_volume_change_m3", "stable_timestep_seconds", "step"]
__version__ = "0.1.0"
