# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
# License: ../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt
"""CEM2D scientific foundation — primary research and modification file.

Study the six groups in order. All active physics and the numerical sequence
are here; storage, grid tracing, file input and run management are delegated.
This is the original reference physics, not yet Bangladesh-specific.
Arrays use [x][y]; the computational domain includes periodic padding.
"""

# Python's built-in math library supplies trig functions, square roots and powers.
# struct converts numbers to specific binary formats; used here only to match gravity.
import math
import struct

# Supporting functions remain available here for existing callers and tests.
# A dot before a module name means another Python file in this same package.
# These imported helpers do the detailed cell searches and storage work for us.
from .grid import (
    _grid_at, _clear_grid, zero_vars, find_beach_cells,
    find_tide_beach_cells, find_rock_cells, find_next_cell,
    find_next_tide_cell, find_next_rock_cell,
)
# allocate_arrays creates lists for grid values; real_wave_in reads wave records.
from .state import allocate_arrays
from .io import real_wave_in

# Preserve CEM2D's original numerical constants.
# PI is the original approximation of pi; angles in calculations use radians.
PI = 3.141592654
# pack('f', ...) stores a 32-bit float; unpack reads it back. [0] takes the value.
# This preserves the original gravity value rather than rounding it differently.
G = struct.unpack("f", struct.pack("f", 9.81))[0]


# Paper references: Leach et al. (2021), GMD 14, 5507-5523.
# DOI: 10.5194/gmd-14-5507-2021. Section numbers below refer to this paper.
# Study key: s is the whole model state; s.Name accesses one stored variable.
# s.Grid[x][y] means a cell at column x and row y; indices start at zero.
# i usually indexes the ordered shoreline cells, not a full grid column.
# Lists are changed in place: a function can update s without returning it.
# Eq. (4), Section 4.4, is Morris sensitivity analysis, not a timestep law.
# It is not implemented here; evaluate sensitivity separately from the model.
# ==========================================================================
# 1. DOMAIN, PARAMETERS AND INITIAL CONDITIONS
# Physical defaults, shelf/shoreface geometry and periodic lateral boundaries.
# ==========================================================================

def create_state(xmax, ymax, cell_width=100, initial_depth=10, init_beach=25):
    """Allocate the original grid and shoreline arrays without Windows Forms."""
    # SimpleNamespace is a built-in container for named values (e.g. s.CellWidth).
    from types import SimpleNamespace
    # Reject domains too small for the original neighbour searches.
    if xmax < 6 or ymax < 5:
        raise ValueError("Grid is too small for CEM2D boundary/search routines")
    # Paper Sections 3 and 4.1, Figs. 4 and 7: square cells and the initial profile.
    # The real domain is xmax by ymax; pbEnd includes copied periodic columns.
    # // is integer floor division. Display bounds locate the real domain in padding.
    s = SimpleNamespace(xmax=xmax, ymax=ymax, pbEnd=2*xmax,
                        xDisplayStart=xmax//2, xDisplayEnd=(3*xmax)//2,
                        # MaxBeachLength is shoreline storage capacity; CellWidth is W in metres.
                        MaxBeachLength=xmax*ymax, CellWidth=cell_width,
                        # InitialDepth is the reference shelf depth (m); InitBeach is a reference y index.
                        InitialDepth=initial_depth, InitBeach=init_beach,
                        # ShelfSlope and ShorefaceSlope are rise/run (dimensionless), not degrees.
                        # DepthShoreface is the minimum depth used in the original geometry (m).
                        DepthShoreface=10, ShelfSlope=0.1, ShorefaceSlope=0.01,
                        # WDThreshold is a 0.005 m wet/dry cutoff; maxDomainDepth is a datum offset.
                        WDThreshold=0.005, maxDomainDepth=0.0, WaterLevel=0.0,
                        # MaxDist limits shoreface cell count; shadow step is in grid-cell units.
                        MaxDist=50, ShadowYMax=ymax, ShadowStepDistance=0.2,
                        # Counters and flags used by the software; zero means no cells counted yet.
                        TotalBeachCells=0, TotalRockCells=0, counter=0,
                        FlowZeroCount=0, Resuldata_freq=3650, autorestart=0,
                        Restart_count=1, NextX=0, NextY=0, BehindX=0, BehindY=0,
                        NextRockX=0, NextRockY=0, BehindRockX=0, BehindRockY=0,
                        FellOffArray="\0", FellOffRockArray="\0",
                        # Optional sediment source/sink settings (disabled in the baseline timestep).
                        NumSources=0, ColumnSources=0, NumSinks=0,
                        ColumnSinks=0, HaveSinks=0, Sinkiness=0.0,
                        # Temporary geometry results: depth and distance in metres, intercept in cells.
                        Depth=0.0, Distance=0.0, Yintercept=0.0, DepthEffective=0.0,
                        # Paper Sections 4.1-4.2: daily timestep, wave period (s), offshore height (m).
                        TimeStepValue=1, WaveAngle=0.0, Period=8.0, OffShoreWvHt=1.7,
                        # WaveIn: 0=stochastic A/U, 1=angle bins, 2=file, 3=manual.
                        # Asym=A; Highness is the low-angle threshold (approximately 1-U).
                        WaveIn=3, coastrotation=0.0, Duration=1.0, Asym=0.0,
                        Highness=0.0, waveperiodchange=1.0, waveheightchange=1.0,
                        # Input and manual wave angles are in degrees; WaveAngle is in radians.
                        WaveAngleIn=0.0, WavePeriodIn=0.0, WaveHeightIn=0.0,
                        Wavecount=0, realWave_Split=[], realWave_Content="",
                        readwavename="", wave_filename="",
                        manual_angle=0.0, manual_period=8.0, manual_height=1.7,
                        # DoTides/DoSLR: 1 enables the process; lists store water levels by step.
                        # Index -1 here means the first update advances the index to zero.
                        DoTides=0, DoSLR=0, WLCount=-1, WLArray=[],
                        SLRCount=-1, SLRArray=[], SLR=0.0, SLRrate=0,
                        # FindCellError is the retry spacing (cells), not an accuracy tolerance.
                        HighWaterHeight=0.0, FindStart=0, FindRockStart=0,
                        FindCellError=5, StopAfter=0.0, seed=1,
                        # Software timing, output filenames and diagnostic totals; no new physics.
                        cycle=0.0, time_factor=1.0, save_time=0.0,
                        saveinterval=1000.0, hit=0, TotalSediment=0.0,
                        wavesavename="", StartFromFile="y", Wavedata="y", SaveDEM=1,
                        SaveFrequency=3650, StartSavingAt=0, SaveImage=1,
                        Vol_Wet=0.0, Cells_Wet=0.0, Vol_Dry=0.0, Cells_Dry=0.0,
                        Start_Vol_Wet=0.0, Start_Cells_Wet=0.0,
                        Start_Vol_Dry=0.0, Start_Cells_Dry=0.0,
                        # Inactive rock-weathering and overwash settings. See optional.py if needed.
                        NoWeathering=0.0, CliffHeight=0.0, MaxFillCell=1,
                        CurrentPercentFine=0.0, BigDistanceToBeach=1000.0*cell_width,
                        TimeToSweepFullBeach=50, LookDist=10, OWType=0,
                        CritBWidth=350.0, OWMinDepth=0.01, OWflag=0,
                        MaxOver=0.01, OverwashLimit=60.0,
                        SlowWeatherCoeff=0.0, FastWeatherCoeff=0.0,
                        PercentFineFast=0.0, PercentFineSlow=0.0, ErosionRatePerYear=0.0)
    # Create the grid and shoreline lists in state.py; return the completed state.
    allocate_arrays(s, ymax)
    return s


