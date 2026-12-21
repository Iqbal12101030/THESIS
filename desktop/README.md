# Iqbal Coastal Evolution Model (ICEM) desktop interface

Run from the repository root (Python 3.12 + Tkinter):

~~~bat
py -3 -m src.cem2d_python.gui
~~~

The GUI defaults to the numerically verified **original Windows executable** reference. The alternate archived-source profile remains selectable. The verified engine and physical equations are unchanged by the new viewer.

## Run duration and map interval

**Simulate for (days)** is the number of additional simulated days to run from the
current state. The CEM2D numerical reference has one daily morphology time step;
a 100-day run performs 100 steps, and running another 20 days continues to day 120.
Loading a new DEM resets the day count.

**Map update interval (days)** controls only which completed simulation days are
eligible for a live display snapshot (default 5 days). Redraws are rate-limited
and intermediate frames may be skipped when the calculation is faster than
the display, but the final model day is always displayed. This setting does
**not** change numerical time stepping, wave forcing, physical model parameters,
or save physical DEM checkpoints. **Save DEM** exports the current final or
paused model-datum state manually.

The ICEM label identifies the user's desktop project. The active engine
remains a CEM2D v1.1-derived Python reference (GPL v3) and does not yet
constitute a new independently validated coastal evolution model.

## Existing model functions now visible

The GUI exposes only capabilities **already in this Python repository**:

- Load an ESRI ASCII 100 m DEM, Run/Pause and Save DEM (existing CEM2D model-datum output).
- Manual waves: height, period, angle.
- Stochastic waves: height, period, directional asymmetry, high-angle fraction.
- Recorded wave series: angle, period, height triples.
- Tides: minimum/range; sea-level rise: increment, years, and stepped or continuous rise.
- Choose the executable/archive numerical reference.

Unfinished historical source/sink, overwash and rock controls are intentionally **not** added to the GUI until their complete workflows are implemented and tested. To change water forcing or wave input mode after a run, reload the DEM; this prevents inconsistent simulation state.

## Elevation and shoreline visualization

The plot uses x = alongshore distance (m), y = cross-shore distance (m), with actual metre ticks. **Coastline-focused zoom** is on by default; the full extent can be displayed. Both the initial coast (red) and present waterline (purple) have independent visibility toggles.

Elevation is in metres relative to the **original DEM's vertical datum**, after subtracting the internal CEM2D maxDomainDepth offset. Physical seabed at z < 0 is **blue**, land at z ≥ 0 is **sand / brown, darkening at higher elevations**; the two separate colorbars show actual value limits. Water level and wave height **never determine land/sea raster colors**, so high waves do not turn dry topography into seabed. The purple line represents the current waterline at the simulated water level.

Four latitude/longitude labels describe the **displayed map corners** only when a matching projected-coordinate WKT file (e.g., study.asc + study.prj) and optional pyproj are available. Otherwise the labels stay blank; missing optional geographic information does not block simulation. Optional Pillow speeds up heatmap display; without it, Tkinter renders the raster directly.

~~~bat
py -3 -m pip install pillow pyproj
~~~

**Scientific warning:** Save DEM retains the original **model-datum ASCII grid** for numerical parity, not an ArcGIS-ready physical-height raster. Remove the documented model offset and verify the input DEM vertical datum before any geospatial interpretation.

See [ArcGIS Pro integration and thesis plan](../docs/arcgis_thesis_integration.md) and [compiled C# provenance](../docs/cem2d_executable_revision_audit.md).

~~~bat
py -3 -m unittest discover -s tests -p "test_cem2d*.py" -v
~~~
