# Copyright 2019 Chloe Leach (GNU GPL v3). Modified version, see README.md.
"""runtime"""
from collections.abc import Iterable

_INT_MAX = 2147483647


def _int32(value):
    return (value + 2147483648) % 4294967296 - 2147483648


def _framework_sample(seed):
    """First legacy System.Random() sample for the supplied .NET Framework seed."""
    if not -2147483648 <= seed <= _INT_MAX or not isinstance(seed, int):
        raise ValueError("Expected signed 32-bit .NET seed")
    subtraction = _INT_MAX if seed == -2147483648 else abs(seed)
    mj = 161803398 - subtraction
    state = [0] * 56
    state[55] = mj
    mk = 1
    for i in range(1, 55):
        ii = (21 * i) % 55
        state[ii] = mk
        mk = _int32(mj - mk)
        if mk < 0:
            mk += _INT_MAX
        mj = state[ii]
    for _ in range(4):
        for i in range(1, 56):
            state[i] = _int32(state[i] - state[1 + (i + 30) % 55])
            if state[i] < 0:
                state[i] += _INT_MAX
    value = _int32(state[1] - state[22])
    if value == _INT_MAX:
        value -= 1
    if value < 0:
        value += _INT_MAX
    return value * (1.0 / _INT_MAX)


def framework_draw(seed):
    """Archived 2019 source: (Random().Next(0, 1000) + 1) / 1000."""
    return (int(_framework_sample(seed) * 1000) + 1) / 1000.0


def framework_draw_executable(seed):
    """Decompiled Windows executable: Random().Next(0, 101) / 100."""
    return int(_framework_sample(seed) * 101) / 100.0


def csharp_tick_count():
    """Source-equivalent seed for .NET Framework's parameterless Random().

    Environment.TickCount is a signed 32-bit millisecond count since boot on
    Windows. The historical executable creates a NEW Random per call;
    it does not retain a common random generator. Non-Windows environments
    use a monotonic millisecond counter for an approximate seed source.
    """
    import os
    import time
    if os.name == "nt":
        import ctypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.GetTickCount.restype = ctypes.c_uint32
        return _int32(int(kernel32.GetTickCount()))
    return _int32(time.monotonic_ns() // 1_000_000)


def original_csharp_draw():
    """Port C# RandZeroToOne(): new Random().Next(0,1000), then (n+1)/1000.

    The legacy .NET Framework seeded algorithm is implemented in
    framework_draw(); the original program's historical clock ticks are
    unknown, so past executable trajectories cannot be reconstructed
    without their actual seed stream.
    """
    return framework_draw(csharp_tick_count())


def original_csharp_draw_executable():
    """First RNG draw from the decompiled executable, using its clock seed."""
    return framework_draw_executable(csharp_tick_count())


class SeedReplay:
    """SeedReplay"""
    def __init__(self, seeds: Iterable[int], executable=False):
        self._seeds = iter(seeds)
        self._draw = framework_draw_executable if executable else framework_draw
        self.count = 0

    def __call__(self):
        seed = next(self._seeds)
        self.count += 1
        return self._draw(seed)
