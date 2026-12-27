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
G = struct.unpack("f", struct.pack("f", 9.81))[0]  # gravity = 9.81 m/s2 (stored as 9.8100004, as in the original CEM2D)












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
                        MaxBeachLength=xmax*ymax,



                        # Coast profile
                        CellWidth=cell_width,         # width of one square cell (m)
                        InitialDepth=initial_depth,   # sea floor depth at row InitBeach (m)
                        InitBeach=init_beach,         # row number where the depth is InitialDepth
                        DepthShoreface=10,            # minimum depth of the shoreface due to wave action (m)
                        ShelfSlope=0.1,               # slope of the continental shelf (m/m)
                        ShorefaceSlope=0.01,          # slope of the shoreface, the sea floor near the beach (m/m)
                        WDThreshold=0.005,            # a cell is land if it is this much above the water (m)





                        maxDomainDepth=0.0, WaterLevel=0.0,
                        MaxDist=50, ShadowYMax=ymax, ShadowStepDistance=0.2,
                        TotalBeachCells=0, TotalRockCells=0, counter=0,
                        FlowZeroCount=0, Resuldata_freq=3650, autorestart=0,
                        Restart_count=1, NextX=0, NextY=0, BehindX=0, BehindY=0,
                        NextRockX=0, NextRockY=0, BehindRockX=0, BehindRockY=0,
                        FellOffArray="\0", FellOffRockArray="\0",
                        NumSources=0, ColumnSources=0, NumSinks=0,
                        ColumnSinks=0, HaveSinks=0, Sinkiness=0.0,
                        Depth=0.0, Distance=0.0, Yintercept=0.0, DepthEffective=0.0,



                        # Time and waves
                        TimeStepValue=1,                           # length of one step (days)
                        WaveAngle=0.0,                             # wave direction now (radians, 0 = straight to the coast)
                        Period=12.0 if executable else 8.0,        # offshore wave period (s)
                        OffShoreWvHt=0.5 if executable else 1.7,   # offshore wave height (m)
                        WaveIn=0 if executable else 3,             # wave input: 0 random, 1 bins, 2 wave file, 3 manual
                        coastrotation=0.0,                         # angle added to every wave direction (degrees)
                        Duration=1.0,                              # steps run with the same wave
                        Asym=0.0,                                  # random waves: share with a positive angle (0 to 1)
                        Highness=0.0,                              # random waves: share below 45 degrees (0 to 1)
                        waveperiodchange=1.0,                      # manual wave period is multiplied by this
                        waveheightchange=1.0,                      # manual wave height is multiplied by this





                        WaveAngleIn=0.0, WavePeriodIn=0.0, WaveHeightIn=0.0,
                        Wavecount=0, realWave_Split=[], realWave_Content="",
                        readwavename="", wave_filename="",



                        # Manual wave (used when WaveIn = 3)
                        manual_angle=45.0 if executable else 0.0,  # wave direction (degrees)
                        manual_period=7.3 if executable else 8.0,  # wave period (s)
                        manual_height=0.9 if executable else 1.7,  # wave height (m)
                        HeightType="original",                     # wave height used: "original", "significant" or "rms"
                        SandDensity=2650.0,                        # density of sand grains (kg/m3)
                        WaterDensity=1025.0,                       # density of sea water (kg/m3)
                        Porosity=0.4,                              # share of empty space in the sand (0 to 1)
                        KSignificant=0.39, KRms=0.77,              # CERC coefficient K for Hs and for Hrms (calibration)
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


            # Shelf depth (straight sloping sea floor)
            s.Depth = s.InitialDepth + ((y - s.InitBeach) * s.CellWidth * s.ShelfSlope)
            # Depth        = sea floor depth at row y (m)
            # InitialDepth = depth at row InitBeach (m)
            # y            = row number
            # CellWidth    = width of one cell (m)
            # ShelfSlope   = slope of the shelf (m/m)




            # Where the shoreface slope meets the shelf slope
            s.Distance = _divide(s.Depth, s.ShorefaceSlope - s.ShelfSlope)   # Depth / (ShorefaceSlope - ShelfSlope), in m
            s.Yintercept = y + s.Distance / s.CellWidth                      # the same place as a row number




            # Floor depth used by the model, never less than DepthShoreface
            s.DepthShelf[x][y] = max(s.Depth, s.DepthShoreface)




    s.maxDomainDepth = s.DepthShelf[s.xDisplayEnd-1][s.ymax-1]
    for y in range(s.ymax-1, -1, -1):  # range(start, stop, step) , s.ymax= Last row number, This code basically takes each row by row from last to first
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            elevation = dem[x-s.xDisplayStart][y]


            # DEM above 0 = land height, DEM at or below 0 = water depth
            if elevation > 0:
                s.Elevation[x][y], s.WaterDepth0[x][y] = elevation, 0.0
            else:
                s.Elevation[x][y] = 0.0
                s.WaterDepth0[x][y] = min(elevation*-1, s.DepthShelf[x][y])  # not deeper than the model floor




    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            s.DomainDepthCS[x][y] = s.maxDomainDepth - s.DepthShelf[x][y]  # floor height = deepest floor depth - floor depth here
    s.wavesavename = (f"OUTPUT_FILES/Run_{s.Restart_count}/wavedata.out"
                      if s.autorestart == 1 else "OUTPUT_FILES/wavedata.out")
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):


            # Starting sand thickness, height and volume of each cell
            s.DepthShelfMaterial[x][y] = s.DepthShelf[x][y] - s.WaterDepth0[x][y]   # sand below sea level = floor depth − water depth
            s.TElevationCS[x][y] = s.DepthShelfMaterial[x][y] + s.Elevation[x][y]   # sand thickness = sand below sea level + land height
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]  # height of top surface = sand thickness + floor height
            s.Volume[x][y] = s.TElevationCS[x][y] * s.CellWidth * s.CellWidth  # volume = thickness × length × width




            # Land (1) or water (0)
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)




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


        # Tide (straight-line rise and fall)
        rate = 4380
        inc = s.HighWaterHeight / rate
        # inc             = water level change in one step (m)
        # HighWaterHeight = tidal range, height of high tide above low tide (m)
        # rate            = steps from low tide to high tide, 4380 is the original CEM2D value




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


            # Sea-level rise, same amount every step
            increment = s.SLR / s.SLRrate
            # increment = rise in one step (m)
            # SLR       = total rise (m)
            # SLRrate   = slr_years * 365 = number of steps for that rise




            s.SLRArray = [0.0]*(s.SLRrate+1)
            for x in range(s.SLRrate+1):
                s.SLRArray[x] = value
                value += increment
        else:


            # Sea-level rise as a jump of SLR metres after every SLRrate steps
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



    # Wave input 0: random waves
    if s.WaveIn == 0:
        angle = draw() * PI / 4.0      # random angle, 0 to 45 degrees (PI/4 = 45 degrees)
        if draw() >= s.Highness:
            angle += PI / 4.0          # high-angle wave, 45 to 90 degrees
        if draw() >= s.Asym:
            angle = -1.0 * angle       # wave from the other side





    # Wave input 1: wave direction bins
    if s.WaveIn == 1:
        rand_bin, rand_angle = draw(), draw()
        i = 1
        while i < len(s.WaveProb) and not rand_bin < s.WaveProb[i]:
            i += 1
        if i >= len(s.WaveProb):
            raise ValueError("WaveIn=1 has no matching cumulative probability bin; "
                             "the original C# ReadWaveIn() is unimplemented, "
                             "so initialize WaveProb and WaveMax explicitly")
        angle = -(rand_angle * (s.WaveMax[i] - s.WaveMax[i-1]) + s.WaveMax[i-1]) * PI / 180
        # WaveMax    = upper angle of each bin (degrees)
        # rand_angle = random number that picks a place inside the bin
        # PI / 180   = changes degrees to radians





    # Wave input 2: wave file (angle, period, height)
    if s.WaveIn == 2:
        real_wave_in(s)
        angle = s.WaveAngleIn + s.coastrotation   # file angle + coast rotation (degrees)
        s.Period, s.OffShoreWvHt = s.WavePeriodIn, s.WaveHeightIn
        angle /= 180 / PI                         # degrees to radians





    # Wave input 3: manual wave
    if s.WaveIn == 3:
        s.WaveAngleIn, s.WavePeriodIn, s.WaveHeightIn = (
            s.manual_angle, s.manual_period, s.manual_height)
        angle = s.WaveAngleIn + s.coastrotation             # typed angle + coast rotation (degrees)
        if angle >= 180.0:
            angle -= 360.0
        s.Period = s.WavePeriodIn * s.waveperiodchange       # typed period * change factor (s)
        s.OffShoreWvHt = s.WaveHeightIn * s.waveheightchange  # typed height * change factor (m)
        if angle > 90 or angle < -90:
            angle, s.OffShoreWvHt = 0.0, 1e-10               # wave going away from the coast, so almost no wave
        angle /= 180 / PI                                    # degrees to radians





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


    # Shoreline angle between point i and the next point i + 1
    # a[i]  = shoreline angle (radians, 0 = straight coast)
    # x, y  = column and row of the shoreline point
    # wet   = 1 for land, 0 for water
    # atan  = turns a slope into an angle
    for i in range(1, n - 1):
        wet_here = wet[x[i]][y[i]]
        wet_next = wet[x[i + 1]][y[i + 1]]


        if x[i] > x[i + 1]:       # next point is to the left
            a[i] = PI - math.atan((y[i + 1] - wet_next) - (y[i] - wet_here))
            if a[i] > PI:
                a[i] -= 2.0 * PI
        elif x[i] < x[i + 1]:     # next point is to the right
            a[i] = math.atan((y[i + 1] + wet_next) - (y[i] + wet_here))
        elif y[i] > y[i + 1]:     # same column, next point is toward the land
            a[i] = -PI / 2.0 + math.atan((x[i + 1] + wet_next) - (x[i] + wet_here))
        elif y[i] < y[i + 1]:     # same column, next point is toward the sea
            a[i] = PI / 2.0 + math.atan((x[i + 1] + wet_next) - (x[i] + wet_here))





    # Average angle at point k = mean of the angles before and after it
    for k in range(1, n):
        around[k] = (a[k - 1] + a[k]) / 2
        if x[k - 1] - x[k + 1] == 2 and _cs_copysign(a[k - 1], a[k]) != a[k - 1]:
            around[k] += PI
            if around[k] > PI:
                around[k] -= 2.0 * PI





    # Upwind "u" or downwind "d"
    for j in range(1, n):
        up[j] = "u" if abs(s.WaveAngle - around[j]) >= 42.0 / (180 / PI) else "d"
    # WaveAngle - around = angle between the wave and the coast (radians)
    # 42.0               = angle (degrees) taken as giving the most sand transport
    # 180 / PI           = changes degrees to radians





    for arr in (a, around, up):
        arr[0] = arr[1]
        arr[n - 1] = arr[n - 2]









