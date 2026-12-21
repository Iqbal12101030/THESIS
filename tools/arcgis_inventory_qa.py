"""ArcGIS Pro metadata QA for the user's file inventory; does not modify GIS data.

Run inside ArcGIS Pro Python Command Prompt:
  python tools/arcgis_inventory_qa.py ArcGIS_File_List.csv --output GIS_QA.csv
"""
import argparse
import csv
from pathlib import Path


FIELDS = (
    "path", "status", "kind", "crs_name", "crs_type", "crs_wkid",
    "linear_unit", "vertical_coordinate_system", "cell_x", "cell_y",
    "columns", "rows", "minimum_x", "minimum_y", "maximum_x",
    "maximum_y", "pixel_type", "nodata_definition", "warning",
)


def select_sources(csv_path, include_shapefiles=False):
    """Pick actual TIFFs and optionally shapefiles, not internal .gdb files."""
    with Path(csv_path).open(newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        if "FullName" not in (rows.fieldnames or []):
            raise ValueError("Inventory must contain FullName column")
        paths = {r["FullName"].strip() for r in rows if r.get("FullName")}
    suffixes = {".tif", ".tiff"}
    if include_shapefiles:
        suffixes.add(".shp")
    return sorted(p for p in paths if Path(p).suffix.lower() in suffixes)


def inspect(path, arcpy):
    """Read metadata only; never resample, infer a datum, or fill a raster void."""
    record = {field: "" for field in FIELDS}
    record["path"] = path
    record["kind"] = "raster" if Path(path).suffix.lower() in (".tif", ".tiff") else "vector"
    if not Path(path).exists():
        record["status"] = "not found"
        return record
    try:
        desc = arcpy.Describe(path)
        sr = getattr(desc, "spatialReference", None)
        for field, prop in (("crs_name", "name"), ("crs_type", "type"),
                             ("crs_wkid", "factoryCode"),
                             ("linear_unit", "linearUnitName"),
                             ("vertical_coordinate_system", "VCSName")):
            record[field] = str(getattr(sr, prop, "") or "")
        extent = getattr(desc, "extent", None)
        for field, prop in (("minimum_x", "XMin"), ("minimum_y", "YMin"),
                             ("maximum_x", "XMax"), ("maximum_y", "YMax")):
            record[field] = str(getattr(extent, prop, "") or "")
        if record["kind"] == "raster":
            ras = arcpy.Raster(path)
            for field, prop in (("cell_x", "meanCellWidth"),
                                 ("cell_y", "meanCellHeight"),
                                 ("columns", "width"), ("rows", "height"),
                                 ("pixel_type", "pixelType"),
                                 ("nodata_definition", "noDataValue")):
                value = getattr(ras, prop, "")
                record[field] = str(value if value is not None else "")
        warnings = []
        if record["crs_name"].lower() in ("", "unknown"):
            warnings.append("CRS unknown")
        if not record["vertical_coordinate_system"]:
            warnings.append("Vertical datum not documented")
        if record["kind"] == "raster":
            try:
                if abs(float(record["cell_x"]) - 100.0) > 1e-6:
                    warnings.append("Not a 100 m model grid; investigate first")
            except (ValueError, TypeError):
                warnings.append("Cell size unavailable")
        record["warning"] = "; ".join(warnings)
        record["status"] = "read"
    except Exception as e:
        record["status"] = "error"
        record["warning"] = str(e)
    return record


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory")
    p.add_argument("--output", required=True)
    p.add_argument("--include-shapefiles", action="store_true")
    args = p.parse_args(argv)
    try:
        files = select_sources(args.inventory, args.include_shapefiles)
    except (ValueError, OSError) as e:
        p.error(str(e))
    try:
        import arcpy
    except ImportError:
        p.error("ArcPy required: use ArcGIS Pro Python Command Prompt")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for filename in files:
            writer.writerow(inspect(filename, arcpy))
    print(f"Inspected {len(files)} paths -> {output}")
    print("Actual offshore elevation, NoData coverage and vertical reference still need QA.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
