# BCEM

**Coastal Evolution Modelling · Research Software**

BCEM is a Python desktop application for exploring coastline evolution from gridded terrain and wave forcing. It provides a live simulation map, configurable water levels and straightforward DEM export.

[![Validation](https://github.com/Iqbal12101030/THESIS/actions/workflows/python-tests.yml/badge.svg)](https://github.com/Iqbal12101030/THESIS/actions/workflows/python-tests.yml)

## Get started (Windows)

1. [Download this repository](https://github.com/Iqbal12101030/THESIS/archive/refs/heads/main.zip) and extract it.
2. Install **Python 3.12** with Tkinter (included in the standard Windows Python installer).
3. Double-click **`Start_BCEM.bat`**.
4. Select **Example DEM** to explore the interface, or load your own prepared DEM.
5. Set **Simulate for (days)** and **Map update interval (days)**, then select **Run**.

**Pause** stops after the current completed calculation. **Save DEM** exports the current numerical state as an ASCII grid. The view shows a red initial shoreline and a purple current shoreline; these are terrain-based boundaries, **not animated wave crests**.

Optional, free dependencies for improved image rendering and coordinate labels:

```powershell
py -3 -m pip install pillow pyproj
```

## Data and limitations

| Input | Requirement |
| --- | --- |
| Elevation grid | ESRI ASCII (`.asc`, properly formatted `.txt`/`.dat`, or gzip-compressed ASCII) |
| Cell spacing | **100 m** in both directions |
| Coverage | Complete grid without NoData cells |
| Elevations | Consistent vertical datum; coastal terrain and bathymetry |
| Wave forcing | Manual inputs, stochastic mode, or wave-record file |

ArcGIS Pro rasters can be exported using **Raster to ASCII**. GeoTIFF and geodatabase rasters are not directly accepted by the current desktop loader.

This is a **research prototype**. Numerical regression tests verify reference behavior; they do **not** establish field calibration, predictive accuracy, or validation for a particular coastline. GIS projection and vertical-datum consistency must be checked separately.

## Project structure

| Location | Purpose |
| --- | --- |
| [Scientific engine](src/cem2d_python/) | Numerical model, execution and desktop interface |
| [Regression tests](tests/) | Model, input and graphical verification |
| [Example data](data/cem2d-quickstart/) | Reproducible demonstration DEM |
| [Research documentation](docs/) | Scientific and numerical verification records |
| [Utilities](tools/) | Data preparation and comparison scripts |
| [Upstream provenance and license](references/cem2d-v1.1/) | Attribution and GPL-3.0 licensing information |

For advanced commands, see the [desktop guide](desktop/README.md) and [engine guide](src/cem2d_python/README.md).

## Reproducibility and attribution

BCEM's current numerical engine is **derived from earlier GPL-3.0-licensed coastal modelling software**, not an independently calibrated new numerical formulation. The original authors, licensing terms, code history and benchmark provenance are documented in [upstream attribution](references/cem2d-v1.1/README.md). Retain these notices when distributing modified versions.

Run tests from the repository root using `Run_Tests.bat` or:

```powershell
py -3 -m unittest discover -s tests -p "test_cem2d*.py" -v
```

The full graphical regression suite runs in the [continuous-integration workflow](https://github.com/Iqbal12101030/THESIS/actions/workflows/python-tests.yml); local Windows tests may skip GUI checks that depend on Linux's virtual display.
