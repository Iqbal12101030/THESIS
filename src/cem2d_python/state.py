# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
# License: ../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt
"""Supporting storage allocation for the numerical model."""


def allocate_arrays(s, ymax):
    """Allocate original grid and shoreline storage with unchanged defaults."""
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
