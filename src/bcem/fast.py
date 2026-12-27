"""Quick NumPy form of the slow whole-grid loops in model.py and grid.py.

Same sums, same results. Each quick form stands for one exact piece of code. If that
piece is edited in model.py or grid.py, its quick form is left out and the edited code runs.
"""
import inspect
import math
import sys

import numpy as np

from . import grid, model


def use(s):
    """Store the grids of a state as arrays, so the quick forms can work on them."""
    for name, value in vars(s).items():
        if isinstance(value, list) and value and isinstance(value[0], list):
            text = isinstance(value[0][0], str)
            setattr(s, name, np.array(value, dtype=object if text else None))


# Whole-grid updates

def _land(s, part=slice(None)):
    s.AboveWater[part] = (s.TElevationDomain[part] >=
                          s.WaterLevel + s.maxDomainDepth + s.WDThreshold)


def _save_volumes(s):
    s.PreviousVolume[:] = s.Volume
    s.VolumeChange[:] = 0.0


def _volume(s, area):
    s.VolumeChange *= area
    s.Volume += s.VolumeChange
    s.TElevationCS[:] = s.Volume / area
    s.TElevationDomain[:] = s.TElevationCS + s.DomainDepthCS
    _land(s)


def _depth(s, area, part=slice(None)):
    thickness = s.TElevationCS[part] + s.SedimentChange[part]
    thickness[thickness < 0] = 0
    s.TElevationCS[part] = thickness
    s.TElevationDomain[part] = thickness + s.DomainDepthCS[part]
    s.Volume[part] = thickness * area
    _land(s, part)


def _zero(s):
    n = s.MaxBeachLength
    for value, names in ((-1, "X Y XRock YRock XBehind YBehind XRockBehind YRockBehind"),
                         ("?", "InShadow UpWind"), (-999, "ShorelineAngle"),
                         (0.0, "VolumeAcrossBorder ActualVolumeAcross")):
        for name in names.split():
            getattr(s, name)[:n] = [value] * n


# Slope relaxation, one column at a time

def _sum(parts):
    """Python's sum() of three numbers, which carries the rounding error since 3.12."""
    total, error = 0.0, 0.0
    for v in parts:
        new = total + v
        error = error + np.where(np.abs(total) >= np.abs(v), (total - new) + v, (v - new) + total)
        total = new
    return total + error if sys.version_info >= (3, 12) else total


def _slide(s, critical_height):
    area = s.CellWidth * s.CellWidth
    z, sand, last = s.TElevationDomain, s.SedimentChange, s.ymax - 2
    for x in range(2, s.pbEnd - 2):
        height = [np.maximum(0.0, z[x, 2:last] - neighbor) for neighbor in
                  (z[x, 3:last + 1], z[x + 1, 2:last], z[x, 1:last - 1])]
        stable = [np.maximum(0.0, (h - critical_height) / 2) for h in height]
        total = _sum(stable)
        available = np.maximum(np.maximum(height[0], height[1]), height[2]) / 2
        some = total > 0
        change = [np.minimum((np.where(some, v / np.where(some, total, 1.0), 0.0) * 100
                              / 100 * available) / 2, v) for v in stable]
        sand[x, 3:last + 1] += change[0]
        sand[x, 2:last] -= 0.0 + change[0] + change[1] + change[2]
        sand[x, 1:last - 1] += change[2]
        sand[x + 1, 2:last] += change[1]
        part = slice(None) if x == 2 else slice(x, x + 2)   # only these columns changed
        _depth(s, area, part)
        sand[part] = 0


# Wave shadow

