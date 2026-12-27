# BCEM

**Coastal evolution simulation software**

BCEM is a Python desktop application for simulating coastal terrain changes from an elevation grid and wave conditions.

BCEM is a modified Python version of CEM2D (Leach et al., 2021).

## Run on Windows

1. Install Python 3.12 with Tkinter.
2. Download and extract this repository.
3. Open **`Start_BCEM.bat`**.
4. Select **Browse** to choose an elevation grid, then **Load DEM**. An example is in `data/example`.
5. Choose the simulation duration and map interval, then select **Run**.

The first start installs NumPy, which needs internet once. Without NumPy, BCEM gives the same results but runs slower.

BCEM opens in its own Microsoft Edge window and works without internet. Closing the window stops BCEM. The map shows the initial and current shorelines, with distances in km. While a simulation runs, waves move over the sea along the wave angle, with more space between them for a longer period. They are drawn to look natural and are not a wave calculation. **Pause** finishes the current calculation safely. **Save DEM** exports the simulated grid.

## Input

- ESRI ASCII elevation grid: `.asc`, properly formatted `.txt` or `.dat`, or gzip-compressed ASCII.
- **100 m** square cells and complete elevation data (no missing cells).
- Wave conditions; optional tide and sea-level rise settings.
- **Sand transport settings** choose the wave height used: significant height (Hs, the default), root-mean-square height (Hrms) or the formula of Komar (1998), Eq. 9.6b, which also takes Hrms. Hs and Hrms use the CERC formula of the Shore Protection Manual (1984). Sand density, water density, porosity and K can be changed; empty boxes use the manual's values.

Export ArcGIS rasters using **Raster to ASCII** before loading them.

## Optional package

```powershell
py -3 -m pip install pyproj
```

pyproj enables optional geographic coordinate labels. It is not required for numerical simulation.

## Speed

`fast.py` holds quick NumPy forms of the slow loops in `model.py` and `grid.py`, with the same results. If you edit one of those loops, BCEM uses your edited code, which runs slower.

## Tests

Run **`Run_Tests.bat`** or inspect the [BCEM validation workflow](.github/workflows/python-tests.yml). The regression tests preserve the numerical reference but do not establish field calibration or predictive accuracy.

## License

GPL-3.0; see [LICENSE](LICENSE). The model code is derived from CEM2D v1.1, © 2019 Chloe Leach, released under the GNU GPL v3. It was rewritten in Python and modified in 2026. Changes to the numerical model require independent verification.
