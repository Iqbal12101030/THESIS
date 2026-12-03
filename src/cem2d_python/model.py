# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
# License: ../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt
"""CEM2D scientific foundation — primary research and modification file.

Study the six groups in order. All active physics and the numerical sequence
are here; storage, grid tracing, file input and run management are delegated.
This is the original reference physics, not yet Bangladesh-specific.
Arrays use [x][y]; the computational domain includes periodic padding.
"""

# HOW TO READ THE CODE
# 1. Read the comment immediately above a line, then the line itself.
# 2. Work through the example by substituting numbers into the variables.
# 3. Read "Model:" to understand why CEM2D needs the operation.
# Start with advance_morphology in Section 6 to see the whole model.
# The examples are for learning only; none changes the simulation settings.
# Paper: Leach et al. (2021), CEM2D V1.1, DOI 10.5194/gmd-14-5507-2021.
# Paper Eq. (1) = alongshore transport; Eq. (2) = old CEM's filled fraction;
# Eq. (3) = the condition for downhill sediment redistribution.
# Eq. (4) measures parameter sensitivity (Section 4.4); it is not a
# simulation equation and has not been implemented in this file.
#
# import math loads Python's built-in mathematics library.
# For example, math.sin(PI/2) is approximately 1, and math.sqrt(4) is 2.
# import struct loads a library used here to reproduce numerical precision.
import math
import struct

# Supporting functions remain available here for existing callers and tests.
# from .grid import ... loads named functions from grid.py in this folder.
# The dot means the same Python package, not an external library.
# The parentheses let the import continue onto multiple lines.
# _grid_at reads a grid cell; _clear_grid resets a table to zero;
# zero_vars resets shoreline work lists; find_* functions locate cells.
# Model: these helpers handle the grid search, not the transport equation.
# You can study their inputs/outputs here without studying their internals.
from .grid import (
    _grid_at, _clear_grid, zero_vars, find_beach_cells,
    find_tide_beach_cells, find_rock_cells, find_next_cell,
    find_next_tide_cell, find_next_rock_cell,
)
# allocate_arrays creates the storage tables in state.py.
# real_wave_in loads wave records using io.py. Both are supporting functions.
from .state import allocate_arrays
from .io import real_wave_in

# Preserve CEM2D's original numerical constants.
# PI is a variable storing the original numerical value of pi.
# Python trigonometric functions use radians, so 180 degrees = PI radians.
PI = 3.141592654
# G is gravity, approximately 9.81 m/s^2.
# Read from the innermost operation outward:
# struct.pack("f", 9.81) represents 9.81 as a 32-bit floating-point number.
# struct.unpack("f", ...) reads it back as a tuple with one element.
# [0] takes that first element (about 9.8100004196).
# Model: keep the rounding used in the original calculation of Eq. (1).
# You do not need to study binary formats to change coastal physics.
G = struct.unpack("f", struct.pack("f", 9.81))[0]


# ==========================================================================
# 1. DOMAIN, PARAMETERS AND INITIAL CONDITIONS
# Physical defaults, shelf/shoreface geometry and periodic lateral boundaries.
# ==========================================================================

# A function is defined with def name(arguments):. Its indented code runs
# only when the function is called. Here xmax and ymax are the number of
# real columns and rows, not distances in metres. The remaining arguments
# have default values. Example: create_state(10,5) sets cell_width=100,
# initial_depth=10, and init_beach=25 unless other values are supplied.
# Model: create the starting domain and physical settings (paper Sec. 4.1).
def create_state(xmax, ymax, cell_width=100, initial_depth=10, init_beach=25):
    """Allocate the original grid and shoreline arrays without Windows Forms."""
    # SimpleNamespace is a built-in Python container of named values.
    # Example: a = SimpleNamespace(height=2) means a.height returns 2.
    # We use s in the same way. It will hold the entire model's current state:
    # grid dimensions, water level, sediment volumes, angles, etc.
    # When a function receives s, it can change its stored values.
    from types import SimpleNamespace
    # if tests a condition. "or" means either condition may be true.
    # If xmax=4 or ymax=3, raise ValueError stops with the message below.
    # Model: reject tiny grids where the original neighbour searches may fail.
    if xmax < 6 or ymax < 5:
        raise ValueError("Grid is too small for CEM2D boundary/search routines")
    # The right-hand side creates the container. The left-hand s stores it.
    # xmax=xmax means store the input xmax under the name xmax inside s.
    # For example, if xmax=10, then s.xmax=10 and s.pbEnd=2*10=20.
    # Why double? The model copies strips of the coast to its left/right sides.
    # These copied columns allow a periodic boundary (paper Sec. 4.1).
    s = SimpleNamespace(xmax=xmax, ymax=ymax, pbEnd=2*xmax,
                        # // is integer floor division: 11//2=5, not 5.5.
                        # With xmax=10, xDisplayStart=5 and xDisplayEnd=15 (excluded).
                        # Real columns are 5..14 inside the 20-column computational grid.
                        xDisplayStart=xmax//2, xDisplayEnd=(3*xmax)//2,
                        # MaxBeachLength reserves xmax*ymax slots for tracing shoreline points.
                        # CellWidth stores W, the width of one square cell (m). W=100 gives
                        # an area of 100*100=10,000 m^2. See paper Eq. (2), Sec. 4.1 and Fig. 4.
                        MaxBeachLength=xmax*ymax, CellWidth=cell_width,
                        # InitialDepth stores the reference shelf depth (m).
                        # InitBeach stores a reference y row index, not a distance in metres.
                        # They are used below to calculate depth at other rows.
                        InitialDepth=initial_depth, InitBeach=init_beach,
                        # DepthShoreface=10 is the minimum depth imposed by the code (m).
                        # Slope means vertical rise or fall divided by horizontal distance.
                        # ShelfSlope=0.1 means 10 m of depth change over 100 m horizontally.
                        # ShorefaceSlope=0.01 means 1 m over 100 m. These are ratios, not degrees.
                        # Paper Sec. 4.1 gives these settings for the idealized coast.
                        DepthShoreface=10, ShelfSlope=0.1, ShorefaceSlope=0.01,
                        # WDThreshold=0.005 is a 5 mm extra height used in the wet/dry test.
                        # maxDomainDepth will store a vertical reference offset after DEM loading.
                        # WaterLevel=0 initially means the reference sea level.
                        WDThreshold=0.005, maxDomainDepth=0.0, WaterLevel=0.0,
                        # MaxDist caps the estimated shoreface length at 50 cells.
                        # ShadowYMax sets the upper row limit for the wave-blocking search.
                        # ShadowStepDistance=0.2 moves the search 0.2 cell widths per trial.
                        MaxDist=50, ShadowYMax=ymax, ShadowStepDistance=0.2,
                        # These three start at zero: number of traced beach/rock points and steps.
                        TotalBeachCells=0, TotalRockCells=0, counter=0,
                        # Software bookkeeping: count unclassified flow, report every 3650 steps,
                        # and autorestart=0 disables automatic restart.
                        FlowZeroCount=0, Resuldata_freq=3650, autorestart=0,
                        # Restart_count identifies a run. NextX/NextY store the next searched cell;
                        # BehindX/BehindY store a corresponding cell behind it.
                        Restart_count=1, NextX=0, NextY=0, BehindX=0, BehindY=0,
                        # The same temporary coordinates for the optional rock shoreline.
                        NextRockX=0, NextRockY=0, BehindRockX=0, BehindRockY=0,
                        # "\0" is the null character, used as an initial marker (not the string "0").
                        # The grid search later sets flags such as "y" or "n".
                        FellOffArray="\0", FellOffRockArray="\0",
                        # NumSources and NumSinks count places where sand is added or removed.
                        # ColumnSources and ColumnSinks select an entire column rather than a point.
                        NumSources=0, ColumnSources=0, NumSinks=0,
                        # HaveSinks is an on/off flag; Sinkiness is the chance of activating a sink.
                        # Model: these are optional processes, not called by the normal timestep.
                        ColumnSinks=0, HaveSinks=0, Sinkiness=0.0,
                        # Temporary results start at 0: depth and distance (m), an intersection
                        # position in grid rows, and the resulting effective sediment depth (m).
                        Depth=0.0, Distance=0.0, Yintercept=0.0, DepthEffective=0.0,
                        # TimeStepValue is the number of days in the transport calculation.
                        # WaveAngle starts at 0 radians, Period=8 seconds, OffShoreWvHt=1.7 m.
                        # The paper uses a daily timestep, 8 s and 1.7 m (Sec. 4.1-4.2).
                        TimeStepValue=1, WaveAngle=0.0, Period=8.0, OffShoreWvHt=1.7,
                        # WaveIn is an integer telling find_wave_angle where to obtain a wave:
                        # 0=random A/U climate, 1=probability bins, 2=recorded waves, 3=manual.
                        # coastrotation rotates input angles (degrees). Duration controls the number
                        # of morphology steps using the selected wave; Asym controls its direction.
                        WaveIn=3, coastrotation=0.0, Duration=1.0, Asym=0.0,
                        # Highness is the internal cutoff for high-angle waves (approximately 1-U).
                        # The two multipliers allow changing input period/height; 1 leaves them alone.
                        Highness=0.0, waveperiodchange=1.0, waveheightchange=1.0,
                        # Store the incoming angle (degrees), period (seconds) and height (m).
                        WaveAngleIn=0.0, WavePeriodIn=0.0, WaveHeightIn=0.0,
                        # [] is an empty list; "" is empty text. The wave-file reader fills these.
                        # Wavecount tracks the position in the recorded series.
                        Wavecount=0, realWave_Split=[], realWave_Content="",
                        readwavename="", wave_filename="",
                        # These are the wave conditions used when WaveIn=3 (manual input).
                        manual_angle=0.0, manual_period=8.0, manual_height=1.7,
                        # DoTides and DoSLR are flags: 0=disabled, 1=enabled.
                        # WLCount=-1 is the starting list index. Adding 1 on the first step gives 0.
                        # WLArray will hold a list of water-level values; it starts empty.
                        DoTides=0, DoSLR=0, WLCount=-1, WLArray=[],
                        # SLR means sea-level rise; SLRArray stores rise values by step.
                        # SLRCount indexes the list; SLRrate holds the interval in days.
                        SLRCount=-1, SLRArray=[], SLR=0.0, SLRrate=0,
                        # HighWaterHeight stores the rise above low tide (m).
                        # FindStart/FindRockStart store the column where a shoreline search starts.
                        HighWaterHeight=0.0, FindStart=0, FindRockStart=0,
                        # If the search fails, try 5 columns farther along (FindCellError).
                        # StopAfter controls when the run stops. seed is a stored legacy setting;
                        # the default Python random function does not use this field directly.
                        FindCellError=5, StopAfter=0.0, seed=1,
                        # The following values are software clock, output and diagnostic settings.
                        # They are not additional physical laws; you can skip memorizing them.
                        cycle=0.0, time_factor=1.0, save_time=0.0,
                        # saveinterval controls the output clock; hit is a temporary counter;
                        # TotalSediment will sum the volumes in the entire computational grid.
                        saveinterval=1000.0, hit=0, TotalSediment=0.0,
                        # Output filename and yes/no flags for inputs, wave data and DEM saving.
                        wavesavename="", StartFromFile="y", Wavedata="y", SaveDEM=1,
                        # Output frequency, starting step, and image-saving flag.
                        SaveFrequency=3650, StartSavingAt=0, SaveImage=1,
                        # Initial empty totals for measured wet/dry volumes and cell counts.
                        # The Start_ fields hold baseline totals for comparison in reports.
                        Vol_Wet=0.0, Cells_Wet=0.0, Vol_Dry=0.0, Cells_Dry=0.0,
                        Start_Vol_Wet=0.0, Start_Cells_Wet=0.0,
                        Start_Vol_Dry=0.0, Start_Cells_Dry=0.0,
                        # The remaining parameters concern optional rock weathering and overwash
                        # (sand carried over a barrier by water). These processes are inactive in
                        # the normal step; their implementations are in optional.py.
                        NoWeathering=0.0, CliffHeight=0.0, MaxFillCell=1,
                        # Rock fine-material fraction and a large initial distance for beach search.
                        CurrentPercentFine=0.0, BigDistanceToBeach=1000.0*cell_width,
                        # Rock-beach search frequency/radius; OWType selects the overwash method.
                        TimeToSweepFullBeach=50, LookDist=10, OWType=0,
                        # CritBWidth is critical barrier width (m); OWMinDepth is a minimum depth;
                        # OWflag reports whether overwash occurred.
                        CritBWidth=350.0, OWMinDepth=0.01, OWflag=0,
                        # MaxOver limits overwash amount in its own routine; OverwashLimit is
                        # an angle limit in degrees. They are not used by the normal timestep.
                        MaxOver=0.01, OverwashLimit=60.0,
                        # Rock weathering coefficients for slow and fast rock; both start disabled.
                        SlowWeatherCoeff=0.0, FastWeatherCoeff=0.0,
                        # Fine-material fractions and a rock erosion reporting value.
                        # The final parenthesis closes the SimpleNamespace(...) call.
                        PercentFineFast=0.0, PercentFineSlow=0.0, ErosionRatePerYear=0.0)
    # Pass the container s and row count ymax to the function in state.py.
    # It creates the empty 2D grid lists and 1D shoreline lists inside s.
    # For example, s.Volume[2][3] accesses column 2, row 3 (indices start at 0).
    allocate_arrays(s, ymax)
    # return s sends that filled container back to the caller.
    # Model: all following functions receive this same state and update it.
    return s


