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

# Stage 2: numerical routines ported from the original CEM2D source.
# State attributes retain C# names to make comparisons and study straightforward.
# Grid storage is [x][y], not [row][column]. Arrays are mutated in place.

def _divide(a, b):
    """IEEE double division as used in C#, including zero denominators."""
    if b != 0:
        return a / b
    if a == 0:
        return math.nan
    return math.copysign(math.inf, a) * math.copysign(1.0, b)


def _grid_at(grid, x, y):
    if x < 0 or y < 0:
        raise IndexError("CEM2D grid index outside domain")
    return grid[x][y]


def _cs_copysign(x, y):
    # Original copysign compares Math.Sign, including the zero-sign case.
    return -x if ((x > 0) - (x < 0)) != ((y > 0) - (y < 0)) else x


def determine_angles(s):
    """Original DetermineAngles, lines 13040–13130."""
    x, y, wet = s.X, s.Y, s.AboveWater
    a, around, up = s.ShorelineAngle, s.SurroundingAngle, s.UpWind
    n = s.TotalBeachCells
    for i in range(1, n - 1):
        if x[i] > x[i + 1]:
            a[i] = PI - math.atan((y[i + 1] - wet[x[i + 1]][y[i + 1]]) -
                                  (y[i] - wet[x[i]][y[i]]))
            if a[i] > PI:
                a[i] -= 2.0 * PI
        elif x[i] < x[i + 1]:
            a[i] = math.atan((y[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                             (y[i] + wet[x[i]][y[i]]))
        elif y[i] > y[i + 1]:
            a[i] = -PI / 2.0 + math.atan((x[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                                         (x[i] + wet[x[i]][y[i]]))
        elif y[i] < y[i + 1]:
            a[i] = PI / 2.0 + math.atan((x[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                                        (x[i] + wet[x[i]][y[i]]))
    for k in range(1, n):
        around[k] = (a[k - 1] + a[k]) / 2
        if x[k - 1] - x[k + 1] == 2 and _cs_copysign(a[k - 1], a[k]) != a[k - 1]:
            around[k] += PI
            if around[k] > PI:
                around[k] -= 2.0 * PI
    for j in range(1, n):
        up[j] = "u" if abs(s.WaveAngle - around[j]) >= 42.0 / (180 / PI) else "d"
    for arr in (a, around, up):
        arr[0] = arr[1]
        arr[n - 1] = arr[n - 2]


def determine_sed_transport(s):
    """Original DetermineSedTransport, lines 13132–13243."""
    a, up, shadow = s.ShorelineAngle, s.UpWind, s.InShadow
    direction = s.DirectionAcrossBorder
    used = 0.0
    for i in range(1, s.TotalBeachCells):
        max_t = "n"
        if s.WaveAngle - a[i] > 0:
            cell, nxt, last, correction = i, 1, -1, 0
            direction[i] = "r"
        else:
            cell, nxt, last, correction = i + 1, -1, 1, -1
            direction[i] = "l"
        if shadow[cell] == "n":
            if ((up[cell] == "d" and up[cell + nxt] == "u" and shadow[cell + nxt] == "n")
                    or (up[cell + last] == "u" and up[cell] == "d" and shadow[cell + last] == "n")):
                max_t = "y"
            do_flux = True
            local = up[cell]
            if shadow[cell + nxt] == "y":
                local = "u"
            if shadow[cell + last] == "y" and local == "u":
                do_flux = False
            if local == "u":
                used = a[cell + last + correction]
            elif local == "d":
                used = a[cell + correction]
            if abs(used) > PI / 2.0:
                do_flux = False
            if do_flux:
                sed_trans(i, used, max_t, s.WaveAngle, s.Period, s.OffShoreWvHt,
                          s.TimeStepValue, s.Angle_1, s.VolumeAcrossBorder)
    direction[0] = direction[1]
    direction[s.TotalBeachCells - 1] = direction[s.TotalBeachCells - 2]


def flow_in_cell(s):
    """Original FlowInCell, lines 13381–13453."""
    directions = {("r", "r"): "R", ("r", "l"): "C",
                  ("l", "r"): "D", ("l", "l"): "L"}
    d, f = s.DirectionAcrossBorder, s.FlowThroughCell
    total = 0.0
    for i in range(1, s.TotalBeachCells + 1):
        f[i] = directions.get((d[i - 1], d[i]), f[i])
        total += s.TElevationCS[s.X[i]][s.Y[i]]
    f[0] = directions.get((d[s.TotalBeachCells - 1], d[0]), "R")


def _effective_depth(s, i):
    s.Depth = s.InitialDepth + ((s.Y[i] - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    s.Distance = _divide(s.Depth, s.ShorefaceSlope - s.ShelfSlope * math.cos(s.ShorelineAngle[i]))
    s.Yintercept = s.Y[i] + s.Distance * math.cos(s.ShorelineAngle[i]) / s.CellWidth
    s.DepthEffective = s.InitialDepth + ((s.Yintercept - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    if s.DepthEffective < s.DepthShoreface:
        s.DepthEffective = s.DepthShoreface


def fix_flow(s):
    """Original FixFlow, lines 13455–13838: preserve all three sweep directions."""
    n = s.TotalBeachCells
    actual, volume = s.ActualVolumeAcross, s.VolumeAcrossBorder
    for i in range(n):
        actual[i] = volume[i]
    for kind, indices in (("D", range(1, n)), ("R", range(1, n)), ("L", range(n - 1, 0, -1))):
        for i in indices:
            _effective_depth(s, i)
            if s.FlowThroughCell[i] != kind:
                continue
            # Both wet/dry branches in the C# source compute the same amount.
            _grid_at(s.AboveWater, s.XBehind[i], s.YBehind[i])
            amount = s.CellWidth * s.CellWidth * s.DepthEffective
            if kind == "D":
                total = volume[i - 1] + volume[i]
                if total <= amount:
                    actual[i], actual[i - 1] = volume[i], volume[i - 1]
                if total > amount:
                    actual[i] = volume[i] / total * amount
                    actual[i - 1] = volume[i - 1] / total * amount
            elif kind == "R":
                if actual[i - 1] + amount >= volume[i]:
                    actual[i] = volume[i]
                if actual[i - 1] + amount < volume[i]:
                    actual[i] = actual[i - 1] + amount
            else:
                if actual[i] + amount >= volume[i - 1]:
                    actual[i - 1] = volume[i - 1]
                if actual[i] + amount < volume[i - 1]:
                    actual[i - 1] = actual[i] + amount
    actual[0] = volume[1]


def adjust_shore(s, i):
    """Original AdjustShore, lines 18240–19985, numerical portion only."""
    a, vi, vo = s.ActualVolumeAcross, s.VolumeIn, s.VolumeOut
    if i != 0:
        kind = s.FlowThroughCell[i]
        if kind == "L":
            vi[i], vo[i] = a[i], a[i - 1]
        elif kind == "C":
            vi[i], vo[i] = a[i], -a[i - 1]
        elif kind == "D":
            vi[i], vo[i] = -a[i - 1], a[i]
        elif kind == "R":
            vi[i], vo[i] = a[i - 1], a[i]
        elif s.counter == 0:
            s.FlowZeroCount = 0
        elif s.counter == 1:
            s.FlowZeroCount += 1
    delta_area = (vi[i] - vo[i]) / (s.CellWidth * s.CellWidth)
    s.VolumeChange[s.X[i]][s.Y[i]] += delta_area
    # Diagnostic DeltaArea.out writing is outside the numerical port.


def find_tide_beach(s):
    """Original FindTideBeach, lines 5118–5138."""
    for y in range(s.ymax):
        for x in range(s.pbEnd):
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)


def _clear_grid(grid):
    for col in grid:
        for y in range(len(col)):
            col[y] = 0


def volume_recal(s):
    """Original VolumeRecal, lines 12822–12994, numerical portion only."""
    area = s.CellWidth * s.CellWidth
    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            s.VolumeChange[x][y] *= area
            s.Volume[x][y] += s.VolumeChange[x][y]
            s.TElevationCS[x][y] = s.Volume[x][y] / area
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
    _clear_grid(s.VolumeChange)


def depth_elevation(s):
    """Original DepthElevation, lines 12995–13039."""
    area = s.CellWidth * s.CellWidth
    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            s.TElevationCS[x][y] += s.SedimentChange[x][y]
            if s.TElevationCS[x][y] < 0:
                s.TElevationCS[x][y] = 0
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            s.Volume[x][y] = s.TElevationCS[x][y] * area
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
    _clear_grid(s.SedimentChange)


def _landslide_cell(s, x, y):
    # Preserve the original three-neighbour loop (the fourth stays zero).
    neighbors = ((x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y))
    height = [0.0] * 4
    stable = [0.0] * 4
    for n in range(3):
        nx, ny = neighbors[n]
        height[n] = max(0.0, s.TElevationDomain[x][y] - s.TElevationDomain[nx][ny])
        stable[n] = max(0.0, (height[n] - 1.01) / 2)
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


def oops_im_landsliding(s):
    """Original OopsImLandsliding, lines 12222–12718."""
    if s.counter % 10 == 0:
        for repeat in range(2):
            for x in range(2, s.pbEnd - 2):
                for y in range(2, s.ymax - 2):
                    _landslide_cell(s, x, y)
                depth_elevation(s)


def shoreline_landslide(s):
    """Original ShorelineLandslide (unused in main loop), lines 12719–12821."""
    for i in range(1, s.TotalBeachCells - 1):
        _landslide_cell(s, s.X[i], s.Y[i])
    depth_elevation(s)


def periodic_boundary_copy(s):
    """Original PeriodicBoundaryCopy, lines 4318–4420."""
    names = ("AllRock", "TypeOfRock", "PercentFullSand", "PercentFullRock",
             "AboveTideOLD", "AboveWater", "ShorelineCell", "Linear_Shoreline",
             "Age", "Elevation", "Volume", "PreviousVolume", "VolumeChange",
             "DepthShelf", "DepthShelfMaterial", "WaterDepth0", "DomainDepthCS",
             "TElevationCS", "TElevationDomain")
    grids = [getattr(s, name) for name in names]
    for start, stop, offset in ((s.xmax, s.xDisplayEnd, -s.xmax),
                                (s.xDisplayStart, s.xmax, s.xmax)):
        for x in range(start, stop):
            for y in range(s.ymax):
                for grid in grids:
                    grid[x + offset][y] = grid[x][y]


def zero_vars(s):
    """Original ZeroVars, lines 22050–22075."""
    for z in range(s.MaxBeachLength):
        for name in ("X", "Y", "XRock", "YRock", "XBehind", "YBehind",
                     "XRockBehind", "YRockBehind"):
            getattr(s, name)[z] = -1
        s.InShadow[z] = "?"
        s.ShorelineAngle[z] = -999
        s.UpWind[z] = "?"
        s.VolumeAcrossBorder[z] = 0.0
        s.ActualVolumeAcross[z] = 0.0


def find_if_in_shadow(s, xin, yin, shad_max):
    """Original FindIfInShadow, lines 21180–21325."""
    xcheck, ycheck, iteration = xin, yin, 1
    while ycheck < shad_max and -1 < xcheck < s.pbEnd:
        ydistance = iteration * s.ShadowStepDistance * math.cos(s.WaveAngle)
        ycheck = yin + round(ydistance)
        xdistance = -iteration * s.ShadowStepDistance * math.sin(s.WaveAngle)
        xcheck = xin + round(xdistance)
        if ycheck >= s.ymax - 1 or xcheck >= s.pbEnd - 1:
            return "n"
        if ycheck < 0 or xcheck < 0:
            return "n"
        if (s.AboveWater[xcheck][ycheck] == 1 and
                ycheck + 1 > yin + s.AboveWater[xin][yin] +
                abs(_divide(xcheck - xin, math.tan(s.WaveAngle))) and
                -1 < xcheck < s.pbEnd - 1):
            return "y"
        iteration += 1
    return "n"


def shadow_sweep(s):
    """Original ShadowSweep, lines 21159–21179."""
    for i in range(s.TotalBeachCells + 1):
        s.InShadow[i] = find_if_in_shadow(s, s.X[i], s.Y[i], s.ShadowYMax)


def find_if_in_shadow_domain(s, xin, yin, shad_max):
    """Original FindIfInShadow_domain, lines 21352–21501."""
    return float(find_if_in_shadow(s, xin, yin, shad_max) == "y")


def shadow_sweep_domain(s):
    """Original ShadowSweep_domain, lines 21326–21351."""
    _clear_grid(s.InShadow_domain)
    for x in range(s.pbEnd):
        for y in range(s.ymax):
            s.InShadow_domain[x][y] = find_if_in_shadow_domain(s, x, y, s.ShadowYMax)


def find_average_shoreface(s):
    """Original FindAverageShoreface, lines 20266–20978."""
    for arr in (s.direction, s.numCells):
        for i in range(len(arr)):
            arr[i] = 0
    z, wet = s.TElevationDomain, s.AboveWater
    for i in range(s.TotalBeachCells):
        a, x, y = s.ShorelineAngle[i], s.X[i], s.Y[i]
        if -0.785398 < a <= 0.785398:
            d = 1
        elif -2.35619449060255 < a <= -0.785398:
            d = 3
        elif 2.35619449060255 < a <= PI or -PI <= a <= -2.35619449060255:
            d = 3 if x > s.X[i + 1] and x > s.X[i - 1] else 5
        elif 0.785398 < a <= 2.35619449060255:
            d = 7
        else:
            d = 1
        s.direction[i] = d
        n, step = 1, 1
        if d == 1:
            while (y + step < s.ymax - 1 and z[x][y + step] <= z[x][y + step - 1] + 0.1
                   and s.numCells[i] < s.MaxDist and wet[x][y + step] == 0):
                n += 1
                step += 1
        elif d == 5:
            while (y - step > 1 and z[x][y - step] <= z[x][y - step + 1] + 0.1
                   and wet[x][y - step] == 0):
                n += 1
                step += 1
        elif d in (3, 7):
            sign = 1 if d == 3 else -1
            holder = x
            stop = False
            while n < s.MaxDist and not stop:
                pos = holder + sign * step
                if pos >= s.pbEnd or pos < 0:
                    holder = 0 if d == 3 else s.pbEnd - 1
                    previous = s.pbEnd - 2 if d == 3 else 1
                    step = 0
                    while step < 2 and n < s.MaxDist:
                        pos = holder + sign * step
                        if z[pos][y] <= z[previous][y] + 0.1 and wet[pos][y] == 0:
                            n += 1
                            previous += sign
                        else:
                            stop = True
                            break
                        step += 1
                elif z[pos][y] <= z[pos - sign][y] + 0.1 and wet[pos][y] == 0:
                    n += 1
                    step += 1
                else:
                    break
        s.numCells[i] = min(n, s.MaxDist)


def do_source(s):
    """Original DoSource, lines 21101–21158 (optional process)."""
    for j in range(s.NumSources):
        for i in range(s.MaxBeachLength):
            if s.X[i] == s.SourceX[j]:
                if s.ColumnSources == 1:
                    s.Volume[s.X[i]][s.Y[i]] += 0.001
                elif s.Y[i] == s.SourceY[j]:
                    s.Volume[s.X[i]][s.Y[i]] += 5 * s.CellWidth * s.CellWidth


def find_beach_cells(s, x_start):
    """Original FindBeachCells, lines 8497–9265."""
    ystart = s.ymax - 1
    while _grid_at(s.AboveWater, x_start, ystart) == 0:
        ystart -= 1
    s.X[0], s.Y[0] = x_start, ystart
    s.XBehind[0], s.YBehind[0] = s.X[0], s.Y[0]
    while _grid_at(s.AboveWater, x_start + 1, ystart) == 0:
        ystart -= 1
    s.X[1], s.Y[1] = x_start + 1, ystart
    s.XBehind[1], s.YBehind[1] = s.X[0], s.Y[0]
    z = 1
    while s.X[z] < s.pbEnd - 1 and z < s.MaxBeachLength - 1:
        z += 1
        s.NextX = s.NextY = s.BehindX = s.BehindY = -2
        find_next_cell(s, s.X[z - 1], s.Y[z - 1], z - 1)
        s.X[z], s.Y[z], s.XBehind[z], s.YBehind[z] = s.NextX, s.NextY, s.BehindX, s.BehindY
        if s.NextX < 1 or (s.NextX == s.X[0] and s.NextY == s.Y[0]) or z > s.MaxBeachLength - 2:
            s.FellOffArray = "y"
            zero_vars(s)
            return
    s.TotalBeachCells, s.FellOffArray = z, "n"


def find_tide_beach_cells(s, x_start):
    """Original FindTideBeachCells, lines 5139–5912."""
    for i in (0, 1):
        ystart = s.ymax - 1
        while _grid_at(s.AboveWater, x_start + i, ystart) == 0:
            ystart -= 1
        s.X[i], s.Y[i] = x_start + i, ystart + 1
        s.XBehind[i], s.YBehind[i] = s.X[0], s.Y[0]
    z = 1
    while s.X[z] < s.pbEnd - 1 and z < s.MaxBeachLength - 1:
        z += 1
        s.NextX = s.NextY = s.BehindX = s.BehindY = -2
        find_next_tide_cell(s, s.X[z - 1], s.Y[z - 1], z - 1)
        s.X[z], s.Y[z], s.XBehind[z], s.YBehind[z] = s.NextX, s.NextY, s.BehindX, s.BehindY
        if s.NextX < 1 or (s.NextX == s.X[0] and s.NextY == s.Y[0]) or z > s.MaxBeachLength - 2:
            s.FellOffArray = "y"
            zero_vars(s)
            return
    s.TotalBeachCells, s.FellOffArray = z, "n"
    if s.counter == 0:
        s.initialX[:len(s.X)] = s.X
        s.initialY[:len(s.Y)] = s.Y
    _clear_grid(s.ShorelineCell)
    for i in range(s.TotalBeachCells):
        s.ShorelineCell[s.X[i]][s.Y[i]] = 1


def find_rock_cells(s, x_start):
    """Original FindRockCells, lines 9950–10567."""
    ystart = s.ymax - 1
    for i in (0, 1):
        while _grid_at(s.AllRock, x_start + i, ystart) == 0:
            ystart -= 1
        ystart += 1
        s.XRock[i], s.YRock[i] = x_start + i, ystart
        s.XRockBehind[i], s.YRockBehind[i] = s.XRock[0], s.YRock[0]
    z = 1
    while s.XRock[z] < s.pbEnd - 1 and z < s.MaxBeachLength - 1:
        z += 1
        s.NextRockX = s.NextRockY = s.BehindRockX = s.BehindRockY = -2
        find_next_rock_cell(s, s.XRock[z - 1], s.YRock[z - 1], z - 1)
        s.XRock[z], s.YRock[z] = s.NextRockX, s.NextRockY
        s.XRockBehind[z], s.YRockBehind[z] = s.BehindRockX, s.BehindRockY
        if (s.NextRockX < 1 or (s.NextRockX == s.XRock[0] and s.NextRockY == s.YRock[0])
                or z > s.MaxBeachLength - 2):
            s.FellOffRockArray = "y"
            zero_vars(s)
            return
    s.TotalRockCells, s.FellOffRockArray = z, "n"


def find_next_cell(s, x, y, z):
    """Direct transcription of original lines 9266–9949; branch order preserved."""
    if (s.Y[z - 1] == s.Y[z])  and  (s.X[z - 1] == s.X[z] - 1):
        if (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z] - 1):
        if (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1))  == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y))  == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z]):
        if (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y))  == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1)) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
    elif (s.Y[z - 1] == s.Y[z] + 1)  and  (s.X[z - 1] == s.X[z] + 1):
        if (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x, y - 1))  == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX - 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y)) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1))  == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
    elif (s.Y[z - 1] == s.Y[z])  and  (s.X[z - 1] == s.X[z] + 1):
        if (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y)) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1))  == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
    elif (s.Y[z - 1] == s.Y[z] - 1)  and  (s.X[z - 1] == s.X[z] + 1):
        if (_grid_at(s.AboveWater, x - 1, y - 1)) == 1:
            s.NextX = x - 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y)) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1)) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY + 1
            return
        elif (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif _grid_at(s.AboveWater, x + 2, y) == 1  or  _grid_at(s.AboveWater, x + 2, y - 1) == 1  or  _grid_at(s.AboveWater, x + 2, y + 1) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
    elif (s.Y[z - 1] == s.Y[z] - 1)  and  (s.X[z - 1] == s.X[z]):
        if (_grid_at(s.AboveWater, x - 1, y)) == 1:
            s.NextX = x - 1
            s.NextY = y
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x - 1, y + 1)) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x, y + 1) ) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
    elif (s.Y[z - 1] == s.Y[z] - 1)  and  (s.X[z - 1] == s.X[z] - 1):
        if (_grid_at(s.AboveWater, x - 1, y + 1)) == 1:
            s.NextX = x - 1
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x, y + 1)) == 1:
            s.NextX = x
            s.NextY = y + 1
            s.BehindX = s.NextX + 1
            s.BehindY = s.NextY
            return
        elif (_grid_at(s.AboveWater, x + 1, y + 1)) == 1:
            s.NextX = x + 1
            s.NextY = y + 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y)) == 1:
            s.NextX = x + 1
            s.NextY = y
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x + 1, y - 1)) == 1:
            s.NextX = x + 1
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return
        elif (_grid_at(s.AboveWater, x, y - 1)) == 1:
            s.NextX = x
            s.NextY = y - 1
            s.BehindX = s.NextX
            s.BehindY = s.NextY - 1
            return


