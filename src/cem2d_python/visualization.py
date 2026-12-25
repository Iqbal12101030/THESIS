"""Presentation-only DEM rendering helpers (no changes to CEM2D physics).

CEM2D stores model-domain elevations with a constant maxDomainDepth offset.
Plot seabed/land elevations after subtracting that offset, in metres relative
to the input DEM's vertical reference. Colors split water from land at the
model's current water level (tide and sea-level rise), as the model and the
original CEM2D display do. Wave height never changes the colors.
"""
import math
from pathlib import Path


SEA_STOPS = ((0.0, (161, 201, 229)), (0.45, (50, 116, 182)),
             (1.0, (11, 43, 102)))
LAND_STOPS = ((0.0, (237, 213, 164)), (0.5, (167, 119, 79)),
              (1.0, (66, 39, 30)))
# Lowest land elevation above the water level (m): the model's WDThreshold.
LAND_MIN = 0.005


def elevation_matrix(state):
    """Central N-column DEM, x-major and south-up, relative to DEM datum."""
    datum = state.maxDomainDepth
    return [[float(state.TElevationDomain[x][y] - datum)
             for y in range(state.ymax)]
            for x in range(state.xDisplayStart, state.xDisplayEnd)]


def range_for_elevations(elevation, bottom=0, top=None):
    """Color limits (seabed, land) from the DEM rows bottom:top.

    Each side ends at its 98th percentile of depth or height, so a few extreme
    cells, such as a boundary row, cannot flatten the rest of the map. Cells
    beyond a limit take the end color. Sides split at LAND_MIN.
    """
    values = [v for col in elevation for v in col[bottom:top]
              if math.isfinite(v)]
    if not values:
        raise ValueError("DEM has no finite elevation values")

    def limit(sizes):
        if not sizes:
            return 0.0
        sizes.sort()
        return sizes[math.ceil(0.98 * len(sizes)) - 1] or sizes[-1]

    return (-limit([-v for v in values if v < LAND_MIN]),
            limit([v for v in values if v >= LAND_MIN]))


def _interpolate(stops, fraction):
    fraction = max(0.0, min(1.0, fraction))
    for (x0, c0), (x1, c1) in zip(stops, stops[1:]):
        if fraction <= x1:
            blend = (fraction - x0) / (x1 - x0)
            return tuple(round(a + blend * (b - a)) for a, b in zip(c0, c1))
    return stops[-1][1]


def color_for_elevation(elevation, minimum, maximum, water_level=0.0):
    """Blue for cells under water; tan/brown for land above the water level."""
    if not math.isfinite(elevation):
        return "#dedede"
    height = elevation - water_level
    if height < LAND_MIN:
        span = max(0.0, water_level - minimum)
        rgb = _interpolate(SEA_STOPS, -height / span if span else 0.0)
    else:
        span = max(0.0, maximum - water_level)
        rgb = _interpolate(LAND_STOPS, height / span if span else 0.0)
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def contour_segments(elevation, level=0.0):
    """Interpolated isoline segments (x,y measured in grid cell-centre units).

    Unlike one shoreline height per column, marching squares preserves
    headlands, islands and multiple shoreline branches. An ambiguous saddle
    is connected consistently; no invented geographic location is inferred.
    """
    nx = len(elevation)
    if nx < 2:
        return []
    ny = len(elevation[0])
    if ny < 2 or any(len(col) != ny for col in elevation):
        raise ValueError("DEM must be a rectangular grid of at least 2x2")
    result = []
    for x in range(nx - 1):
        for y in range(ny - 1):
            values = (elevation[x][y], elevation[x + 1][y],
                      elevation[x + 1][y + 1], elevation[x][y + 1])
            corners = ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1))
            edges = ((0, 1), (1, 2), (2, 3), (3, 0))
            crossings = []
            for a, b in edges:
                va, vb = values[a], values[b]
                if (va >= level) == (vb >= level):
                    continue
                weight = (level - va) / (vb - va)
                xa, ya = corners[a]
                xb, yb = corners[b]
                crossings.append((xa + weight * (xb - xa),
                                  ya + weight * (yb - ya)))
            if len(crossings) == 2:
                result.append((crossings[0], crossings[1]))
            elif len(crossings) == 4:
                result.append((crossings[0], crossings[1]))
                result.append((crossings[2], crossings[3]))
    return result