def load_dem(s, dem):
    """Numerical part of load_DEM(), original lines 3413–3641.

    dem[x][y] contains the signed input elevations, without periodic padding.
    The original fixed filename is replaced by an explicit input argument.
    File writing and GUI updates are kept outside this calculation.
    """
    # s is the model state we just created. dem is the input elevation table.
    # DEM = digital elevation model: +3 means 3 m above reference sea level,
    # -4 means 4 m below it. dem[x][y] reads column x and row y.
    # len(dem) counts columns; len(col) counts rows in one column.
    # any(...) checks each column and returns True if even one has wrong length.
    # != means "not equal". Stop if dimensions do not match s.xmax and s.ymax.
    # Model: every starting elevation must correspond to exactly one real cell.
    if len(dem) != s.xmax or any(len(col) != s.ymax for col in dem):
        raise ValueError("DEM dimensions must match the model domain")
    # s.ymax is the total number of grid rows. y is a loop variable.
    # If s.ymax=5, range(s.ymax-1,-1,-1) becomes range(4,-1,-1).
    # Python gives y the values 4,3,2,1,0; stop=-1 is excluded, step=-1.
    # This visits all rows in decreasing order (not a change in water level).
    for y in range(s.ymax-1, -1, -1):
        # For every y, x takes values from xDisplayStart to xDisplayEnd-1.
        # With start=5,end=15, x=5,6,...,14. These are the real columns.
        # The inner loop runs fully before the outer y moves to the next row.
        # Model: calculate the starting shelf geometry for every real cell.
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # y is the current row; s.InitBeach is the reference row.
            # (y-s.InitBeach)*s.CellWidth turns their row difference into metres.
            # Multiply by ShelfSlope and add the reference depth InitialDepth.
            # Example: y=26, InitBeach=25, W=100, slope=0.1, depth=10 -> 20 m.
            # Store the result in s.Depth. Model: represent a straight sloping shelf.
            s.Depth = s.InitialDepth + ((y-s.InitBeach)*s.CellWidth*s.ShelfSlope)
            # _divide(a,b) divides a by b using the original numerical rules (see Sec. 3).
            # Here a is the calculated depth and b is the difference of the two slopes.
            # Example: 20/(0.01-0.1)=-222.22 m (signed intersection distance).
            s.Distance = _divide(s.Depth, s.ShorefaceSlope-s.ShelfSlope)
            # s.Distance is in metres. Divide by W to express it in grid rows.
            # Add that signed row difference to y and store the intersection position.
            # Model: this is part of the assumed straight-slope geometry (Fig. 2).
            s.Yintercept = y + s.Distance/s.CellWidth
            # max(a,b) returns the larger number, e.g. max(5,10)=10.
            # Store the shelf depth at [x][y], but never less than DepthShoreface.
            s.DepthShelf[x][y] = max(s.Depth, s.DepthShoreface)
    # xDisplayEnd-1 is the last real column; ymax-1 is the last row.
    # Read that cell's shelf depth and store it as maxDomainDepth.
    # Model: use one common offset for elevations on an internal vertical ruler.
    s.maxDomainDepth = s.DepthShelf[s.xDisplayEnd-1][s.ymax-1]
    # Run the same two loops again. This time read the input DEM elevations.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # The input DEM has no copied columns. Convert x back to an input index.
            # Example: x=7 and xDisplayStart=5 -> dem[2][y]. Save the height as elevation.
            elevation = dem[x-s.xDisplayStart][y]
            # If elevation is positive, it is above the reference sea level.
            # The comma assignment sets two values: land height=elevation, water depth=0.
            # Example: +3 -> s.Elevation[x][y]=3, s.WaterDepth0[x][y]=0.
            if elevation > 0:
                s.Elevation[x][y], s.WaterDepth0[x][y] = elevation, 0.0
            # else runs when the if condition was false (elevation <=0).
            # Set land height to zero. Turn negative elevation into positive water depth.
            else:
                s.Elevation[x][y] = 0.0
                # min(a,b) returns the smaller value. For DEM=-4 and shelf depth=10,
                # min(-4*-1,10)=4. For DEM=-12, the depth is capped at 10.
                # Model: the starting sea floor cannot lie below the assumed shelf base.
                s.WaterDepth0[x][y] = min(elevation*-1, s.DepthShelf[x][y])
    # Visit the real cells once more to find the shelf-base height.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # Subtract the local shelf depth from the common offset.
            # Example: offset=30 m, shelf depth=10 m -> base height=20 m.
            # This is the base height measured using the model's shifted vertical ruler.
            s.DomainDepthCS[x][y] = s.maxDomainDepth-s.DepthShelf[x][y]
    # This is a conditional expression: A if condition else B.
    # If autorestart=1, use the first filename; otherwise use the second.
    # f"...{s.Restart_count}..." inserts the run number into the text.
    # Model: this selects an output file only; it does not affect terrain physics.
    s.wavesavename = (f"OUTPUT_FILES/Run_{s.Restart_count}/wavedata.out"
                      if s.autorestart == 1 else "OUTPUT_FILES/wavedata.out")
    # Loop through the real grid again to initialize thickness, volume and height.
    # Paper Sec. 3, Fig. 4(b): CEM2D stores vertical sediment rather than a
    # fraction of a horizontal cell (old CEM's Eq. 2).
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.xDisplayStart, s.xDisplayEnd):
            # Read shelf depth and water depth from the same cell and subtract.
            # Example: shelf depth=10, water depth=4 -> sediment thickness=6 m.
            # DepthShelfMaterial stores sediment below the reference sea level.
            s.DepthShelfMaterial[x][y] = s.DepthShelf[x][y]-s.WaterDepth0[x][y]
            # Add any land height above sea level to that thickness.
            # With land height=0, TElevationCS=6+0=6 m of sediment from the shelf base.
            s.TElevationCS[x][y] = s.DepthShelfMaterial[x][y]+s.Elevation[x][y]
            # Add the thickness to the shelf-base height (DomainDepthCS).
            # With base height=20, TElevationDomain=6+20=26 m on the shifted ruler.
            # It is 4 m below reference sea level (offset=30).
            s.TElevationDomain[x][y] = s.TElevationCS[x][y]+s.DomainDepthCS[x][y]
            # Multiply thickness by width twice to calculate volume (m^3).
            # Example: 6*100*100=60,000 m^3. Store it at Volume[x][y].
            # Model: this lets later fluxes add or remove a known sediment volume.
            s.Volume[x][y] = s.TElevationCS[x][y]*s.CellWidth*s.CellWidth
            # The >= operator compares the surface elevation with the water threshold.
            # Example: surface=26, WaterLevel=0, offset=30, WDThreshold=0.005.
            # 26 >= 30.005 is False; int(False)=0. int(True)=1.
            # Store that 0/1 in AboveWater. 0 means wet, 1 means dry.
            # Model: use the land/water boundary to locate the shoreline (Fig. 5).
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel+s.maxDomainDepth+s.WDThreshold)
    # Call the boundary-copy function below to fill the extra side columns.
    periodic_boundary_copy(s)
    # Now x visits all computational columns (range(pbEnd)), not just real ones.
    for y in range(s.ymax-1, -1, -1):
        for x in range(s.pbEnd):
            # += means add to the old value: TotalSediment = TotalSediment + Volume[x][y].
            # Model: sum starting sediment, including copied padding cells. This is not
            # the total of just the physical domain; be careful in conservation analysis.
            s.TotalSediment += s.Volume[x][y]


def periodic_boundary_copy(s):
    """Original PeriodicBoundaryCopy, lines 4318–4420."""
    # names is a tuple (an ordered group of values in parentheses).
    # Each item is a text label for one grid table in s.
    # Model: the periodic boundary must copy all relevant cell information,
    # not only the elevation. Paper Sec. 4.1 describes periodic side boundaries.
    names = ("AllRock", "TypeOfRock", "PercentFullSand", "PercentFullRock",
             "AboveTideOLD", "AboveWater", "ShorelineCell", "Linear_Shoreline",
             "Age", "Elevation", "Volume", "PreviousVolume", "VolumeChange",
             "DepthShelf", "DepthShelfMaterial", "WaterDepth0", "DomainDepthCS",
             "TElevationCS", "TElevationDomain")
    # [getattr(s,name) for name in names] is a list comprehension.
    # For each name in the tuple, getattr reads that attribute from s.
    # Example: getattr(s,"Volume") gives the same table as s.Volume.
    # grids becomes a list of references to those original tables.
    grids = [getattr(s, name) for name in names]
    # This loop unpacks one (start,stop,offset) triple at a time.
    # Example xmax=10, start=5, end=15:
    # First triple (10,15,-10) copies real columns 10..14 into 0..4.
    # Second triple (5,10,10) copies real columns 5..9 into 15..19.
    # If real columns are A B C D, the padded coast is C D | A B C D | A B.
    for start, stop, offset in ((s.xmax, s.xDisplayEnd, -s.xmax),
                                (s.xDisplayStart, s.xmax, s.xmax)):
        # For the current triple, x runs from start to stop-1.
        # For each x, y visits all rows; grid then takes each table in grids.
        for x in range(start, stop):
            for y in range(s.ymax):
                for grid in grids:
                    # Read grid[x][y] and write it to grid[x+offset][y].
                    # Example: x=12, offset=-10, y=3 copies [12][3] to [2][3].
                    # Model: a process leaving one side can encounter the copied opposite side.
                    # This assumption needs review for an open Bangladesh coastal domain.
                    grid[x + offset][y] = grid[x][y]


# ==========================================================================
# 2. EXTERNAL FORCING
# Prescribed tide/SLR schedules and offshore wave climate selection.
# ==========================================================================

