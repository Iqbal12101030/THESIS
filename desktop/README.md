# BCEM — Desktop Guide

## Launch

Windows: run `Start_BCEM.bat` from the repository root. Alternative:

```powershell
py -3 -m src.cem2d_python.gui
```

Python 3.12 and Tkinter are required. Pillow and pyproj are optional.

## Workflow

1. Choose **Example DEM**, or browse to a complete, 100 m ESRI ASCII elevation grid.
2. Set **Simulate for (days)** and **Map update interval (days)**.
3. Configure waves and, if needed, tides or sea-level rise.
4. Select **Run**. The simulation map plays recorded intermediate numerical states.
5. Select **Pause** for a safe stop, or **Save DEM** after the run.

The display cadence controls visualization, not numerical forcing. Intermediate states may be skipped when an exceptionally large run exceeds the bounded preview buffer. The final state is always displayed.

The purple **Current shoreline** is a wet/dry terrain contour using the simulated water level; it does not depict individual waves. The blue seabed and brown land colors always follow the elevation datum, not wave height.

## Outputs and geospatial interpretation

The saved ASCII DEM is in the model's internal elevation datum, intended for numerical comparison. It is **not automatically an ArcGIS-ready physical-height raster**. Validate the vertical offset and coordinate metadata before geographic analysis.

## Verification

Run `Run_Tests.bat` or consult the repository's GitHub Actions validation results. See [scientific provenance and licensing](../references/cem2d-v1.1/README.md) for the upstream reference.
