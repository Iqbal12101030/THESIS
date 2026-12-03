# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
# License: ../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt
"""CEM2D scientific foundation — primary research and modification file.

Study the six groups in order. All active physics and the numerical sequence
are here; storage, grid tracing, file input and run management are delegated.
This is the original reference physics, not yet Bangladesh-specific.
Arrays use [x][y]; the computational domain includes periodic padding.
"""

# Read this file like a worked example, not a list of Python commands.
# math is Python's built-in calculator: math.sin(PI/2) gives about 1.
# struct is used only to keep the same rounding as the original model.
import math
import struct

# Supporting functions remain available here for existing callers and tests.
# These functions live in other Python files in this folder.
# The leading dot means "this package". You can skip their internal code.
from .grid import (
    _grid_at, _clear_grid, zero_vars, find_beach_cells,
    find_tide_beach_cells, find_rock_cells, find_next_cell,
    find_next_tide_cell, find_next_rock_cell,
)
# allocate_arrays makes the empty tables; real_wave_in reads wave records.
from .state import allocate_arrays
from .io import real_wave_in

# Preserve CEM2D's original numerical constants.
# PI means pi. 180 degrees = pi radians. Python sin/cos/atan use radians.
PI = 3.141592654
# G is gravitational acceleration, about 9.81 m/s^2.
# The struct command rounds 9.81 to the original 32-bit precision.
# No need to learn binary formats to understand the coastal physics.
G = struct.unpack("f", struct.pack("f", 9.81))[0]


# START HERE: WHAT DOES THE MODEL ACTUALLY DO?
# Imagine a coast drawn on graph paper. Each square holds a height of sand.
# A wave arrives, moves sand along the coast, and changes the square heights.
# Steep drops between squares also make sand move downhill.
# The water/land boundary moves as the heights or water level change.
# Repeat these steps many times to predict how the coast evolves.
# Read Section 6 (advance_morphology) first for the overall story.
# Then study Sections 1-5 to understand each calculation.
# Paper: Leach et al. (2021), CEM2D V1.1, DOI 10.5194/gmd-14-5507-2021.
# Equation 1 = sand moved by waves; Eq. 2 = change in filled fraction (old CEM);
# Eq. 3 = sand sliding downhill; Eq. 4 = test of parameter sensitivity, not
# part of the simulation. The fourth equation is not implemented here.
# PYTHON BASICS USED THROUGHOUT:
# s is a container holding everything about the current coast.
# s.CellWidth means the value named CellWidth inside s (e.g. 100 m).
# s.Volume[2][3] means the volume in grid column 2, row 3 (count from zero).
# s.X[i], s.Y[i] are the grid coordinates of shoreline point i.
# For example, X=[2,3,4], Y=[5,5,6]: point 1 is at grid cell (3,5).
# Some short names (x, a, wet) point to existing lists, not copies.
# Changing a[2] changes the corresponding entry in the original list.
# A function can change values inside s even if it returns nothing.
# All examples in comments are small teaching examples, not model inputs.
# ==========================================================================
# 1. DOMAIN, PARAMETERS AND INITIAL CONDITIONS
# Physical defaults, shelf/shoreface geometry and periodic lateral boundaries.
# ==========================================================================

# GOAL: define the size of the coast, initial physics settings and storage.
# Paper Section 3 and Section 4.1 (initial domain, Fig. 4 and Fig. 7).
# Example: create_state(600,200) makes 600 x 200 real cells.
# Each default cell is 100 m x 100 m = 10,000 m^2 (one hectare).
# The numbers after "=" in def are defaults, used if no value is supplied.
# The paper's idealized domain is 600 alongshore by 200 cross-shore cells;
# the function can also take a different size.
def create_state(xmax, ymax, cell_width=100, initial_depth=10, init_beach=25):
    """Allocate the original grid and shoreline arrays without Windows Forms."""
    # SimpleNamespace is a ready-made container. Example:
    # a=SimpleNamespace(height=2) creates a.height, which equals 2.
    from types import SimpleNamespace
    # Too few cells would make the neighbour search fail; raise stops with an error.
    if xmax < 6 or ymax < 5:
        raise ValueError("Grid is too small for CEM2D boundary/search routines")
    # Extra columns are copies of the real coast, so waves/sand can pass its sides.
    # Example: xmax=10 -> 20 columns in memory, real columns 5 through 14.
    # The five extra columns on each side are used for the periodic boundary.
    # xmax//2 is integer division: 11//2 = 5 (discard the fraction).
    s = SimpleNamespace(xmax=xmax, ymax=ymax, pbEnd=2*xmax,
                        xDisplayStart=xmax//2, xDisplayEnd=(3*xmax)//2,
                        # Storage limit for shoreline points; CellWidth is W in the paper.
                        MaxBeachLength=xmax*ymax, CellWidth=cell_width,
                        # InitialDepth is reference depth in metres; InitBeach is its row number.
                        InitialDepth=initial_depth, InitBeach=init_beach,
                        # Slope = rise/run. 0.01 means 1 m vertical change over 100 m horizontal.
                        # ShelfSlope=0.1 means 10 m change over 100 m. Both are ratios, not angles.
                        # DepthShoreface=10 imposes a minimum depth of 10 m in this code.
                        DepthShoreface=10, ShelfSlope=0.1, ShorefaceSlope=0.01,
                        # WDThreshold=0.005 m means the wet/dry test uses a 5 mm offset.
                        # maxDomainDepth is the vertical zero-level shift, calculated from the DEM.
                        # WaterLevel=0 starts at the reference sea level.
                        WDThreshold=0.005, maxDomainDepth=0.0, WaterLevel=0.0,
                        # MaxDist=50 limits the stored shoreface extent to 50 cells.
                        # ShadowStepDistance=0.2 means a shadow search moves 0.2 grid cells at a time.
                        MaxDist=50, ShadowYMax=ymax, ShadowStepDistance=0.2,
                        # The following counters and search flags are bookkeeping, not new equations.
                        # counter counts completed steps. "\0" is an initial empty-character marker.
                        TotalBeachCells=0, TotalRockCells=0, counter=0,
                        FlowZeroCount=0, Resuldata_freq=3650, autorestart=0,
                        Restart_count=1, NextX=0, NextY=0, BehindX=0, BehindY=0,
                        NextRockX=0, NextRockY=0, BehindRockX=0, BehindRockY=0,
                        FellOffArray="\0", FellOffRockArray="\0",
                        # Sources add sand; sinks remove sand. They are not called in the baseline step.
                        NumSources=0, ColumnSources=0, NumSinks=0,
                        ColumnSinks=0, HaveSinks=0, Sinkiness=0.0,
                        # These four names hold temporary depth/distance results, initially zero.
                        Depth=0.0, Distance=0.0, Yintercept=0.0, DepthEffective=0.0,
                        # One day per default model step; wave period=8 s, height=1.7 m.
                        TimeStepValue=1, WaveAngle=0.0, Period=8.0, OffShoreWvHt=1.7,
                        # WaveIn selects how waves arrive: 0=random A/U, 1=angle bins,
                        # 2=recorded waves, 3=manually chosen. See find_wave_angle below.
                        # Asym controls which side waves come from; Highness is the low-angle cutoff.
                        WaveIn=3, coastrotation=0.0, Duration=1.0, Asym=0.0,
                        Highness=0.0, waveperiodchange=1.0, waveheightchange=1.0,
                        # The input height/period/angle values are stored before conversion.
                        WaveAngleIn=0.0, WavePeriodIn=0.0, WaveHeightIn=0.0,
                        Wavecount=0, realWave_Split=[], realWave_Content="",
                        readwavename="", wave_filename="",
                        manual_angle=0.0, manual_period=8.0, manual_height=1.7,
                        # Tides and sea-level rise (SLR) are off at 0, on at 1.
                        # The empty lists will hold water levels; index -1 becomes 0 on first use.
                        DoTides=0, DoSLR=0, WLCount=-1, WLArray=[],
                        SLRCount=-1, SLRArray=[], SLR=0.0, SLRrate=0,
                        # FindCellError=5 means retry the shoreline search 5 columns farther along.
                        HighWaterHeight=0.0, FindStart=0, FindRockStart=0,
                        FindCellError=5, StopAfter=0.0, seed=1,
                        # These values control runtime, output files and recorded totals. Skip for physics.
                        cycle=0.0, time_factor=1.0, save_time=0.0,
                        saveinterval=1000.0, hit=0, TotalSediment=0.0,
                        wavesavename="", StartFromFile="y", Wavedata="y", SaveDEM=1,
                        SaveFrequency=3650, StartSavingAt=0, SaveImage=1,
                        Vol_Wet=0.0, Cells_Wet=0.0, Vol_Dry=0.0, Cells_Dry=0.0,
                        Start_Vol_Wet=0.0, Start_Cells_Wet=0.0,
                        Start_Vol_Dry=0.0, Start_Cells_Dry=0.0,
                        # These settings belong to optional rock erosion and storm overwash.
                        # They do not run in the baseline simulation. Study optional.py only if needed.
                        NoWeathering=0.0, CliffHeight=0.0, MaxFillCell=1,
                        CurrentPercentFine=0.0, BigDistanceToBeach=1000.0*cell_width,
                        TimeToSweepFullBeach=50, LookDist=10, OWType=0,
                        CritBWidth=350.0, OWMinDepth=0.01, OWflag=0,
                        MaxOver=0.01, OverwashLimit=60.0,
                        SlowWeatherCoeff=0.0, FastWeatherCoeff=0.0,
                        PercentFineFast=0.0, PercentFineSlow=0.0, ErosionRatePerYear=0.0)
    # Make empty lists in state.py, then return the container to the caller.
    allocate_arrays(s, ymax)
    return s


