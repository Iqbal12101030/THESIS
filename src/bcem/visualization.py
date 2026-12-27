"""Presentation-only DEM rendering helpers (no changes to model physics).

The model stores model-domain elevations with a constant maxDomainDepth offset.
Plot seabed/land elevations after subtracting that offset, in metres relative
to the input DEM's vertical reference. Colors split water from land at the
model's current water level (tide and sea-level rise), as the model
does. Wave height never changes the colors.
"""
import math
from collections import deque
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


def sea_cells(elevation, level=0.0):
    """Cells below level that connect by their sides to the offshore boundary.

    Isolated inland depressions are not part of the sea. The seaward edge is
    inferred only when one cross-shore edge has more submerged cells; equally
    wet edges are both retained.
    """
    nx = len(elevation)
    ny = len(elevation[0]) if nx else 0
    if nx < 2 or ny < 2 or any(len(col) != ny for col in elevation):
        raise ValueError("DEM must be a rectangular grid of at least 2x2")
    wet = [[value < level for value in col] for col in elevation]
    south = sum(col[0] for col in wet)
    north = sum(col[-1] for col in wet)
    edges = ([0] if south >= north else []) + ([ny - 1] if north >= south else [])
    sea = [[False] * ny for _ in range(nx)]
    queue = deque()
    for y in edges:
        for x in range(nx):
            if wet[x][y] and not sea[x][y]:
                sea[x][y] = True
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (0 <= xx < nx and 0 <= yy < ny and wet[xx][yy]
                    and not sea[xx][yy]):
                sea[xx][yy] = True
                queue.append((xx, yy))
    return sea


def shoreline_curves(elevation, level=0.0):
    """Smooth shoreline between the land and the sea; see land_outlines."""
    return land_outlines(sea_cells(elevation, level))


def land_outlines(water):
    """Closed outlines of the land, as control points in cell-edge units.

    The points are the middles of the cell sides between land and water. The
    window rounds them into a smooth curve, which stays within a quarter of a
    cell of those sides and never passes the centre of a cell. The outlines
    close one cell outside the grid, so only the real shoreline is on the map.
    Land cells that touch at a corner stay joined, as in the shoreline search.
    """
    nx, ny = len(water), len(water[0])
    # Repeat the border cells once, so the curve runs straight off the map.
    columns = [0, *range(nx), nx - 1]
    rows = [0, *range(ny), ny - 1]
    land = {(i - 1, j - 1) for i, x in enumerate(columns)
            for j, y in enumerate(rows) if not water[x][y]}

    # Cell sides between land and water, directed with the land on the left.
    sides = {}
    for x, y in land:
        for beside, start, end in (
                ((x, y - 1), (x, y), (x + 1, y)),
                ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
                ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
                ((x - 1, y), (x, y + 1), (x, y))):
            if beside not in land:
                sides.setdefault(start, []).append(end)

    curves = []
    while sides:
        start = next(iter(sides))
        end = sides[start][0]
        curve = []
        while start in sides:
            sides[start].remove(end)
            if not sides[start]:
                del sides[start]
            curve.append(((start[0] + end[0]) / 2, (start[1] + end[1]) / 2))
            # At a corner shared by two land cells, turn right to join them.
            right = (end[0] + end[1] - start[1], end[1] - end[0] + start[0])
            start, choices = end, sides.get(end, [])
            if choices:
                end = right if right in choices else choices[0]
        curves.append(curve)
    return curves


def shoreline_window(nx, ny, *curve_sets):
    """Display viewport in cross-shore cell-edge units [0,ny]."""
    samples = [y for curves in curve_sets for curve in curves
               for x, y in curve if 0 < x < nx and 0 < y < ny]
    if not samples:
        return 0.0, float(ny)
    low = min(samples)
    high = max(samples)
    pad = max(8.0, min(25.0, ny * 0.055))
    start = max(0.0, math.floor(low - pad))
    stop = min(float(ny), math.ceil(high + pad))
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
