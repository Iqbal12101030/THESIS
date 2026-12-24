# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
# License: ../../LICENSE
"""model"""

import math
import struct

from .grid import (
    _grid_at, _clear_grid, zero_vars, find_beach_cells,
    find_tide_beach_cells, find_rock_cells, find_next_cell,
    find_next_tide_cell, find_next_rock_cell,
)
from .state import allocate_arrays
from .io import real_wave_in

PI = 3.141592654
G = struct.unpack("f", struct.pack("f", 9.81))[0]


# ==========================================================================
# 1. DOMAIN, PARAMETERS AND INITIAL CONDITIONS
# ==========================================================================

# Domain and model parameters
def create_state(xmax, ymax, cell_width=100, initial_depth=10, init_beach=25,
                 reference_version="archive"):
    """Domain and model parameters"""
    from types import SimpleNamespace
    if reference_version not in ("archive", "executable"):
        raise ValueError("Reference version must be 'archive' or 'executable'")
    executable = reference_version == "executable"
    if xmax < 6 or ymax < 5:
        raise ValueError("Grid is too small for CEM2D boundary/search routines")
    s = SimpleNamespace(xmax=xmax, ymax=ymax, pbEnd=2*xmax,   #  pbEnd = periodic boundary end which means width of 2*map in column number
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
                        TimeStepValue=1, WaveAngle=0.0,
                        Period=12.0 if executable else 8.0,
                        OffShoreWvHt=0.5 if executable else 1.7,
                        WaveIn=0 if executable else 3, coastrotation=0.0, Duration=1.0, Asym=0.0,
                        Highness=0.0, waveperiodchange=1.0, waveheightchange=1.0,
                        WaveAngleIn=0.0, WavePeriodIn=0.0, WaveHeightIn=0.0,
                        Wavecount=0, realWave_Split=[], realWave_Content="",
                        readwavename="", wave_filename="",
                        manual_angle=45.0 if executable else 0.0,
                        manual_period=7.3 if executable else 8.0,
                        manual_height=0.9 if executable else 1.7,
                        DoTides=0, DoSLR=0, WLCount=-1, WLArray=[],
                        SLRCount=-1, SLRArray=[], SLR=0.0, SLRrate=0,
                        HighWaterHeight=0.0, reference_version=reference_version,
                        FindStart=0, FindRockStart=0,
                        FindCellError=5, StopAfter=0.0, seed=1,
                        cycle=0.0, time_factor=1.0, save_time=0.0,
                        saveinterval=1000.0, hit=0, TotalSediment=0.0,
                        wavesavename="OUTPUT_FILES/Wavedata.out" if executable else "",
                        StartFromFile="y", Wavedata="n" if executable else "y",
                        SaveDEM=1,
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
    allocate_arrays(s, ymax)
    return s


# Initial elevation and sediment grid
def load_dem(s, dem):
    """Initial elevation and sediment grid"""
    if len(dem) != s.xmax or any(len(col) != s.ymax for col in dem):
        raise ValueError("DEM dimensions must match the model domain")
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            s.Depth = s.InitialDepth + ((y-s.InitBeach)*s.CellWidth*s.ShelfSlope)
            s.Distance = _divide(s.Depth, s.ShorefaceSlope-s.ShelfSlope)
            s.Yintercept = y + s.Distance/s.CellWidth
            s.DepthShelf[x][y] = max(s.Depth, s.DepthShoreface)
    s.maxDomainDepth = s.DepthShelf[s.xDisplayEnd-1][s.ymax-1]
    for y in range(s.ymax-1, -1, -1):  # range(start, stop, step) , s.ymax= Last row number, This code basically takes each row by row from last to first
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
            s.DepthShelfMaterial[x][y] = s.DepthShelf[x][y]-s.WaterDepth0[x][y]   # sand below sea level = floor depth − water depth
            s.TElevationCS[x][y] = s.DepthShelfMaterial[x][y]+s.Elevation[x][y]
            s.TElevationDomain[x][y] = s.TElevationCS[x][y]+s.DomainDepthCS[x][y]  # height of top surface = sand thickness + floor height
            s.Volume[x][y] = s.TElevationCS[x][y]*s.CellWidth*s.CellWidth  # volume = thickness × length × width
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel+s.maxDomainDepth+s.WDThreshold)
    periodic_boundary_copy(s)
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            s.TotalSediment += s.Volume[x][y]


# Periodic boundary conditions
def periodic_boundary_copy(s):  #  53–78 is copied into 0–25, and 26–52 into 79–105. The source stays unchanged.
    """Periodic boundary conditions"""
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


# ==========================================================================
# 2. EXTERNAL FORCING
# ==========================================================================

# Tide and sea-level forcing
def configure_water_levels(s, low_tide=0.0, high_water_height=0.0,
                           slr=0.0, slr_years=1, step_slr=False):
    """Tide and sea-level forcing"""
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


# Original C# random draw (new System.Random each call, not Python's RNG).
def rand_zero_to_one():
    """Equivalent to the archived C# RandZeroToOne() under legacy .NET seeds."""
    from .runtime import original_csharp_draw
    return original_csharp_draw()