# GOAL: turn the starting land/sea heights into sediment volumes.
# DEM (digital elevation model) is a table of heights in metres.
# Positive means above reference sea level; negative means below.
# Paper Section 3, Fig. 4(b): the coast can rise/fall vertically.
def load_dem(s, dem):
    """Numerical part of load_DEM(), original lines 3413–3641.

    dem[x][y] contains the signed input elevations, without periodic padding.
    The original fixed filename is replaced by an explicit input argument.
    File writing and GUI updates are kept outside this calculation.
    """
    # Check that the input contains exactly xmax columns, each ymax entries.
    # len counts entries; any(...) is True if even one column has the wrong length.
    if len(dem) != s.xmax or any(len(col) != s.ymax for col in dem):
        raise ValueError("DEM dimensions must match the model domain")
    # Loop through the rows from last to first, and only real (not copied) columns.
    # Example: range(4,-1,-1) gives 4,3,2,1,0; the stop value -1 is excluded.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # Compute shelf depth at row y using a straight sloping bottom.
            # Example: reference depth=10, one cell farther seaward, W=100,
            # slope=0.1 -> depth=10+1*100*0.1=20 m.
            s.Depth = s.InitialDepth + ((y-s.InitBeach)*s.CellWidth*s.ShelfSlope)
            # Find the intersection of two straight slopes (shoreface and shelf).
            # Divide a depth by a slope difference to get a horizontal distance (m).
            # Divide distance by W to convert metres into number of cells.
            s.Distance = _divide(s.Depth, s.ShorefaceSlope-s.ShelfSlope)
            s.Yintercept = y + s.Distance/s.CellWidth
            # Choose the larger of the calculated depth and the minimum allowed depth.
            s.DepthShelf[x][y] = max(s.Depth, s.DepthShoreface)
    # The farthest shelf depth becomes the internal reference offset.
    # Think of this as shifting the ruler's zero point so heights are convenient.
    s.maxDomainDepth = s.DepthShelf[s.xDisplayEnd-1][s.ymax-1]
    # Split a DEM value into two non-negative quantities: land height or water depth.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # Convert a padded column index back to the original DEM column.
            elevation = dem[x-s.xDisplayStart][y]
            # Example: DEM=+3 -> land height=3 m, water depth=0.
            # The comma assignment sets both values together, like a,b=3,0.
            if elevation > 0:
                s.Elevation[x][y], s.WaterDepth0[x][y] = elevation, 0.0
            else:
                # Example: DEM=-4 -> land height=0, water depth=4 m.
                # min stops water depth from exceeding the shelf depth.
                s.Elevation[x][y] = 0.0
                s.WaterDepth0[x][y] = min(elevation*-1, s.DepthShelf[x][y])
    # Find the bottom height on the shifted ruler: offset - shelf depth.
    # Example: offset=30 m, shelf depth=10 m -> bottom height=20 m.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            s.DomainDepthCS[x][y] = s.maxDomainDepth-s.DepthShelf[x][y]
    # Select an output filename. f"..." inserts a value inside curly braces.
    # This filename has no effect on the physics.
    s.wavesavename = (f"OUTPUT_FILES/Run_{s.Restart_count}/wavedata.out"
                      if s.autorestart == 1 else "OUTPUT_FILES/wavedata.out")
    # WORKED EXAMPLE: shelf depth 10 m, DEM -4 m, W=100 m.
    # Sediment thickness=10-4=6 m. Volume=6*10,000=60,000 m^3.
    # With offset 30 m, bottom height=20 m and surface height=26 m.
    # The surface is 4 m below sea level (30 m on the shifted ruler).
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # Sand thickness below reference sea level = shelf depth - water depth.
            s.DepthShelfMaterial[x][y] = s.DepthShelf[x][y]-s.WaterDepth0[x][y]
            # Total sediment thickness = submerged thickness + land height.
            s.TElevationCS[x][y] = s.DepthShelfMaterial[x][y]+s.Elevation[x][y]
            # Surface height = bottom height + sediment thickness.
            s.TElevationDomain[x][y] = s.TElevationCS[x][y]+s.DomainDepthCS[x][y]
            # A square column of sediment has volume = thickness * W * W.
            s.Volume[x][y] = s.TElevationCS[x][y]*s.CellWidth*s.CellWidth
            # Check whether the cell is dry: int(True)=1, int(False)=0.
            # In the example, 26 < 30.005, so AboveWater=0 (water).
            # Despite the old variable name, AboveWater=1 means land, not water.
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel+s.maxDomainDepth+s.WDThreshold)
    # Copy side boundaries and sum all volumes (including the copied cells).
    # TotalSediment here is a padded-grid total, not just the real coast.
    periodic_boundary_copy(s)
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            s.TotalSediment += s.Volume[x][y]


# GOAL: connect the left and right sides of the simulated coast.
# Paper Section 4.1: periodic lateral boundaries.
# Imagine real columns A B C D, with padding: C D | A B C D | A B.
# When a wave/sediment moves off one end, the opposite side is available.
# This does not describe a real open coast boundary; review for Bangladesh.
def periodic_boundary_copy(s):
    """Original PeriodicBoundaryCopy, lines 4318–4420."""
    # names is a tuple (a fixed list of labels) of grid tables to copy.
    names = ("AllRock", "TypeOfRock", "PercentFullSand", "PercentFullRock",
             "AboveTideOLD", "AboveWater", "ShorelineCell", "Linear_Shoreline",
             "Age", "Elevation", "Volume", "PreviousVolume", "VolumeChange",
             "DepthShelf", "DepthShelfMaterial", "WaterDepth0", "DomainDepthCS",
             "TElevationCS", "TElevationDomain")
    # getattr(s,"Volume") is the same as s.Volume.
    # The list comprehension gets each table by its name.
    grids = [getattr(s, name) for name in names]
    # Each group supplies a start column, stop column and copy offset.
    # For xmax=10, copy the rightmost strip 10 columns left, the left strip 10 right.
    for start, stop, offset in ((s.xmax, s.xDisplayEnd, -s.xmax),
                                (s.xDisplayStart, s.xmax, s.xmax)):
        for x in range(start, stop):
            for y in range(s.ymax):
                for grid in grids:
                    # Copy the value of every table at (x,y) to (x+offset,y).
                    grid[x + offset][y] = grid[x][y]