def load_dem(s, dem):
    """Numerical part of load_DEM(), original lines 3413–3641.

    dem[x][y] contains the signed input elevations, without periodic padding.
    The original fixed filename is replaced by an explicit input argument.
    File writing and GUI updates are kept outside this calculation.
    """
    # DEM = digital elevation model. len counts entries; any tests if one is true.
    if len(dem) != s.xmax or any(len(col) != s.ymax for col in dem):
        raise ValueError("DEM dimensions must match the model domain")
    # range(start, stop, step) excludes stop; -1 visits rows from high to low.
    # Loop over real domain columns, excluding the periodic copies.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # Shelf depth = reference depth + cross-shore distance * shelf slope.
            # The distance uses (y - InitBeach) grid cells, converted to metres.
            s.Depth = s.InitialDepth + ((y-s.InitBeach)*s.CellWidth*s.ShelfSlope)
            # Estimate where the straight shoreface and shelf slopes intersect.
            s.Distance = _divide(s.Depth, s.ShorefaceSlope-s.ShelfSlope)
            s.Yintercept = y + s.Distance/s.CellWidth
            # max(a,b) takes the larger value: shelf depth cannot be below the minimum.
            s.DepthShelf[x][y] = max(s.Depth, s.DepthShoreface)
    # Reference elevation offset is taken from the far corner of the shelf.
    s.maxDomainDepth = s.DepthShelf[s.xDisplayEnd-1][s.ymax-1]
    # Separate signed DEM heights into land elevation and positive water depth.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # Subtract the padding offset to find the matching input DEM column.
            elevation = dem[x-s.xDisplayStart][y]
            if elevation > 0:
                s.Elevation[x][y], s.WaterDepth0[x][y] = elevation, 0.0
            else:
                # Limit the initial water depth to the available shelf depth.
                s.Elevation[x][y] = 0.0
                s.WaterDepth0[x][y] = min(elevation*-1, s.DepthShelf[x][y])
    # Convert local shelf depth to a common internal vertical reference (datum).
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            s.DomainDepthCS[x][y] = s.maxDomainDepth-s.DepthShelf[x][y]
    # Choose the wave-output filename; this is software, not a physical law.
    s.wavesavename = (f"OUTPUT_FILES/Run_{s.Restart_count}/wavedata.out"
                      if s.autorestart == 1 else "OUTPUT_FILES/wavedata.out")
    # Paper Section 3, Fig. 4b: sediment thickness, surface elevation and volume.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # Thickness below reference sea level = shelf depth minus water depth.
            s.DepthShelfMaterial[x][y] = s.DepthShelf[x][y]-s.WaterDepth0[x][y]
            # Add land height to get total sediment thickness above the shelf.
            s.TElevationCS[x][y] = s.DepthShelfMaterial[x][y]+s.Elevation[x][y]
            # Surface elevation on the internal datum = thickness + shelf-base elevation.
            s.TElevationDomain[x][y] = s.TElevationCS[x][y]+s.DomainDepthCS[x][y]
            # Volume (m^3) = sediment thickness (m) * square cell area (m^2).
            s.Volume[x][y] = s.TElevationCS[x][y]*s.CellWidth*s.CellWidth
            # int(True)=1 (dry/land); int(False)=0 (wet/water). Compare on same datum.
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel+s.maxDomainDepth+s.WDThreshold)
    # Fill lateral padding; then sum sediment volume over the padded grid.
    periodic_boundary_copy(s)
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            s.TotalSediment += s.Volume[x][y]


def periodic_boundary_copy(s):
    """Original PeriodicBoundaryCopy, lines 4318–4420."""
    # Paper Section 4.1: periodic lateral boundaries (opposite sides connect).
    # The tuple lists every grid that must be copied to keep boundary data consistent.
    names = ("AllRock", "TypeOfRock", "PercentFullSand", "PercentFullRock",
             "AboveTideOLD", "AboveWater", "ShorelineCell", "Linear_Shoreline",
             "Age", "Elevation", "Volume", "PreviousVolume", "VolumeChange",
             "DepthShelf", "DepthShelfMaterial", "WaterDepth0", "DomainDepthCS",
             "TElevationCS", "TElevationDomain")
    # getattr(s, name) retrieves a named field; this list holds references to grids.
    grids = [getattr(s, name) for name in names]
    # Copy each opposite-side strip to its padding using +/- xmax columns.
    for start, stop, offset in ((s.xmax, s.xDisplayEnd, -s.xmax),
                                (s.xDisplayStart, s.xmax, s.xmax)):
        for x in range(start, stop):
            for y in range(s.ymax):
                for grid in grids:
                    grid[x + offset][y] = grid[x][y]


