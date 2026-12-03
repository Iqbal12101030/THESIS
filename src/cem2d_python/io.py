# CEM2D Python reference port, GPL v3; see references/cem2d-v1.1.
"""Headless input/output for the CEM2D numerical model."""
from pathlib import Path


def read_dem(path):
    """Read an ESRI ASCII grid as [x][y], with y increasing northward."""
    with Path(path).open() as f:
        header = dict(line.lower().split() for line in (f.readline() for _ in range(6)))
        nx, ny = int(header["ncols"]), int(header["nrows"])
        values = [float(v) for v in f.read().split()]
    if len(values) != nx*ny:
        raise ValueError("DEM cell count does not match header")
    nodata = float(header["nodata_value"])
    if nodata in values:
        raise ValueError("DEM contains NoData; prepare a complete grid first")
    dem = [[values[(ny-1-y)*nx+x] for y in range(ny)] for x in range(nx)]
    return dem, header


def write_dem(path, s, header):
    """Save model-datum elevation (TElevationDomain) for the unpadded domain."""
    with Path(path).open("w") as f:
        for key, value in (("ncols", s.xmax), ("nrows", s.ymax),
                           ("xllcorner", header["xllcorner"]),
                           ("yllcorner", header["yllcorner"]),
                           ("cellsize", s.CellWidth), ("NODATA_value", -9999)):
            f.write(f"{key} {value}\n")
        for y in range(s.ymax-1, -1, -1):
            f.write(" ".join(str(s.TElevationDomain[x][y])
                             for x in range(s.xDisplayStart, s.xDisplayEnd))+"\n")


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
