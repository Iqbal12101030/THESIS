# ArcGIS Pro 3.4 + CEM2D: thesis data and verification workflow

## Scope and evidence

The user's ArcGIS inventory (ArcGIS_File_List.csv, 397 file records) contains **file paths, names, extensions and sizes only**. It is **not** a raster-content or projection audit. Consequently, actual CRS, elevation units, vertical datum, raster extent, NoData coverage, coastline epoch and bathymetry quality remain unverified. Do not treat a filename as confirmation of spatial reference, spatial resolution, valid depth or model suitability.

The active thesis stack is deliberately **three separate tools**:

1. **ArcGIS Pro 3.4 / ArcPy** — geospatial preparation, coordinate systems, DEM quality assurance, region selection, independent observed-coastline extraction, map publication.
2. **Verified CEM2D Python numerical engine** — source-faithful model runs, forcing and checkpoint outputs. Treat the numerical physics as frozen during GUI development.
3. **Python coastline viewer** — understandable numerical outputs, separated land/bathymetry elevation palettes, before/after contour overlays, reproducible figures.

**Ding's paper** is a later, independent model extension. Study and document its code and physics before coupling it; do not embed assumptions in the established CEM2D baseline.

## Inventory of relevant datasets (not yet scientifically validated)

| Inventory group | Examples present | Scientific use and warning |
| --- | --- | --- |
| GEDTM30 terrain | GEDTM30 (2025, Version 1.2)/rasters_GEDTM30/output_be.tif (about 1.16 GB), DTM.gdb | Candidate high-detail terrain. Confirm actual pixel size, horizontal and vertical datum, NoData and coastal extent in ArcGIS Pro before use; GEDTM30 folder name alone is not a resolution measurement. |
| CEGIS DEM | CEGIS_DEM_300m_Elevation_metres.tif, CEGIS_DemBD_300m_Original_values.tif, CEGIS_bd_dem_cegis_300m_Integer.tif | Independent terrain source / elevation consistency check. Resampling 300 m to 100 m does **not** create 100 m actual information. |
| ESA WorldCover 2021 | Six geographic tiles of 10 m WorldCover map + InputQuality rasters; BD_WorldCover_ESA.gdb | Land-cover and water-land mask / figure context; **classification is not elevation or bathymetry**, and 2021 is not automatically the model's coastline date. |
| OpenStreetMap Bangladesh | Roads, buildings, water areas, waterways, land-use and admin areas in shapefiles | Place-name, river, settlement, land-use and exposure context. Not automatically an observational shoreline truth dataset. |
| Hydrology | Hydro_Conditioned_DEM.tif, D8 flow direction/accumulation, DInf specific catchment area, TWI, streams shapefile | Potential river/inland hydrology and boundary context. A hydro-conditioned terrain surface is not an independently measured seabed. |
| Administrative boundaries | All Wards.shp | Regional study-area definition, cartography, and exposure summaries. |

The inventory does **not demonstrate a complete dated wave time series, independent observed coastline series, nearshore bathymetry dataset, tide gauge series or validated vertical-datum transformation**. Those must be verified or acquired before observational calibration and field validation are claimed.

## Run the inventory QA helper in ArcGIS Pro

A **read-only** ArcPy metadata inspector is included in tools/arcgis_inventory_qa.py. Open **ArcGIS Pro Python Command Prompt**, change to the THESIS repository root, and execute:

~~~bat
python tools\arcgis_inventory_qa.py "E:\THESIS\ArcGIS_File_List.csv" --output "E:\THESIS\ArcGIS_QA.csv"
~~~

Use the actual path where you saved ArcGIS_File_List.csv; the example folder above is not verified on your computer. The script checks listed GeoTIFF existence and collects recorded raster pixel size, CRS, bounding box, dimensions and vertical-reference field. Missing data are recorded as missing; it does **not** fill any DEM voids, reproject data, or claim a missing datum. Include the 23 listed shapefiles by appending --include-shapefiles.

## First: ArcGIS Pro data audit (do not resample blindly)