# ==========================================================================
# 2. EXTERNAL FORCING
# Prescribed tide/SLR schedules and offshore wave climate selection.
# ==========================================================================

def configure_water_levels(s, low_tide=0.0, high_water_height=0.0,
                           slr=0.0, slr_years=1, step_slr=False):
    """Water-level arrays from initialise(), with the original 4380-step tide."""
    # Paper Sections 3 and 4.3: prescribed water-level change, not a flow solver.
    # Tide here is a triangular ramp (up then down), not a harmonic tide equation.
    if s.DoTides == 1:
        s.WaterLevel, s.HighWaterHeight = low_tide, high_water_height
        # 4380 is the original number of steps per rising half-cycle.
        rate = 4380
        inc = s.HighWaterHeight / rate
        # [0.0]*N makes a list of N zeros; include both endpoints of the cycle.
        s.WLArray = [0.0]*(2*rate+1)
        value = s.WaterLevel
        # Fill the rising part of the tide series, one increment per step.
        for x in range(rate+1):
            s.WLArray[x] = value
            value += inc
        # Reverse at the peak and fill the falling part; finish at the starting level.
        value -= inc
        for x in range(rate+1, len(s.WLArray)):
            value -= inc
            s.WLArray[x] = value
            if x == len(s.WLArray)-1:
                s.WLArray[x] = s.WaterLevel
    if s.DoSLR == 1:
        # SLR = sea-level rise. Convert the chosen interval in years to days (365/year).
        s.SLR, s.SLRrate = slr, slr_years*365
        if s.SLRrate <= 0:
            raise ValueError("SLR rate must be positive")
        value = 0.0
        # Continuous mode: distribute the prescribed rise evenly over the interval.
        if not step_slr:
            increment = s.SLR / s.SLRrate
            s.SLRArray = [0.0]*(s.SLRrate+1)
            for x in range(s.SLRrate+1):
                s.SLRArray[x] = value
                value += increment
        # Step mode: increase by the prescribed amount at each interval boundary.
        else:
            s.SLRArray = [0.0]*(int(s.StopAfter)+1)
            for x in range(len(s.SLRArray)):
                # % is remainder; zero means x is an exact multiple of SLRrate.
                if x % s.SLRrate == 0 and x > 0:
                    value += s.SLR
                s.SLRArray[x] = value


def rand_zero_to_one():
    """Same discrete distribution as CEM2D; Python RNG sequence is different."""
    # random is built in; randrange excludes 1001. Result is 0.001 to 1.000.
    import random
    return random.randrange(1, 1001)/1000.0


def find_wave_angle(s, draw=rand_zero_to_one):
    """Original FindWaveAngle(), lines 4891–5000."""
    # draw is a function supplied as an argument; draw() obtains one random value.
    # Paper Section 4.2, Fig. 8: choose offshore wave forcing (not a transport law).
    angle = 0.0
    # Mode 0: sample an angle in the four-bin A/U wave-climate distribution.
    if s.WaveIn == 0:
        # Choose an angle between 0 and 45 degrees (stored in radians).
        angle = draw()*PI/4.0
        # Shift to the high-angle bin (45-90 degrees) with probability near 1-Highness.
        if draw() >= s.Highness:
            angle += PI/4.0
        # Choose the opposite wave direction when the draw exceeds the A threshold.
        if draw() >= s.Asym:
            angle = -1.0*angle
    # Mode 1: choose a bin using cumulative probabilities, then an angle inside it.
    if s.WaveIn == 1:
        rand_bin, rand_angle = draw(), draw()
        i = 1
        # Walk along the cumulative probability list until the selected bin is found.
        while not rand_bin < s.WaveProb[i]:
            i += 1
        # Interpolate between bin edges and convert degrees to radians; preserve sign.
        angle = -(rand_angle*(s.WaveMax[i]-s.WaveMax[i-1])+s.WaveMax[i-1])*PI/180
    # Mode 2: read angle, period and height from a wave time series (io.py).
    if s.WaveIn == 2:
        real_wave_in(s)
        # Rotate the input angle to the model coastline's coordinate system.
        angle = s.WaveAngleIn+s.coastrotation
        s.Period, s.OffShoreWvHt = s.WavePeriodIn, s.WaveHeightIn
        # Divide by 180/pi to convert degrees to radians.
        angle /= 180/PI
    # Mode 3: use manual wave settings; allow the original scaling factors.
    if s.WaveIn == 3:
        s.WaveAngleIn, s.WavePeriodIn, s.WaveHeightIn = (
            s.manual_angle, s.manual_period, s.manual_height)
        angle = s.WaveAngleIn+s.coastrotation
        # Wrap angles at +180 degrees by subtracting one full rotation.
        if angle >= 180.0:
            angle -= 360.0
        s.Period = s.WavePeriodIn*s.waveperiodchange
        s.OffShoreWvHt = s.WaveHeightIn*s.waveheightchange
        # Waves outside +/-90 degrees are replaced by near-zero-height normal waves.
        if angle > 90 or angle < -90:
            angle, s.OffShoreWvHt = 0.0, 1e-10
        angle /= 180/PI
    # Return the selected offshore angle in radians.
    return angle


# ==========================================================================
# 3. COASTLINE GEOMETRY AND WAVE EXPOSURE
# Wet/dry classification, local orientation, shadowing and shoreface extent.
# ==========================================================================

