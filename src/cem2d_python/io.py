# CEM2D Python reference port, GPL v3; see references/cem2d-v1.1.
"""Input/output for the archived 100 m CEM2D numerical reference."""
import math
import gzip
from pathlib import Path


def read_dem(path):
    """Read a complete ESRI ASCII grid into the CEM2D x-major, south-up domain."""
    source = Path(path)
    # The repository's bundled reference grid is distributed as .txt.gz.
    opener = gzip.open if source.suffix.lower() == ".gz" else open
    with opener(source, "rt", encoding="utf-8-sig") as file:
        header = dict(line.lower().split() for line in (file.readline() for _ in range(6)))
        nx, ny = int(header["ncols"]), int(header["nrows"])
        if nx <= 0 or ny <= 0:
            raise ValueError("DEM dimensions must be positive")
        values = [float(value) for value in file.read().split()]
    if len(values) != nx * ny:
        raise ValueError("DEM cell count does not match header")
    nodata = float(header["nodata_value"])
    geometry = [float(header[key]) for key in ("xllcorner", "yllcorner", "cellsize")]
    if not math.isfinite(nodata) or not all(math.isfinite(value) for value in geometry):
        raise ValueError("DEM header contains non-finite metadata")
    if geometry[2] <= 0:
        raise ValueError("DEM cell size must be positive")
    if any(not math.isfinite(value) or value == nodata for value in values):
        raise ValueError("DEM contains NoData or non-finite cells; prepare a complete grid first")
    dem = [[values[(ny - 1 - y) * nx + x] for y in range(ny)] for x in range(nx)]
    return dem, header


def write_dem(path, s, header):
    """Write the N-column central CEM2D window, in its internal model datum."""
    with Path(path).open("w") as file:
        for key, value in (("ncols", s.xmax), ("nrows", s.ymax),
                           ("xllcorner", header["xllcorner"]),
                           ("yllcorner", header["yllcorner"]),
                           ("cellsize", s.CellWidth), ("NODATA_value", -9999)):
            file.write(f"{key} {value}\n")
        for y in range(s.ymax - 1, -1, -1):
            file.write(" ".join(str(s.TElevationDomain[x][y])
                                for x in range(s.xDisplayStart, s.xDisplayEnd)) + "\n")


def real_wave_in(s):
    """Consume one angle/period/height triple from the original repeated wave series."""
    if s.autorestart == 1:
        s.readwavename = f"INPUT_FILES/WaveClimate/WaveClimate_{s.Restart_count}.dat"
    else:
        s.readwavename = s.wave_filename
    if s.counter == 0:
        s.realWave_Content = " ".join(Path(s.readwavename).read_text().split())
        s.realWave_Split = s.realWave_Content.split()  # empty input produces []
        s.Wavecount = 0
        if not s.realWave_Split or len(s.realWave_Split) % 3 != 0:
            raise ValueError("Wave climate input must contain complete angle/period/height triples")
        # Validate all rows before simulation modifies any state, preventing partial runs.
        for i in range(0, len(s.realWave_Split), 3):
            angle, period, height = map(float, s.realWave_Split[i:i + 3])
            if (not all(math.isfinite(v) for v in (angle, period, height))
                    or period <= 0 or height <= 0):
                raise ValueError(f"Invalid wave forcing triple at record {i // 3 + 1}")
    if s.Wavecount == len(s.realWave_Split):
        s.Wavecount = 0
    s.WaveAngleIn = float(s.realWave_Split[s.Wavecount])
    s.WavePeriodIn = float(s.realWave_Split[s.Wavecount + 1])
    s.WaveHeightIn = float(s.realWave_Split[s.Wavecount + 2])
    s.Wavecount += 3
