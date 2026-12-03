# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
# Ported routines: SedTrans (original lines 13245–13379), Raise (22024–22038).
# License: ../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt (repository root relative).
"""CEM2D baseline: wave transformation and alongshore transport magnitude."""

import math
import struct

# Preserve C# constants, including the original single-precision gravity.
PI = 3.141592654
G = struct.unpack("f", struct.pack("f", 9.81))[0]


def _raise_positive(base, exponent):
    if base > 0:
        return math.pow(base, exponent)
    # The original calls PauseRun (GUI/output) and returns 0. Outside this
    # first port's positive-base domain, stop rather than hide that dependency.
    raise ValueError("CEM2D Raise requires a positive base in this port")


def sed_trans(i, shore_angle, max_t, wave_angle, period, offshore_wave_height,
              time_step_value, angle_1, volume_across_border):
    """Port SedTrans for finite, positive wave heights/periods.

    Angles are radians; period is seconds; height is metres; timestep is days.
    Updates the supplied arrays in place, including the original i == 1 rule.
    A shadow-angle early return leaves both arrays untouched. Transport direction
    is handled elsewhere in CEM2D; this routine returns a magnitude in the array.
    """
    if not (math.isfinite(period) and period > 0 and
            math.isfinite(offshore_wave_height) and offshore_wave_height > 0 and
            math.isfinite(wave_angle) and math.isfinite(shore_angle)):
        raise ValueError("Finite angles and positive finite height/period required")

    depth = 3 * offshore_wave_height
    refract_step = 0.2
    k_break = 0.4
    rho = 1020.0

    angle_deep = wave_angle - shore_angle
    if max_t == "y":
        angle_deep = PI / 4.0
    if angle_deep > 0.995 * PI / 2.0 or angle_deep < -0.995 * PI / 2.0:
        return

    c_deep = G * period / (2.0 * PI)
    l_deep = c_deep * period
    while True:
        wave_length = l_deep * _raise_positive(math.tanh(_raise_positive(
            _raise_positive(2.0 * PI / period, 2) * depth / G, 0.75)), 2.0 / 3.0)
        c = wave_length / period
        kh = 2 * PI * depth / wave_length
        n = 0.5 * (1 + 2.0 * kh / math.sinh(2.0 * kh))
        angle = math.asin(c / c_deep * math.sin(angle_deep))
        angle_1[i] = angle
        wave_height = offshore_wave_height * _raise_positive(
            c_deep * math.cos(angle_deep) / (c * 2.0 * n * math.cos(angle)), 0.5)
        if wave_height > depth * k_break or depth <= refract_step:
            break
        depth -= refract_step

    volume_across_border[i] = abs(1.1 * rho * _raise_positive(G, 3.0 / 2.0) *
        _raise_positive(wave_height, 2.5) * math.cos(angle) * math.sin(angle) *
        time_step_value)
    if i == 1:
        volume_across_border[0] = volume_across_border[1]
