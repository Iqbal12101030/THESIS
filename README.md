# BCEM

**Coastal evolution simulation software**

BCEM is a Python desktop application for simulating coastal terrain changes from an elevation grid and wave conditions.

## About this work

BCEM is a Python version of CEM2D (Leach et al., 2021). I used an AI assistant to help with the code and to study how the model works. I will do the Bangladesh changes and the analysis myself, and I can explain every part of the code.

## Run on Windows

1. Install Python 3.12 with Tkinter.
2. Download and extract this repository.
3. Open **`Start_BCEM.bat`**.
4. Select **Example DEM** or load your own elevation grid.
5. Choose the simulation duration and map interval, then select **Run**.

The display shows the initial and current shorelines. **Pause** finishes the current calculation safely. **Save DEM** exports the simulated grid.

## Input

- ESRI ASCII elevation grid: `.asc`, properly formatted `.txt` or `.dat`, or gzip-compressed ASCII.
- **100 m** square cells and complete elevation data (no missing cells).
- Wave conditions; optional tide and sea-level rise settings.

Export ArcGIS rasters using **Raster to ASCII** before loading them.

## Optional performance packages

```powershell
py -3 -m pip install pillow pyproj
```

Pillow improves map rendering; pyproj enables optional geographic coordinate labels. Neither is required for numerical simulation.

## Tests

Run **`Run_Tests.bat`** or inspect the [BCEM validation workflow](.github/workflows/python-tests.yml). The regression tests preserve the numerical reference but do not establish field calibration or predictive accuracy.

## License

GPL-3.0; see [LICENSE](LICENSE). Derived scientific source retains its original © 2019 Chloe Leach notices. Changes to the numerical model require independent verification.