# ==========================================================================
# 2. EXTERNAL FORCING
# Prescribed tide/SLR schedules and offshore wave climate selection.
# ==========================================================================

# GOAL: prepare a list of future water levels, one number per step.
# Paper Sections 3 and 4.3: water level can change over time.
# This is a prescribed rise/fall, not a calculation of tidal currents.
def configure_water_levels(s, low_tide=0.0, high_water_height=0.0,
                           slr=0.0, slr_years=1, step_slr=False):
    """Water-level arrays from initialise(), with the original 4380-step tide."""
    # If tides are enabled, build a rise then fall (triangle-shaped water level).
    if s.DoTides == 1:
        s.WaterLevel, s.HighWaterHeight = low_tide, high_water_height
        # Example with rate=2 instead of 4380: low=0 m, rise=2 m,
        # the list would be [0,1,2,1,0]. Actual code uses 4380 rising steps.
        # high_water_height is the rise above low tide, not the absolute peak.
        rate = 4380
        inc = s.HighWaterHeight / rate
        # [0.0]*5 makes [0.0,0.0,0.0,0.0,0.0].
        # Reserve space for both halves and the shared peak.
        s.WLArray = [0.0]*(2*rate+1)
        value = s.WaterLevel
        # Start at low tide, put the current height in the list, add one increment.
        for x in range(rate+1):
            s.WLArray[x] = value
            value += inc
        # Go back one increment after the rising loop; now descend to low tide.
        value -= inc
        for x in range(rate+1, len(s.WLArray)):
            value -= inc
            s.WLArray[x] = value
            # Force the last entry to match low tide exactly (avoid rounding drift).
            if x == len(s.WLArray)-1:
                s.WLArray[x] = s.WaterLevel
    # Sea-level rise is separate from the tide. Both can be enabled together.
    if s.DoSLR == 1:
        # Convert the chosen interval from years to days, using 365 days/year.
        s.SLR, s.SLRrate = slr, slr_years*365
        if s.SLRrate <= 0:
            raise ValueError("SLR rate must be positive")
        value = 0.0
        # Gradual mode: e.g. 0.365 m over 365 steps -> 0.001 m per step.
        if not step_slr:
            increment = s.SLR / s.SLRrate
            s.SLRArray = [0.0]*(s.SLRrate+1)
            for x in range(s.SLRrate+1):
                s.SLRArray[x] = value
                value += increment
        # Step mode: e.g. +0.5 m every year -> 0 at day 364,
        # 0.5 at day 365, 1.0 at day 730.
        else:
            s.SLRArray = [0.0]*(int(s.StopAfter)+1)
            for x in range(len(s.SLRArray)):
                # % is the remainder: 730%365=0, so it is time to add another rise.
                if x % s.SLRrate == 0 and x > 0:
                    value += s.SLR
                s.SLRArray[x] = value


# GOAL: choose a random number for the wave climate or sweep order.
def rand_zero_to_one():
    """Same discrete distribution as CEM2D; Python RNG sequence is different."""
    # random.randrange(1,1001) picks an integer 1 to 1000, inclusive.
    # Example: 250 becomes 0.250 after division by 1000.
    import random
    return random.randrange(1, 1001)/1000.0


# GOAL: choose the next incoming offshore wave angle.
# Paper Section 4.2, Fig. 8: A and U control the random wave climate.
# A controls the fraction from one side; U controls high-angle wave fraction.
# The code uses Highness as approximately 1-U (the low-angle cutoff).
# draw is a function; draw() calls it. Passing a fixed sequence helps testing.
def find_wave_angle(s, draw=rand_zero_to_one):
    """Original FindWaveAngle(), lines 4891–5000."""
    angle = 0.0
    # MODE 0: choose a random angle between 0 and 90 degrees, with either sign.
    if s.WaveIn == 0:
        # First random number: 0.4*(pi/4)=18 degrees.
        angle = draw()*PI/4.0
        # Second draw: if it reaches Highness, add 45 degrees.
        # Example: Highness=0.3 and draw=0.7 -> 18+45=63 degrees.
        if draw() >= s.Highness:
            angle += PI/4.0
        # Third draw chooses the sign. Asym=0.75, draw=0.9 -> -63 degrees.
        # Draws below Asym keep the positive angle. Equality follows the >= rule.
        if draw() >= s.Asym:
            angle = -1.0*angle
    # MODE 1: choose from a table of angle ranges and their probabilities.
    if s.WaveIn == 1:
        rand_bin, rand_angle = draw(), draw()
        i = 1
        # Example cumulative limits [0,0.5,1]: a draw of 0.7 selects bin 2.
        # The while loop keeps increasing i until the probability limit is higher.
        while not rand_bin < s.WaveProb[i]:
            i += 1
        # Choose a point between the two edges of that bin.
        # Example edges 20 and 40, draw=0.25 -> 25 degrees.
        # The original rule negates the value and converts it to radians.
        angle = -(rand_angle*(s.WaveMax[i]-s.WaveMax[i-1])+s.WaveMax[i-1])*PI/180
    # MODE 2: use measured or prepared wave records (angle, period, height).
    if s.WaveIn == 2:
        real_wave_in(s)
        # Add coastrotation to change the reference direction, then store period/height.
        angle = s.WaveAngleIn+s.coastrotation
        s.Period, s.OffShoreWvHt = s.WavePeriodIn, s.WaveHeightIn
        # degrees * pi/180 = radians. angle /= (180/pi) does the same division in place.
        angle /= 180/PI
    # MODE 3: use the manually entered angle, period and height.
    if s.WaveIn == 3:
        s.WaveAngleIn, s.WavePeriodIn, s.WaveHeightIn = (
            s.manual_angle, s.manual_period, s.manual_height)
        angle = s.WaveAngleIn+s.coastrotation
        # Example: 200 degrees becomes -160 degrees by subtracting 360.
        if angle >= 180.0:
            angle -= 360.0
        # Multiply the period and height by their chosen scaling factors.
        s.Period = s.WavePeriodIn*s.waveperiodchange
        s.OffShoreWvHt = s.WaveHeightIn*s.waveheightchange
        # Ignore waves coming from the landward side: set angle=0 and H=10^-10 m.
        # This is the original model's practical near-zero-wave rule.
        if angle > 90 or angle < -90:
            angle, s.OffShoreWvHt = 0.0, 1e-10
        angle /= 180/PI
    # Send the chosen angle (radians) back to the timestep driver.
    return angle


# ==========================================================================
# 3. COASTLINE GEOMETRY AND WAVE EXPOSURE
# Wet/dry classification, local orientation, shadowing and shoreface extent.
# ==========================================================================

# Numerical compatibility helpers (no physical parameter to calibrate).
# Small Python helper, not a coastal equation: normal division when possible.
# Unlike Python's usual exception, the original model allows 0/0 and x/0.
def _divide(a, b):
    """IEEE double division as used in C#, including zero denominators."""
    if b != 0:
        return a / b
    # 0/0 gives NaN (undefined); a nonzero number divided by 0 gives infinity.
    # math.copysign(1,-2) gives -1.0. These rules preserve the reference behavior.
    if a == 0:
        return math.nan
    return math.copysign(math.inf, a) * math.copysign(1.0, b)


# Small helper: flip x if its sign differs from y (including zero).
# Example: x=3,y=-2 returns -3. True counts as 1 and False as 0.
def _cs_copysign(x, y):
    # Original copysign compares Math.Sign, including the zero-sign case.
    return -x if ((x > 0) - (x < 0)) != ((y > 0) - (y < 0)) else x


# GOAL: decide which squares are land and which are water.
# Paper Section 3: trace the shoreline along the wet/dry boundary (Fig. 5).
# Think of a 2 m-high cell: a 1 m water level leaves it dry;
# a 3 m water level submerges it. Both heights must use the same ruler.
def find_tide_beach(s):
    """Original FindTideBeach, lines 5118–5138."""
    # Visit every cell, including the copied side columns.
    for y in range(s.ymax):
        for x in range(s.pbEnd):
            # The comparison is True/False. int turns it into the land/water flag 1/0.
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)