def find_next_tide_cell(s, x, y, z):
    """Direct transcription of original lines 7545–8496; branch order preserved."""
    a = 1
    b = 1
    if (s.Y[z - a] == s.Y[z])  and  (s.X[z - a] == s.X[z] - a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] + a)  and  (s.X[z - a] == s.X[z] - a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] + a)  and  (s.X[z - a] == s.X[z]):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] + a)  and  (s.X[z - a] == s.X[z] + a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX - b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z])  and  (s.X[z - a] == s.X[z] + a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] - a)  and  (s.X[z - a] == s.X[z] + a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] - a)  and  (s.X[z - a] == s.X[z]):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif (s.Y[z - a] == s.Y[z] - a)  and  (s.X[z - a] == s.X[z] - a):
        getOut = 0
        while getOut == 0:
            if _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif s.X[z - a] < s.X[z]:
        getOut = 0
        while getOut == 0  and  (x + b < pbEnd - 1):
            if _grid_at(s.AboveWater, x, y + b) == 1:
                s.NextX = x
                s.NextY = y + b
                s.BehindX = s.NextX + b
                s.BehindY = s.NextY
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y + b) == 1:
                s.NextX = x + b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y) == 1:
                s.NextX = x + b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x + b, y - b) == 1:
                s.NextX = x + b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY - b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0
    elif s.X[z - a] > s.X[z]:
        getOut = 0
        while getOut == 0  and  (x - b > 0):
            if _grid_at(s.AboveWater, x, y - b) == 1:
                s.NextX = x
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y - b) == 1:
                s.NextX = x - b
                s.NextY = y - b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y) == 1:
                s.NextX = x - b
                s.NextY = y
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            elif _grid_at(s.AboveWater, x - b, y + b) == 1:
                s.NextX = x - b
                s.NextY = y + b
                s.BehindX = s.NextX
                s.BehindY = s.NextY + b
                getOut = 1
                return
            else:
                b += 1
                getOut = 0