def _ray(s):
    """Cells on the line toward the incoming wave, from its starting cell."""
    key = s.WaveAngle, s.ShadowStepDistance, s.ymax, s.pbEnd
    if getattr(s, "RayKey", None) != key:
        steps = np.arange(1, int((s.ymax + s.pbEnd + 2) / s.ShadowStepDistance) + 1)
        dy = np.rint(steps * s.ShadowStepDistance * math.cos(s.WaveAngle)).astype(int)
        dx = np.rint(-steps * s.ShadowStepDistance * math.sin(s.WaveAngle)).astype(int)
        new = np.ones(len(steps), bool)
        new[1:] = (np.diff(dx) != 0) | (np.diff(dy) != 0)
        dx, dy = dx[new], dy[new]
        rise = np.array([abs(model._divide(int(d), math.tan(s.WaveAngle))) for d in dx])
        s.Ray, s.RayKey = (dx, dy, rise), key
    return s.Ray


def _shadow(s, xin, yin, shad_max):
    wrap = getattr(s, "HeightType", "komar") != "komar"
    if not (yin < shad_max and (wrap or -1 < xin < s.pbEnd)):
        return "n"
    dx, dy, rise = _ray(s)
    x, y = xin + dx, yin + dy
    outside = (y >= s.ymax - 1) | (y < 0)
    outside |= abs(dx) >= s.xmax if wrap else (x >= s.pbEnd - 1) | (x < 0)
    stop = int(outside.argmax()) if outside.any() else len(x)
    beyond = y[:stop] >= shad_max
    if beyond.any():
        stop = int(beyond.argmax()) + 1
    x, y = x[:stop] % s.pbEnd, y[:stop]
    blocked = (s.AboveWater[x, y] == 1) & (y + 1 > yin + s.AboveWater[xin, yin] + rise[:stop])
    return "y" if blocked.any() else "n"


# Exact pieces of the model code and their quick forms

COPY = '''        for x in range(start, stop):
            for y in range(s.ymax):
                for grid in grids:
                    grid[x + offset][y] = grid[x][y]
'''
WET = '''    for y in range(s.ymax):
        for x in range(s.pbEnd):
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
'''
SAVE = '''    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            s.PreviousVolume[x][y] = s.Volume[x][y]
            s.VolumeChange[x][y] = 0.0
'''
VOLUME = '''    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            s.VolumeChange[x][y] *= area
            s.Volume[x][y] += s.VolumeChange[x][y]
            s.TElevationCS[x][y] = s.Volume[x][y] / area
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
'''
DEPTH = '''    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            s.TElevationCS[x][y] += s.SedimentChange[x][y]
            if s.TElevationCS[x][y] < 0:
                s.TElevationCS[x][y] = 0
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            s.Volume[x][y] = s.TElevationCS[x][y] * area
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
'''
SLIDE = '''            for x in range(2, s.pbEnd - 2):
                for y in range(2, s.ymax - 2):
                    _landslide_cell(s, x, y)
                depth_elevation(s)
'''
SLIDE_CELL = '''def _landslide_cell(s, x, y):
    neighbors = ((x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y))
    height = [0.0] * 4
    stable = [0.0] * 4
    for n in range(3):
        nx, ny = neighbors[n]
        height[n] = max(0.0, s.TElevationDomain[x][y] - s.TElevationDomain[nx][ny])
        stable[n] = max(0.0, (height[n] - critical_height) / 2)
    total = sum(stable[:3])
    available = max(height) / 2
    change = [0.0] * 4
    count = 0.0
    for n in range(3):
        percent = _divide(stable[n], total) * 100
        if math.isnan(percent) or height[n] == 0:
            percent = 0.0
        change[n] = min((percent / 100 * available) / 2, stable[n])
        count += change[n]
    s.SedimentChange[x][y] -= count
    for n, (nx, ny) in enumerate(neighbors):
        s.SedimentChange[nx][ny] += change[n]
'''
ZERO = '''    for z in range(s.MaxBeachLength):
        for name in ("X", "Y", "XRock", "YRock", "XBehind", "YBehind",
                     "XRockBehind", "YRockBehind"):
            getattr(s, name)[z] = -1
        s.InShadow[z] = "?"
        s.ShorelineAngle[z] = -999
        s.UpWind[z] = "?"
        s.VolumeAcrossBorder[z] = 0.0
        s.ActualVolumeAcross[z] = 0.0
'''
CLEAR = '''    for col in grid:
        for y in range(len(col)):
            col[y] = 0
'''
SHADOW = '''    xcheck, ycheck, iteration = xin, yin, 1
    wrap = getattr(s, "HeightType", "komar") != "komar"
    while ycheck < shad_max and (wrap or -1 < xcheck < s.pbEnd):
        ydistance = iteration * s.ShadowStepDistance * math.cos(s.WaveAngle)
        ycheck = yin + round(ydistance)
        xdistance = -iteration * s.ShadowStepDistance * math.sin(s.WaveAngle)
        xcheck = xin + round(xdistance)
        if not 0 <= ycheck < s.ymax - 1 or (not wrap and not 0 <= xcheck < s.pbEnd - 1):
            return "n"
        if wrap and abs(xcheck - xin) >= s.xmax:
            return "n"
        if (s.AboveWater[xcheck % s.pbEnd][ycheck] == 1 and
                ycheck + 1 > yin + s.AboveWater[xin][yin] +
                abs(_divide(xcheck - xin, math.tan(s.WaveAngle))) and
                (wrap or -1 < xcheck < s.pbEnd - 1)):
            return "y"
        iteration += 1
    return "n"
'''