# Find if in shadow
def find_if_in_shadow(s, xin, yin, shad_max):
    """Find if in shadow"""
    xcheck, ycheck, iteration = xin, yin, 1
    wrap = getattr(s, "HeightType", "original") != "original"   # the coast repeats, so follow the wave past the map edge (original CEM2D stops there)
    while ycheck < shad_max and (wrap or -1 < xcheck < s.pbEnd):
        ydistance = iteration * s.ShadowStepDistance * math.cos(s.WaveAngle)
        ycheck = yin + round(ydistance)
        xdistance = -iteration * s.ShadowStepDistance * math.sin(s.WaveAngle)
        xcheck = xin + round(xdistance)
        if not 0 <= ycheck < s.ymax - 1 or (not wrap and not 0 <= xcheck < s.pbEnd - 1):
            return "n"
        if wrap and abs(xcheck - xin) >= s.xmax:   # one full length of the coast checked
            return "n"
        if (s.AboveWater[xcheck % s.pbEnd][ycheck] == 1 and
                ycheck + 1 > yin + s.AboveWater[xin][yin] +
                abs(_divide(xcheck - xin, math.tan(s.WaveAngle))) and
                (wrap or -1 < xcheck < s.pbEnd - 1)):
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
              time_step_value, angle_1, volume_across_border, k_break=0.4,
              height_type="original", sand_density=2650.0,
              water_density=1025.0, porosity=0.4, k_significant=0.39, k_rms=0.77):
    """Wave transformation and sediment transport"""
    if not (math.isfinite(period) and period > 0 and
            math.isfinite(offshore_wave_height) and offshore_wave_height > 0 and
            math.isfinite(wave_angle) and math.isfinite(shore_angle)):
        raise ValueError("Finite angles and positive finite height/period required")

    H0 = offshore_wave_height   # wave height in deep water (m)
    T = period                  # wave period (s)
    Q = volume_across_border    # sand moved across each border (m3)

    h = 3 * H0           # starting water depth (m), 3 times the wave height
    refract_step = 0.2   # depth is reduced by this much each time (m)
    rho = 1020.0         # density of sea water (kg/m3), original CEM2D value





    # Angle between the wave and the coast in deep water
    angle0 = wave_angle - shore_angle
    if max_t == "y":
        angle0 = PI / 4.0   # 45 degrees, used where sand transport is the largest
    if angle0 > 0.995 * PI / 2.0 or angle0 < -0.995 * PI / 2.0:
        return              # wave travels almost parallel to the coast, or away from it





    # Deep-water wave speed and wavelength (linear wave theory)
    C0 = G * T / (2.0 * PI)  # C0 = speed of wave at sea side of the wave (m/s)
    L0 = C0 * T  # L0 = Wavelength of the wave at sea side (m). Distance = speed × time.





    # Move the wave toward the coast, one small depth step at a time, until it breaks
    while True:


        # Wavelength at depth h (Fenton and McKee approximation)
        L = L0 * math.tanh(((2.0 * PI / T) ** 2 * h / G) ** 0.75) ** (2.0 / 3.0)
        # L  = Wavelength of that same wave at beach side at desired depth (m)
        # L0 = wavelength in deep water (m)
        # T  = wave period (s)
        # h  = water depth being checked (m)
        # G  = gravity (m/s2)




        # Wave speed at depth h
        C = L / T   # speed = wavelength / period (m/s)




        # Wave energy speed factor (linear wave theory)
        kh = 2 * PI * h / L
        n = 0.5 * (1 + 2.0 * kh / math.sinh(2.0 * kh))
        # n  = speed of wave energy / speed of wave (0.5 in deep water, 1 in very shallow water)
        # kh = water depth compared with wavelength (no unit)




        # Wave turning, refraction (Snell's law)
        angle = math.asin(C / C0 * math.sin(angle0))
        angle_1[i] = angle
        # angle  = angle between the wave and the coast at depth h (radians)
        # angle0 = the same angle in deep water (radians)
        # C, C0  = wave speed at depth h and in deep water (m/s)




        # Wave height at depth h, shoaling and refraction (conservation of wave energy flux)
        H = H0 * (C0 * math.cos(angle0) / (C * 2.0 * n * math.cos(angle))) ** 0.5
        # H     = wave height at depth h (m)
        # H0    = wave height in deep water (m)
        # ** 0.5 = square root




        # Wave breaking (depth-limited breaking)
        if H > h * k_break or h <= refract_step:
            break
        # k_break = wave breaks when its height is more than this part of the depth (0.5 or 0.4)




        h -= refract_step




    # CERC formula (alongshore sand transport)
    if height_type == "original":
        Q[i] = abs(1.1 * rho * (G ** 1.5) * (H ** 2.5) * math.cos(angle) * math.sin(angle) * time_step_value)
    # Q     = sand moved along the coast across border i in one step (m3)
    # 1.1   = fixed number from the original CEM2D code, its reason is not given in the code or the paper
    # rho   = 1020 = density of sea water (kg/m3)
    # G     = 9.81 = gravity (m/s2)
    # H     = wave height where the wave breaks (m)
    # angle = angle between the breaking wave and the coast (radians)
    # time_step_value = number of days in one step
    # 1.1 * rho * G ** 1.5 = 34,474 = K, the calibration coefficient in the CEM2D paper (Leach et al. 2021, Eq. 1)

    # CERC formula with the wave energy flux P (Shore Protection Manual 1984, Vol. 1)
    else:
        if height_type == "significant":
            P = 0.0884 * water_density * G ** 1.5 * H ** 2.5 * math.sin(2 * angle)   # Eq. 4-44, p. 4-94
            K = k_significant                                                        # standard value 0.39, p. 4-96
        elif height_type == "rms":
            E = water_density * G * H ** 2 / 8                                       # wave energy (J/m2), p. 4-92
            P = 2 * (n * C) * (E / 4 * math.sin(2 * angle))                          # Eq. 4-40, p. 4-94
            K = k_rms                                                                # standard value 0.77, p. 4-96
        else:
            raise ValueError("Wave height type must be 'original', 'significant' or 'rms'")
        Q[i] = abs(K * P / ((sand_density - water_density) * G * (1 - porosity)) * 86400 * time_step_value)   # Eq. 4-49, p. 4-96
    # P            = wave energy flux along the coast (W per m of coast)
    # K            = CERC coefficient, one value for each height type (no unit)
    # n * C        = speed of wave energy where the wave breaks (m/s)
    # 1 - porosity = share of solid sand, a' in the manual
    # 86400        = seconds in one day

    if i == 1:
        Q[0] = Q[1]