def configure_water_levels(s, low_tide=0.0, high_water_height=0.0,
                           slr=0.0, slr_years=1, step_slr=False):
    """Water-level arrays from initialise(), with the original 4380-step tide."""
    # The function receives s plus optional water-level inputs in metres.
    # DoTides==1 checks whether the tidal mode is enabled (== tests equality).
    # If false, Python skips the whole indented tidal block.
    # Model: prescribe water heights, not tidal currents (paper Sec. 3, 4.3).
    if s.DoTides == 1:
        # Assign the two input values to fields in s: low_tide and the amount of rise.
        # Example low=-0.5 m, high_water_height=1 m -> peak=+0.5 m.
        s.WaterLevel, s.HighWaterHeight = low_tide, high_water_height
        # rate is the number of increasing steps (4380 in the original).
        # inc is how much the water level increases at one step: rise/rate.
        # For a teaching example rate=2 and rise=2 m, inc=1 m per step.
        rate = 4380
        inc = s.HighWaterHeight / rate
        # [0.0] is a list with one zero. Multiplying it by N repeats the zero N times.
        # 2*rate+1 includes the rising part, falling part and shared endpoints.
        # If rate=2, WLArray starts as [0,0,0,0,0]. Actual length is 8761.
        s.WLArray = [0.0]*(2*rate+1)
        # value starts at the current low water level, e.g. 0 m.
        value = s.WaterLevel
        # range(rate+1) gives x=0..rate. x here indexes time, NOT a grid column.
        # In each iteration, save value in WLArray[x], then increase value by inc.
        # With low=0, rate=2, inc=1: entries 0,1,2 become 0,1,2.
        for x in range(rate+1):
            s.WLArray[x] = value
            value += inc
        # The loop just increased value once past the peak; subtract one inc.
        # In the example value was 3 after the loop, now it is 2 again.
        value -= inc
        # range(rate+1,len(WLArray)) visits the remaining time indices.
        # Subtract inc, then store value. Example entries 3,4 become 1,0.
        # Model: a prescribed triangle-shaped tide: [0,1,2,1,0], not a sine tide.
        for x in range(rate+1, len(s.WLArray)):
            value -= inc
            s.WLArray[x] = value
            # len(list)-1 is the last valid index. Force its level to equal low tide.
            # Model: prevents tiny rounding differences at the cycle's end.
            if x == len(s.WLArray)-1:
                s.WLArray[x] = s.WaterLevel
    # This is a separate if, not elif, so sea-level rise can run with tides.
    if s.DoSLR == 1:
        # SLR stores the total chosen rise (m); SLRrate stores the interval in days.
        # Example slr_years=2 -> 2*365=730. Both variables come from inputs.
        s.SLR, s.SLRrate = slr, slr_years*365
        # Reject a zero or negative interval because later division would be invalid.
        if s.SLRrate <= 0:
            raise ValueError("SLR rate must be positive")
        # value starts at zero rise relative to the chosen initial level.
        value = 0.0
        # not step_slr is True when the Boolean step_slr is False.
        # Use this branch for a gradual increase, not sudden jumps.
        if not step_slr:
            # Divide total rise by the number of days. Example 0.365/365=0.001 m/day.
            # Make a list with room for every day, including day zero.
            increment = s.SLR / s.SLRrate
            s.SLRArray = [0.0]*(s.SLRrate+1)
            # x is a time index. Save the current rise, then increase it by increment.
            # Example the first three values are 0,0.001,0.002 m.
            for x in range(s.SLRrate+1):
                s.SLRArray[x] = value
                value += increment
        # Otherwise use stepwise rise. int(s.StopAfter) converts the stop value
        # into a whole number of steps, and +1 includes step zero.
        else:
            s.SLRArray = [0.0]*(int(s.StopAfter)+1)
            # Visit every entry of the new rise list. % is the remainder of division.
            # Example 730%365=0, but 364%365=364. x>0 excludes the initial day.
            # Only when both tests are true, add the chosen SLR amount to value.
            for x in range(len(s.SLRArray)):
                if x % s.SLRrate == 0 and x > 0:
                    value += s.SLR
                # Store value whether it increased or not. For 0.5 m each year, the offset
                # is 0 on day 364, 0.5 on day 365, 1.0 on day 730.
                # Model: the simulation reads these stored water-level offsets each step.
                s.SLRArray[x] = value


def rand_zero_to_one():
    """Same discrete distribution as CEM2D; Python RNG sequence is different."""
    # import random loads Python's built-in random-number library.
    # randrange(1,1001) picks an integer from 1 through 1000 (1001 excluded).
    # Divide by 1000.0: if the integer is 250, return 0.25 to the caller.
    # Model: random numbers choose wave angle and scanning order.
    # This reproduces the original discrete distribution, not its random sequence.
    import random
    return random.randrange(1, 1001)/1000.0


def find_wave_angle(s, draw=rand_zero_to_one):
    """Original FindWaveAngle(), lines 4891–5000."""
    # find_wave_angle receives s and draw, a function argument.
    # Default draw=rand_zero_to_one means draw() calls that function.
    # No parentheses in the default: we pass the function itself, not its result.
    # angle=0.0 creates a local starting variable (not yet stored in s).
    # Model: select the offshore wave for this step (paper Sec. 4.2, Fig. 8).
    angle = 0.0
    # Mode 0 means the random four-bin wave climate described by A and U.
    # A controls which side waves arrive from. U controls the high-angle fraction.
    # This code stores a low-angle cutoff called Highness (approximately 1-U).
    if s.WaveIn == 0:
        # Call draw() once and multiply the returned number by PI/4 (=45 degrees).
        # Example draw=0.4 -> angle=0.4*45=18 degrees, stored in radians.
        angle = draw()*PI/4.0
        # Call draw() again, independently. Compare the new result with Highness.
        # Example Highness=0.3 and draw=0.7: test is True, so += adds 45 degrees.
        # The angle becomes 18+45=63 degrees, placing it in the high-angle bin.
        if draw() >= s.Highness:
            angle += PI/4.0
        # Call draw() a third time. If Asym=0.75 and draw=0.9, negate the angle.
        # -1.0*63 gives -63 degrees. Otherwise keep the positive angle.
        # Model: select which side of the coast the wave approaches from.
        if draw() >= s.Asym:
            angle = -1.0*angle
    # Mode 1 uses user-supplied angle bins with cumulative probabilities.
    # The comma assignment makes two independent draws, one per variable.
    # rand_bin chooses the bin; rand_angle selects a position inside it.
    if s.WaveIn == 1:
        rand_bin, rand_angle = draw(), draw()
        # i starts at 1 so the bin will have a lower edge i-1 and upper edge i.
        i = 1
        # while repeats as long as its condition is true.
        # For WaveProb=[0,0.5,1.0], rand_bin=0.7, start with i=1:
        # not (0.7<0.5) is True, so i+=1 gives 2; not (0.7<1) is False, stop.
        # The cumulative probabilities must cover the draws for this to succeed.
        while not rand_bin < s.WaveProb[i]:
            i += 1
        # WaveMax[i]-WaveMax[i-1] is the bin width in degrees.
        # Example lower=20, upper=40, rand_angle=0.25:
        # 0.25*(40-20)+20=25 degrees. Negate and multiply by PI/180 to get radians.
        # Model: choose an angle inside the selected probability bin.
        angle = -(rand_angle*(s.WaveMax[i]-s.WaveMax[i-1])+s.WaveMax[i-1])*PI/180
    # Mode 2 uses wave records from a file. real_wave_in(s) changes fields in s.
    if s.WaveIn == 2:
        real_wave_in(s)
        # Read the record's angle and add coastline rotation, both in degrees.
        # Example 30+10=40 degrees in the model's coordinate system.
        angle = s.WaveAngleIn+s.coastrotation
        # Copy the loaded period and wave height into the fields used by transport.
        s.Period, s.OffShoreWvHt = s.WavePeriodIn, s.WaveHeightIn
        # /= means divide and assign back: angle=angle/(180/PI).
        # Example 90/(180/PI)=PI/2. Converts degrees to radians.
        angle /= 180/PI
    # Mode 3 uses manually specified inputs. The three-item assignment copies
    # manual_angle, manual_period and manual_height into the incoming-wave fields.
    if s.WaveIn == 3:
        s.WaveAngleIn, s.WavePeriodIn, s.WaveHeightIn = (
            s.manual_angle, s.manual_period, s.manual_height)
        # Rotate the manual direction just as for recorded waves.
        angle = s.WaveAngleIn+s.coastrotation
        # If angle is at least 180 degrees, subtract 360 degrees.
        # Example 200-360=-160, the same direction in the signed-angle convention.
        if angle >= 180.0:
            angle -= 360.0
        # Multiply the incoming period by a period factor and height by a height factor.
        # Example period=8, factor=1.5 -> Period=12 seconds.
        s.Period = s.WavePeriodIn*s.waveperiodchange
        s.OffShoreWvHt = s.WaveHeightIn*s.waveheightchange
        # "or" means either angle>90 or angle<-90 is enough to enter this branch.
        # Assign angle=0 and height=1e-10 (0.0000000001 m) together.
        # Model: practically suppress waves approaching from the landward side.
        # The original uses a tiny positive height to avoid a zero-height calculation.
        if angle > 90 or angle < -90:
            angle, s.OffShoreWvHt = 0.0, 1e-10
        # Convert the final manual angle from degrees to radians.
        angle /= 180/PI
    # Return the chosen angle; engine.py assigns it to s.WaveAngle.
    # The function also changes period and height in s for file/manual inputs.
    return angle


# ==========================================================================
# 3. COASTLINE GEOMETRY AND WAVE EXPOSURE
# Wet/dry classification, local orientation, shadowing and shoreface extent.
# ==========================================================================

# Numerical compatibility helpers (no physical parameter to calibrate).
# _divide receives two numbers, a (top of fraction) and b (bottom).
# A leading underscore in the name marks a helper, not a new physical law.
# Python normally raises an error for division by zero. This helper instead
# matches the original program's numeric behavior in such cases.
def _divide(a, b):
    """IEEE double division as used in C#, including zero denominators."""
    # != means not equal. If b is not zero, simply return a/b.
    # Example: _divide(6,2) returns 3. The function stops at return.
    if b != 0:
        return a / b
    # If Python reaches this line, b must be zero. If a is also zero,
    # return math.nan, a special value meaning "not a number" (undefined 0/0).
    if a == 0:
        return math.nan
    # math.inf means positive infinity. math.copysign(value,sign_source)
    # returns the value's magnitude with the sign of the second number.
    # This line produces positive/negative infinity for nonzero a divided by 0.
    # Model: preserve legacy numerical behavior; do not treat infinity as a depth.
    return math.copysign(math.inf, a) * math.copysign(1.0, b)


# This helper receives x and y, two numbers (not grid coordinates here).
# It flips the sign of x when x and y have different signs.
def _cs_copysign(x, y):
    # Original copysign compares Math.Sign, including the zero-sign case.
    # (x>0)-(x<0) is 1 if x>0, -1 if x<0, or 0 if x=0:
    # Python treats True as 1 and False as 0 in arithmetic. Compare with y.
    # The expression "-x if condition else x" picks one result.
    # Example: x=3,y=-2 -> signs 1 and -1 differ, so return -3.
    # Model: the shoreline-angle calculation uses this special sign test.
    return -x if ((x > 0) - (x < 0)) != ((y > 0) - (y < 0)) else x


def find_tide_beach(s):
    """Original FindTideBeach, lines 5118–5138."""
    # Here s.ymax is the row count, so range(s.ymax) assigns y=0..ymax-1.
    # For each y, the inner loop assigns x=0..pbEnd-1 (all columns).
    # Example ymax=3, pbEnd=4: visit 12 cells in total.
    for y in range(s.ymax):
        for x in range(s.pbEnd):
            # Read TElevationDomain[x][y], the surface height on the internal ruler.
            # Add WaterLevel, the internal zero-level offset maxDomainDepth,
            # and the small wet/dry tolerance WDThreshold on the right.
            # Example surface=31, level=0.5, offset=30, tolerance=0.005:
            # 31 >= 30.505 is True, so int(True)=1. If surface=30, store 0.
            # Model: 1 means land above the water threshold; 0 means water.
            # Paper Sec. 3, Fig. 5: the boundary between these cells is the coastline.
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)