def _plain(text):
    """Code without side notes and blank lines."""
    lines = (line.split("  #")[0].rstrip() for line in text.splitlines())
    return "\n".join(line for line in lines if line and not line.lstrip().startswith("#")) + "\n"


def _critical_height():
    """The critical height expression, if the rest of the sliding code is unchanged."""
    lines, found = [], None
    for line in _plain(inspect.getsource(model._landslide_cell)).splitlines(True):
        if line.startswith("    critical_height = "):
            found = line.split("=", 1)[1].strip()
        else:
            lines.append(line)
    same = "".join(lines) == SLIDE_CELL and DEPTH in _plain(inspect.getsource(model.depth_elevation))
    return found if same else None


def _install():
    critical = _critical_height()
    quick = {
        "periodic_boundary_copy": (COPY, '''        for grid in grids:
            grid[start + offset:stop + offset] = grid[start:stop]
'''),
        "find_tide_beach": (WET, "    _fast._land(s)\n"),
        "find_if_in_shadow": (SHADOW, "    return _fast._shadow(s, xin, yin, shad_max)\n"),
        "volume_recal": (VOLUME, "    _fast._volume(s, area)\n"),
        "depth_elevation": (DEPTH, "    _fast._depth(s, area)\n"),
        "oops_im_landsliding": (SLIDE, f"            _fast._slide(s, {critical})\n" if critical else None),
        "advance_morphology": (SAVE, "    _fast._save_volumes(s)\n"),
        "zero_vars": (ZERO, "    _fast._zero(s)\n"),
        "_clear_grid": (CLEAR, "    grid[:] = 0\n"),
    }
    left_out = []
    for name, (slow, fast) in quick.items():
        home = grid if name in ("zero_vars", "_clear_grid") else model
        original = getattr(home, name)
        text = _plain(inspect.getsource(original))
        if fast is None or text.count(slow) != 1:
            left_out.append(name)
            continue
        space = {}
        exec(compile(text.replace(slow, fast), f"<quick {name}>", "exec"), home.__dict__, space)
        both = _choose(space[name], original)
        for module in (grid, model):
            if getattr(module, name, None) is original:
                setattr(module, name, both)
    return left_out


def _choose(quick, original):
    """Quick form for states prepared with use(), the original for any other state."""
    def run(s, *args, **kwargs):
        ready = isinstance(s if original.__name__ == "_clear_grid" else getattr(s, "Volume", None), np.ndarray)
        return (quick if ready else original)(s, *args, **kwargs)
    run.__name__, run.__doc__, run.__wrapped__ = original.__name__, original.__doc__, original
    return run


model._fast = grid._fast = sys.modules[__name__]
LEFT_OUT = _install()
