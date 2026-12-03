# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
"""Runtime compatibility separate from the scientific equations.

CEM2D RandZeroToOne creates a fresh .NET Framework Random on each call.
The original seed field is not passed to the constructor. The clock seeds
must be recorded to reproduce the original random draws exactly.
"""
from collections.abc import Iterable

_INT_MAX = 2147483647


def _int32(value):
    return (value + 2147483648) % 4294967296 - 2147483648


def framework_draw(seed):
    """First Random(seed).Next(0,1000), transformed as in RandZeroToOne."""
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
    return (int(value * (1.0 / _INT_MAX) * 1000) + 1) / 1000.0


class SeedReplay:
    """Inject the recorded seed of each original Random construction."""
    def __init__(self, seeds: Iterable[int]):
        self._seeds = iter(seeds)
        self.count = 0

    def __call__(self):
        seed = next(self._seeds)
        self.count += 1
        return framework_draw(seed)