# GOAL: measure which way the coastline is facing at each shoreline point.
# Paper Section 3, p.5510: the grid gives only a few possible local angles.
# For example, cells (2,5) -> (3,5) form a straight horizontal segment;
# (2,5) -> (3,6) gives a diagonal segment, about 45 degrees.
# The code uses those steps to estimate orientation theta for Eq. (1).
def determine_angles(s):
    """Original DetermineAngles, lines 13040–13130."""
    # x and y are lists of shoreline coordinates; wet is the land/water table.
    # a stores segment angles; around stores averaged angles; up stores method flags.
    # The short names are references: writing a[i] also updates s.ShorelineAngle[i].
    x, y, wet = s.X, s.Y, s.AboveWater
    a, around, up = s.ShorelineAngle, s.SurroundingAngle, s.UpWind
    n = s.TotalBeachCells
    # Skip the endpoints here; compare point i to point i+1.
    # atan is inverse tangent: atan(1)=45 degrees (pi/4), atan(0)=0.
    # The 0/1 land flags are included in the original segment-angle rules.
    for i in range(1, n - 1):
        # If next x is smaller, the shoreline turns left; use pi minus atan.
        if x[i] > x[i + 1]:
            a[i] = PI - math.atan((y[i + 1] - wet[x[i + 1]][y[i + 1]]) -
                                  (y[i] - wet[x[i]][y[i]]))
            # Keep angles in the conventional range -pi to pi by subtracting 2*pi.
            if a[i] > PI:
                a[i] -= 2.0 * PI
        # If next x is larger, use the y difference to measure the segment angle.
        elif x[i] < x[i + 1]:
            a[i] = math.atan((y[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                             (y[i] + wet[x[i]][y[i]]))
        # If x is unchanged but y decreases, start the angle at -90 degrees.
        elif y[i] > y[i + 1]:
            a[i] = -PI / 2.0 + math.atan((x[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                                         (x[i] + wet[x[i]][y[i]]))
        # If y increases, start at +90 degrees.
        elif y[i] < y[i + 1]:
            a[i] = PI / 2.0 + math.atan((x[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                                        (x[i] + wet[x[i]][y[i]]))
    # Average the two nearby angles. Example: 0 and 45 -> 22.5 degrees.
    for k in range(1, n):
        around[k] = (a[k - 1] + a[k]) / 2
        # Special case: opposite-signed angles near a left-facing turn need wrapping.
        # Example: averaging +170 and -170 normally gives 0, not the correct side.
        # The original test decides when to add 180 degrees.
        if x[k - 1] - x[k + 1] == 2 and _cs_copysign(a[k - 1], a[k]) != a[k - 1]:
            around[k] += PI
            if around[k] > PI:
                around[k] -= 2.0 * PI
    # Compare incoming wave angle with local shoreline angle.
    # Below 42 degrees use 'd' (local/central method); at or above use 'u' (upwind).
    # Central uses the nearby border angle; upwind uses the upstream segment.
    # This is a numerical choice (which angle to feed into Eq. 1), not a new law.
    for j in range(1, n):
        up[j] = "u" if abs(s.WaveAngle - around[j]) >= 42.0 / (180 / PI) else "d"
    # At the endpoints, copy the neighbouring value instead of computing a missing one.
    for arr in (a, around, up):
        arr[0] = arr[1]
        arr[n - 1] = arr[n - 2]


# GOAL: check whether a headland blocks a wave from reaching a shoreline cell.
# Paper Section 2, Fig. 3: a protruding coast can shelter the coast behind it.
# Imagine looking from a beach toward the incoming wave along a straight ray.
# If a land square blocks that path, the cell is shadowed.
def find_if_in_shadow(s, xin, yin, shad_max):
    """Original FindIfInShadow, lines 21180–21325."""
    # xin,yin are the beach point; xcheck,ycheck are the position being checked.
    xcheck, ycheck, iteration = xin, yin, 1
    # Keep stepping while within the search limits.
    while ycheck < shad_max and -1 < xcheck < s.pbEnd:
        # Split the ray into y and x movement using cosine and sine of the wave angle.
        # Example angle=0: y grows, x stays fixed.
        # round(2.4)=2 converts the ray position to an integer grid index.
        ydistance = iteration * s.ShadowStepDistance * math.cos(s.WaveAngle)
        ycheck = yin + round(ydistance)
        xdistance = -iteration * s.ShadowStepDistance * math.sin(s.WaveAngle)
        xcheck = xin + round(xdistance)
        # If outside the search area, return 'n' (no blocking land found).
        if ycheck >= s.ymax - 1 or xcheck >= s.pbEnd - 1:
            return "n"
        if ycheck < 0 or xcheck < 0:
            return "n"
        # Check for a land square on the ray. The tan term compares its position
        # with the line from the beach point along the incoming wave direction.
        if (s.AboveWater[xcheck][ycheck] == 1 and
                ycheck + 1 > yin + s.AboveWater[xin][yin] +
                abs(_divide(xcheck - xin, math.tan(s.WaveAngle))) and
                -1 < xcheck < s.pbEnd - 1):
            # Return 'y' as soon as blocking land is found.
            return "y"
        # If not blocked, increase the travel distance and try again.
        iteration += 1
    return "n"


def shadow_sweep(s):
    """Original ShadowSweep, lines 21159–21179."""
    # Run this check for every shoreline cell and save the yes/no flags.
    for i in range(s.TotalBeachCells + 1):
        s.InShadow[i] = find_if_in_shadow(s, s.X[i], s.Y[i], s.ShadowYMax)


def find_if_in_shadow_domain(s, xin, yin, shad_max):
    """Original FindIfInShadow_domain, lines 21352–21501."""
    # A numeric shadow mask uses 1.0 for shadow, 0.0 for no shadow.
    return float(find_if_in_shadow(s, xin, yin, shad_max) == "y")


def shadow_sweep_domain(s):
    """Original ShadowSweep_domain, lines 21326–21351."""
    # Optional full-grid version: first erase the old mask, then test every square.
    _clear_grid(s.InShadow_domain)
    for x in range(s.pbEnd):
        for y in range(s.ymax):
            s.InShadow_domain[x][y] = find_if_in_shadow_domain(s, x, y, s.ShadowYMax)


# GOAL: estimate how far the shoreface extends away from each beach point.
# The shoreface is the sloping seabed just offshore. Here the code searches
# in a grid direction, not along an exact bathymetric ray.
# Related to the profile geometry in paper Sections 2-3.
def find_average_shoreface(s):
    """Original FindAverageShoreface, lines 20266–20978."""
    # Reset direction and cell-count lists before measuring new values.
    for arr in (s.direction, s.numCells):
        for i in range(len(arr)):
            arr[i] = 0
    # z is the height table; wet is the land/water table.
    z, wet = s.TElevationDomain, s.AboveWater
    for i in range(s.TotalBeachCells):
        # Read angle and coordinates for the current shoreline point.
        a, x, y = s.ShorelineAngle[i], s.X[i], s.Y[i]
        # Choose one of four grid directions:
        # 1=+y, 3=+x, 5=-y, 7=-x. Angle ranges are expressed in radians.
        # For example, -45 < angle <= 45 degrees chooses +y.
        if -0.785398 < a <= 0.785398:
            d = 1
        elif -2.35619449060255 < a <= -0.785398:
            d = 3
        # The original also checks neighbouring x positions at a sharp turn.
        elif 2.35619449060255 < a <= PI or -PI <= a <= -2.35619449060255:
            d = 3 if x > s.X[i + 1] and x > s.X[i - 1] else 5
        elif 0.785398 < a <= 2.35619449060255:
            d = 7
        else:
            d = 1
        s.direction[i] = d
        # Start with one cell counted and search one cell away.
        n, step = 1, 1
        # Look forward along +y. Keep going while the next square is underwater,
        # within the limit, and no more than 0.1 m higher than the previous square.
        # Example: previous height=5.0, next=5.05 passes; 5.2 fails.
        if d == 1:
            while (y + step < s.ymax - 1 and z[x][y + step] <= z[x][y + step - 1] + 0.1
                   and s.numCells[i] < s.MaxDist and wet[x][y + step] == 0):
                n += 1
                step += 1
        # Same type of search in the opposite y direction.
        elif d == 5:
            while (y - step > 1 and z[x][y - step] <= z[x][y - step + 1] + 0.1
                   and wet[x][y - step] == 0):
                n += 1
                step += 1
        # For the two horizontal directions, sign=+1 or -1 moves right or left.
        elif d in (3, 7):
            sign = 1 if d == 3 else -1
            holder = x
            stop = False
            while n < s.MaxDist and not stop:
                pos = holder + sign * step
                # At the array edge, wrap around to the opposite side (periodic boundary).
                if pos >= s.pbEnd or pos < 0:
                    holder = 0 if d == 3 else s.pbEnd - 1
                    previous = s.pbEnd - 2 if d == 3 else 1
                    step = 0
                    # Check up to two cells at the opposite side using the original rule.
                    while step < 2 and n < s.MaxDist:
                        pos = holder + sign * step
                        if z[pos][y] <= z[previous][y] + 0.1 and wet[pos][y] == 0:
                            n += 1
                            previous += sign
                        # break exits the loop immediately if the next cell fails the test.
                        else:
                            stop = True
                            break
                        step += 1
                # Otherwise keep stepping through suitable underwater cells.
                elif z[pos][y] <= z[pos - sign][y] + 0.1 and wet[pos][y] == 0:
                    n += 1
                    step += 1
                else:
                    break
        # Save n, but never more than MaxDist. This is a grid-length estimate,
        # not a depth at which waves break.
        s.numCells[i] = min(n, s.MaxDist)


# ==========================================================================
# 4. WAVE TRANSFORMATION AND ALONGSHORE SEDIMENT TRANSPORT
# Refraction, shoaling, breaking, transport direction and available sediment.
# ==========================================================================

# This helper computes powers, e.g. _raise_positive(4,0.5)=2.
# It preserves the original positive-base rule; not a separate physical model.
def _raise_positive(base, exponent):
    if base > 0:
        return math.pow(base, exponent)
    # The original calls PauseRun (GUI/output) and returns 0. Outside this
    # first port's positive-base domain, stop rather than hide that dependency.
    raise ValueError("CEM2D Raise requires a positive base in this port")


# GOAL: calculate how much sand a wave wants to move past one shoreline border.
# Paper Section 2, Eq. (1): use the wave height and angle AT BREAKING,
# not just the offshore values. First we transform the offshore wave.
# Example: offshore wave height=1 m, period=8 s, relative angle=30 degrees.
# As water gets shallow, wave speed and direction change; height may change too.
# We keep trying smaller water depths until the code's breaking rule is met.
# Then we use the resulting height and angle in the sediment formula.
# i identifies the border; the two list arguments receive calculated results.
# No need to memorize the intermediate wave formulas before understanding this flow.
def sed_trans(i, shore_angle, max_t, wave_angle, period, offshore_wave_height,
              time_step_value, angle_1, volume_across_border):
    """Port SedTrans for finite, positive wave heights/periods.

    Angles are radians; period is seconds; height is metres; timestep is days.
    Updates the supplied arrays in place, including the original i == 1 rule.
    A shadow-angle early return leaves both arrays untouched. Transport direction
    is handled elsewhere in CEM2D; this routine returns a magnitude in the array.
    """
    # Check valid inputs: math.isfinite rejects infinity and NaN.
    # Wave height and period must be positive. raise ValueError stops invalid cases.
    if not (math.isfinite(period) and period > 0 and
            math.isfinite(offshore_wave_height) and offshore_wave_height > 0 and
            math.isfinite(wave_angle) and math.isfinite(shore_angle)):
        raise ValueError("Finite angles and positive finite height/period required")

    # Start the trial at water depth=3*offshore wave height (e.g. 1 m -> 3 m).
    # This is an arbitrary starting depth, not a reading from the DEM.
    # Try shallower depths in steps of 0.2 m.
    # k_break=0.4: break when wave height exceeds 40% of the depth.
    # rho is water density (1020 kg/m^3). Keep the original coefficient.
    depth = 3 * offshore_wave_height
    refract_step = 0.2
    k_break = 0.4
    rho = 1020.0

    # Subtract local coast orientation from the incoming wave direction.
    # Example: wave angle=50 degrees, coast angle=20 -> relative angle=30 degrees.
    angle_deep = wave_angle - shore_angle
    # A special flag forces the trial offshore angle to 45 degrees.
    # The transport factor sin(a)*cos(a) peaks at 45 degrees for fixed Hb;
    # this flag is a numerical rule, not a guarantee of the offshore maximum.
    if max_t == "y":
        angle_deep = PI / 4.0
    # If the wave is nearly parallel to the coast (about 89.55 degrees), skip it.
    # return exits this function without changing the result lists.
    if angle_deep > 0.995 * PI / 2.0 or angle_deep < -0.995 * PI / 2.0:
        return

    # Deep-water wave speed c0=g*T/(2*pi), in m/s.
    # Deep-water wavelength L0=c0*T, in metres.
    # For T=8 s: c0 is about 12.49 m/s and L0 about 99.9 m.
    c_deep = G * period / (2.0 * PI)
    l_deep = c_deep * period
    # while True repeats until a break command is reached.
    while True:
        # Wavelength L in the trial water depth h:
        # L=L0*tanh(((2*pi/T)^2*h/g)^0.75)^(2/3).
        # tanh is a standard calculator function (hyperbolic tangent).
        # This approximation gives shorter wavelengths as the water gets shallower.
        # The paper describes wave transformation; these specific steps come from code.
        wave_length = l_deep * _raise_positive(math.tanh(_raise_positive(
            _raise_positive(2.0 * PI / period, 2) * depth / G, 0.75)), 2.0 / 3.0)
        # Wave speed c=L/T. Example L=40 m, T=8 s -> c=5 m/s.
        # kh=2*pi*h/L is a dimensionless relative-depth quantity.
        c = wave_length / period
        kh = 2 * PI * depth / wave_length
        # n relates the speed of wave energy to the speed of an individual crest.
        # sinh is hyperbolic sine; this formula comes from linear wave theory.
        n = 0.5 * (1 + 2.0 * kh / math.sinh(2.0 * kh))
        # Refraction (Snell's law): sin(new angle) = (c/c0)*sin(old angle).
        # Example: speed falls by half, old angle=30 degrees, sin(30)=0.5.
        # Then sin(new angle)=0.25, so asin(0.25)=14.5 degrees.
        # The wave turns toward the shore-normal direction.
        angle = math.asin(c / c_deep * math.sin(angle_deep))
        # Store that angle in the output list at border i.
        angle_1[i] = angle
        # Shoaling/refraction: adjust wave height using energy-flux conservation.
        # The power 0.5 means square root. H=H0*sqrt(c0*cos(a0)/(2*n*c*cos(a))).
        # As speed and angle change, this computes the new height.
        wave_height = offshore_wave_height * _raise_positive(
            c_deep * math.cos(angle_deep) / (c * 2.0 * n * math.cos(angle)), 0.5)
        # Breaking test: if H=0.6 m and depth=1 m, 0.6>0.4*1, so stop.
        # Also stop at depth <=0.2 m even if the breaking condition was not met.
        # The calculated height/angle at loop exit are used in Eq. (1).
        if wave_height > depth * k_break or depth <= refract_step:
            break
        # If not yet stopped, reduce depth by 0.2 m and calculate again.
        depth -= refract_step

    # PAPER EQ. (1): Qs = K * Hb^2.5 * sin(alpha_b) * cos(alpha_b).
    # Hb = breaking wave height (wave_height); alpha_b = phi_b - theta (angle).
    # K is the calibration factor; code uses 1.1*rho*G^1.5.
    # A bigger wave moves more sand. If Hb doubles, Hb^2.5 grows by ~5.66.
    # At angle=0, sin(0)=0 -> no alongshore transport.
    # At angle=45 degrees, sin(45)*cos(45)=0.5.
    # These angle examples assume the SAME breaking height.
    # Multiply Qs by the timestep to get the moved volume in the model.
    # abs(-100)=100: store only the amount; left/right is decided elsewhere.
    # The paper defines Qs in m^3/day; check the original coefficient and units
    # before using it for calibrated physical predictions in Bangladesh.
    volume_across_border[i] = abs(1.1 * rho * _raise_positive(G, 3.0 / 2.0) *
        _raise_positive(wave_height, 2.5) * math.cos(angle) * math.sin(angle) *
        time_step_value)
    # Border 0 uses the same amount as border 1 in the original code.
    if i == 1:
        volume_across_border[0] = volume_across_border[1]


# GOAL: decide which way sand goes, which shoreline angle to use,
# and whether a wave reaches the border before applying Eq. (1).
# Paper Sections 2-3: central/upwind finite differences and wave shadowing.
def determine_sed_transport(s):
    """Original DetermineSedTransport, lines 13132–13243."""
    # a=segment angle list, up=method list, shadow=blocking flag list.
    # direction records 'r' or 'l' for each shoreline border.
    a, up, shadow = s.ShorelineAngle, s.UpWind, s.InShadow
    direction = s.DirectionAcrossBorder
    used = 0.0
    # For each border, start with normal transport (max_t='n').
    for i in range(1, s.TotalBeachCells):
        max_t = "n"
        # Compare the wave angle and coast angle. Positive difference -> right.
        # Otherwise -> left. nxt/last are offsets (+1 or -1) to nearby entries.
        # The correction accounts for which side of the border is the source.
        if s.WaveAngle - a[i] > 0:
            cell, nxt, last, correction = i, 1, -1, 0
            direction[i] = "r"
        else:
            cell, nxt, last, correction = i + 1, -1, 1, -1
            direction[i] = "l"
        # Only a source that receives waves ('n' = not shadowed) can move sediment.
        if shadow[cell] == "n":
            # If nearby exposed points change from central to upwind, turn on
            # the original maximum-transport flag. That flag is used in sed_trans.
            if ((up[cell] == "d" and up[cell + nxt] == "u" and shadow[cell + nxt] == "n")
                    or (up[cell + last] == "u" and up[cell] == "d" and shadow[cell + last] == "n")):
                max_t = "y"
            # Assume transport is allowed. If the next cell is shadowed, use upwind;
            # if the upstream cell is shadowed and upwind is needed, block transport.
            do_flux = True
            local = up[cell]
            if shadow[cell + nxt] == "y":
                local = "u"
            if shadow[cell + last] == "y" and local == "u":
                do_flux = False
            # 'u' uses a segment on the upstream side; 'd' uses the local segment.
            # These indexing rules choose the shoreline angle used in Eq. (1).
            if local == "u":
                used = a[cell + last + correction]
            elif local == "d":
                used = a[cell + correction]
            # If the chosen angle is beyond +/-90 degrees, suppress this flux.
            if abs(used) > PI / 2.0:
                do_flux = False
            # Now call sed_trans with the selected angle and wave data.
            # It writes the volume magnitude into s.VolumeAcrossBorder.
            if do_flux:
                sed_trans(i, used, max_t, s.WaveAngle, s.Period, s.OffShoreWvHt,
                          s.TimeStepValue, s.Angle_1, s.VolumeAcrossBorder)
    # Fill the end directions by copying the nearest computed direction.
    direction[0] = direction[1]
    direction[s.TotalBeachCells - 1] = direction[s.TotalBeachCells - 2]


# GOAL: look at the two sides of one cell and classify sand movement.
# Imagine three boxes in a row: left | middle | right.
# r,r: sand passes to the right (R); l,l: passes left (L).
# r,l: both sides send sand INTO the middle (C, convergence).
# l,r: both sides send sand OUT of it (D, divergence).
def flow_in_cell(s):
    """Original FlowInCell, lines 13381–13453."""
    # A dictionary maps a pair of direction letters to a flow type.
    # Example: directions[("r","l")] gives "C".
    directions = {("r", "r"): "R", ("r", "l"): "C",
                  ("l", "r"): "D", ("l", "l"): "L"}
    d, f = s.DirectionAcrossBorder, s.FlowThroughCell
    total = 0.0
    for i in range(1, s.TotalBeachCells + 1):
        # get(key,default) returns the dictionary value, or the default if missing.
        # The key is the direction of the left border i-1 and right border i.
        f[i] = directions.get((d[i - 1], d[i]), f[i])
        # Add the sediment thickness to a running total (original unused calculation).
        total += s.TElevationCS[s.X[i]][s.Y[i]]
    # The first cell uses the last/first border pair, as in the original.
    f[0] = directions.get((d[s.TotalBeachCells - 1], d[0]), "R")


# GOAL: estimate how much depth of sediment could be available to move.
# Paper Section 2, Fig. 2: depth of closure (DoC) is the assumed point
# where the straight shoreface meets the continental shelf.
# It is not the actual local water depth or a measured breaking depth.
# This is a geometric assumption to review before adapting the model.
def _effective_depth(s, i):
    # Compute reference shelf depth at the current y position, just as load_dem.
    s.Depth = s.InitialDepth + ((s.Y[i] - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    # Find the intersection distance using the two slope values and local angle.
    # cos(theta) projects the shoreface direction onto the y axis.
    # The denominator is the difference of the projected slopes.
    s.Distance = _divide(s.Depth, s.ShorefaceSlope - s.ShelfSlope * math.cos(s.ShorelineAngle[i]))
    # Convert the projected distance to a row number by dividing by cell width.
    s.Yintercept = s.Y[i] + s.Distance * math.cos(s.ShorelineAngle[i]) / s.CellWidth
    # Use that row to compute the effective depth; enforce a 10 m default minimum.
    s.DepthEffective = s.InitialDepth + ((s.Yintercept - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    if s.DepthEffective < s.DepthShoreface:
        s.DepthEffective = s.DepthShoreface


# GOAL: do not let the calculated transport remove unlimited sand.
# Example: a cell has an allowance of 100 m^3. Waves demand 80 to the
# right and 120 to the left. Demand=200 > 100, so scale to 40 and 60.
# This is the original depth-based transport limiter, not a new CERC formula.
def fix_flow(s):
    """Original FixFlow, lines 13455–13838: preserve all three sweep directions."""
    # volume=desired transport; actual=allowed transport (both lists).
    n = s.TotalBeachCells
    actual, volume = s.ActualVolumeAcross, s.VolumeAcrossBorder
    # First copy the desired amounts into the actual amounts.
    for i in range(n):
        actual[i] = volume[i]
    # The outer loop chooses D, then R, then L; each has its own scanning order.
    # range(1,n) visits increasing i; range(n-1,0,-1) visits decreasing i.
    for kind, indices in (("D", range(1, n)), ("R", range(1, n)), ("L", range(n - 1, 0, -1))):
        for i in indices:
            # Calculate the depth allowance at this point, even if its flow type differs.
            _effective_depth(s, i)
            # continue skips the rest of this iteration and goes to the next point.
            if s.FlowThroughCell[i] != kind:
                continue
            # Both wet/dry branches in the C# source compute the same amount.
            # This line checks a neighbouring cell's index; its returned value is unused.
            _grid_at(s.AboveWater, s.XBehind[i], s.YBehind[i])
            # Allowance = square area * effective depth (m^3).
            # Example W=100, depth=10 -> 100*100*10=100,000 m^3.
            amount = s.CellWidth * s.CellWidth * s.DepthEffective
            # D: sum the desired outgoing left and right volumes.
            if kind == "D":
                total = volume[i - 1] + volume[i]
                if total <= amount:
                    actual[i], actual[i - 1] = volume[i], volume[i - 1]
                # If the sum exceeds the allowance, multiply each desired share by allowance.
                # The two scaled amounts add up to the allowable total.
                if total > amount:
                    actual[i] = volume[i] / total * amount
                    actual[i - 1] = volume[i - 1] / total * amount
            # R: sand arriving from the left plus the cell's allowance can go right.
            # Example incoming=20, allowance=100, demand=150 -> allowed outgoing=120.
            elif kind == "R":
                if actual[i - 1] + amount >= volume[i]:
                    actual[i] = volume[i]
                if actual[i - 1] + amount < volume[i]:
                    actual[i] = actual[i - 1] + amount
            # L: apply the same limit in the opposite direction.
            else:
                if actual[i] + amount >= volume[i - 1]:
                    actual[i - 1] = volume[i - 1]
                if actual[i] + amount < volume[i - 1]:
                    actual[i - 1] = actual[i] + amount
    # Keep the original end-border convention (border 0 copies desired border 1).
    actual[0] = volume[1]


# ==========================================================================
# 5. MORPHOLOGICAL UPDATE AND SEDIMENT BALANCE
# Flux convergence/divergence, elevation, slope redistribution and optional sources/sinks.
# ==========================================================================

# GOAL: turn the sand gained or lost by a shoreline cell into height change.
# Paper Eq. (2) was for horizontal fill in old CEM.
# CEM2D changes the height instead (Section 3). See the example below.
def adjust_shore(s, i):
    """Original AdjustShore, lines 18240–19985, numerical portion only."""
    # a=allowed border volumes, vi=volume in, vo=volume out.
    a, vi, vo = s.ActualVolumeAcross, s.VolumeIn, s.VolumeOut
    # For a nonzero shoreline index, read its flow type (R,L,C,D).
    if i != 0:
        kind = s.FlowThroughCell[i]
        # L: sand enters from border i and leaves from border i-1.
        if kind == "L":
            vi[i], vo[i] = a[i], a[i - 1]
        # C: both borders bring sand in. Store outflow as negative so subtraction
        # adds the two incoming quantities.
        elif kind == "C":
            vi[i], vo[i] = a[i], -a[i - 1]
        # D: both borders remove sand. Store inflow as negative so both are losses.
        elif kind == "D":
            vi[i], vo[i] = -a[i - 1], a[i]
        # R: sand enters from border i-1 and leaves from border i.
        elif kind == "R":
            vi[i], vo[i] = a[i - 1], a[i]
        # If the flow type is unknown, maintain the original diagnostic counter.
        elif s.counter == 0:
            s.FlowZeroCount = 0
        elif s.counter == 1:
            s.FlowZeroCount += 1
    # PAPER EQ. (2): old CEM used delta_F = Qs_net*dt/(W^2*D_i).
    # F is filled fraction (0 to 1), W is cell width, D_i is closure depth.
    # CEM2D instead calculates delta_z=(V_in-V_out)/W^2, in metres.
    # Example: W=100 m, in=600 m^3, out=100 m^3.
    # Net gain=500 m^3; height gain=500/10,000=0.05 m (5 cm).
    # If net gain is negative, height falls. dt is already in V_in and V_out.
    # The old name delta_area is misleading: this is a height change, not an area.
    # VolumeChange temporarily stores metres, not m^3, until volume_recal.
    delta_area = (vi[i] - vo[i]) / (s.CellWidth * s.CellWidth)
    # Find this shoreline point's grid coordinates (s.X[i],s.Y[i]).
    # += means add to the previous stored value; several changes can accumulate.
    s.VolumeChange[s.X[i]][s.Y[i]] += delta_area
    # Diagnostic DeltaArea.out writing is outside the numerical port.


# GOAL: apply the height calculation to all shoreline cells.
def transport_sediment_sweep(s, draw=rand_zero_to_one):
    """Original TransportSedimentSweep(); ErodeTheBeach is an empty method."""
    # Randomly choose left-to-right or right-to-left order.
    # A conditional expression chooses one of two range objects.
    order = (range(s.TotalBeachCells) if draw()*2 > 1
             else range(s.TotalBeachCells-1, -1, -1))
    for i in order:
        # Call adjust_shore once for each index in that order.
        adjust_shore(s, i)


# GOAL: apply all accumulated changes to the real sediment columns.
# Paper Section 3: after Eq. (1) flux, update volume and surface elevation.
def volume_recal(s):
    """Original VolumeRecal, lines 12822–12994, numerical portion only."""
    # area is the cell's horizontal area. W=100 -> area=10,000 m^2.
    area = s.CellWidth * s.CellWidth
    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            # Convert height change back to volume. Example 0.05*10,000=500 m^3.
            # x *= area means x = x*area.
            s.VolumeChange[x][y] *= area
            # Add 500 m^3 to the old volume. Example 60,000 -> 60,500.
            # Divide by area -> new sediment thickness 6.05 m instead of 6 m.
            s.Volume[x][y] += s.VolumeChange[x][y]
            s.TElevationCS[x][y] = s.Volume[x][y] / area
            # Add shelf-base height. With base=20 m, surface becomes 26.05 m.
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            # Compare with water level on the same ruler; update the land/water flag.
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
    # Erase the change table after applying it, so the same sand is not added twice.
    _clear_grid(s.VolumeChange)


# GOAL: update elevations and volumes after sand slides downhill.
# This is the same bookkeeping idea as volume_recal, for the slope process.
def depth_elevation(s):
    """Original DepthElevation, lines 12995–13039."""
    area = s.CellWidth * s.CellWidth
    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            # Add the height gained/lost by redistribution, not by alongshore waves.
            # If it would make sediment thickness negative, set it to zero.
            s.TElevationCS[x][y] += s.SedimentChange[x][y]
            if s.TElevationCS[x][y] < 0:
                s.TElevationCS[x][y] = 0
            # Update surface height, sediment volume and wet/dry flag again.
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            s.Volume[x][y] = s.TElevationCS[x][y] * area
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
    # Clear these slope-change values before the next redistribution pass.
    _clear_grid(s.SedimentChange)


# GOAL: move sand from a high square to nearby low squares if too steep.
# Paper Section 3, Eq. (3), Fig. 6. Example: one square is 5 m high,
# its neighbour is 2 m high. Drop=3 m over 100 m -> slope=0.03.
# The code's critical drop is 1.01 m, so the slope is too steep.
# Moving sand down lowers the high square AND raises the low square.
# This is a simple slope-based rule, not a calculation of currents.
def _landslide_cell(s, x, y):
    # Preserve the original three-neighbour loop (the fourth stays zero).
    # List four neighbouring coordinates: up, right, down, left.
    # Example (3,4) -> (3,5),(4,4),(3,3),(2,4). No diagonal cells.
    neighbors = ((x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y))
    # Make four slots for height difference and allowed transfer.
    height = [0.0] * 4
    stable = [0.0] * 4
    # Important original-code limitation: range(3) gives 0,1,2 only.
    # The fourth (left) slot stays zero. Paper describes orthogonal neighbours.
    # Do not silently fix this; investigate directional bias for the thesis.
    for n in range(3):
        nx, ny = neighbors[n]
        # Subtract neighbour height from centre height. max(0,...) ignores uphill.
        # Example centre=5, neighbour=2 -> 3 m; neighbour=6 -> 0 m.
        height[n] = max(0.0, s.TElevationDomain[x][y] - s.TElevationDomain[nx][ny])
        # PAPER EQ. (3): height drop / cell width > critical slope m_cr.
        # At W=100 m, the fixed 1.01 m threshold means m_cr=0.0101.
        # Example drop=3: excess=3-1.01=1.99 m, stable=1.99/2=0.995 m.
        # Why divide by 2? Moving 0.995 m lowers one equal-area cell and raises
        # the other by 0.995 m, reducing their height difference by 1.99 m.
        # The later code can move less than this amount in one pass.
        # If drop=0.8 m, max(0,...) gives zero, so no transfer.
        # The threshold is hard-coded in metres, not scaled by W. Review for BaCEM.
        stable[n] = max(0.0, (height[n] - 1.01) / 2)
    # Sum the three allowances; [:3] means entries 0 through 2.
    # available is half the largest height drop. Example drop=3 -> available=1.5.
    total = sum(stable[:3])
    available = max(height) / 2
    # Start all transfer amounts and the total moved amount at zero.
    change = [0.0] * 4
    count = 0.0
    # Divide each neighbour's allowance by the total to get its share in percent.
    # Example allowances 0.4 and 0.6 -> shares 40% and 60%.
    for n in range(3):
        percent = _divide(stable[n], total) * 100
        # If total=0, _divide gives NaN (undefined), so set percentage to zero.
        if math.isnan(percent) or height[n] == 0:
            percent = 0.0
        # Choose the smaller of the share-based transfer and the allowance.
        # For the one-neighbour 3 m example, share=100%, available=1.5,
        # so min(1.5/2,0.995)=0.75 m moves in this pass, not 0.995 m.
        # Repeat passes gradually reduce the excessive slope.
        change[n] = min((percent / 100 * available) / 2, stable[n])
        count += change[n]
    # Subtract the sum of all transfers from the centre. Add each to its neighbour.
    # Example centre loses 0.75 m, neighbour gains 0.75 m.
    # Since the cells have the same area, this transfer conserves their total sand.
    # enumerate gives index and value together: (0,first neighbour), (1,second)...
    s.SedimentChange[x][y] -= count
    for n, (nx, ny) in enumerate(neighbors):
        s.SedimentChange[nx][ny] += change[n]


# GOAL: decide WHEN to run the downhill redistribution and WHERE to run it.
# Paper Section 3: both threshold and frequency influence the model results.
def oops_im_landsliding(s):
    """Original OopsImLandsliding, lines 12222–12718."""
    # Run every 10 steps (0,10,20,...), and make two sweeps each time.
    # % gives remainder; counter%10==0 means an exact multiple of 10.
    if s.counter % 10 == 0:
        for repeat in range(2):
            # Visit the interior cells, leaving two rows/columns at the edges.
            for x in range(2, s.pbEnd - 2):
                for y in range(2, s.ymax - 2):
                    _landslide_cell(s, x, y)
                # Apply changes after each column is processed, not after the whole grid.
                # This ordering matters: later columns see earlier updates.
                # It is an original numerical feature to consider when investigating bias.
                depth_elevation(s)


def shoreline_landslide(s):
    """Original ShorelineLandslide (unused in main loop), lines 12719–12821."""
    # Alternative routine, not called by the main model: only use shoreline cells.
    for i in range(1, s.TotalBeachCells - 1):
        _landslide_cell(s, s.X[i], s.Y[i])
    depth_elevation(s)


# Optional source (not called by the baseline step): add sediment at chosen cells.
def do_source(s):
    """Original DoSource, lines 21101–21158 (optional process)."""
    # Scan every configured source and find matching shoreline coordinates.
    for j in range(s.NumSources):
        for i in range(s.MaxBeachLength):
            if s.X[i] == s.SourceX[j]:
                # Column mode adds 0.001 m^3; point mode adds 5*cell area in m^3.
                if s.ColumnSources == 1:
                    s.Volume[s.X[i]][s.Y[i]] += 0.001
                elif s.Y[i] == s.SourceY[j]:
                    s.Volume[s.X[i]][s.Y[i]] += 5 * s.CellWidth * s.CellWidth


# Optional sink (not called by the baseline step): remove sediment.
def do_sink(s, draw=rand_zero_to_one):
    """Original DoSink(), optional and inactive in CEMmain()."""
    # Exit if disabled, or if the random draw exceeds the chosen chance.
    if s.HaveSinks == 0 or draw() > s.Sinkiness:
        return
    # For a matched column (or specific point), set the sediment volume to zero.
    for j in range(s.NumSinks):
        for i in range(s.MaxBeachLength):
            if s.X[i] == s.SinkX[j] and (s.ColumnSinks == 1 or s.Y[i] == s.SinkY[j]):
                s.Volume[s.X[i]][s.Y[i]] = 0.0


# ==========================================================================
# 6. NUMERICAL MODEL STRUCTURE
# The actual order of operations within one morphology step.
# ==========================================================================

# READ THIS FUNCTION FIRST TO SEE THE WHOLE MODEL.
# It performs one numerical step after the wave has been chosen.
# The overall logic is: water level -> shoreline -> wave effect -> sand flux
# -> height change -> slope redistribution -> next step.
# Each called function is explained in the earlier numbered sections.
def advance_morphology(s, draw=rand_zero_to_one):
    """One numerical morphology step, in the original order.

    Wave forcing is already selected by the simulation driver. Returns False
    if the original shoreline search terminates before sediment transport.
    """
    # STEP 1: keep the old sediment volume and clear the current change table.
    # Example: save 60,000 m^3 as PreviousVolume before applying this step.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            s.PreviousVolume[x][y] = s.Volume[x][y]
            s.VolumeChange[x][y] = 0.0
    # STEP 2: if tides are on, advance to the next entry of the water-level list.
    # At the end, reset the index to 0 (the original holds the prior level on
    # that reset step). If tides are off, use reference level zero.
    if s.DoTides == 1:
        s.WLCount += 1
        if s.WLCount > len(s.WLArray)-1:
            s.WLCount = 0
        else:
            s.WaterLevel = s.WLArray[s.WLCount]
    else:
        s.WaterLevel = 0.0
    # Add the current sea-level-rise offset. After the list finishes,
    # use the final prescribed rise from s.SLR.
    if s.DoSLR == 1:
        s.SLRCount += 1
        if s.SLRCount > len(s.SLRArray)-1:
            s.WaterLevel += s.SLR
        else:
            s.WaterLevel += s.SLRArray[s.SLRCount]
    # STEP 3: copy the side boundaries and reset old shoreline search results.
    periodic_boundary_copy(s)
    zero_vars(s)
    s.FellOffArray, s.FindStart = "y", 1
    s.FellOffRockArray, s.FindRockStart = "y", 0
    # STEP 4: find land/water and trace the coastline again.
    # The shoreline can move because heights or water level changed.
    # find_beach_cells uses grid.py; you do not need to study its detailed search.
    if s.DoTides == 1:
        find_tide_beach(s)
    # If the search fails, retry from another column.
    # If the start goes too far, return False to stop this step.
    while s.FellOffArray == "y":
        if s.DoTides == 1:
            find_tide_beach_cells(s, s.FindStart)
        else:
            find_beach_cells(s, s.FindStart)
        s.FindStart += s.FindCellError
        if s.FindStart > s.pbEnd//2:
            return False
    # STEP 5: identify blocked waves and measure the local shoreline angle.
    shadow_sweep(s)
    determine_angles(s)
    # STEP 6: calculate wanted sediment movement (Eq. 1).
    # Classify which way it flows and limit it to the depth-based allowance.
    determine_sed_transport(s)
    flow_in_cell(s)
    fix_flow(s)
    # STEP 7: estimate shoreface extent; calculate each cell's gain/loss in height
    # (CEM2D's vertical version of the old CEM Eq. 2).
    find_average_shoreface(s)
    transport_sediment_sweep(s, draw)
    # STEP 8: update actual heights/volumes and move excess steep-slope sand (Eq. 3).
    # Example: a cell gains 5 cm from waves, then shares sand with lower neighbours.
    # The next step uses this changed surface, not the original DEM.
    volume_recal(s)
    oops_im_landsliding(s)
    # True means this step finished successfully. engine.py manages time/reporting.
    return True


# Software entry point: calls the driver in engine.py. Skip for physics.
def advance_wave_cycle(s, draw=rand_zero_to_one, report=None):
    """Compatibility entry point; the software driver lives in engine.py."""
    # Import here to avoid the two files importing each other during startup.
    # "as run_cycle" simply gives the imported function a shorter local name.
    from .engine import advance_wave_cycle as run_cycle
    return run_cycle(s, draw, report)