# Numerical compatibility helpers (no physical parameter to calibrate).
def _divide(a, b):
    """IEEE double division as used in C#, including zero denominators."""
    # Python raises an error for division by zero; preserve the reference behavior.
    if b != 0:
        return a / b
    # NaN means not a number (0/0); inf is infinity. copysign copies a sign.
    if a == 0:
        return math.nan
    return math.copysign(math.inf, a) * math.copysign(1.0, b)


def _cs_copysign(x, y):
    # Original copysign compares Math.Sign, including the zero-sign case.
    # Conditional expression: return -x if signs differ, otherwise x.
    # True and False act like 1 and 0 in the sign calculation.
    return -x if ((x > 0) - (x < 0)) != ((y > 0) - (y < 0)) else x


def find_tide_beach(s):
    """Original FindTideBeach, lines 5118–5138."""
    # Paper Section 3, Fig. 5: classify land/water from current surface elevation.
    # Water level and surface elevation must use the same internal datum.
    for y in range(s.ymax):
        for x in range(s.pbEnd):
            # Store 1 if elevation reaches the threshold, otherwise 0.
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)


def determine_angles(s):
    """Original DetermineAngles, lines 13040–13130."""
    # Paper Section 3, p. 5510: local shoreline orientation from nearby cells.
    # These short names refer to existing lists, not copies of them.
    x, y, wet = s.X, s.Y, s.AboveWater
    a, around, up = s.ShorelineAngle, s.SurroundingAngle, s.UpWind
    n = s.TotalBeachCells
    # Find the angle of each segment using the direction to the next shoreline cell.
    # Wet/dry flags shift the segment geometry; atan is inverse tangent in radians.
    for i in range(1, n - 1):
        # Next cell lies to the left; use pi to select the correct angle quadrant.
        if x[i] > x[i + 1]:
            a[i] = PI - math.atan((y[i + 1] - wet[x[i + 1]][y[i + 1]]) -
                                  (y[i] - wet[x[i]][y[i]]))
            # Wrap angles above pi into the negative-angle range.
            if a[i] > PI:
                a[i] -= 2.0 * PI
        # Next cell lies to the right; compute its segment angle.
        elif x[i] < x[i + 1]:
            a[i] = math.atan((y[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                             (y[i] + wet[x[i]][y[i]]))
        # Next cell lies in negative y direction; use -pi/2 as the reference.
        elif y[i] > y[i + 1]:
            a[i] = -PI / 2.0 + math.atan((x[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                                         (x[i] + wet[x[i]][y[i]]))
        # Next cell lies in positive y direction; use +pi/2 as the reference.
        elif y[i] < y[i + 1]:
            a[i] = PI / 2.0 + math.atan((x[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                                        (x[i] + wet[x[i]][y[i]]))
    # Average adjacent segment angles to estimate orientation at the middle cell.
    for k in range(1, n):
        around[k] = (a[k - 1] + a[k]) / 2
        # Special case for the original angle wrap near a leftward-facing shoreline.
        if x[k - 1] - x[k + 1] == 2 and _cs_copysign(a[k - 1], a[k]) != a[k - 1]:
            around[k] += PI
            if around[k] > PI:
                around[k] -= 2.0 * PI
    # Use the original 42-degree threshold to select upwind ('u') or central ('d').
    # Paper Sections 2-3: threshold-based finite differences for sediment flux.
    for j in range(1, n):
        up[j] = "u" if abs(s.WaveAngle - around[j]) >= 42.0 / (180 / PI) else "d"
    # Copy adjacent results to both ends rather than estimate missing neighbours.
    for arr in (a, around, up):
        arr[0] = arr[1]
        arr[n - 1] = arr[n - 2]


def find_if_in_shadow(s, xin, yin, shad_max):
    """Original FindIfInShadow, lines 21180–21325."""
    # Paper Section 2, Fig. 3: land can block waves before they reach a cell.
    # Trace toward the approaching waves, a small distance per iteration.
    xcheck, ycheck, iteration = xin, yin, 1
    while ycheck < shad_max and -1 < xcheck < s.pbEnd:
        # cos and sin split travel distance into y and x components; round to grid indices.
        ydistance = iteration * s.ShadowStepDistance * math.cos(s.WaveAngle)
        ycheck = yin + round(ydistance)
        xdistance = -iteration * s.ShadowStepDistance * math.sin(s.WaveAngle)
        xcheck = xin + round(xdistance)
        # Stop if the search exits the allowed grid; 'n' means not shadowed.
        if ycheck >= s.ymax - 1 or xcheck >= s.pbEnd - 1:
            return "n"
        if ycheck < 0 or xcheck < 0:
            return "n"
        # Test whether a land cell crosses the wave path above the starting shoreline.
        if (s.AboveWater[xcheck][ycheck] == 1 and
                ycheck + 1 > yin + s.AboveWater[xin][yin] +
                abs(_divide(xcheck - xin, math.tan(s.WaveAngle))) and
                -1 < xcheck < s.pbEnd - 1):
            # 'y' means waves are blocked; stop searching as soon as this is found.
            return "y"
        iteration += 1
    return "n"


def shadow_sweep(s):
    """Original ShadowSweep, lines 21159–21179."""
    # Check every traced shoreline point and store its shadow flag.
    for i in range(s.TotalBeachCells + 1):
        s.InShadow[i] = find_if_in_shadow(s, s.X[i], s.Y[i], s.ShadowYMax)


def find_if_in_shadow_domain(s, xin, yin, shad_max):
    """Original FindIfInShadow_domain, lines 21352–21501."""
    # Convert shadow result to numeric 1.0 or 0.0 for the full-grid mask.
    return float(find_if_in_shadow(s, xin, yin, shad_max) == "y")


def shadow_sweep_domain(s):
    """Original ShadowSweep_domain, lines 21326–21351."""
    # Optional full-domain shadow map: clear old results, then check every cell.
    _clear_grid(s.InShadow_domain)
    for x in range(s.pbEnd):
        for y in range(s.ymax):
            s.InShadow_domain[x][y] = find_if_in_shadow_domain(s, x, y, s.ShadowYMax)


def find_average_shoreface(s):
    """Original FindAverageShoreface, lines 20266–20978."""
    # Reset stored direction and extent of the shoreface for each shoreline cell.
    for arr in (s.direction, s.numCells):
        for i in range(len(arr)):
            arr[i] = 0
    # Paper Sections 2-3: shoreface geometry. This routine estimates extent on grid.
    # z is the surface elevation grid; wet is the 0/1 land/water grid.
    z, wet = s.TElevationDomain, s.AboveWater
    for i in range(s.TotalBeachCells):
        a, x, y = s.ShorelineAngle[i], s.X[i], s.Y[i]
        # Assign a grid direction using the angle sectors (roughly +/-45 and 135 degrees).
        # 1=+y, 5=-y, 3=+x, 7=-x; use the original special case for a sharp turn.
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
        # n counts cells; step is the search distance in cells.
        n, step = 1, 1
        # Search along +y while within the domain and still underwater.
        # Accept elevations no more than 0.1 m above the previous cell.
        if d == 1:
            while (y + step < s.ymax - 1 and z[x][y + step] <= z[x][y + step - 1] + 0.1
                   and s.numCells[i] < s.MaxDist and wet[x][y + step] == 0):
                n += 1
                step += 1
        # Repeat in the -y direction.
        elif d == 5:
            while (y - step > 1 and z[x][y - step] <= z[x][y - step + 1] + 0.1
                   and wet[x][y - step] == 0):
                n += 1
                step += 1
        # For sideways searches, sign chooses +x or -x; handle periodic wrapping.
        elif d in (3, 7):
            sign = 1 if d == 3 else -1
            holder = x
            stop = False
            while n < s.MaxDist and not stop:
                pos = holder + sign * step
                # Reached the array edge: restart at the opposite side and check two cells.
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
                # Continue if the next cell is wet and passes the elevation test; otherwise stop.
                elif z[pos][y] <= z[pos - sign][y] + 0.1 and wet[pos][y] == 0:
                    n += 1
                    step += 1
                else:
                    break
        # Cap the stored extent at MaxDist; this is not an actual wave-breaking depth.
        s.numCells[i] = min(n, s.MaxDist)


# ==========================================================================
# 4. WAVE TRANSFORMATION AND ALONGSHORE SEDIMENT TRANSPORT
# Refraction, shoaling, breaking, transport direction and available sediment.
# ==========================================================================

def _raise_positive(base, exponent):
    # math.pow(base, exponent) computes base raised to a power, like base**exponent.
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
    # math.isfinite rejects NaN and infinity; positive wave height and period required.
    if not (math.isfinite(period) and period > 0 and
            math.isfinite(offshore_wave_height) and offshore_wave_height > 0 and
            math.isfinite(wave_angle) and math.isfinite(shore_angle)):
        raise ValueError("Finite angles and positive finite height/period required")

    # Paper Sections 2-3: transform offshore waves over assumed parallel contours.
    # Start at an arbitrary depth of 3*H0 (m), not the local bathymetric depth.
    # Reduce depth by 0.2 m; use breaking ratio H/h = 0.4 and rho=1020 kg/m^3.
    depth = 3 * offshore_wave_height
    refract_step = 0.2
    k_break = 0.4
    rho = 1020.0

    # Relative offshore wave angle = offshore direction minus shoreline orientation.
    angle_deep = wave_angle - shore_angle
    # The original maximum-transport flag forces the offshore angle to 45 degrees.
    # This is a numerical rule; not proof that offshore flux always peaks at 45 degrees.
    if max_t == "y":
        angle_deep = PI / 4.0
    # Ignore nearly grazing or landward waves (approximately +/-89.55 degrees).
    if angle_deep > 0.995 * PI / 2.0 or angle_deep < -0.995 * PI / 2.0:
        return

    # Deep-water phase speed c0=g*T/(2*pi), wavelength L0=c0*T.
    c_deep = G * period / (2.0 * PI)
    l_deep = c_deep * period
    # Repeatedly transform the wave until the breaking condition is reached.
    # The paper describes linear wave theory; the detailed formulas below are in code.
    while True:
        # Approximate finite-depth wavelength: L=L0*tanh(((2*pi/T)^2*h/g)^0.75)^(2/3).
        wave_length = l_deep * _raise_positive(math.tanh(_raise_positive(
            _raise_positive(2.0 * PI / period, 2) * depth / G, 0.75)), 2.0 / 3.0)
        # c=L/T (phase speed, m/s); kh is wavenumber times depth (dimensionless).
        c = wave_length / period
        kh = 2 * PI * depth / wave_length
        # n is group-speed/phase-speed ratio; sinh is the hyperbolic sine.
        n = 0.5 * (1 + 2.0 * kh / math.sinh(2.0 * kh))
        # Snell refraction: sin(alpha)=(c/c0)*sin(alpha0); asin returns the angle.
        angle = math.asin(c / c_deep * math.sin(angle_deep))
        # Save the calculated relative angle for this shoreline border.
        angle_1[i] = angle
        # Shoaling/refraction: H=H0*sqrt(c0*cos(alpha0)/(2*n*c*cos(alpha))).
        wave_height = offshore_wave_height * _raise_positive(
            c_deep * math.cos(angle_deep) / (c * 2.0 * n * math.cos(angle)), 0.5)
        # Break the loop when H>0.4*h, or at the minimum depth step.
        if wave_height > depth * k_break or depth <= refract_step:
            break
        # Otherwise try a shallower depth.
        depth -= refract_step

    # PAPER EQ. (1), p. 5509: Qs=K*Hb^(5/2)*sin(alpha_b)*cos(alpha_b).
    # K is represented by 1.1*rho*g^(3/2); retain original coefficient/units.
    # Here wave_height=Hb, angle=alpha_b=phi_b-theta; multiply by timestep.
    # abs gives magnitude only; direction is stored separately. Audit scaling before calibration.
    volume_across_border[i] = abs(1.1 * rho * _raise_positive(G, 3.0 / 2.0) *
        _raise_positive(wave_height, 2.5) * math.cos(angle) * math.sin(angle) *
        time_step_value)
    # Original first-border convention: copy border 1 to border 0.
    if i == 1:
        volume_across_border[0] = volume_across_border[1]


def determine_sed_transport(s):
    """Original DetermineSedTransport, lines 13132–13243."""
    # Paper Sections 2-3: choose transport direction and orientation for Eq. (1).
    a, up, shadow = s.ShorelineAngle, s.UpWind, s.InShadow
    direction = s.DirectionAcrossBorder
    used = 0.0
    # Loop over shoreline borders; start with normal (not forced maximum) flux.
    for i in range(1, s.TotalBeachCells):
        max_t = "n"
        # Positive relative angle gives rightward transport ('r'); negative/zero gives 'l'.
        # cell, nxt, last and correction select the appropriate neighbouring segment.
        if s.WaveAngle - a[i] > 0:
            cell, nxt, last, correction = i, 1, -1, 0
            direction[i] = "r"
        else:
            cell, nxt, last, correction = i + 1, -1, 1, -1
            direction[i] = "l"
        # Only calculate transport when the source cell is not shadowed.
        if shadow[cell] == "n":
            # At a transition between central and upwind cases, request maximum transport.
            if ((up[cell] == "d" and up[cell + nxt] == "u" and shadow[cell + nxt] == "n")
                    or (up[cell + last] == "u" and up[cell] == "d" and shadow[cell + last] == "n")):
                max_t = "y"
            # Choose the local finite-difference rule; shadowed neighbours can change it.
            do_flux = True
            local = up[cell]
            if shadow[cell + nxt] == "y":
                local = "u"
            if shadow[cell + last] == "y" and local == "u":
                do_flux = False
            # Upwind uses the upstream segment; central uses the local border segment.
            if local == "u":
                used = a[cell + last + correction]
            elif local == "d":
                used = a[cell + correction]
            # Reject a chosen shoreline orientation outside +/-90 degrees.
            if abs(used) > PI / 2.0:
                do_flux = False
            # Calculate wave transformation and Eq. (1) magnitude for this border.
            if do_flux:
                sed_trans(i, used, max_t, s.WaveAngle, s.Period, s.OffShoreWvHt,
                          s.TimeStepValue, s.Angle_1, s.VolumeAcrossBorder)
    # Copy the adjacent directions into the original endpoint slots.
    direction[0] = direction[1]
    direction[s.TotalBeachCells - 1] = direction[s.TotalBeachCells - 2]


def flow_in_cell(s):
    """Original FlowInCell, lines 13381–13453."""
    # Dictionary: map two border directions to one cell flow type.
    # R=rightward, L=leftward, C=convergence (deposition), D=divergence (erosion).
    directions = {("r", "r"): "R", ("r", "l"): "C",
                  ("l", "r"): "D", ("l", "l"): "L"}
    d, f = s.DirectionAcrossBorder, s.FlowThroughCell
    total = 0.0
    for i in range(1, s.TotalBeachCells + 1):
        # dict.get(key, default) returns the mapped type or keeps the previous value.
        f[i] = directions.get((d[i - 1], d[i]), f[i])
        # The original accumulates total sediment thickness here; not used later.
        total += s.TElevationCS[s.X[i]][s.Y[i]]
    # Use opposite-side border directions for the first cell.
    f[0] = directions.get((d[s.TotalBeachCells - 1], d[0]), "R")


def _effective_depth(s, i):
    # Paper Section 2, Fig. 2: estimate depth at shelf/shoreface intersection.
    # Start from reference shelf depth; project the shoreface along local orientation.
    s.Depth = s.InitialDepth + ((s.Y[i] - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    # Solve the straight-slope intersection distance, accounting for orientation.
    s.Distance = _divide(s.Depth, s.ShorefaceSlope - s.ShelfSlope * math.cos(s.ShorelineAngle[i]))
    # Convert distance into a cross-shore grid coordinate.
    s.Yintercept = s.Y[i] + s.Distance * math.cos(s.ShorelineAngle[i]) / s.CellWidth
    # Evaluate shelf depth there, then enforce the minimum DepthShoreface.
    s.DepthEffective = s.InitialDepth + ((s.Yintercept - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    if s.DepthEffective < s.DepthShoreface:
        s.DepthEffective = s.DepthShoreface


def fix_flow(s):
    """Original FixFlow, lines 13455–13838: preserve all three sweep directions."""
    # Limit requested flux to available sediment; actual and volume are list references.
    n = s.TotalBeachCells
    actual, volume = s.ActualVolumeAcross, s.VolumeAcrossBorder
    # Initially assume all requested sediment can move.
    for i in range(n):
        actual[i] = volume[i]
    # Sweep divergent cells first, then rightward and leftward paths in order.
    for kind, indices in (("D", range(1, n)), ("R", range(1, n)), ("L", range(n - 1, 0, -1))):
        for i in indices:
            _effective_depth(s, i)
            # continue skips a cell if it is not the current flow type.
            if s.FlowThroughCell[i] != kind:
                continue
            # Both wet/dry branches in the C# source compute the same amount.
            _grid_at(s.AboveWater, s.XBehind[i], s.YBehind[i])
            # Available volume = W^2 * effective depth (m^3).
            amount = s.CellWidth * s.CellWidth * s.DepthEffective
            # D: two outgoing fluxes compete for the same available sediment volume.
            if kind == "D":
                total = volume[i - 1] + volume[i]
                if total <= amount:
                    actual[i], actual[i - 1] = volume[i], volume[i - 1]
                # If requested total exceeds available volume, reduce both proportionally.
                if total > amount:
                    actual[i] = volume[i] / total * amount
                    actual[i - 1] = volume[i - 1] / total * amount
            # R: outgoing flux cannot exceed incoming flux plus the available volume.
            elif kind == "R":
                if actual[i - 1] + amount >= volume[i]:
                    actual[i] = volume[i]
                if actual[i - 1] + amount < volume[i]:
                    actual[i] = actual[i - 1] + amount
            # L: same limitation applied in the reverse direction.
            else:
                if actual[i] + amount >= volume[i - 1]:
                    actual[i - 1] = volume[i - 1]
                if actual[i] + amount < volume[i - 1]:
                    actual[i - 1] = actual[i] + amount
    # Retain the original first-border value; do not change during refactoring.
    actual[0] = volume[1]


# ==========================================================================
# 5. MORPHOLOGICAL UPDATE AND SEDIMENT BALANCE
# Flux convergence/divergence, elevation, slope redistribution and optional sources/sinks.
# ==========================================================================

def adjust_shore(s, i):
    """Original AdjustShore, lines 18240–19985, numerical portion only."""
    # ActualVolumeAcross holds limited transport; vi and vo are in/out volumes.
    a, vi, vo = s.ActualVolumeAcross, s.VolumeIn, s.VolumeOut
    # For each nonzero shoreline index, assign incoming/outgoing flux by flow type.
    if i != 0:
        kind = s.FlowThroughCell[i]
        # L/R: one border is input and the other is output.
        if kind == "L":
            vi[i], vo[i] = a[i], a[i - 1]
        # C: both borders supply sediment; negative outflow makes net gain positive.
        elif kind == "C":
            vi[i], vo[i] = a[i], -a[i - 1]
        # D: both borders remove sediment; negative inflow makes net loss negative.
        elif kind == "D":
            vi[i], vo[i] = -a[i - 1], a[i]
        elif kind == "R":
            vi[i], vo[i] = a[i - 1], a[i]
        # Unclassified flow: keep the original diagnostic counter behavior.
        elif s.counter == 0:
            s.FlowZeroCount = 0
        elif s.counter == 1:
            s.FlowZeroCount += 1
    # PAPER EQ. (2) is for original CEM: delta_F=Qs_net*dt/(W^2*D_i).
    # CEM2D Section 3 uses vertical change instead: delta_z=(V_in-V_out)/W^2.
    # No division by closure depth D_i: stored change is in metres, not fraction.
    # delta_area and VolumeChange are historical names; at this point both store height change.
    delta_area = (vi[i] - vo[i]) / (s.CellWidth * s.CellWidth)
    # += adds the new height change to the cell's existing accumulated change.
    s.VolumeChange[s.X[i]][s.Y[i]] += delta_area
    # Diagnostic DeltaArea.out writing is outside the numerical port.


def transport_sediment_sweep(s, draw=rand_zero_to_one):
    """Original TransportSedimentSweep(); ErodeTheBeach is an empty method."""
    # Choose forward or reverse shoreline sweep with one random draw.
    # The conditional expression returns one of two ranges; physics is unchanged.
    order = (range(s.TotalBeachCells) if draw()*2 > 1
             else range(s.TotalBeachCells-1, -1, -1))
    for i in order:
        # Apply the net flux to every shoreline cell in the chosen order.
        adjust_shore(s, i)


def volume_recal(s):
    """Original VolumeRecal, lines 12822–12994, numerical portion only."""
    # Paper Section 3: update volume, elevation and wet/dry status after transport.
    area = s.CellWidth * s.CellWidth
    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            # Convert the stored height change (m) into volume change (m^3) using W^2.
            s.VolumeChange[x][y] *= area
            # Add net sediment gain/loss; divide by area to get new sediment thickness.
            s.Volume[x][y] += s.VolumeChange[x][y]
            s.TElevationCS[x][y] = s.Volume[x][y] / area
            # Add the shelf-base datum offset to get surface elevation.
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            # Reclassify wet/dry after the update.
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
    # Clear the temporary change grid so transport is not counted again.
    _clear_grid(s.VolumeChange)


def depth_elevation(s):
    """Original DepthElevation, lines 12995–13039."""
    # After slope redistribution, convert changed thickness back into volume.
    area = s.CellWidth * s.CellWidth
    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            # SedimentChange is a height change (m); prevent negative sediment thickness.
            s.TElevationCS[x][y] += s.SedimentChange[x][y]
            if s.TElevationCS[x][y] < 0:
                s.TElevationCS[x][y] = 0
            # Rebuild surface elevation and volume, then update land/water flags.
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            s.Volume[x][y] = s.TElevationCS[x][y] * area
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
    # Clear the redistribution buffer for the next sweep.
    _clear_grid(s.SedimentChange)


def _landslide_cell(s, x, y):
    # Preserve the original three-neighbour loop (the fourth stays zero).
    # Paper Section 3, Eq. (3), Fig. 6: move material from steep to lower neighbours.
    # Coordinates are the four orthogonal neighbours; no diagonals.
    neighbors = ((x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y))
    # Create one height difference and one excess-height value per neighbour.
    height = [0.0] * 4
    stable = [0.0] * 4
    # Original range(3) checks indices 0, 1, 2 only; fourth is not processed.
    for n in range(3):
        nx, ny = neighbors[n]
        # Positive elevation drop from the centre to a neighbour; ignore uphill transfer.
        height[n] = max(0.0, s.TElevationDomain[x][y] - s.TElevationDomain[nx][ny])
        # PAPER EQ. (3): delta_z/delta_w > m_cr (critical slope).
        # Code uses a fixed 1.01 m drop: at W=100 m this means m_cr=0.0101.
        # The excess drop is halved (two equal-area cells). Threshold is not scaled with W.
        # Research review: test slope threshold and directional bias; do not silently fix.
        stable[n] = max(0.0, (height[n] - 1.01) / 2)
    # stable[:3] selects the first three entries; sum gives total excess.
    # available is half of the largest downward height difference.
    total = sum(stable[:3])
    available = max(height) / 2
    # Prepare a list of transfers (height units) and an accumulator.
    change = [0.0] * 4
    count = 0.0
    # Share the available amount according to each neighbour's excess-height weight.
    for n in range(3):
        percent = _divide(stable[n], total) * 100
        # If all excess values are zero, division yields NaN; set the share to zero.
        if math.isnan(percent) or height[n] == 0:
            percent = 0.0
        # Limit transfer to the neighbour's excess-height allowance.
        change[n] = min((percent / 100 * available) / 2, stable[n])
        count += change[n]
    # Subtract total height from the source; add the same transfers to neighbours.
    # enumerate gives both the list index n and the neighbour coordinates.
    s.SedimentChange[x][y] -= count
    for n, (nx, ny) in enumerate(neighbors):
        s.SedimentChange[nx][ny] += change[n]


def oops_im_landsliding(s):
    """Original OopsImLandsliding, lines 12222–12718."""
    # Paper Section 3: redistribution threshold and sweep frequency affect results.
    # Original schedule: every 10 counter steps (including 0), repeat sweep twice.
    if s.counter % 10 == 0:
        for repeat in range(2):
            # Skip two outer cells on each side; loop over the interior grid.
            for x in range(2, s.pbEnd - 2):
                for y in range(2, s.ymax - 2):
                    _landslide_cell(s, x, y)
                # Apply accumulated changes after each x-column, not after the entire sweep.
                # Preserve this order: it can influence directional bias and numerical results.
                depth_elevation(s)


def shoreline_landslide(s):
    """Original ShorelineLandslide (unused in main loop), lines 12719–12821."""
    # Inactive alternative: redistribute only along the traced shoreline.
    for i in range(1, s.TotalBeachCells - 1):
        _landslide_cell(s, s.X[i], s.Y[i])
    depth_elevation(s)


def do_source(s):
    """Original DoSource, lines 21101–21158 (optional process)."""
    # Optional source: scan configured source positions and matching shoreline cells.
    for j in range(s.NumSources):
        for i in range(s.MaxBeachLength):
            if s.X[i] == s.SourceX[j]:
                # Column mode adds a small fixed volume; point mode adds 5 m times cell area.
                if s.ColumnSources == 1:
                    s.Volume[s.X[i]][s.Y[i]] += 0.001
                elif s.Y[i] == s.SourceY[j]:
                    s.Volume[s.X[i]][s.Y[i]] += 5 * s.CellWidth * s.CellWidth


def do_sink(s, draw=rand_zero_to_one):
    """Original DoSink(), optional and inactive in CEMmain()."""
    # Optional sink: skip if disabled or random draw exceeds its probability.
    if s.HaveSinks == 0 or draw() > s.Sinkiness:
        return
    # Match sink column (and row for point mode), then remove all stored sediment.
    for j in range(s.NumSinks):
        for i in range(s.MaxBeachLength):
            if s.X[i] == s.SinkX[j] and (s.ColumnSinks == 1 or s.Y[i] == s.SinkY[j]):
                s.Volume[s.X[i]][s.Y[i]] = 0.0


# ==========================================================================
# 6. NUMERICAL MODEL STRUCTURE
# The actual order of operations within one morphology step.
# ==========================================================================

def advance_morphology(s, draw=rand_zero_to_one):
    """One numerical morphology step, in the original order.

    Wave forcing is already selected by the simulation driver. Returns False
    if the original shoreline search terminates before sediment transport.
    """
    # 1) Save the old sediment volumes; reset the current timestep's flux changes.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            s.PreviousVolume[x][y] = s.Volume[x][y]
            s.VolumeChange[x][y] = 0.0
    # 2) Update the water level from the prescribed tidal array.
    # When the index wraps, the reference resets it but holds the previous level for that step.
    if s.DoTides == 1:
        s.WLCount += 1
        if s.WLCount > len(s.WLArray)-1:
            s.WLCount = 0
        else:
            s.WaterLevel = s.WLArray[s.WLCount]
    else:
        s.WaterLevel = 0.0
    # Add prescribed SLR to the tidal level (or zero baseline if tide is disabled).
    # After the SLR series ends, keep adding the final prescribed offset.
    if s.DoSLR == 1:
        s.SLRCount += 1
        if s.SLRCount > len(s.SLRArray)-1:
            s.WaterLevel += s.SLR
        else:
            s.WaterLevel += s.SLRArray[s.SLRCount]
    # 3) Refresh periodic boundaries and reset shoreline work arrays.
    periodic_boundary_copy(s)
    zero_vars(s)
    s.FellOffArray, s.FindStart = "y", 1
    s.FellOffRockArray, s.FindRockStart = "y", 0
    # 4) Reclassify wet/dry for dynamic tide; find the ordered shoreline cells.
    if s.DoTides == 1:
        find_tide_beach(s)
    # Retry from a later column if the grid-search routine reports failure.
    while s.FellOffArray == "y":
        if s.DoTides == 1:
            find_tide_beach_cells(s, s.FindStart)
        else:
            find_beach_cells(s, s.FindStart)
        s.FindStart += s.FindCellError
        # Stop the timestep if the original search limit is reached.
        if s.FindStart > s.pbEnd//2:
            return False
    # 5) Identify wave shadows (Fig. 3), then local shoreline angles (Section 3).
    shadow_sweep(s)
    determine_angles(s)
    # 6) Compute Eq. (1) flux, flow convergence/divergence and sediment limits.
    determine_sed_transport(s)
    flow_in_cell(s)
    fix_flow(s)
    # 7) Estimate shoreface extent; apply net flux (CEM2D adaptation of Eq. 2).
    find_average_shoreface(s)
    transport_sediment_sweep(s, draw)
    # 8) Update elevations and perform critical-slope redistribution (Eq. 3).
    volume_recal(s)
    oops_im_landsliding(s)
    # True signals that the numerical step completed; engine.py manages the clock.
    return True


def advance_wave_cycle(s, draw=rand_zero_to_one, report=None):
    """Compatibility entry point; the software driver lives in engine.py."""
    # Import the run driver only when needed to avoid circular imports.
    # 'as run_cycle' gives the imported function a local alias. No physics here.
    from .engine import advance_wave_cycle as run_cycle
    return run_cycle(s, draw, report)
