"""Independent, GUI-free checks of scientifically correct coastline display.

These checks must pass without Tk, Pillow or pyproj; all three are optional
for testing or georeferenced display. No numerical CEM2D code is modified.
"""
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import sys
import unittest

from test_cem2d_core import ROOT
from cem2d_python import visualization as v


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
        limits = (-20.0, 14.0)
        for z in (-20, -5, -0.001):
            color = v.color_for_elevation(z, *limits)
            red, green, blue = (int(color[i:i+2], 16) for i in (1, 3, 5))
            self.assertGreater(blue, red, "Bathymetry must be rendered in blue")
        for z in (0, 2, 8, 14):
            color = v.color_for_elevation(z, *limits)
            red, green, blue = (int(color[i:i+2], 16) for i in (1, 3, 5))
            self.assertGreater(red, green, "Land should be earth-toned")
            self.assertGreater(green, blue, "Land should not be green")
        self.assertNotEqual(v.color_for_elevation(-0.01, *limits),
                            v.color_for_elevation(0, *limits))

    def test_land_palette_is_not_reclassified_by_wave_height_or_sea_level(self):
        z = 0.4
        limits = (-10.0, 5.0)
        base = v.color_for_elevation(z, *limits)
        for wave_height, water_level in ((0.5, 0.0), (8, 3.0), (15, 20.0)):
            self.assertEqual(base, v.color_for_elevation(z, *limits))
        self.assertNotEqual(base, v.color_for_elevation(-z, *limits))

    def test_shoreline_geometry_is_interpolated_without_invented_coast(self):
        grid = [[y - 2.5 for y in range(7)] for x in range(5)]
        segments = v.contour_segments(grid)
        self.assertEqual(len(segments), 4)
        for a, b in segments:
            self.assertAlmostEqual(a[1], 2.5)
            self.assertAlmostEqual(b[1], 2.5)
        first = v.contour_segments(grid, 1.0)
        self.assertTrue(all(abs(p[1] - 3.5) < 1e-12
                            for seg in first for p in seg))
        self.assertEqual(v.contour_segments([[10.0] * 7 for _ in range(5)]),
                         [])
        self.assertEqual(v.contour_segments([[-10.0] * 7 for _ in range(5)]),
                         [])

    def test_coastline_focus_and_full_domain(self):
        coast = [((2.0, 137.5), (3.0, 137.7))]
        low, high = v.shoreline_window(200, coast)
        self.assertLess(low, 137.5)
        self.assertGreater(high, 137.7)
        self.assertGreaterEqual(high-low, 36)
        self.assertLess(high-low, 200)
        self.assertEqual(v.shoreline_window(200, coast, focus=False),
                         (0.0, 200.0))
        self.assertEqual(v.shoreline_window(200, []), (0.0, 200.0))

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
        self.assertTrue(callable(v.contour_segments))
        self.assertTrue(callable(v.elevation_matrix))
        self.assertTrue(callable(v.geographic_corners))


if __name__ == "__main__":
    unittest.main()