def determine_angles(s):
    """Original DetermineAngles, lines 13040–13130."""
    # The comma assignment creates three local names at once.
    # x refers to s.X (list of shoreline column indices), y to s.Y (row indices),
    # and wet to s.AboveWater (2D table of 0/1 land-water flags).
    # Example X=[2,3,4], Y=[5,5,6]: point i=1 lies at cell (3,5),
    # so wet[x[1]][y[1]] reads wet[3][5]. x and y here are lists, not integers.
    # Model: the traced points form an ordered coastline (paper Fig. 5).
    x, y, wet = s.X, s.Y, s.AboveWater
    # a refers to the segment-angle list, around to the averaged-angle list,
    # and up to the list of method letters. These are not separate copies.
    # Writing a[1]=0 changes s.ShorelineAngle[1] as well.
    a, around, up = s.ShorelineAngle, s.SurroundingAngle, s.UpWind
    # n is the number stored in TotalBeachCells. It controls the loop limits.
    n = s.TotalBeachCells
    # For n=5, range(1,n-1) gives i=1,2,3 (end=4 excluded).
    # The calculations use point i and the next point i+1; endpoints are handled below.
    # Model: estimate the angle theta of each coastline segment for Eq. (1).
    # Paper Sec. 3 explains the limited grid-based orientation resolution.
    for i in range(1, n - 1):
        # Compare column x[i] with column x[i+1]. If x[i] is larger,
        # the next shoreline point is to the left. Example x[i]=4,x[i+1]=3.
        if x[i] > x[i + 1]:
            # Work from the inner brackets outward:
            # wet[x[i+1]][y[i+1]] reads the next point's land flag (0 or 1).
            # y[i+1]-that flag shifts its row position by 0 or 1 cell.
            # Do the same at point i, subtract the two adjusted rows, then take atan.
            # math.atan(1)=PI/4 (45 degrees); math.atan(0)=0.
            # PI minus that result chooses a left-facing angle.
            # Example same adjusted rows -> PI-atan(0)=PI (180 degrees).
            # Model: use the neighbouring cell positions to estimate shoreline direction.
            a[i] = PI - math.atan((y[i + 1] - wet[x[i + 1]][y[i + 1]]) -
                                  (y[i] - wet[x[i]][y[i]]))
            # If the result is above PI (180 degrees), subtract 2*PI (360 degrees).
            # Example 225 degrees becomes -135 degrees, representing the same direction.
            if a[i] > PI:
                a[i] -= 2.0 * PI
        # elif is tested only if the preceding if was false.
        # If the next column is larger, the segment goes toward positive x.
        elif x[i] < x[i + 1]:
            # This time the two adjusted rows use +wet rather than -wet.
            # Subtract them, then take atan. Example equal flags and y rises by 1:
            # atan(1)=45 degrees. If y stays the same, atan(0)=0 degrees.
            # This is the original cell-based angle rule, not a fitted continuous curve.
            a[i] = math.atan((y[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                             (y[i] + wet[x[i]][y[i]]))
        # If x did not change and y[i]>y[i+1], the segment goes toward negative y.
        # The formula starts at -PI/2 (-90 degrees), then adjusts it using
        # atan of the difference between the two x positions plus their land flags.
        # Equal adjusted x positions give -90 degrees.
        elif y[i] > y[i + 1]:
            a[i] = -PI / 2.0 + math.atan((x[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                                         (x[i] + wet[x[i]][y[i]]))
        # If y increases instead, start at +PI/2 (+90 degrees) and apply the same
        # x-position correction. The result is stored in a[i], in radians.
        elif y[i] < y[i + 1]:
            a[i] = PI / 2.0 + math.atan((x[i + 1] + wet[x[i + 1]][y[i + 1]]) -
                                        (x[i] + wet[x[i]][y[i]]))
    # For each k from 1 to n-1, read a[k-1] and a[k], then take their average.
    # Example 0 degrees and 45 degrees -> (0+45)/2=22.5 degrees.
    # Store it in around[k] (s.SurroundingAngle[k]).
    # Model: the local angle is estimated from two adjacent segments.
    for k in range(1, n):
        around[k] = (a[k - 1] + a[k]) / 2
        # This if has two tests joined by and; both must be true.
        # First, x[k-1]-x[k+1]==2 checks a particular leftward grid pattern.
        # Second, _cs_copysign changes the first angle if their signs differ;
        # != compares that result with the original first angle.
        # The code then adds PI to the average and wraps it if above PI.
        # Why? Near the +/-180-degree boundary an ordinary average can point the
        # wrong way: +170 and -170 average to 0 although both are near 180.
        # This corrects the selected grid pattern using the original rule.
        if x[k - 1] - x[k + 1] == 2 and _cs_copysign(a[k - 1], a[k]) != a[k - 1]:
            around[k] += PI
            if around[k] > PI:
                around[k] -= 2.0 * PI
    # j takes 1,2,...,n-1. s.WaveAngle holds the incoming angle in radians.
    # abs(s.WaveAngle-around[j]) gives the size of the angle difference.
    # 42.0/(180/PI) converts 42 degrees to radians for a fair comparison.
    # The conditional expression saves "u" if difference>=42 degrees, else "d".
    # Example wave=60 degrees, around=20: difference=40 -> "d".
    # If wave=70, around=20: difference=50 -> "u".
    # Model: choose the upstream angle (upwind) or local angle (central)
    # when estimating sediment flux (paper Secs. 2-3). 42 is the code's cutoff.
    for j in range(1, n):
        up[j] = "u" if abs(s.WaveAngle - around[j]) >= 42.0 / (180 / PI) else "d"
    # arr successively refers to each list a, around and up.
    # arr[0]=arr[1] copies the second entry into the first.
    # arr[n-1]=arr[n-2] copies the adjacent entry into the end slot.
    # Example n=5: copy index 1 to 0 and 3 to 4.
    # Model: fill endpoint values without calculating a missing neighbouring angle.
    for arr in (a, around, up):
        arr[0] = arr[1]
        arr[n - 1] = arr[n - 2]


def find_if_in_shadow(s, xin, yin, shad_max):
    """Original FindIfInShadow, lines 21180–21325."""
    # xin and yin are the coordinates of the shoreline point to test.
    # shad_max is the last row limit for the search. The assignment sets
    # xcheck=xin, ycheck=yin, and iteration=1 (first trial).
    # Model: look from the shoreline toward arriving waves to see whether
    # another part of the coast blocks them (paper Sec. 2, Fig. 3).
    xcheck, ycheck, iteration = xin, yin, 1
    # while means keep repeating until a condition becomes False or return runs.
    # -1<xcheck<s.pbEnd checks x is inside the column range.
    # The other condition limits the current y position. Both must be true.
    while ycheck < shad_max and -1 < xcheck < s.pbEnd:
        # iteration*ShadowStepDistance is the search distance in cell widths.
        # cos(WaveAngle) gives its y component; negative sin gives its x component.
        # Example angle=0, iteration=5, step=0.2: ydistance=1, xdistance=0.
        ydistance = iteration * s.ShadowStepDistance * math.cos(s.WaveAngle)
        # round converts the computed distance to a whole grid offset.
        # Example yin=4 and ydistance=1.2 -> ycheck=4+1=5.
        ycheck = yin + round(ydistance)
        # Compute the signed x displacement. A positive wave angle gives negative x
        # movement under this coordinate convention.
        xdistance = -iteration * s.ShadowStepDistance * math.sin(s.WaveAngle)
        # Add the rounded x displacement to xin to locate the trial cell.
        # Model: sample cells along a straight incoming-wave ray, not a flow field.
        xcheck = xin + round(xdistance)
        # If the trial cell is at/beyond the upper row or column limit, return "n".
        # "n" means no blocking land was found before leaving the search area.
        if ycheck >= s.ymax - 1 or xcheck >= s.pbEnd - 1:
            return "n"
        # If either coordinate is negative, return "n" before indexing the grid.
        # This matters because Python negative indices could otherwise read from its end.
        if ycheck < 0 or xcheck < 0:
            return "n"
        # The long if joins three tests with and:
        # 1. AboveWater[xcheck][ycheck]==1: the trial cell is land.
        # 2. ycheck+1 is beyond the estimated ray position from the starting point.
        #    tan(angle) converts the x displacement into the corresponding y distance;
        #    abs removes its sign, and the starting land flag adjusts the starting row.
        # 3. xcheck lies strictly inside the column limits.
        # All must pass for this original geometric blocking test to return "y".
        # Model: a shadowed cell should not export wave-driven sediment.
        if (s.AboveWater[xcheck][ycheck] == 1 and
                ycheck + 1 > yin + s.AboveWater[xin][yin] +
                abs(_divide(xcheck - xin, math.tan(s.WaveAngle))) and
                -1 < xcheck < s.pbEnd - 1):
            # return "y" stops searching immediately and reports that land blocked the ray.
            return "y"
        # If no blockage was detected, add 1 to iteration and calculate a farther
        # trial point on the next loop. The search starts from xin,yin each time.
        iteration += 1
    # If the while loop ended without finding a blocker, return "n".
    return "n"


def shadow_sweep(s):
    """Original ShadowSweep, lines 21159–21179."""
    # range(TotalBeachCells+1) includes the original last index.
    # For each i, s.X[i],s.Y[i] locate that shoreline point; s.ShadowYMax limits the search.
    # Call the helper above and store its returned "y" or "n" in InShadow[i].
    # Model: prepare the wave-blocking flags for sediment transport.
    for i in range(s.TotalBeachCells + 1):
        s.InShadow[i] = find_if_in_shadow(s, s.X[i], s.Y[i], s.ShadowYMax)


def find_if_in_shadow_domain(s, xin, yin, shad_max):
    """Original FindIfInShadow_domain, lines 21352–21501."""
    # Call find_if_in_shadow and compare the returned letter with "y".
    # Example returned "y" -> True -> float(True)=1.0; "n" -> 0.0.
    # This optional helper represents shadows as numbers for a map.
    return float(find_if_in_shadow(s, xin, yin, shad_max) == "y")


def shadow_sweep_domain(s):
    """Original ShadowSweep_domain, lines 21326–21351."""
    # _clear_grid sets every old shadow-mask entry to zero.
    _clear_grid(s.InShadow_domain)
    # Here the outer loop visits columns and the inner loop visits rows.
    # At every cell call the numeric shadow helper and store the result.
    # Model: produce a full-domain shadow mask (not called by the active step).
    for x in range(s.pbEnd):
        for y in range(s.ymax):
            s.InShadow_domain[x][y] = find_if_in_shadow_domain(s, x, y, s.ShadowYMax)


def find_average_shoreface(s):
    """Original FindAverageShoreface, lines 20266–20978."""
    # arr first refers to s.direction, then s.numCells (two 1D lists).
    # For each, len(arr) counts slots; range gives every index and arr[i]=0
    # clears that slot. This removes the previous shoreface estimates.
    for arr in (s.direction, s.numCells):
        for i in range(len(arr)):
            arr[i] = 0
    # z is a short name for the surface-elevation grid; wet for the 0/1 grid.
    # Both refer to the original tables, not copies.
    z, wet = s.TElevationDomain, s.AboveWater
    # i runs over the stored shoreline points, not all domain cells.
    # For each point read its angle a (a single number here) and coordinates x,y.
    # Model: estimate the extent of the sloping seabed (shoreface) in a grid direction.
    for i in range(s.TotalBeachCells):
        a, x, y = s.ShorelineAngle[i], s.X[i], s.Y[i]
        # These numbers are angles in radians: 0.785398 ~45 degrees,
        # 2.35619449 ~135 degrees. Chained comparisons test a whole range.
        # If angle lies between -45 and +45 (right bound included), set d=1.
        # Direction labels: 1=+y, 3=+x, 5=-y, 7=-x. They are codes, not degrees.
        if -0.785398 < a <= 0.785398:
            d = 1
        # If angle is between about -135 and -45 degrees, set d=3 (+x).
        elif -2.35619449060255 < a <= -0.785398:
            d = 3
        # For angles around +/-180 degrees, test the x positions on both sides.
        # "3 if ... else 5" chooses +x when x is larger than both neighbours;
        # otherwise chooses -y. This preserves the original sharp-turn rule.
        elif 2.35619449060255 < a <= PI or -PI <= a <= -2.35619449060255:
            d = 3 if x > s.X[i + 1] and x > s.X[i - 1] else 5
        # If angle is between about +45 and +135 degrees, choose d=7 (-x).
        # Otherwise use the default d=1 (+y).
        elif 0.785398 < a <= 2.35619449060255:
            d = 7
        else:
            d = 1
        # Store d at shoreline index i. n starts as 1 cell already counted,
        # and step starts at 1 cell away from (x,y).
        s.direction[i] = d
        n, step = 1, 1
        # For d=1, keep looking at the next positive-y cell (x,y+step).
        # The while condition checks four things:
        # - y+step is within the row boundary;
        # - next surface height <= previous height +0.1 m;
        # - stored numCells[i] < MaxDist (the original uses the stored value, not n);
        # - wet[x][y+step]==0, so the candidate is water.
        # Example height 5.0 followed by 5.05 passes the height test; 5.2 fails.
        # Each passing cell increases n and step by one.
        # Model: measure a grid extent of the shoreface, not the breaking depth.
        if d == 1:
            while (y + step < s.ymax - 1 and z[x][y + step] <= z[x][y + step - 1] + 0.1
                   and s.numCells[i] < s.MaxDist and wet[x][y + step] == 0):
                n += 1
                step += 1
        # For d=5, do the similar search in negative y.
        # The candidate is y-step and the previous row is y-step+1.
        # Keep going only while inside the specified bound, underwater, and
        # no more than 0.1 m higher than the previous row.
        elif d == 5:
            while (y - step > 1 and z[x][y - step] <= z[x][y - step + 1] + 0.1
                   and wet[x][y - step] == 0):
                n += 1
                step += 1
        # "d in (3,7)" is True if d is either 3 or 7 (horizontal search).
        # sign becomes +1 for +x, -1 for -x. holder remembers the starting column;
        # stop=False means we have not yet found a reason to end the search.
        elif d in (3, 7):
            sign = 1 if d == 3 else -1
            holder = x
            stop = False
            # while n<MaxDist and not stop means both the count limit and flag permit it.
            # pos=holder+sign*step calculates the next x position.
            # Example holder=4, sign=-1, step=2 -> pos=2.
            while n < s.MaxDist and not stop:
                pos = holder + sign * step
                # If pos falls outside [0,pbEnd-1], use the opposite side of the grid.
                # For +x: holder=0, previous=pbEnd-2; for -x: holder=pbEnd-1, previous=1.
                # Reset step=0 to start testing at that copied side.
                # Model: allow lateral periodic continuation (paper Sec. 4.1).
                if pos >= s.pbEnd or pos < 0:
                    holder = 0 if d == 3 else s.pbEnd - 1
                    previous = s.pbEnd - 2 if d == 3 else 1
                    step = 0
                    # Test at most two steps after wrapping, and stop if n reaches MaxDist.
                    # pos again gives the candidate column. Compare its height with previous
                    # column and check its wet flag. Passing both means count it (n+=1)
                    # and advance previous by sign; failing sets stop=True and breaks this loop.
                    while step < 2 and n < s.MaxDist:
                        pos = holder + sign * step
                        if z[pos][y] <= z[previous][y] + 0.1 and wet[pos][y] == 0:
                            n += 1
                            previous += sign
                        else:
                            stop = True
                            break
                        # If it passed, move the trial distance one cell farther.
                        step += 1
                # If the original pos was already inside the domain, compare with pos-sign.
                # For sign=1, this is the column to its left; for -1, to its right.
                # Only a suitable underwater cell counts. Otherwise break ends the search.
                elif z[pos][y] <= z[pos - sign][y] + 0.1 and wet[pos][y] == 0:
                    n += 1
                    step += 1
                else:
                    break
        # min(n,MaxDist) picks the smaller value. Example n=65, limit=50 -> 50.
        # Store the final count. This routine estimates direction and extent only;
        # it does not directly solve wave refraction or the depth of closure.
        s.numCells[i] = min(n, s.MaxDist)


# ==========================================================================
# 4. WAVE TRANSFORMATION AND ALONGSHORE SEDIMENT TRANSPORT
# Refraction, shoaling, breaking, transport direction and available sediment.
# ==========================================================================

def _raise_positive(base, exponent):
    # base is the number being raised to a power; exponent is the power.
    # If base>0, math.pow(base,exponent) calculates it.
    # Example _raise_positive(4,0.5) returns 2 (square root of 4).
    # Otherwise raise ValueError stops, preserving the permitted input domain
    # of this Python reference port. Used in the wave formulas below.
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
    # The function receives i (shoreline border index), shore_angle (theta),
    # max_t (maximum-transport flag), offshore wave angle, period, height,
    # time_step_value (days), and two result lists to update.
    # It has no s argument: all needed wave quantities are passed explicitly.
    # math.isfinite(number) checks that it is not NaN or infinity.
    # The and operators require ALL tests to pass: finite angles, positive
    # finite period and height. not reverses the whole result.
    # Example period=0 -> the positive test fails -> raise ValueError.
    # Model: the linear wave formulas below need valid, positive wave inputs.
    if not (math.isfinite(period) and period > 0 and
            math.isfinite(offshore_wave_height) and offshore_wave_height > 0 and
            math.isfinite(wave_angle) and math.isfinite(shore_angle)):
        raise ValueError("Finite angles and positive finite height/period required")

    # offshore_wave_height is H0 in metres, supplied by the caller.
    # Set the trial water depth h to three times H0, e.g. H0=1 -> h=3 m.
    # Paper Sec. 2 says start at an arbitrary offshore depth and reduce it
    # until breaking. This is NOT a DEM lookup or measured offshore depth.
    depth = 3 * offshore_wave_height
    # refract_step=0.2 is the amount (m) by which the trial depth is reduced.
    refract_step = 0.2
    # k_break=0.4 is the model's breaking-height-to-depth ratio.
    # Example h=2 m gives a height threshold 0.4*2=0.8 m.
    k_break = 0.4
    # rho is seawater density in kg/m^3, used in the transport coefficient.
    rho = 1020.0

    # Subtract the local shoreline orientation from the incoming direction.
    # Example wave angle=50 degrees, shore angle=20 degrees -> 30 degrees.
    # angle_deep is the relative offshore angle (radians), BEFORE refraction.
    # Model: the same incoming wave can meet different parts of a curved coast
    # at different relative angles.
    angle_deep = wave_angle - shore_angle
    # max_t is a text flag; == checks whether it is "y" (yes).
    # If yes, replace the relative offshore angle with PI/4=45 degrees.
    # The sin(a)*cos(a) factor in Eq. (1) peaks at 45 degrees for fixed breaking
    # height. This special offshore-angle rule does not prove offshore flux
    # always peaks at 45 degrees because breaking height/angle may change.
    if max_t == "y":
        angle_deep = PI / 4.0
    # Compute 0.995*(PI/2), about 89.55 degrees. If the angle is outside
    # +/- this limit, return with no value and leave the result lists unchanged.
    # Model: ignore nearly grazing/landward wave cases under the original rule.
    if angle_deep > 0.995 * PI / 2.0 or angle_deep < -0.995 * PI / 2.0:
        return

    # G stores gravity, period is T (seconds). Divide G*T by 2*PI.
    # Example T=8 s -> c_deep ~12.49 m/s (deep-water wave crest speed).
    c_deep = G * period / (2.0 * PI)
    # Multiply speed by period to get l_deep, the deep-water wavelength L0.
    # Example 12.49*8 ~99.9 m. Model: use the deep-water wave as reference.
    l_deep = c_deep * period
    # while True is a loop with an always-true condition. It ends at break below.
    # Each loop uses one trial depth h, then calculates wavelength, speed,
    # wave angle and height. It tries a shallower depth if breaking has not occurred.
    while True:
        # Read the nested function calls from innermost to outermost:
        # 1. 2*PI/period is angular frequency omega (radians/s).
        # 2. _raise_positive(omega,2) squares omega; multiply by depth/G.
        # 3. _raise_positive(result,0.75) raises it to the 3/4 power.
        # 4. math.tanh(...) evaluates the hyperbolic tangent (calculator function).
        # 5. Raise that result to 2/3, then multiply by l_deep.
        # Mathematically: L = L0 * tanh((omega^2*h/g)^0.75)^(2/3).
        # The output wave_length is L in metres at this trial depth.
        # Model: approximate the finite-depth wavelength. As depth decreases,
        # wavelength generally decreases. This detailed formula is in the code;
        # the paper describes linear wave transformation (Sec. 2), not this as Eq. 1.
        wave_length = l_deep * _raise_positive(math.tanh(_raise_positive(
            _raise_positive(2.0 * PI / period, 2) * depth / G, 0.75)), 2.0 / 3.0)
        # Divide wavelength L by period T to obtain c, the local wave crest speed.
        # Example wavelength=40 m, period=8 s -> c=5 m/s.
        c = wave_length / period
        # Compute kh=(2*PI/L)*h. k=2*PI/L is the wavenumber (1/m),
        # and kh has no unit. Example L=40,h=2 -> kh~0.314.
        # This value tells the formulas how shallow the water is relative to the wave.
        kh = 2 * PI * depth / wave_length
        # math.sinh is the hyperbolic sine, not the normal sine function.
        # Calculate 2*kh/sinh(2*kh), add 1, multiply by 0.5, and store in n.
        # n is group speed divided by crest speed: energy travels at n*c.
        # For deep water n approaches 0.5; for very shallow water it approaches 1.
        # Model: this ratio is needed to adjust wave height by energy flux.
        n = 0.5 * (1 + 2.0 * kh / math.sinh(2.0 * kh))
        # First calculate math.sin(angle_deep). Multiply by the speed ratio c/c_deep.
        # math.asin(value) returns the angle whose sine is that value (in radians).
        # Example angle_deep=30 degrees, sin=0.5, c/c_deep=0.5:
        # inside asin is 0.25, giving angle~14.5 degrees.
        # Model: Snell refraction turns waves as their speed decreases near shore.
        angle = math.asin(c / c_deep * math.sin(angle_deep))
        # angle_1 is a list passed into this function. angle_1[i]=angle writes
        # that trial angle into the slot for shoreline border i. Each new trial replaces it.
        angle_1[i] = angle
        # The numerator is c_deep*cos(old relative angle).
        # The denominator is c*2*n*cos(new relative angle).
        # Divide them, take power 0.5 (square root), multiply by H0.
        # Example if the fraction is 1.44 and H0=1 m, new height=1*sqrt(1.44)=1.2 m.
        # Model: calculate the new height using wave energy-flux conservation
        # (shoaling and refraction). It is not yet necessarily the breaking height.
        wave_height = offshore_wave_height * _raise_positive(
            c_deep * math.cos(angle_deep) / (c * 2.0 * n * math.cos(angle)), 0.5)
        # The if contains two alternatives joined by or:
        # H>h*k_break means the trial wave height exceeds the breaking threshold.
        # Example H=0.6,h=1 -> 0.6>0.4 is True.
        # The other condition h<=0.2 also stops the loop, even if the first is false.
        # break exits only the while loop; the function then calculates transport.
        # Model: use the final trial height and angle as the breaking quantities.
        if wave_height > depth * k_break or depth <= refract_step:
            break
        # If neither stop condition was true, depth -= refract_step means
        # h=h-0.2. Example h=3 -> 2.8 m. Then repeat the wave calculations.
        depth -= refract_step

    # PAPER EQUATION (1), p. 5509: Qs=K*Hb^(5/2)*sin(phi_b-theta)*cos(phi_b-theta).
    # Read the Python multiplication one factor at a time:
    # - 1.1*rho*G^(3/2) is the coefficient used by this code for K.
    # - wave_height^2.5 is Hb^(5/2), based on the last wave trial.
    # - math.cos(angle)*math.sin(angle) uses alpha_b=phi_b-theta, radians.
    # - time_step_value multiplies the flux by the step duration (days).
    # abs(...) removes the sign: abs(-100)=100. The direction is stored elsewhere.
    # Example: at alpha_b=0, sin=0, so alongshore transport is zero.
    # At alpha_b=45 degrees, sin*cos=0.5. At the SAME breaking height,
    # this angle factor is largest. Doubling Hb multiplies transport by ~5.66.
    # Write the calculated amount into volume_across_border[i], a list slot.
    # Model: waves deliver a desired sediment volume for each shoreline border.
    # Paper defines Qs in m^3/day. The original code's coefficient and scaling
    # must be checked before physical calibration; they are preserved here.
    volume_across_border[i] = abs(1.1 * rho * _raise_positive(G, 3.0 / 2.0) *
        _raise_positive(wave_height, 2.5) * math.cos(angle) * math.sin(angle) *
        time_step_value)
    # If i equals 1, copy that computed amount to slot 0 as well.
    # Example result[1]=400 -> result[0]=400. Original end-border rule.
    if i == 1:
        volume_across_border[0] = volume_across_border[1]


def determine_sed_transport(s):
    """Original DetermineSedTransport, lines 13132–13243."""
    # a,up,shadow refer to three lists in s: segment angles, method letters,
    # and yes/no blocking flags. direction refers to the border direction list.
    # used is a temporary angle initially set to zero.
    # Model: decide which angle and wave exposure to use in Eq. (1).
    a, up, shadow = s.ShorelineAngle, s.UpWind, s.InShadow
    direction = s.DirectionAcrossBorder
    used = 0.0
    # For each shoreline border i=1..TotalBeachCells-1, start max_t="n".
    # That flag means normal transport unless the condition below sets it to yes.
    for i in range(1, s.TotalBeachCells):
        max_t = "n"
        # s.WaveAngle-a[i] is the local relative offshore angle.
        # If it is positive, set direction[i]="r" (right).
        # The four comma-separated variables receive four numbers at once:
        # cell=i, nxt=1, last=-1, correction=0. They locate the neighbouring segments.
        # Example i=4 -> cell=4, cell+nxt=5, cell+last=3.
        if s.WaveAngle - a[i] > 0:
            cell, nxt, last, correction = i, 1, -1, 0
            direction[i] = "r"
        # Otherwise (zero or negative difference), set direction[i]="l" (left).
        # Use cell=i+1, nxt=-1, last=1 and correction=-1 to reverse the indexing.
        # Example i=4 -> cell=5, cell+nxt=4, cell+last=6.
        # Model: the sign of relative wave direction decides which way sediment flows.
        else:
            cell, nxt, last, correction = i + 1, -1, 1, -1
            direction[i] = "l"
        # shadow[cell] accesses the blocking flag for the selected source cell.
        # Only "n" (not shadowed) lets the indented transport code run.
        # A source sheltered from waves is skipped (paper Fig. 3).
        if shadow[cell] == "n":
            # The long if consists of two alternative groups, joined by or.
            # Group 1: current method="d", next method="u", next cell not shadowed.
            # Group 2: previous method="u", current="d", previous not shadowed.
            # Within each group all three tests must be true (and).
            # Either group sets max_t="y", the special 45-degree rule in sed_trans.
            # Model: preserve the original central/upwind transition handling.
            if ((up[cell] == "d" and up[cell + nxt] == "u" and shadow[cell + nxt] == "n")
                    or (up[cell + last] == "u" and up[cell] == "d" and shadow[cell + last] == "n")):
                max_t = "y"
            # do_flux=True means transport is initially permitted.
            # local=up[cell] reads the current cell's method letter ("u" or "d").
            do_flux = True
            local = up[cell]
            # If the next cell is shadowed ("y"), choose the upwind method instead.
            if shadow[cell + nxt] == "y":
                local = "u"
            # If the previous cell is shadowed AND the chosen method is upwind,
            # set do_flux=False. The transport function will not be called for this border.
            if shadow[cell + last] == "y" and local == "u":
                do_flux = False
            # Select the angle from list a. If local="u", use the upstream index
            # cell+last+correction; if local="d", use the local border index cell+correction.
            # Example rightward border i=4: cell=4,last=-1,correction=0,
            # so upwind uses a[3] and central uses a[4].
            # Model: these are the original finite-difference angle choices (Sec. 2).
            if local == "u":
                used = a[cell + last + correction]
            elif local == "d":
                used = a[cell + correction]
            # abs(used)>PI/2 checks whether the chosen orientation exceeds 90 degrees
            # in magnitude. If yes, set the permission flag False.
            if abs(used) > PI / 2.0:
                do_flux = False
            # if do_flux tests the Boolean directly. If True, call sed_trans.
            # The arguments are border number i, selected angle used, flag max_t,
            # offshore wave angle, period, height, timestep, and the two output lists.
            # Passing the lists means sed_trans writes results directly into s.Angle_1
            # and s.VolumeAcrossBorder. No return value is needed.
            # Model: calculate Eq. (1) only at permitted shoreline borders.
            if do_flux:
                sed_trans(i, used, max_t, s.WaveAngle, s.Period, s.OffShoreWvHt,
                          s.TimeStepValue, s.Angle_1, s.VolumeAcrossBorder)
    # Copy the direction from index 1 to 0 and from index n-2 to n-1.
    # These are the original endpoint rules; not separate transport equations.
    direction[0] = direction[1]
    direction[s.TotalBeachCells - 1] = direction[s.TotalBeachCells - 2]


def flow_in_cell(s):
    """Original FlowInCell, lines 13381–13453."""
    # directions is a dictionary: each key is a tuple of two direction letters,
    # and its value is a one-letter flow type. Example directions[("r","l")]="C".
    # Imagine one cell with a left and a right border:
    # (r,r) -> R: sand goes through toward the right.
    # (l,l) -> L: sand goes through toward the left.
    # (r,l) -> C: both sides send sand in (convergence, deposition).
    # (l,r) -> D: both sides send sand out (divergence, erosion).
    # Model: determine how incoming and outgoing sediment should be counted.
    directions = {("r", "r"): "R", ("r", "l"): "C",
                  ("l", "r"): "D", ("l", "l"): "L"}
    # d is the list of border directions, f the list of cell flow types.
    # total starts at zero (an original diagnostic sum not used below).
    d, f = s.DirectionAcrossBorder, s.FlowThroughCell
    total = 0.0
    # For each i from 1 through TotalBeachCells, read d[i-1] and d[i].
    # directions.get(key,default) returns the mapped letter if the key exists,
    # otherwise the supplied default f[i]. Store the result in f[i].
    # Example left d[i-1]="r", right d[i]="l" -> f[i]="C".
    for i in range(1, s.TotalBeachCells + 1):
        f[i] = directions.get((d[i - 1], d[i]), f[i])
        # s.X[i],s.Y[i] locate the shoreline point in the 2D grid.
        # Read its sediment thickness TElevationCS and add it to total.
        # This total is calculated but not used afterward by this routine.
        total += s.TElevationCS[s.X[i]][s.Y[i]]
    # For cell index zero, look at the last listed border n-1 and first border 0.
    # Use "R" as the default if that pair is missing from the dictionary.
    f[0] = directions.get((d[s.TotalBeachCells - 1], d[0]), "R")


def _effective_depth(s, i):
    # s is the state and i is a shoreline point index. s.Y[i] gives its grid row.
    # Compute the reference shelf depth there: (Y[i]-InitBeach)*CellWidth
    # is the distance in metres, times ShelfSlope, plus InitialDepth.
    # Example Y[i]=26, InitBeach=25, W=100, slope=0.1 -> depth=20 m.
    # Model: use the assumed linear shelf/shoreface geometry (paper Fig. 2).
    s.Depth = s.InitialDepth + ((s.Y[i] - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    # Read local shoreline angle from s.ShorelineAngle[i] and take its cosine.
    # Multiply the shelf slope by that projection; subtract from shoreface slope.
    # _divide(depth,slope_difference) gives the signed intersection distance.
    # Example angle=0, depth=20, slopes .01 and .1 -> 20/(-.09)=-222.22 m.
    # This is the original formula for projecting the two straight slopes.
    s.Distance = _divide(s.Depth, s.ShorefaceSlope - s.ShelfSlope * math.cos(s.ShorelineAngle[i]))
    # Project that distance using cos(theta), divide by W to get row units,
    # then add the point's original row. Example distance=-222.22, W=100,
    # angle=0, row=26 -> Yintercept=23.7778.
    s.Yintercept = s.Y[i] + s.Distance * math.cos(s.ShorelineAngle[i]) / s.CellWidth
    # Evaluate the same shelf-depth formula at Yintercept, which can be fractional.
    # Then test whether DepthEffective is less than DepthShoreface; if so,
    # replace it by that minimum (default 10 m).
    # Model: use this effective depth as the sediment-volume allowance,
    # related to the assumed depth of closure in paper Sec. 2, Fig. 2.
    # It is not a measured local breaking depth.
    s.DepthEffective = s.InitialDepth + ((s.Yintercept - s.InitBeach) * s.CellWidth * s.ShelfSlope)
    if s.DepthEffective < s.DepthShoreface:
        s.DepthEffective = s.DepthShoreface


def fix_flow(s):
    """Original FixFlow, lines 13455–13838: preserve all three sweep directions."""
    # n stores the shoreline point count. actual and volume are references
    # to the allowed and requested border-volume lists in s, respectively.
    # Model: waves may request more sediment than a cell can supply.
    n = s.TotalBeachCells
    actual, volume = s.ActualVolumeAcross, s.VolumeAcrossBorder
    # For i=0..n-1, copy requested volume[i] into actual[i].
    # Start by assuming the full requested amount can be moved.
    for i in range(n):
        actual[i] = volume[i]
    # The outer loop unpacks three (kind,indices) pairs in this exact order:
    # D with increasing indices 1..n-1; R also increasing; L decreasing n-1..1.
    # For example n=5: the L sweep visits 4,3,2,1.
    # Each inner loop takes one i from the current indices range.
    # Model: limit divergent, rightward and leftward transport in separate sweeps.
    for kind, indices in (("D", range(1, n)), ("R", range(1, n)), ("L", range(n - 1, 0, -1))):
        for i in indices:
            # Call _effective_depth(s,i), which writes a depth into s.DepthEffective.
            _effective_depth(s, i)
            # If this cell's type does not match the current sweep kind, continue.
            # continue skips all remaining lines of this inner iteration and advances i.
            # Example kind="D", cell type="R" -> skip it until the R sweep.
            if s.FlowThroughCell[i] != kind:
                continue
            # Both wet/dry branches in the C# source compute the same amount.
            # Read a neighbouring cell using XBehind[i] and YBehind[i].
            # The returned wet/dry value is unused here; the helper also checks indexing.
            # Both original branches used the same volume allowance.
            _grid_at(s.AboveWater, s.XBehind[i], s.YBehind[i])
            # Multiply W*W*DepthEffective to obtain the allowed sediment volume.
            # Example W=100, depth=10 -> 100,000 m^3.
            # Model: use a depth-based cap rather than allowing unlimited erosion.
            amount = s.CellWidth * s.CellWidth * s.DepthEffective
            # For divergence (D), read the two wanted outgoing border volumes.
            # Example volume[i-1]=120, volume[i]=80 -> total=200 m^3.
            if kind == "D":
                total = volume[i - 1] + volume[i]
                # If total<=amount (e.g. 200<=250), copy both requested values unchanged.
                if total <= amount:
                    actual[i], actual[i - 1] = volume[i], volume[i - 1]
                # If total>amount, calculate a scaled amount for each side:
                # actual[i]=(volume[i]/total)*amount, and the same for the other border.
                # Example total=200, cap=100, wanted 80 and 120 -> actual 40 and 60.
                # Model: both outgoing flows compete for the same sediment allowance.
                if total > amount:
                    actual[i] = volume[i] / total * amount
                    actual[i - 1] = volume[i - 1] / total * amount
            # For R flow, compare actual incoming at i-1 plus amount with wanted outflow i.
            # If there is enough, use the wanted outflow. Otherwise cap it at the sum.
            # Example incoming=20, amount=100, wanted=150 -> actual[i]=120.
            elif kind == "R":
                if actual[i - 1] + amount >= volume[i]:
                    actual[i] = volume[i]
                if actual[i - 1] + amount < volume[i]:
                    actual[i] = actual[i - 1] + amount
            # The else is the L sweep (the only remaining sweep kind).
            # Use actual[i] as incoming, compare incoming+amount with wanted volume[i-1].
            # Copy full demand if possible; otherwise cap it at that sum.
            # Model: apply the same sediment limitation in the reverse direction.
            else:
                if actual[i] + amount >= volume[i - 1]:
                    actual[i - 1] = volume[i - 1]
                if actual[i] + amount < volume[i - 1]:
                    actual[i - 1] = actual[i] + amount
    # Finally copy requested border 1 (not limited actual[1]) into actual[0].
    # This is the original end-border rule. Its behavior is not altered here.
    actual[0] = volume[1]


# ==========================================================================
# 5. MORPHOLOGICAL UPDATE AND SEDIMENT BALANCE
# Flux convergence/divergence, elevation, slope redistribution and optional sources/sinks.
# ==========================================================================

def adjust_shore(s, i):
    """Original AdjustShore, lines 18240–19985, numerical portion only."""
    # s is the model state; i is one shoreline point index.
    # a refers to the allowed border-volume list ActualVolumeAcross;
    # vi and vo refer to VolumeIn and VolumeOut. Changes to these lists
    # also change the corresponding fields in s.
    # Model: turn movement across cell borders into net gain/loss at this cell.
    a, vi, vo = s.ActualVolumeAcross, s.VolumeIn, s.VolumeOut
    # if i!=0 means skip the direction assignment for shoreline index 0.
    # For all other points, kind receives the cell's flow letter from FlowThroughCell.
    # Read border i-1 as its left side and border i as its right side.
    if i != 0:
        kind = s.FlowThroughCell[i]
        # L means the sand moves left: the right border i brings sand in,
        # the left border i-1 sends it out. Assign vi[i] and vo[i] together.
        # Example a[i]=80, a[i-1]=50 -> in=80, out=50, net=+30 m^3.
        if kind == "L":
            vi[i], vo[i] = a[i], a[i - 1]
        # C means both borders bring sand in. The code uses a negative outflow.
        # Example a[i]=80, a[i-1]=50 -> vi=80, vo=-50;
        # vi-vo=80-(-50)=130 m^3. Both flows add sediment (deposition).
        elif kind == "C":
            vi[i], vo[i] = a[i], -a[i - 1]
        # D means sand leaves both borders. Store the left loss as negative inflow.
        # Example a[i-1]=50, a[i]=80 -> vi=-50, vo=80;
        # vi-vo=-50-80=-130 m^3. Both flows remove sediment (erosion).
        elif kind == "D":
            vi[i], vo[i] = -a[i - 1], a[i]
        # R means rightward movement: left border is input, right border is output.
        # Example left=50, right=80 -> in=50, out=80, net=-30 m^3.
        elif kind == "R":
            vi[i], vo[i] = a[i - 1], a[i]
        # These elif branches run only if no preceding flow letter matched.
        # At counter=0, reset the diagnostic count; at counter=1, increase it.
        # They are original bookkeeping, not a separate sediment equation.
        elif s.counter == 0:
            s.FlowZeroCount = 0
        elif s.counter == 1:
            s.FlowZeroCount += 1
    # First Python calculates vi[i]-vo[i], the net sediment volume (m^3).
    # Then s.CellWidth*s.CellWidth calculates the area of this square (m^2).
    # Divide net volume by area and assign it to the local variable delta_area.
    # Example W=100 m, vi[i]=600 m^3, vo[i]=100 m^3:
    # area=10,000 m^2; gain=500 m^3; delta_area=500/10,000=0.05 m (5 cm).
    # Despite its old name, delta_area stores a HEIGHT, not an area.
    # Model: convert gain/loss of sand into vertical coastline elevation change.
    # PAPER EQ. (2), p. 5509: old CEM used delta_F=Qs_net*dt/(W^2*D_i).
    # F was a horizontal filling fraction and D_i was depth of closure.
    # CEM2D replaces that fraction with vertical height (paper Sec. 3):
    # delta_z=(V_in-V_out)/W^2. The timestep is already included in the volumes.
    delta_area = (vi[i] - vo[i]) / (s.CellWidth * s.CellWidth)
    # Read s.X[i] and s.Y[i] to find this shoreline point's actual grid cell.
    # Example i=3, X[3]=7, Y[3]=4 -> VolumeChange[7][4].
    # += means add delta_area to the value already stored there.
    # Example old change=0.02, new change=0.05 -> stored change=0.07 m.
    # Model: collect all height changes before applying them to the actual terrain.
    # At this stage VolumeChange holds metres, not m^3 (see volume_recal).
    s.VolumeChange[s.X[i]][s.Y[i]] += delta_area
    # Diagnostic DeltaArea.out writing is outside the numerical port.


def transport_sediment_sweep(s, draw=rand_zero_to_one):
    """Original TransportSedimentSweep(); ErodeTheBeach is an empty method."""
    # draw is a function returning a random number (0.001 to 1.000).
    # draw()*2>1 tests whether that number is greater than 0.5.
    # If True, order is range(TotalBeachCells), which goes 0,1,...,n-1.
    # Otherwise use range(n-1,-1,-1), which goes n-1,...,1,0.
    # Example n=4, draw=0.8 -> 0,1,2,3; draw=0.3 -> 3,2,1,0.
    # Model: choose a scanning direction as in the original, without altering
    # which shoreline points are updated. The order can matter numerically.
    order = (range(s.TotalBeachCells) if draw()*2 > 1
             else range(s.TotalBeachCells-1, -1, -1))
    # for i in order assigns the next index from the chosen range to i.
    # Call adjust_shore(s,i) for that point; it stores its net height change.
    # Repeat until every index in order has been visited.
    for i in order:
        adjust_shore(s, i)


def volume_recal(s):
    """Original VolumeRecal, lines 12822–12994, numerical portion only."""
    # s.CellWidth is W, the side length in metres. Multiply W by itself.
    # Example W=100 -> area=10,000 m^2. Save this for all cells.
    area = s.CellWidth * s.CellWidth
    # The outer y loop visits rows ymax-1 down to zero; the inner x loop
    # visits 0 to pbEnd-1. Together they visit all cells, including padding.
    # Example ymax=3,pbEnd=4: process (0,2),(1,2),(2,2),(3,2), then row 1,
    # then row 0. Model: apply the stored changes to the sediment columns.
    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            # VolumeChange[x][y] currently contains the accumulated height change (m).
            # *= area means replace it with its old value multiplied by cell area.
            # Example 0.05 m * 10,000 m^2=500 m^3. It now contains a VOLUME change.
            s.VolumeChange[x][y] *= area
            # += adds this net volume to the cell's existing sediment volume.
            # Example Volume=60,000 m^3, change=500 -> Volume=60,500 m^3.
            # Negative change removes volume. This applies the alongshore sediment balance.
            s.Volume[x][y] += s.VolumeChange[x][y]
            # Divide the new sediment volume by area to get the new sediment thickness.
            # Example 60,500/10,000=6.05 m. Store it in TElevationCS[x][y].
            s.TElevationCS[x][y] = s.Volume[x][y] / area
            # DomainDepthCS is the base of this cell on the internal height ruler.
            # Add the new thickness to that base. Example base=20 m, thickness=6.05 m
            # -> TElevationDomain=26.05 m (the cell's new surface elevation).
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            # Compare the new surface with the water-level threshold, exactly as in load_dem.
            # int converts True to 1 (dry), False to 0 (wet).
            # Model: erosion or deposition may change a cell from land to water or vice versa.
            # This is CEM2D's evolving vertical terrain (paper Sec. 3, Fig. 4).
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
    # _clear_grid(s.VolumeChange) sets every entry in the change table to zero.
    # It runs after the nested loops, once all changes are applied.
    # Model: the same transported volume must not be added again next step.
    _clear_grid(s.VolumeChange)


def depth_elevation(s):
    """Original DepthElevation, lines 12995–13039."""
    # area=W*W, the area of every square grid cell.
    # This function is similar to volume_recal, but for slope-driven sand movement
    # rather than alongshore wave transport (paper Sec. 3, Eq. 3).
    area = s.CellWidth * s.CellWidth
    # Again visit all rows in reverse and columns in forward order.
    # The x and y loop variables identify the current grid cell.
    for y in range(s.ymax - 1, -1, -1):
        for x in range(s.pbEnd):
            # Read SedimentChange[x][y] (height change from slope redistribution, metres).
            # Add it to the previous sediment thickness TElevationCS[x][y].
            # Example old thickness=6 m, change=-0.75 m -> new thickness=5.25 m.
            s.TElevationCS[x][y] += s.SedimentChange[x][y]
            # If the resulting thickness is negative, replace it with zero.
            # Example -0.2 becomes 0. Model: sediment cannot extend below the shelf base.
            # The zero clamp can affect sediment balance if it activates; check conservation.
            if s.TElevationCS[x][y] < 0:
                s.TElevationCS[x][y] = 0
            # Add the base height to the updated thickness to get the surface elevation.
            # Then multiply thickness by area to get its new volume in m^3.
            # Example base=20, thickness=5.25 -> surface=25.25 m;
            # with W=100, volume=5.25*10,000=52,500 m^3.
            s.TElevationDomain[x][y] = s.TElevationCS[x][y] + s.DomainDepthCS[x][y]
            s.Volume[x][y] = s.TElevationCS[x][y] * area
            # Compare the new surface elevation with the water level plus reference offset
            # and tolerance. Store 1 if dry or 0 if wet, just as in volume_recal.
            s.AboveWater[x][y] = int(s.TElevationDomain[x][y] >=
                                    s.WaterLevel + s.maxDomainDepth + s.WDThreshold)
    # Clear the slope-change table once all cells have been updated.
    # Model: the next slope sweep starts with no pending height changes.
    _clear_grid(s.SedimentChange)


def _landslide_cell(s, x, y):
    # Preserve the original three-neighbour loop (the fourth stays zero).
    # This function receives one grid coordinate x,y, not a shoreline index i.
    # neighbors is a tuple of four coordinate tuples, in this exact order:
    # (x,y+1), (x+1,y), (x,y-1), (x-1,y).
    # Example x=3,y=4 -> ((3,5),(4,4),(3,3),(2,4)).
    # Each pair identifies an adjacent square sharing a side with the centre.
    # Model: examine downhill slopes between cells (paper Sec. 3, Fig. 6).
    neighbors = ((x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y))
    # [0.0]*4 creates the list [0.0,0.0,0.0,0.0].
    # height[n] will store the positive drop to neighbour n (metres).
    # stable[n] will store its maximum permitted transfer thickness (metres)
    # under the original critical-drop formula. Both start with four zeros.
    height = [0.0] * 4
    stable = [0.0] * 4
    # range(3) gives n=0,1,2, not 3. Only the first three neighbours are tested.
    # The fourth entry remains zero, although the tuple lists four neighbours.
    # Model limitation: the original code excludes the negative-x neighbour
    # from this calculation, unlike a full four-direction rule. Retain for baseline;
    # review the directional bias when developing BaCEM.
    for n in range(3):
        # neighbors[n] returns a pair. The comma assignment unpacks it into nx,ny.
        # Example n=0, x=3,y=4 -> nx=3, ny=5. These are neighbour coordinates.
        nx, ny = neighbors[n]
        # Read the central surface height TElevationDomain[x][y] and subtract
        # the neighbour surface height TElevationDomain[nx][ny].
        # max(0.0,result) keeps the result only if it is positive.
        # Example centre=5 m, neighbour=2 m -> height[n]=3 m.
        # If neighbour=6 m, difference=-1 -> height[n]=0 (no downhill drop).
        # Model: sediment can move from higher to lower cells.
        height[n] = max(0.0, s.TElevationDomain[x][y] - s.TElevationDomain[nx][ny])
        # Read the drop from height[n], subtract 1.01 m, divide by 2, then clamp at 0.
        # Example drop=3 m: (3-1.01)/2=0.995 m, so stable[n]=0.995.
        # Example drop=0.8 m: (0.8-1.01)/2<0, so stable[n]=0.
        # PAPER EQ. (3), p. 5510: delta_z/delta_w > m_cr (critical slope).
        # At W=100 m, this code's fixed 1.01 m drop means m_cr=1.01/100=0.0101.
        # Why divide excess drop by 2? Moving thickness t lowers the source by t
        # and raises the equal-area neighbour by t, reducing the gap by 2*t.
        # Example if t=0.995, a 3 m gap shrinks to 1.01 m.
        # This is an allowed transfer, not necessarily the amount actually moved.
        # Model limitation: threshold is a fixed height, not scaled by cell width.
        stable[n] = max(0.0, (height[n] - 1.01) / 2)
    # stable[:3] slices the list from its beginning through index 2.
    # sum(...) adds those first three values. Example [0.4,0.6,0,0] -> total=1.0.
    # This total will be used to give each neighbour a share of the sand.
    total = sum(stable[:3])
    # max(height) finds the largest of the four stored drops, then /2 halves it.
    # Example height=[3,0,0,0] -> available=3/2=1.5 m.
    # This is the original starting allowance for the later transfer calculation.
    available = max(height) / 2
    # change is a new list of four zero transfer amounts; count is a sum initially 0.
    # Each change[n] will contain the thickness actually moved to neighbour n.
    change = [0.0] * 4
    count = 0.0
    # Again visit n=0,1,2. This loop calculates the share sent to each neighbour.
    for n in range(3):
        # Divide stable[n] by total and multiply by 100 to get a percentage.
        # Example stable=[0.4,0.6,0,0], total=1.0: percent=40 for n=0, 60 for n=1.
        # _divide is the helper that returns NaN when both values are zero.
        percent = _divide(stable[n], total) * 100
        # math.isnan(percent) checks whether the result is undefined (NaN).
        # The or also checks for a zero downhill drop. If either holds, set percent=0.
        # Model: no share is assigned when there is no suitable excess slope.
        if math.isnan(percent) or height[n] == 0:
            percent = 0.0
        # Read the expression inside min(...): percent/100 turns the share back
        # into a fraction. Multiply by available, then divide by 2 once more.
        # Compare that with stable[n] and keep whichever is smaller.
        # Example one neighbour drops 3 m: stable=0.995, share=100%, available=1.5.
        # min((100/100*1.5)/2,0.995)=min(0.75,0.995)=0.75 m.
        # Model: the original uses only a limited transfer in one pass.
        # The cap prevents this pair from transferring more than the calculated allowance.
        change[n] = min((percent / 100 * available) / 2, stable[n])
        # Add change[n] to count. Example moves 0.4 and 0.3 -> count=0.7 m.
        # count is the total thickness to subtract from the central cell.
        count += change[n]
    # -= means subtract and assign back. Example central pending change=0,
    # count=0.75 -> SedimentChange[x][y]=-0.75 m.
    # The actual elevation is not changed yet; store a pending loss.
    s.SedimentChange[x][y] -= count
    # enumerate(neighbors) returns (index, coordinate_pair) for every neighbour.
    # The pattern n,(nx,ny) unpacks both the index and its coordinate pair.
    # For example, first result (0,(3,5)) gives n=0,nx=3,ny=5.
    # Add change[n] to the neighbour's pending height change.
    # The fourth neighbour is visited here but receives zero.
    # Model: a 0.75 m loss at one equal-area cell is a 0.75 m gain elsewhere.
    # The transfer itself conserves sediment volume; the later zero clamp and
    # boundaries still need checking in a whole-domain conservation test.
    for n, (nx, ny) in enumerate(neighbors):
        s.SedimentChange[nx][ny] += change[n]


def oops_im_landsliding(s):
    """Original OopsImLandsliding, lines 12222–12718."""
    # counter is the current numerical step index in s. % means remainder.
    # Example 20%10=0, 21%10=1. The block runs at indices 0,10,20,... only.
    # Model: apply the downhill-slope correction periodically rather than every day.
    # Paper Sec. 3 identifies redistribution frequency and threshold as key controls.
    if s.counter % 10 == 0:
        # range(2) gives repeat=0 then 1. The variable is not used in the body;
        # the outer loop simply repeats the following grid sweep twice.
        for repeat in range(2):
            # For x, start at index 2 and stop before pbEnd-2; the last visited is pbEnd-3.
            # For every x, y goes from 2 to ymax-3. Example pbEnd=8,ymax=7:
            # x=2,3,4,5 and y=2,3,4. Two outer columns/rows on each side are skipped.
            # Model: run the slope correction on the selected interior cells.
            for x in range(2, s.pbEnd - 2):
                for y in range(2, s.ymax - 2):
                    # Call _landslide_cell(s,x,y) for each selected cell. It adds pending changes
                    # into SedimentChange but does not directly change the surface height.
                    _landslide_cell(s, x, y)
                # Notice indentation: this line is INSIDE the x loop but OUTSIDE the y loop.
                # After processing every y for one x column, apply the pending changes by
                # calling depth_elevation(s), which also clears the pending table.
                # Model: the next x column sees the updated heights. This order is part of
                # the original numerical method and can affect directional bias.
                depth_elevation(s)


def shoreline_landslide(s):
    """Original ShorelineLandslide (unused in main loop), lines 12719–12821."""
    # i visits the shoreline list from index 1 to TotalBeachCells-2.
    # s.X[i] and s.Y[i] convert each shoreline point into a grid coordinate.
    # Call _landslide_cell on those points, then apply all changes after the loop.
    # Model: an optional shoreline-only slope correction, not used by the active step.
    for i in range(1, s.TotalBeachCells - 1):
        _landslide_cell(s, s.X[i], s.Y[i])
    depth_elevation(s)


def do_source(s):
    """Original DoSource, lines 21101–21158 (optional process)."""
    # NumSources counts chosen places where sediment is added. j indexes them.
    # i visits the allocated shoreline storage (MaxBeachLength slots).
    # This optional source routine is not called by advance_morphology.
    for j in range(s.NumSources):
        for i in range(s.MaxBeachLength):
            # Compare the shoreline point's column s.X[i] with source column SourceX[j].
            # Only when they match does the indented addition code run.
            if s.X[i] == s.SourceX[j]:
                # ColumnSources==1 means a column source: add 0.001 to that cell's volume.
                # Otherwise also compare its row with SourceY[j] to select a specific point.
                # At the matching point, add 5*W*W m^3 (5 m thickness times cell area).
                # Model: optional external sediment supply. It is separate from Eq. (1).
                if s.ColumnSources == 1:
                    s.Volume[s.X[i]][s.Y[i]] += 0.001
                elif s.Y[i] == s.SourceY[j]:
                    s.Volume[s.X[i]][s.Y[i]] += 5 * s.CellWidth * s.CellWidth


def do_sink(s, draw=rand_zero_to_one):
    """Original DoSink(), optional and inactive in CEMmain()."""
    # HaveSinks==0 means no enabled sink. draw()>Sinkiness means a random
    # number exceeds the activation threshold. If either is true, return early.
    # Example Sinkiness=0.3 and draw=0.8 -> no sink operation.
    # This optional process is not called by the active timestep.
    if s.HaveSinks == 0 or draw() > s.Sinkiness:
        return
    # j visits configured sinks, i visits stored shoreline slots.
    # A cell matches if its column equals SinkX[j] AND either column mode is on
    # or its row equals SinkY[j]. The parentheses group that second test.
    # Set Volume[x][y]=0.0 for a match.
    # Model: this removes all stored sediment volume at the selected cells;
    # it is a prescribed sink rather than the normal wave-transport equation.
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
    # START OF ONE MORPHOLOGY STEP. s is the container created in create_state.
    # A wave angle, period and height have already been selected in engine.py.
    # This function updates the coast for that step. Read the following blocks
    # in order; together they show the whole active model.
    #
    # STEP 1: save current volumes and clear the change table.
    # s.ymax is the total number of grid rows (e.g. 5), not a list.
    # Python first evaluates s.ymax-1: 5-1=4.
    # range(start,stop,step) then becomes range(4,-1,-1).
    # The first argument is the starting value, the second is the excluded stop,
    # and the third is the amount added after each iteration.
    # Therefore y takes 4,3,2,1,0. y is a number given by range, NOT an item
    # read from s.ymax. The colon opens the indented loop body.
    for y in range(s.ymax-1, -1, -1):
        # s.pbEnd is the total computational column count, including side copies.
        # For example, if s.pbEnd=6, range(6) gives 0,1,2,3,4,5.
        # x takes each of these values for EVERY y. Because this loop is indented
        # inside the y loop, it finishes all six columns before moving to the next row.
        # First y=4: x=0..5. Then y=3: x=0..5. Finally y=0: x=0..5.
        # Example grid size 6x5 -> 30 visits, one per cell.
        for x in range(s.pbEnd):
            # s.Volume is a 2D table. [x][y] selects a column, then a row.
            # The value on the right is read first. Example x=2,y=4:
            # s.Volume[2][4]=50,000 m^3. The = copies this number into
            # s.PreviousVolume[2][4]. PreviousVolume is another table of the same size.
            # Model: keep a snapshot of the old sediment volume before the new update.
            s.PreviousVolume[x][y] = s.Volume[x][y]
            # s.VolumeChange[x][y]=0.0 replaces the previous pending change at this cell
            # with zero. Example old change=500 -> 0. It does NOT erase s.Volume[x][y].
            # Model: start a fresh erosion/deposition calculation for this timestep,
            # so a previous change is not counted twice. Both inner statements run
            # for every cell of the computational grid.
            s.VolumeChange[x][y] = 0.0
    # STEP 2: set the water level for this step.
    # s.DoTides was set in create_state (0 off, 1 on). == compares values.
    # If DoTides equals 1, execute the indented tidal block.
    if s.DoTides == 1:
        # WLCount is an index into the precomputed water-level list WLArray.
        # +=1 means WLCount=WLCount+1. Starting at -1, the first step uses index 0.
        s.WLCount += 1
        # len(WLArray)-1 gives its last valid index. Example [0,1,2,1,0] has
        # length 5 and last index 4. If WLCount becomes 5, reset it to 0.
        # In the original reset branch WaterLevel is not reassigned that step.
        if s.WLCount > len(s.WLArray)-1:
            s.WLCount = 0
        # Otherwise read the current list entry. Example WLCount=2,
        # WLArray=[0,1,2,1,0] -> WaterLevel=WLArray[2]=2 m.
        # Model: change the water height according to the prescribed tide (Sec. 3).
        else:
            s.WaterLevel = s.WLArray[s.WLCount]
    # This else belongs to if s.DoTides==1. With tides disabled, set WaterLevel=0.
    else:
        s.WaterLevel = 0.0
    # DoSLR is another independent on/off flag. If enabled, add sea-level rise.
    # SLRCount is the index of the prescribed SLRArray; increment by 1.
    if s.DoSLR == 1:
        s.SLRCount += 1
        # If the index is past the final list entry, use the stored final rise s.SLR.
        # Otherwise use the value at SLRArray[SLRCount]. In either case += adds
        # that rise to the water level already set above (not to the previous day's
        # water level). Example tide=0.4 m and rise=0.1 -> new level=0.5 m.
        # Model: the tide and sea-level-rise modes may operate together (Sec. 3, 4.3).
        if s.SLRCount > len(s.SLRArray)-1:
            s.WaterLevel += s.SLR
        else:
            s.WaterLevel += s.SLRArray[s.SLRCount]
    # STEP 3: prepare boundary and shoreline work data.
    # Call periodic_boundary_copy(s). The function defined in Section 1 copies
    # opposite-side strips into the extra columns. It updates the tables inside s.
    periodic_boundary_copy(s)
    # Call zero_vars(s) from grid.py to reset old shoreline coordinates,
    # shadow flags and transport work arrays. No physical sediment is removed.
    # Model: rebuild the shoreline and transport for this new geometry.
    zero_vars(s)
    # The comma assignment sets FellOffArray="y" and FindStart=1.
    # The first flag means the shoreline search has not yet succeeded;
    # FindStart is the first search column. The next line sets the equivalent
    # rock-search flag and start index (rock routines are not active here).
    s.FellOffArray, s.FindStart = "y", 1
    s.FellOffRockArray, s.FindRockStart = "y", 0
    # STEP 4: locate the shoreline (paper Sec. 3, Fig. 5).
    # If tides are enabled, call find_tide_beach(s) from Section 3 first.
    # It compares all cell surface heights with the new water level and updates
    # AboveWater flags. If tides are disabled, skip this explicit classification.
    if s.DoTides == 1:
        find_tide_beach(s)
    # while s.FellOffArray=="y" repeats as long as the search reports failure.
    # The called search function changes that flag inside s when successful.
    while s.FellOffArray == "y":
        # If tides are on, use find_tide_beach_cells; otherwise use find_beach_cells.
        # Both receive the same state and starting column and fill the ordered lists
        # s.X and s.Y. For example X=[2,3,4], Y=[5,5,6] describes three points.
        # Their detailed grid search is in grid.py; you can skip its code initially.
        # Model: find the current land-water boundary before calculating wave transport.
        if s.DoTides == 1:
            find_tide_beach_cells(s, s.FindStart)
        else:
            find_beach_cells(s, s.FindStart)
        # Increase FindStart by FindCellError (default 5) after each search.
        # Example first start=1 -> next=6. If another attempt is needed, try there.
        s.FindStart += s.FindCellError
        # pbEnd//2 gives half the computational column count as a whole number.
        # If FindStart is greater than that limit, return False and exit this function.
        # The simulation driver treats False as a stop condition.
        if s.FindStart > s.pbEnd//2:
            return False
    # STEP 5: call shadow_sweep(s) to store "y"/"n" for every shoreline point.
    # The "y" points are sheltered by other land; waves cannot drive transport
    # out of such cells under the original rule (paper Fig. 3).
    shadow_sweep(s)
    # Call determine_angles(s), which reads s.X and s.Y and fills the shoreline
    # orientation lists and central/upwind method flags (Section 3 above).
    # Model: Eq. (1) needs the local shoreline orientation theta.
    determine_angles(s)
    # STEP 6: call determine_sed_transport(s). It selects the direction and
    # local angle, then calls sed_trans to transform waves and compute Eq. (1).
    # The result is stored in VolumeAcrossBorder (desired border volumes).
    determine_sed_transport(s)
    # Call flow_in_cell(s). It reads left/right direction pairs and stores
    # R, L, C or D for each cell, telling how its two flows combine.
    flow_in_cell(s)
    # Call fix_flow(s). It reads the desired amounts and the assumed sediment
    # depth, then fills ActualVolumeAcross with the limited amounts.
    # Model: prevent the requested transport from exceeding the original allowance.
    fix_flow(s)
    # STEP 7: call find_average_shoreface(s). It fills direction and numCells
    # using the local underwater profile and the original grid-search rules.
    find_average_shoreface(s)
    # Pass s and the draw function to transport_sediment_sweep (not draw()).
    # The called function chooses a scan order, then calls adjust_shore at each
    # point. It collects height changes in VolumeChange from net sediment flux.
    # This is CEM2D's vertical counterpart to the older CEM Eq. (2).
    transport_sediment_sweep(s, draw)
    # STEP 8: call volume_recal(s). Convert those pending height changes into
    # actual volume changes, update sediment thickness and surface elevation,
    # then reclassify land and water and clear VolumeChange.
    volume_recal(s)
    # Call oops_im_landsliding(s). On every tenth counter step it performs two
    # slope-redistribution sweeps and updates the terrain (paper Eq. 3).
    # Model: the new terrain becomes the starting terrain for the next step.
    oops_im_landsliding(s)
    # return True tells the caller that this morphology step finished.
    # The software driver in engine.py manages the clock and output, then
    # selects further waves and repeats the process. This function changes s
    # rather than returning a new grid, so the new coast is already in memory.
    return True


def advance_wave_cycle(s, draw=rand_zero_to_one, report=None):
    """Compatibility entry point; the software driver lives in engine.py."""
    # This wrapper is for software callers (GUI, CLI, tests). It imports the
    # function of the same name from engine.py when needed. "as run_cycle"
    # gives it a different local name, so we do not call this wrapper recursively.
    from .engine import advance_wave_cycle as run_cycle
    # Pass through the same s, draw function and optional report callback.
    # Return the result of the driver. Model: the actual physics is in the
    # functions above; engine.py handles simulation scheduling and reporting.
    return run_cycle(s, draw, report)
