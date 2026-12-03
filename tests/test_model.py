"""Scientific regression tests for the conservative baseline."""

import unittest

import numpy as np

from bacem import ModelConfig, evolve, sediment_volume_change_m3, stable_timestep_seconds, step


class ShorelineNumericsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = ModelConfig(dx_m=50, active_height_m=8, transport_scale_m3_s=0.01)
        self.x = np.arange(201) * self.config.dx_m
        self.initial = 30 * np.exp(-0.5 * ((self.x - 5000) / 450) ** 2)

    def test_closed_domain_conserves_sediment_volume(self) -> None:
        result = evolve(self.initial, self.config, duration_s=365 * 86400, dt_s=86400)
        self.assertAlmostEqual(sediment_volume_change_m3(self.initial, result, self.config), 0.0, delta=1e-7)

    def test_relaxation_reduces_isolated_bulge(self) -> None:
        final = evolve(self.initial, self.config, duration_s=180 * 86400, dt_s=86400)
        self.assertLess(float(np.max(final)), float(np.max(self.initial)))
        self.assertGreater(float(np.min(final)), -1e-8)

    def test_zero_transport_preserves_unchanged_shoreline(self) -> None:
        cfg = ModelConfig(dx_m=50, active_height_m=8, transport_scale_m3_s=0)
        result = evolve(self.initial, cfg, duration_s=100 * 86400, dt_s=86400)
        np.testing.assert_array_equal(result, self.initial)

    def test_uniform_shoreline_stays_flat_without_oblique_forcing(self) -> None:
        initial = np.full(40, 12.0)
        np.testing.assert_array_equal(step(initial, self.config, 86400), initial)

    def test_input_is_not_modified(self) -> None:
        original = self.initial.copy()
        step(self.initial, self.config, 86400)
        np.testing.assert_array_equal(self.initial, original)

    def test_timestep_limit_enforced(self) -> None:
        self.assertGreater(stable_timestep_seconds(self.config), 86400)
        with self.assertRaises(ValueError):
            step(self.initial, self.config, stable_timestep_seconds(self.config) * 1.1)

    def test_invalid_shapes_and_parameters_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ModelConfig(dx_m=-50, active_height_m=8, transport_scale_m3_s=0.01)
        with self.assertRaises(ValueError):
            ModelConfig(dx_m=50, active_height_m=8, transport_scale_m3_s=-1)
        with self.assertRaises(ValueError):
            step([1, 2], self.config, 86400)
        with self.assertRaises(ValueError):
            step([1, 2, float("nan")], self.config, 86400)
        with self.assertRaises(ValueError):
            evolve(self.initial, self.config, duration_s=-1, dt_s=86400)

    def test_noninteger_duration_uses_last_partial_step(self) -> None:
        duration = 86400 * 1.3
        actual = evolve(self.initial, self.config, duration_s=duration, dt_s=86400)
        expected = step(step(self.initial, self.config, 86400), self.config, duration - 86400)
        np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