def find_next_rock_cell(s, x, y, z):
    """Direct transcription of original lines 10568–11098; branch order preserved."""
    if (s.YRock[z - 1] == s.YRock[z])  and  (s.XRock[z - 1] == s.XRock[z] - 1):
        if _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
    elif (s.YRock[z - 1] == s.YRock[z] + 1)  and  (s.XRock[z - 1] == s.XRock[z] - 1):
        if _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
    elif (s.YRock[z - 1] == s.YRock[z] + 1)  and  (s.XRock[z - 1] == s.XRock[z]):
        if _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
    elif (s.YRock[z - 1] == s.YRock[z] + 1)  and  (s.XRock[z - 1] == s.XRock[z] + 1):
        if _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX - 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
    elif (s.YRock[z - 1] == s.YRock[z])  and  (s.XRock[z - 1] == s.XRock[z] + 1):
        if _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
    elif (s.XRock[z - 1] == s.XRock[z] - 1)  and  (s.YRock[z - 1] == s.YRock[z] + 1):
        if _grid_at(s.PercentFullRock, x - 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY + 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
    elif (s.YRock[z - 1] == s.YRock[z] - 1)  and  (s.XRock[z - 1] == s.XRock[z]):
        if _grid_at(s.PercentFullRock, x - 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
    elif (s.YRock[z - 1] == s.YRock[z] - 1)  and  (s.XRock[z - 1] == s.XRock[z] - 1):
        if _grid_at(s.PercentFullRock, x - 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x - 1
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY
            s.BehindRockX = s.NextRockX + 1
            return
        elif _grid_at(s.PercentFullRock, x + 1, y + 1) > 0.0:
            s.NextRockY = y + 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y) > 0.0:
            s.NextRockY = y
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x + 1, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x + 1
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return
        elif _grid_at(s.PercentFullRock, x, y - 1) > 0.0:
            s.NextRockY = y - 1
            s.NextRockX = x
            s.BehindRockY = s.NextRockY - 1
            s.BehindRockX = s.NextRockX
            return

# Stage 3: headless setup, wave forcing, and numerical time integration.

def create_state(xmax, ymax, cell_width=100, initial_depth=10, init_beach=25):
    """Allocate the original grid and shoreline arrays without Windows Forms."""
    from types import SimpleNamespace
    if xmax < 6 or ymax < 5:
        raise ValueError("Grid is too small for CEM2D boundary/search routines")
    s = SimpleNamespace(xmax=xmax, ymax=ymax, pbEnd=2*xmax,
                        xDisplayStart=xmax//2, xDisplayEnd=(3*xmax)//2,
                        MaxBeachLength=xmax*ymax, CellWidth=cell_width,
                        InitialDepth=initial_depth, InitBeach=init_beach,
                        DepthShoreface=10, ShelfSlope=0.1, ShorefaceSlope=0.01,
                        WDThreshold=0.005, maxDomainDepth=0.0, WaterLevel=0.0,
                        MaxDist=50, ShadowYMax=ymax, ShadowStepDistance=0.2,
                        TotalBeachCells=0, TotalRockCells=0, counter=0,
                        FlowZeroCount=0, Resuldata_freq=3650, autorestart=0,
                        Restart_count=1, NextX=0, NextY=0, BehindX=0, BehindY=0,
                        NextRockX=0, NextRockY=0, BehindRockX=0, BehindRockY=0,
                        FellOffArray="\0", FellOffRockArray="\0",
                        NumSources=0, ColumnSources=0, NumSinks=0,
                        ColumnSinks=0, HaveSinks=0, Sinkiness=0.0,
                        Depth=0.0, Distance=0.0, Yintercept=0.0, DepthEffective=0.0,
                        TimeStepValue=1, WaveAngle=0.0, Period=8.0, OffShoreWvHt=1.7,
                        WaveIn=3, coastrotation=0.0, Duration=1.0, Asym=0.0,
                        Highness=0.0, waveperiodchange=1.0, waveheightchange=1.0,
                        WaveAngleIn=0.0, WavePeriodIn=0.0, WaveHeightIn=0.0,
                        Wavecount=0, realWave_Split=[], realWave_Content="",
                        readwavename="", wave_filename="",
                        manual_angle=0.0, manual_period=8.0, manual_height=1.7,
                        DoTides=0, DoSLR=0, WLCount=-1, WLArray=[],
                        SLRCount=-1, SLRArray=[], SLR=0.0, SLRrate=0,
                        HighWaterHeight=0.0, FindStart=0, FindRockStart=0,
                        FindCellError=5, StopAfter=0.0, seed=1,
                        cycle=0.0, time_factor=1.0, save_time=0.0,
                        saveinterval=1000.0, hit=0, TotalSediment=0.0,
                        wavesavename="", StartFromFile="y", Wavedata="y", SaveDEM=1,
                        SaveFrequency=3650, StartSavingAt=0, SaveImage=1,
                        Vol_Wet=0.0, Cells_Wet=0.0, Vol_Dry=0.0, Cells_Dry=0.0,
                        Start_Vol_Wet=0.0, Start_Cells_Wet=0.0,
                        Start_Vol_Dry=0.0, Start_Cells_Dry=0.0,
                        NoWeathering=0.0, CliffHeight=0.0, MaxFillCell=1,
                        CurrentPercentFine=0.0, BigDistanceToBeach=1000.0*cell_width,
                        TimeToSweepFullBeach=50, LookDist=10, OWType=0,
                        CritBWidth=350.0, OWMinDepth=0.01, OWflag=0,
                        MaxOver=0.01, OverwashLimit=60.0,
                        SlowWeatherCoeff=0.0, FastWeatherCoeff=0.0,
                        PercentFineFast=0.0, PercentFineSlow=0.0, ErosionRatePerYear=0.0)
    groups = (
        (0, "AllBeach AllRock AboveWater Age ShorelineCell Linear_Shoreline LowestX LowestY"),
        (False, "AboveTideOLD"), ("\0", "TypeOfRock"),
        (0.0, "PercentFullSand PercentFullRock CellDepth DepthEffectiveArray SedimentChange "
              "VolumeChange Elevation WaterDepth0 DepthShelf DomainDepthCS DepthShelfMaterial "
              "TElevationCS TElevationDomain Volume OriginalVol PreviousVolume InShadow_domain"),
    )
    for default, names in groups:
        for name in names.split():
            setattr(s, name, [[default for y in range(ymax)] for x in range(s.pbEnd)])
    groups = (
        (0, "direction numCells XSt YSt X Y initialX initialY XBehind YBehind XRock YRock "
            "XRockBehind YRockBehind ClosestBeach"),
        ("\0", "InShadow UpWind DirectionAcrossBorder FlowThroughCell"),
        (0.0, "localSFS ShorelineAngle SurroundingAngle VolumeIn VolumeOut VolumeAcrossBorder "
              "ActualVolumeAcross DistanceToBeach MinDistanceToBeach AmountWeathered Angle_1"),
    )
    for default, names in groups:
        for name in names.split():
            setattr(s, name, [default]*s.MaxBeachLength)
    s.WaveProb, s.WaveMax = [0.0]*36, [0.0]*36
    s.SourceX, s.SourceY, s.SinkX, s.SinkY = [], [], [], []
    return s


def configure_water_levels(s, low_tide=0.0, high_water_height=0.0,
                           slr=0.0, slr_years=1, step_slr=False):
    """Water-level arrays from initialise(), with the original 4380-step tide."""
    if s.DoTides == 1:
        s.WaterLevel, s.HighWaterHeight = low_tide, high_water_height
        rate = 4380
        inc = s.HighWaterHeight / rate
        s.WLArray = [0.0]*(2*rate+1)
        value = s.WaterLevel
        for x in range(rate+1):
            s.WLArray[x] = value
            value += inc
        value -= inc
        for x in range(rate+1, len(s.WLArray)):
            value -= inc
            s.WLArray[x] = value
            if x == len(s.WLArray)-1:
                s.WLArray[x] = s.WaterLevel
    if s.DoSLR == 1:
        s.SLR, s.SLRrate = slr, slr_years*365
        if s.SLRrate <= 0:
            raise ValueError("SLR rate must be positive")
        value = 0.0
        if not step_slr:
            increment = s.SLR / s.SLRrate
            s.SLRArray = [0.0]*(s.SLRrate+1)
            for x in range(s.SLRrate+1):
                s.SLRArray[x] = value
                value += increment
        else:
            s.SLRArray = [0.0]*(int(s.StopAfter)+1)
            for x in range(len(s.SLRArray)):
                if x % s.SLRrate == 0 and x > 0:
                    value += s.SLR
                s.SLRArray[x] = value


def load_dem(s, dem):
    """Numerical part of load_DEM(), original lines 3413–3641.

    dem[x][y] contains the signed input elevations, without periodic padding.
    The original fixed filename is replaced by an explicit input argument.
    File writing and GUI updates are kept outside this calculation.
    """
    if len(dem) != s.xmax or any(len(col) != s.ymax for col in dem):
        raise ValueError("DEM dimensions must match the model domain")
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            s.Depth = s.InitialDepth + ((y-s.InitBeach)*s.CellWidth*s.ShelfSlope)
            s.Distance = _divide(s.Depth, s.ShorefaceSlope-s.ShelfSlope)
            s.Yintercept = y + s.Distance/s.CellWidth
            s.DepthShelf[x][y] = max(s.Depth, s.DepthShoreface)
    s.maxDomainDepth = s.DepthShelf[s.xDisplayEnd-1][s.ymax-1]
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            elevation = dem[x-s.xDisplayStart][y]
            if elevation > 0:
                s.Elevation[x][y], s.WaterDepth0[x][y] = elevation, 0.0
            else:
                s.Elevation[x][y] = 0.0
                s.WaterDepth0[x][y] = min(elevation*-1, s.DepthShelf[x][y])
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            s.DomainDepthCS[x][y] = s.maxDomainDepth-s.DepthShelf[x][y]
    s.wavesavename = (f"OUTPUT_FILES/Run_{s.Restart_count}/wavedata.out"
                      if s.autorestart == 1 else "OUTPUT_FILES/wavedata.out")
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            s.DepthShelfMaterial[x][y] = s.DepthShelf[x][y]-s.WaterDepth0[x][y]
            s.TElevationCS[x][y] = s.DepthShelfMaterial[x][y]+s.Elevation[x][y]
            s.TElevationDomain[x][y] = s.TElevationCS[x][y]+s.DomainDepthCS[x][y]
            s.Volume[x][y] = s.TElevationCS[x][y]*s.CellWidth*s.CellWidth
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel+s.maxDomainDepth+s.WDThreshold)
    periodic_boundary_copy(s)
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            s.TotalSediment += s.Volume[x][y]


def rand_zero_to_one():
    """Same discrete distribution as CEM2D; Python RNG sequence is different."""
    import random
    return random.randrange(1, 1001)/1000.0


def real_wave_in(s):
    """Read cyclic angle/period/height triples as in RealWaveIn()."""
    from pathlib import Path
    if s.autorestart == 1:
        s.readwavename = f"INPUT_FILES/WaveClimate/WaveClimate_{s.Restart_count}.dat"
    else:
        s.readwavename = s.wave_filename
    if s.counter == 0:
        s.realWave_Content = " ".join(Path(s.readwavename).read_text().split())
        s.realWave_Split = s.realWave_Content.split(" ")
        s.Wavecount = 0
    if s.Wavecount == len(s.realWave_Split):
        s.Wavecount = 0
    s.WaveAngleIn = float(s.realWave_Split[s.Wavecount])
    s.Wavecount += 1
    s.WavePeriodIn = float(s.realWave_Split[s.Wavecount])
    s.Wavecount += 1
    s.WaveHeightIn = float(s.realWave_Split[s.Wavecount])
    s.Wavecount += 1


def find_wave_angle(s, draw=rand_zero_to_one):
    """Original FindWaveAngle(), lines 4891–5000."""
    angle = 0.0
    if s.WaveIn == 0:
        angle = draw()*PI/4.0
        if draw() >= s.Highness:
            angle += PI/4.0
        if draw() >= s.Asym:
            angle = -1.0*angle
    if s.WaveIn == 1:
        rand_bin, rand_angle = draw(), draw()
        i = 1
        while not rand_bin < s.WaveProb[i]:
            i += 1
        angle = -(rand_angle*(s.WaveMax[i]-s.WaveMax[i-1])+s.WaveMax[i-1])*PI/180
    if s.WaveIn == 2:
        real_wave_in(s)
        angle = s.WaveAngleIn+s.coastrotation
        s.Period, s.OffShoreWvHt = s.WavePeriodIn, s.WaveHeightIn
        angle /= 180/PI
    if s.WaveIn == 3:
        s.WaveAngleIn, s.WavePeriodIn, s.WaveHeightIn = (
            s.manual_angle, s.manual_period, s.manual_height)
        angle = s.WaveAngleIn+s.coastrotation
        if angle >= 180.0:
            angle -= 360.0
        s.Period = s.WavePeriodIn*s.waveperiodchange
        s.OffShoreWvHt = s.WaveHeightIn*s.waveheightchange
        if angle > 90 or angle < -90:
            angle, s.OffShoreWvHt = 0.0, 1e-10
        angle /= 180/PI
    return angle


def do_sink(s, draw=rand_zero_to_one):
    """Original DoSink(), optional and inactive in CEMmain()."""
    if s.HaveSinks == 0 or draw() > s.Sinkiness:
        return
    for j in range(s.NumSinks):
        for i in range(s.MaxBeachLength):
            if s.X[i] == s.SinkX[j] and (s.ColumnSinks == 1 or s.Y[i] == s.SinkY[j]):
                s.Volume[s.X[i]][s.Y[i]] = 0.0


def transport_sediment_sweep(s, draw=rand_zero_to_one):
    """Original TransportSedimentSweep(); ErodeTheBeach is an empty method."""
    order = (range(s.TotalBeachCells) if draw()*2 > 1
             else range(s.TotalBeachCells-1, -1, -1))
    for i in order:
        adjust_shore(s, i)


def advance_wave_cycle(s, draw=rand_zero_to_one, report=None):
    """Headless numerical portion of original CEMmain().

    Return False on its shoreline-search early return or final step.
    GUI events and application restart/exit are not reproduced. An optional
    report(event, state) callback preserves output scheduling.
    """
    from pathlib import Path
    if report is not None and s.counter == 0:
        report("results", s)
    draw()  # Original CEMmain discards one random draw before wave selection.
    if s.autorestart == 1 and s.counter == 0:
        s.WaveIn = 0
        values = Path(f"INPUT_FILES/UA_WaveClimate/UA_WC_Run_{s.Restart_count}.txt").read_text().replace(",", " ").split()
        s.Asym, s.Highness = float(values[0]), 1-float(values[1])
    s.WaveAngle = find_wave_angle(s, draw)
    if report is not None and s.Wavedata == "y":
        report("wave", s)
    for _ in range(math.ceil(s.Duration)):
        for y in range(s.ymax-1, -1, -1):
            for x in range(s.pbEnd):
                s.PreviousVolume[x][y] = s.Volume[x][y]
                s.VolumeChange[x][y] = 0.0
        if s.DoTides == 1:
            s.WLCount += 1
            if s.WLCount > len(s.WLArray)-1:
                s.WLCount = 0
            else:
                s.WaterLevel = s.WLArray[s.WLCount]
        else:
            s.WaterLevel = 0.0
        if s.DoSLR == 1:
            s.SLRCount += 1
            if s.SLRCount > len(s.SLRArray)-1:
                s.WaterLevel += s.SLR
            else:
                s.WaterLevel += s.SLRArray[s.SLRCount]
        periodic_boundary_copy(s)
        zero_vars(s)
        s.FellOffArray, s.FindStart = "y", 1
        s.FellOffRockArray, s.FindRockStart = "y", 0
        if s.DoTides == 1:
            find_tide_beach(s)
        while s.FellOffArray == "y":
            if s.DoTides == 1:
                find_tide_beach_cells(s, s.FindStart)
            else:
                find_beach_cells(s, s.FindStart)
            s.FindStart += s.FindCellError
            if s.FindStart > s.pbEnd//2:
                return False
        shadow_sweep(s)
        determine_angles(s)
        determine_sed_transport(s)
        flow_in_cell(s)
        fix_flow(s)
        find_average_shoreface(s)
        transport_sediment_sweep(s, draw)
        volume_recal(s)
        oops_im_landsliding(s)
        if report is not None:
            if s.counter == 0:
                report("image", s)
            if s.counter % s.Resuldata_freq == 0:
                report("results", s)
            if ((s.counter % s.SaveFrequency == 0 and s.counter > s.StartSavingAt)
                    or s.counter == s.StopAfter) and s.SaveImage == 1:
                report("image", s)
            if (s.counter == 0 or s.counter % s.SaveFrequency == 0) and s.SaveDEM == 1:
                report("dem", s)
        s.counter += 1
        s.cycle += s.time_factor/60
        s.time_factor = 86400.0
        if s.cycle >= s.save_time:
            s.save_time += s.saveinterval
        s.hit = 0
        if s.counter == s.StopAfter+1:
            return False
    return True