def rand_zero_to_one_executable():
    """Use the Random().Next(0, 101) / 100 draw from the supplied Windows executable."""
    from .runtime import original_csharp_draw_executable
    return original_csharp_draw_executable()


# Offshore wave direction
def find_wave_angle(s, draw=rand_zero_to_one):
    """Offshore wave direction"""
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
        while i < len(s.WaveProb) and not rand_bin < s.WaveProb[i]:
            i += 1
        if i >= len(s.WaveProb):
            raise ValueError("WaveIn=1 has no matching cumulative probability bin; "
                             "the original C# ReadWaveIn() is unimplemented, "
                             "so initialize WaveProb and WaveMax explicitly")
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
    if s.WaveIn not in (0, 1, 2, 3):
        raise ValueError(f"Unsupported CEM2D wave mode: {s.WaveIn}")
    return angle


# ==========================================================================
# 3. COASTLINE GEOMETRY AND WAVE EXPOSURE
# ==========================================================================

# Divide
def _divide(a, b):
    """Divide"""
    if b != 0:
        return a / b
    if a == 0:
        return math.nan
    return math.copysign(math.inf, a) * math.copysign(1.0, b)


# Cs copysign
def _cs_copysign(x, y):
    return -x if ((x > 0) - (x < 0)) != ((y > 0) - (y < 0)) else x


# Find tide beach
def find_tide_beach(s):
    """Find tide beach"""
    for y in range(s.ymax):
        for x in range(s.pbEnd):
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)


# Local shoreline orientation
def determine_angles(s):
    """Local shoreline orientation"""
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


# Find if in shadow
def find_if_in_shadow(s, xin, yin, shad_max):
    """Find if in shadow"""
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


# Shadow sweep
def shadow_sweep(s):
    """Shadow sweep"""
    for i in range(s.TotalBeachCells + 1):
        s.InShadow[i] = find_if_in_shadow(s, s.X[i], s.Y[i], s.ShadowYMax)


# Find if in shadow domain
def find_if_in_shadow_domain(s, xin, yin, shad_max):
    """Find if in shadow domain"""
    return float(find_if_in_shadow(s, xin, yin, shad_max) == "y")


# Shadow sweep domain
def shadow_sweep_domain(s):
    """Shadow sweep domain"""
    _clear_grid(s.InShadow_domain)
    for x in range(s.pbEnd):
        for y in range(s.ymax):
            s.InShadow_domain[x][y] = find_if_in_shadow_domain(s, x, y, s.ShadowYMax)


# Find average shoreface
def find_average_shoreface(s):
    """Find average shoreface"""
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


# ==========================================================================
# 4. WAVE TRANSFORMATION AND ALONGSHORE SEDIMENT TRANSPORT
# ==========================================================================

# Raise positive
def _raise_positive(base, exponent):
    if base > 0:
        return math.pow(base, exponent)
    raise ValueError("CEM2D Raise requires a positive base in this port")


# Wave transformation and sediment transport
def sed_trans(i, shore_angle, max_t, wave_angle, period, offshore_wave_height,
              time_step_value, angle_1, volume_across_border, k_break=0.4):
    """Wave transformation and sediment transport"""
    if not (math.isfinite(period) and period > 0 and
            math.isfinite(offshore_wave_height) and offshore_wave_height > 0 and
            math.isfinite(wave_angle) and math.isfinite(shore_angle)):
        raise ValueError("Finite angles and positive finite height/period required")

    depth = 3 * offshore_wave_height
    refract_step = 0.2
    rho = 1020.0

    angle_deep = wave_angle - shore_angle
    if max_t == "y":
        angle_deep = PI / 4.0
    if angle_deep > 0.995 * PI / 2.0 or angle_deep < -0.995 * PI / 2.0:
        return

    c_deep = G * period / (2.0 * PI)  # c_deep = speed of wave at sea side of the wave
    l_deep = c_deep * period  #  Wavelength of the wave at sea side. Distance = speed × time.
    while True:
        wave_length = l_deep * _raise_positive(math.tanh(_raise_positive(
            _raise_positive(2.0 * PI / period, 2) * depth / G, 0.75)), 2.0 / 3.0)  # Wavelength of that same wave at beach side at desired depth.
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


# Alongshore sediment flux
def determine_sed_transport(s):
    """Alongshore sediment flux"""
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
                          s.TimeStepValue, s.Angle_1, s.VolumeAcrossBorder,
                          k_break=0.5 if getattr(s, "reference_version", "archive") == "executable" else 0.4)
    direction[0] = direction[1]
    direction[s.TotalBeachCells - 1] = direction[s.TotalBeachCells - 2]


# Cell sediment inflow and outflow
def flow_in_cell(s):
    """Cell sediment inflow and outflow"""
    directions = {("r", "r"): "R", ("r", "l"): "C",
                  ("l", "r"): "D", ("l", "l"): "L"}
    d, f = s.DirectionAcrossBorder, s.FlowThroughCell
    total = 0.0
    for i in range(1, s.TotalBeachCells + 1):
        f[i] = directions.get((d[i - 1], d[i]), f[i])
        total += s.TElevationCS[s.X[i]][s.Y[i]]
    f[0] = directions.get((d[s.TotalBeachCells - 1], d[0]), "R")


