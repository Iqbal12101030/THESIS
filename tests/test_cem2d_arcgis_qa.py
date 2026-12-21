"""ArcGIS file QA helper tests, runnable without ArcGIS or ArcPy."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from tools.arcgis_inventory_qa import select_sources, inspect


class ArcGISQATests(unittest.TestCase):
    def test_selects_data_not_gdb_components(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            csv_path = root / "ArcGIS_File_List.csv"
            filenames = [root / name for name in (
                "terrain.tif", "land_cover.tif", "coast.shp",
                "coast.shx", "metadata.xml", "x.gdbtable")]
            with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=["FullName", "Name", "Extension", "Size_MB"])
                writer.writeheader()
                for name in filenames:
                    writer.writerow(dict(FullName=str(name), Name=name.name,
                                         Extension=name.suffix, Size_MB=1))
            self.assertEqual(len(select_sources(csv_path)), 2)
            self.assertEqual(len(select_sources(csv_path, include_shapefiles=True)), 3)

    def test_missing_file_keeps_qa_blank(self):
        with TemporaryDirectory() as folder:
            result = inspect(str(Path(folder) / "unavailable.tif"), None)
            self.assertEqual(result["status"], "not found")
            self.assertEqual(result["crs_name"], "")

    def test_fake_arcpy_reads_metadata_without_assuming_vertical_datum(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "elevation.tif"
            path.write_bytes(b"dummy")
            class ArcPy:
                @staticmethod
                def Describe(_):
                    return SimpleNamespace(
                        spatialReference=SimpleNamespace(
                            name="UTM test", type="Projected", factoryCode=32646,
                            linearUnitName="Meter", VCSName=""),
                        extent=SimpleNamespace(XMin=10.0, YMin=20.0, XMax=40.0, YMax=60.0))
                @staticmethod
                def Raster(_):
                    return SimpleNamespace(meanCellWidth=30.0, meanCellHeight=30.0,
                        width=300, height=400, pixelType="F32", noDataValue=-9999)
            result = inspect(str(path), ArcPy)
            self.assertEqual(result["status"], "read")
            self.assertEqual(result["cell_x"], "30.0")
            self.assertEqual(result["crs_wkid"], "32646")
            self.assertIn("Vertical datum not documented", result["warning"])
            self.assertIn("Not a 100 m model grid", result["warning"])


if __name__ == "__main__":
    unittest.main()
