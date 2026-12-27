# Copyright 2019 Chloe Leach (GNU GPL v3). Modified version, see README.md.
# License: ../../LICENSE
"""state"""


def allocate_arrays(s, ymax):
    """Allocate arrays"""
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


def prepare(s):
    """Use the quick NumPy forms of the slow loops. False if NumPy is not installed."""
    try:
        from . import fast
    except ImportError:
        return False
    fast.use(s)
    return True