# Effective depth
def _effective_depth(s, i):
    s.Depth = s.InitialDepth + ((s.Y[i] - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    s.Distance = _divide(s.Depth, s.ShorefaceSlope - s.ShelfSlope * math.cos(s.ShorelineAngle[i]))
    s.Yintercept = s.Y[i] + s.Distance * math.cos(s.ShorelineAngle[i]) / s.CellWidth
    s.DepthEffective = s.InitialDepth + ((s.Yintercept - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    if s.DepthEffective < s.DepthShoreface:
        s.DepthEffective = s.DepthShoreface


# Sediment flux correction
def fix_flow(s):
    """Sediment flux correction"""
    n = s.TotalBeachCells
    actual, volume = s.ActualVolumeAcross, s.VolumeAcrossBorder
    for i in range(n):
        actual[i] = volume[i]
    for kind, indices in (("D", range(1, n)), ("R", range(1, n)), ("L", range(n - 1, 0, -1))):
        for i in indices:
            _effective_depth(s, i)
            if s.FlowThroughCell[i] != kind:
                continue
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


# ==========================================================================
# 5. MORPHOLOGICAL UPDATE AND SEDIMENT BALANCE
# ==========================================================================

# Shoreline sediment redistribution
def adjust_shore(s, i):
    """Shoreline sediment redistribution"""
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


# Transport sediment sweep
def transport_sediment_sweep(s, draw=rand_zero_to_one):
    """Transport sediment sweep"""
    order = (range(s.TotalBeachCells) if draw()*2 > 1
             else range(s.TotalBeachCells-1, -1, -1))
    for i in order:
        adjust_shore(s, i)


# Sediment volume balance
def volume_recal(s):
    """Sediment volume balance"""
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


# Depth and elevation update
def depth_elevation(s):
    """Depth and elevation update"""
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


# Landslide cell
def _landslide_cell(s, x, y):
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


# Slope relaxation
def oops_im_landsliding(s):
    """Slope relaxation"""
    interval = 50 if getattr(s, "reference_version", "archive") == "executable" else 10
    if s.counter % interval == 0:
        for repeat in range(2):
            for x in range(2, s.pbEnd - 2):
                for y in range(2, s.ymax - 2):
                    _landslide_cell(s, x, y)
                depth_elevation(s)


# Shoreline slope relaxation
def shoreline_landslide(s):
    """Shoreline slope relaxation"""
    for i in range(1, s.TotalBeachCells - 1):
        _landslide_cell(s, s.X[i], s.Y[i])
    depth_elevation(s)


# Do source
def do_source(s):
    """Do source"""
    for j in range(s.NumSources):
        for i in range(s.MaxBeachLength):
            if s.X[i] == s.SourceX[j]:
                if s.ColumnSources == 1:
                    s.Volume[s.X[i]][s.Y[i]] += 0.001
                elif s.Y[i] == s.SourceY[j]:
                    s.Volume[s.X[i]][s.Y[i]] += 5 * s.CellWidth * s.CellWidth


# Do sink
def do_sink(s, draw=rand_zero_to_one):
    """Do sink"""
    if s.HaveSinks == 0 or draw() > s.Sinkiness:
        return
    for j in range(s.NumSinks):
        for i in range(s.MaxBeachLength):
            if s.X[i] == s.SinkX[j] and (s.ColumnSinks == 1 or s.Y[i] == s.SinkY[j]):
                s.Volume[s.X[i]][s.Y[i]] = 0.0


# ==========================================================================
# 6. NUMERICAL MODEL STRUCTURE
# ==========================================================================

# Morphology timestep
def advance_morphology(s, draw=rand_zero_to_one):
    """Morphology timestep"""
    # STEP 1: save current volumes and clear the change table.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            s.PreviousVolume[x][y] = s.Volume[x][y]
            s.VolumeChange[x][y] = 0.0
    # STEP 2: set the water level for this step.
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
    # STEP 3: prepare boundary and shoreline work data.
    periodic_boundary_copy(s)
    zero_vars(s)
    s.FellOffArray, s.FindStart = "y", 1
    s.FellOffRockArray, s.FindRockStart = "y", 0
    # STEP 4: locate the shoreline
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
    # STEP 5: call shadow_sweep(s) to store "y"/"n" for every shoreline point.
    shadow_sweep(s)
    determine_angles(s)
    # STEP 6: call determine_sed_transport(s)
    determine_sed_transport(s)
    flow_in_cell(s)
    fix_flow(s)
    # STEP 7: call find_average_shoreface(s)
    find_average_shoreface(s)
    transport_sediment_sweep(s, draw)
    # STEP 8: call volume_recal(s)
    volume_recal(s)
    oops_im_landsliding(s)
    return True


# Simulation timestep
def advance_wave_cycle(s, draw=rand_zero_to_one, report=None):
    """Simulation timestep"""
    from .engine import advance_wave_cycle as run_cycle
    return run_cycle(s, draw, report)
