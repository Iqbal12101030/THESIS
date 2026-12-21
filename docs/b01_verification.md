# B_01 executable-to-Python checkpoint verification

## Confirmed snapshot convention

CEM2D's original output label (DEM_File_K.dat) is the value of the C# counter **inside** an update. The output is saved after the sediment and landslide updates but before counter++. Therefore, DEM_File_0.dat represents **1 completed update**, DEM_File_10.dat **11**, DEM_File_20.dat **21**, and DEM_File_30.dat **31**. The Python GUI's manually saved initial state is 0 completed updates, and its Iteration 30 represents 30 updates. Do not compare these pairs as if they represented identical stages.

The original output contains a **2*N-column periodic domain** (106 x 200 for the example) while the standard Python export contains the central **N columns** (53 x 200). The C# central window begins at N//2 in the padded domain. Both grids use CEM2D's internal model elevation datum, not validated topographic elevations. Do not imply GIS georeferencing has been corrected by cropping computational arrays.

The historical C# `RandZeroToOne()` constructs a fresh legacy `System.Random()` instance on each draw, seeded from `Environment.TickCount`. The Python default now reproduces this source algorithm using a legacy .NET random port and Windows `GetTickCount()` (an approximate monotonic seed on non-Windows platforms). The already-executed Windows run's individual tick seeds were not captured. Its exact historical draw sequence cannot be reconstructed just from DEM outputs. Optional `--csharp-ticks` can replay a **recorded** seed for every original draw, without fabricating a random series.

## Procedure (Windows, from the repository root)

Retain the original model input DEM_Example.txt and the four **unchanged** DEM_File_0.dat, DEM_File_10.dat, DEM_File_20.dat, and DEM_File_30.dat outputs. Verify manual wave forcing was 0.6 m, 8 s, 15 degrees; no tides, sea-level rise, sources or sinks. The saved metaFile.out may describe defaults recorded **before** the first wave cycle. If available, preserve OUTPUT_FILES/wavedata.out to check the actual executed forcing.

Run the Python reference benchmark using the **same input DEM file**:

```bat
py -3 tools\run_reference_checkpoints.py "E:\THESIS\CEM2D_C#\INPUT_FILES\DEM_Example.txt" --height 0.6 --period 8 --angle 15 --counters 0,10,20,30 --output-dir "E:\THESIS\Verification\Python_aligned"
```

This exports Python_CSharp_0.asc, Python_CSharp_10.asc, Python_CSharp_20.asc, and Python_CSharp_30.asc, corresponding to **1, 11, 21 and 31** completed Python updates. It also writes `checkpoint_manifest.json` with wave inputs, source DEM SHA-256, and the random source. Without a recorded C# tick trace, a *new* run is not expected to reproduce the exact previous trajectory.

Compare one pair, explicitly cropping the original periodic domain:

```bat
py -3 tools\compare_dem.py "E:\THESIS\CEM2D_C#\OUTPUT_FILES\DEM_File_0.dat" "E:\THESIS\Verification\Python_aligned\Python_CSharp_0.asc" --crop-reference-center
```

Repeat for counters 10, 20 and 30 (the original paths may differ if files were moved). Record exact unequal cells, maximum absolute difference, RMSE, mean signed error, and net model-datum elevation-volume difference.

## Interpretation

1. Confirm phase alignment and the same DEM/wave forcing first.
2. If counter 0 differs, inspect the stochastic transport sweep and shoreface initialization; do not modify coefficients to fit one trajectory.
3. If each difference is localized at the shoreline and metrics vary with Python seed, report a stochastic reproducibility limitation rather than claiming a port defect.
4. An exact comparison of the **same C# run** requires its per-draw tick seed trace, identical input and aligned output events. Supply such a trace using `--csharp-ticks file.txt` only if actually recorded from C#. The historical source-based differential tests and the uploaded 2018 Windows executable are not interchangeable evidence.

## GUI status

The Tkinter interface now says Ready, Running, Paused, Completed, or Stopped early. It reports the number of completed Python updates, and Save DEM suggests a filename containing that count. **Run adds the requested number of steps** to the current model; it does not reset the model unless Load is clicked.
