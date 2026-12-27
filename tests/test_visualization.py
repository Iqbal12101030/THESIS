"""Independent, GUI-free checks of scientifically correct coastline display.

These checks must pass without Tk or pyproj; both are optional
for testing or georeferenced display. No numerical model code is modified.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import math
import random
import sys
import unittest

from test_core import ROOT
from bcem import model, visualization as v


class CoastalVisualizationTests(unittest.TestCase):
    def test_model_datum_is_removed_only_for_display(self):
        domain = [[1750.0, 1742.0], [1755.5, 1749.0]]
        model_state = SimpleNamespace(xDisplayStart=0, xDisplayEnd=2,
                                      ymax=2, maxDomainDepth=1750.0,
                                      TElevationDomain=domain, WaterLevel=4.0,
                                      OffShoreWvHt=8.0)
        self.assertEqual(v.elevation_matrix(model_state),
                         [[0.0, -8.0], [5.5, -1.0]])
        self.assertEqual(domain, [[1750.0, 1742.0], [1755.5, 1749.0]])

    def test_bathymetry_and_land_have_distinct_palettes(self):
        for _, (red, green, blue) in v.SEA_STOPS:
            self.assertGreater(blue, red, "Bathymetry must be rendered in blue")
        for _, (red, green, blue) in v.LAND_STOPS:
            self.assertGreater(red, green, "Land should be earth-toned")
            self.assertGreater(green, blue, "Land should not be green")

    def test_land_color_starts_at_the_model_wet_dry_threshold(self):
        self.assertEqual(v.LAND_MIN, model.create_state(6, 5).WDThreshold)

    def test_color_limits_follow_displayed_terrain_not_extreme_rows(self):
        column = [2000.0] + [float(z) for z in range(140, -60, -1)] + [-1000.0]
        dem = [column] * 5
        low, high = v.range_for_elevations(dem)
        self.assertTrue(-60 <= low <= -55 and 135 <= high <= 140, (low, high))
        low, high = v.range_for_elevations(dem, 121, 161)
        self.assertTrue(-19 <= low <= -18 and 19 <= high <= 20, (low, high))
        # Uniform, one-sided and mostly zero terrain remain drawable.
        self.assertEqual(v.range_for_elevations([[3.0, 3.0]]), (0.0, 3.0))
        self.assertEqual(v.range_for_elevations([[0.0] * 99 + [4.0]]),
                         (0.0, 4.0))

    @staticmethod
    def on_map(curves, nx, ny):
        return [p for curve in curves for p in curve
                if 0 < p[0] < nx and 0 < p[1] < ny]

    @staticmethod
    def rounded(curve, steps=8):
        """Points of the curve that the window draws."""
        for i, (bx, by) in enumerate(curve):
            ax, ay = curve[i - 1]
            cx, cy = curve[(i + 1) % len(curve)]
            for k in range(steps):
                t = k / steps
                a, c = (1 - t) ** 2 / 2, t ** 2 / 2
                yield (a * ax + (1 - a - c) * bx + c * cx,
                       a * ay + (1 - a - c) * by + c * cy)

    def test_shoreline_lies_on_the_sides_of_the_land_cells(self):
        field = [[-2.0 if y >= 3 else 1.0 for y in range(7)] for _ in range(5)]
        curves = v.shoreline_curves(field)
        self.assertEqual(sorted(self.on_map(curves, 5, 7)),
                         [(x + 0.5, 3.0) for x in range(5)])
        self.assertEqual(v.shoreline_curves([[-10.0] * 7 for _ in range(5)]), [])
        dry = v.shoreline_curves([[10.0] * 7 for _ in range(5)])
        self.assertEqual(self.on_map(dry, 5, 7), [])

    def test_smooth_shoreline_keeps_every_cell_on_its_own_side(self):
        draw = random.Random(1)
        for _ in range(40):
            nx, ny = 9, 12
            field = [[1.0 if y < 3 or (y < 10 and draw.random() < 0.5) else -1.0
                      for y in range(ny)] for _ in range(nx)]
            sea = v.sea_cells(field)
            curves = [list(self.rounded(c)) for c in v.shoreline_curves(field)]
            for x in range(nx):
                for y in range(ny):
                    crossings = sum(
                        (a[1] > y + 0.5) != (b[1] > y + 0.5) and x + 0.5 < a[0] +
                        (y + 0.5 - a[1]) / (b[1] - a[1]) * (b[0] - a[0])
                        for c in curves for a, b in zip(c, c[1:] + c[:1]))
                    self.assertEqual(crossings % 2 == 0, sea[x][y], (x, y))

    def test_smooth_shoreline_stays_within_a_quarter_cell(self):
        # A step, a one-cell spit and an island.
        field = [[1.0 if y < (3 if x < 4 else 5) or (x == 7 and y < 9)
                  or (x, y) == (2, 7) else -1.0 for y in range(12)]
                 for x in range(10)]
        sea = v.sea_cells(field)
        sides = [(x, y + 1, x + 1, y + 1) for x in range(10) for y in range(11)
                 if sea[x][y] != sea[x][y + 1]]
        sides += [(x + 1, y, x + 1, y + 1) for x in range(9) for y in range(12)
                  if sea[x][y] != sea[x + 1][y]]
        for curve in v.shoreline_curves(field):
            for x, y in self.rounded(curve):
                if 0 < x < 10 and 0 < y < 12:
                    gap = min(math.hypot(x - min(max(x, a), c), y - min(max(y, b), d))
                              for a, b, c, d in sides)
                    self.assertLessEqual(gap, 0.25 + 1e-9)

    def test_shoreline_traces_only_ocean_connected_wet_cells(self):
        # North is seaward; the small isolated landward depression is not sea.
        field = [[-3.0 if y >= 5 else 2.0 for y in range(9)]
                 for _ in range(9)]
        field[4][2] = -1.0
        original = [col[:] for col in field]
        self.assertFalse(v.sea_cells(field)[4][2])
        # The colors still show it as water, with its own outline.
        water = v.land_outlines([[z < 0 for z in col] for col in field])
        self.assertIn((4.5, 2.0), self.on_map(water, 9, 9))
        marine = self.on_map(v.shoreline_curves(field), 9, 9)
        self.assertEqual({y for _, y in marine}, {5.0})
        self.assertEqual(field, original, "display filtering must not mutate DEM")

        # A reversed coast must still have a seaward-connected shoreline.
        flipped = [col[::-1] for col in field]
        other = self.on_map(v.shoreline_curves(flipped), 9, 9)
        self.assertEqual({y for _, y in other}, {4.0})

    def test_shoreline_follows_the_water_level(self):
        field = [[-2.0 if y >= 4 else 1.0 for y in range(8)]
                 for _ in range(6)]
        self.assertTrue(self.on_map(v.shoreline_curves(field, 0.0), 6, 8))
        self.assertEqual(v.shoreline_curves(field, 1.5), [])
        # No submerged cell at either cross-shore edge => no defensible
        # ocean-connected shoreline; do not display inland-only contours.
        isolated = [[-1.0 if x == 3 and y == 3 else 2.0
                     for y in range(8)] for x in range(8)]
        self.assertEqual(self.on_map(v.shoreline_curves(isolated), 8, 8), [])

    def test_coastline_focus_and_full_domain(self):
        coast = [[(2.0, 137.5), (3.0, 137.7), (-1.0, 20.0)]]
        low, high = v.shoreline_window(53, 200, coast)
        self.assertLess(low, 137.5)
        self.assertGreater(high, 137.7)
        self.assertGreaterEqual(high-low, 36)
        self.assertLess(high-low, 60)
        self.assertEqual(v.shoreline_window(53, 200, []), (0.0, 200.0))

    def test_missing_optional_crs_is_silent(self):
        with TemporaryDirectory() as folder:
            dem = Path(folder) / "test.asc"
            dem.write_text("unused")
            head = dict(xllcorner=0, yllcorner=0,
                        ncols=53, nrows=200, cellsize=100)
            self.assertEqual(v.geographic_corners(dem, head), {})

    def test_crs_corner_labels_respect_displayed_zoom_bounds(self):
        class FakeCRS:
            @staticmethod
            def from_wkt(wkt):
                return "projected"
            @staticmethod
            def from_epsg(value):
                return "geographic"
        class FakeTransformer:
            @staticmethod
            def from_crs(a,b,always_xy=False):
                class Converter:
                    def transform(self, x, y):
                        return (x/100000.0, y/100000.0)
                return Converter()
        with TemporaryDirectory() as folder:
            dem = Path(folder) / "test.asc"
            dem.write_text("unused")
            dem.with_suffix(".prj").write_text("fake-wkt")
            head = dict(xllcorner=100000, yllcorner=200000,
                        ncols=53, nrows=200, cellsize=100)
            with patch.dict(sys.modules, {
                "pyproj": SimpleNamespace(CRS=FakeCRS, Transformer=FakeTransformer)
            }):
                corners = v.geographic_corners(dem, head, bottom=100, top=145)
            self.assertEqual(set(corners), {"NW", "NE", "SW", "SE"})
            self.assertEqual(corners["SW"], (2.1, 1.0))
            self.assertEqual(corners["NE"], (2.145, 1.053))
            self.assertIn("N", v.corner_text(*corners["SW"]))

    def test_core_renderer_import_does_not_require_tk_or_third_party(self):
        self.assertTrue(callable(v.shoreline_curves))
        self.assertTrue(callable(v.elevation_matrix))
        self.assertTrue(callable(v.geographic_corners))


if __name__ == "__main__":
    unittest.main()