def sea_connected_waterline(elevation, level=0.0):
    """Contour only water connected to the offshore cross-shore boundary.

    A generic elevation isoline also encloses isolated inland depressions.
    Those are not part of the marine waterline. This display-only function
    identifies submerged cells connected by an edge (4-neighbour topology)
    to the seaward y-boundary, then contours that connected region.
    The seaward edge is inferred only when one cross-shore edge has more
    submerged cells; equally wet edges are both retained. The original
    elevations and CEM2D state are never modified.
    """
    from collections import deque

    nx = len(elevation)
    if nx < 2:
        return []
    ny = len(elevation[0])
    if ny < 2 or any(len(col) != ny for col in elevation):
        raise ValueError("DEM must be a rectangular grid of at least 2x2")
    wet = [[value < level for value in col] for col in elevation]
    south = sum(wet[x][0] for x in range(nx))
    north = sum(wet[x][ny - 1] for x in range(nx))
    if north == 0 and south == 0:
        return []
    edges = []
    if south >= north and south:
        edges.append(0)
    if north >= south and north:
        edges.append(ny - 1)

    connected = [[False] * ny for _ in range(nx)]
    queue = deque()
    for y in edges:
        for x in range(nx):
            if wet[x][y] and not connected[x][y]:
                connected[x][y] = True
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y),
                       (x, y - 1), (x, y + 1)):
            if (0 <= xx < nx and 0 <= yy < ny and wet[xx][yy]
                    and not connected[xx][yy]):
                connected[xx][yy] = True
                queue.append((xx, yy))

    # Replace isolated, non-marine wet vertices with dry values only in this
    # temporary contour field. This leaves the actual DEM/coloring untouched.
    display_field = [
        [value if not wet[x][y] or connected[x][y] else level + 1.0
         for y, value in enumerate(column)]
        for x, column in enumerate(elevation)
    ]
    return contour_segments(display_field, level)


def shoreline_window(ny, *segment_sets, focus=True):
    """Display viewport in cross-shore cell-edge units [0,ny]."""
    if not focus:
        return 0.0, float(ny)
    samples = [p[1] for segments in segment_sets for segment in segments
               for p in segment]
    if not samples:
        return 0.0, float(ny)
    low = min(samples)
    high = max(samples)
    pad = max(8.0, min(25.0, ny * 0.055))
    start = max(0.0, math.floor(low - pad))
    stop = min(float(ny), math.ceil(high + pad + 1))
    minimum = min(float(ny), 36.0)
    if stop - start < minimum:
        midpoint = (start + stop) / 2
        start = max(0.0, midpoint - minimum / 2)
        stop = min(float(ny), start + minimum)
        start = max(0.0, stop - minimum)
    return start, stop


def geographic_corners(dem_path, header, bottom=0.0, top=None):
    """Return displayed geographic corner coords, or {} if CRS unavailable.

    A 100 m ESRI ASCII grid header does not identify its horizontal CRS.
    Require a matching .prj/.wkt sidecar and pyproj for a trustworthy
    transformation to WGS84. No optional geolocation is invented.
    """
    try:
        path = Path(dem_path)
        wkt_path = next((p for p in (
            path.with_suffix(".prj"), path.with_suffix(".PRJ"),
            path.with_suffix(".wkt")) if p.is_file()), None)
        if wkt_path is None:
            return {}
        from pyproj import CRS, Transformer
        source = CRS.from_wkt(wkt_path.read_text(encoding="utf-8-sig"))
        x0 = float(header["xllcorner"])
        y0 = float(header["yllcorner"])
        size = float(header["cellsize"])
        nx = int(header["ncols"])
        ny = int(header["nrows"])
        top = float(ny) if top is None else top
        transformer = Transformer.from_crs(source, CRS.from_epsg(4326),
                                            always_xy=True)
        corners = {}
        for name, x, y in (
            ("NW", x0, y0 + top * size),
            ("NE", x0 + nx * size, y0 + top * size),
            ("SW", x0, y0 + bottom * size),
            ("SE", x0 + nx * size, y0 + bottom * size),
        ):
            longitude, latitude = transformer.transform(x, y)
            if not all(math.isfinite(v) for v in (longitude, latitude)):
                return {}
            if abs(latitude) > 90 or abs(longitude) > 180:
                return {}
            corners[name] = (latitude, longitude)
        return corners
    except Exception:
        # Optional corrupted/incomplete CRS sidecars may never block the model.
        return {}


def corner_text(latitude, longitude):
    return "{:.5f}° {}, {:.5f}° {}".format(
        abs(latitude), "N" if latitude >= 0 else "S",
        abs(longitude), "E" if longitude >= 0 else "W")