1. Open the actual candidate GeoTIFF and compare with the raw raster catalog. Inspect **Source** properties: spatial reference, linear units, extent, actual cell size, min/max, NoData and raster statistics. Check the vertical datum with the data provider; horizontal CRS alone cannot establish elevation reference.
2. Make an explicit study polygon along the real coast with sufficient open-water and inland coverage. Ensure it is physically compatible with the original model's **alongshore periodic boundary**; do not assume every irregular coastal area is admissible.
3. Compare the 30 m candidate terrain against CEGIS ~300 m and other independent measurements where overlapping. Identify artificial coastal berms, gaps, river channels, and datum offsets before creating the modeling surface.
4. Obtain/reference measured offshore bathymetry if the DEM contains land-only relief. CEM2D needs a continuous **land + submerged coastal terrain** profile. **Never fabricate missing seabed depths from sea level or water classifications.**
5. In ArcGIS Pro, choose and document a projected CRS with meaningful **metre units** for the study area. Use **Project Raster** with **bilinear interpolation for continuous elevation**, not for categorical WorldCover classes. For categorical layers, use nearest-neighbor and retain source class codes.
6. Use cellsize **100 m**, explicit grid alignment (Snap Raster), study extent, and stable documented resampling. Use **Raster To ASCII** to export CEM2D input. Run a preflight checking exactly six ESRI ASCII metadata lines plus complete finite elevation grid, no NoData, adequate dimensions, and 100 m cells. Preserve source files.
7. Export the **real projected CRS WKT** in a same-basename .prj adjacent to the ASCII DEM. This is **optional for computation**; it enables the four authentic latitude/longitude labels in the GUI with pyproj. If unknown, leave all four labels blank instead of guessing.
8. Preserve a QA log: source IDs, spatial extent, time/epoch, CRS, vertical reference, cell size, resampling method, nodata treatment, output checksum and ArcGIS geoprocessing history.

Esri official method references:
- [Project Raster in ArcGIS Pro 3.4](https://pro.arcgis.com/en/pro-app/3.4/tool-reference/data-management/project-raster.htm)
- [Cell size and resampling in ArcGIS Pro 3.4](https://pro.arcgis.com/en/pro-app/3.4/help/analysis/spatial-analyst/performing-analysis/cell-size-and-resampling-in-analysis.htm)
- [Converting raster to ASCII](https://pro.arcgis.com/en/pro-app/3.4/tool-reference/conversion/about-converting-from-raster-data.htm)

## Second: a two-tier validation protocol

**Tier A — conversion / numerical fidelity (already established for T_01).** Protect the 16 checkpoint benchmark (151 continuous updates; 169,600 original executable-versus-Python cell comparisons), run unit and regression tests on every GUI or data-code change, and compare other forcing modes against original C# as independent evidence becomes available.

**Tier B — Bangladesh observational credibility (not established by conversion fidelity).** Extract at least two dated coastlines from imagery or reliable vector surveys at comparable tidal stages; transform them into the same datum and map projection; measure shoreline changes, spatial error, uncertainty and temporal differences. Distinguish grid-cell model resolution (100 m) from real observational accuracy. Compare shoreline displacement, sediment budget and sensitivity to verified wave/tide/SLR inputs.

A model reproducing the original C# perfectly can still give a poor Bangladesh forecast if initial DEM, sea-floor depth, boundary conditions or forcing are incorrect. Report both tiers separately.

## Third: useful ArcGIS Pro thesis outputs

- Study-area map with DEM coverage, administrative extent and source provenance.
- Initial model bathymetry/land elevation map with a **fixed zero-elevation split**, red initial coastline and labelled horizontal/vertical datums.
- Observed shoreline epochs (with survey/imagery dates, extraction uncertainty and tidal-stage notes).
- Simulated versus observed shoreline change lines with distance and uncertainty maps, and before/after 2D elevation differences.
- Exposure overlays: settlements, land use, protected areas and river mouths; use OSM/ESA for context, not automatic validation.
- Sensitivity maps and a reproducible GIS-to-CEM2D data processing flowchart.

## Important model-datum warning

The Python numerical output currently preserves the original CEM2D internal field TElevationDomain, which includes the model's maxDomainDepth offset. The GUI subtracts maxDomainDepth **for displaying physical/model-relative elevations**. Directly importing a saved CEM2D output ASCII file into ArcGIS as an actual topographic DEM would be wrong without removing that offset and verifying the original vertical datum. The bathymetry color values in the viewer are **not automatically geodetic MSL**.

## Thesis sequence

1. Freeze and version the source-faithful Python baseline and its C# parity reports.
2. Finish the desktop map and forcing UI without adding unimplemented scientific physics.
3. Perform ArcGIS raster inventory/CRS/vertical-datum audits; choose a study coast only after reviewing actual extents.
4. Construct a complete 100 m land-and-seabed DEM and verify its physical plausibility.
5. Collect observational shorelines and forcing, then validate/sensitivity-test the baseline.
6. Study Ding's equations and code independently, identify compatible boundary/state variables, write a coupling specification, then introduce and test the new physics in a **separate versioned model**. No unpublished formula is to be invented or silently backported.