# Alongshore sediment flux
def determine_sed_transport(s):
    """Alongshore sediment flux"""
    a, up, shadow = s.ShorelineAngle, s.UpWind, s.InShadow
    direction = s.DirectionAcrossBorder
    used = 0.0


    # Wave breaking number: wave breaks when height > k_break * depth
    k_break = 0.5 if getattr(s, "reference_version", "archive") == "executable" else 0.4
    # 0.5 = original CEM2D program (CEM2D.exe)
    # 0.4 = original CEM2D 2019 source code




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
                          k_break=k_break,
                          height_type=getattr(s, "HeightType", "original"), sand_density=getattr(s, "SandDensity", 2650.0),
                          water_density=getattr(s, "WaterDensity", 1025.0), porosity=getattr(s, "Porosity", 0.4),
                          k_significant=getattr(s, "KSignificant", 0.39), k_rms=getattr(s, "KRms", 0.77))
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


    # Depth of closure (where the shoreface slope meets the shelf slope)
    s.Depth = s.InitialDepth + ((s.Y[i] - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    s.Distance = _divide(s.Depth, s.ShorefaceSlope - s.ShelfSlope * math.cos(s.ShorelineAngle[i]))
    s.Yintercept = s.Y[i] + s.Distance * math.cos(s.ShorelineAngle[i]) / s.CellWidth
    s.DepthEffective = s.InitialDepth + ((s.Yintercept - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    # Depth          = shelf depth at shoreline point i (m)
    # Distance       = distance to where the two slopes meet (m), _divide(a, b) = a / b
    # Yintercept     = row number where the two slopes meet
    # DepthEffective = shelf depth at that row (m)
    # ShorelineAngle = angle of the coast at point i (radians)




    # Smallest allowed depth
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


            # Most sand that one cell can give in one step
            amount = s.CellWidth * s.CellWidth * s.DepthEffective
            # amount         = sand volume (m3) = length * width * depth
            # DepthEffective = depth of closure (m)




            # D: sand leaves the cell on both sides
            if kind == "D":
                total = volume[i - 1] + volume[i]
                if total <= amount:
                    actual[i], actual[i - 1] = volume[i], volume[i - 1]
                if total > amount:   # not enough sand, so share it in proportion
                    actual[i] = volume[i] / total * amount
                    actual[i - 1] = volume[i - 1] / total * amount




            # R: sand moves right, out <= in + amount
            elif kind == "R":
                if actual[i - 1] + amount >= volume[i]:
                    actual[i] = volume[i]
                if actual[i - 1] + amount < volume[i]:
                    actual[i] = actual[i - 1] + amount




            # L: sand moves left, out <= in + amount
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



    # Sediment continuity (sand in - sand out)
    delta_area = (vi[i] - vo[i]) / (s.CellWidth * s.CellWidth)
    s.VolumeChange[s.X[i]][s.Y[i]] += delta_area
    # delta_area = change in sand height of the cell (m)
    # vi, vo     = sand coming in and going out (m3)
    # CellWidth  = width of one cell (m)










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


            # New sand volume and height of each cell
            s.VolumeChange[x][y] *= area                   # volume change (m3) = height change * cell area
            s.Volume[x][y] += s.VolumeChange[x][y]         # new volume = old volume + change
            s.TElevationCS[x][y] = s.Volume[x][y] / area   # sand thickness (m) = volume / cell area
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]  # height of top surface = sand thickness + floor height




            # Land (1) or water (0)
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


    # Critical slope rule (Leach et al. 2021, Eq. 3)
    critical_height = 1.01   # sand slides when the height difference between two cells is more than this (m)
    for n in range(3):       # checks the first 3 of the 4 neighbours, as in the original CEM2D
        nx, ny = neighbors[n]
        height[n] = max(0.0, s.TElevationDomain[x][y] - s.TElevationDomain[nx][ny])
        stable[n] = max(0.0, (height[n] - critical_height) / 2)
    # height = how much higher this cell is than its neighbour (m)
    # stable = half of the extra height above the critical height (m)




    # Sand that slides to each neighbour
    total = sum(stable[:3])
    available = max(height) / 2   # half of the largest height difference (m)
    change = [0.0] * 4
    count = 0.0
    for n in range(3):
        percent = _divide(stable[n], total) * 100   # share of this neighbour (%)
        if math.isnan(percent) or height[n] == 0:
            percent = 0.0
        change[n] = min((percent / 100 * available) / 2, stable[n])   # sand height given to this neighbour (m)
        count += change[n]




    # This cell loses what its neighbours gain
    s.SedimentChange[x][y] -= count
    for n, (nx, ny) in enumerate(neighbors):
        s.SedimentChange[nx][ny] += change[n]










# Slope relaxation
def oops_im_landsliding(s):
    """Slope relaxation"""


    # How often sliding is checked (steps)
    interval = 50 if getattr(s, "reference_version", "archive") == "executable" else 10
    # 50 = original CEM2D program (CEM2D.exe)
    # 10 = original CEM2D 2019 source code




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
    s.FellOffArray, s.FindStart, s.TurnBack = "y", 1, False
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
            if s.TurnBack or s.DoTides == 1:
                return False
            s.TurnBack, s.FindStart = True, 1   # original CEM2D stops here; search again, turning back at the tip of a one-cell-wide spit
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
