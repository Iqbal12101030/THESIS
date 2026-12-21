# Baseline verification on Windows

Install Python 3.12 with Tkinter and the Windows Python launcher. Extract the repository ZIP. Double-click Run_Tests.bat, then Start_CEM2D.bat.

Use the original QuickStart DEM_Example.txt in both applications. Select manual waves: height 0.6 m, period 8 s, angle 15 degrees. Disable optional forcing, sources and sinks in the original application. Confirm matching model parameters and iteration counts before comparison.

For a 30-iteration Python run, open Command Prompt in the repository root:

```bat
py -3 -m src.cem2d_python "E:\Thesis\CEM2D_Original\INPUT_FILES\DEM_Example.txt" --steps 30 --height 0.6 --period 8 --angle 15 --output python_30.asc
```

Adjust the DEM path to its actual location. Save the original model metadata and output grids at matching counters. The Python ASCII export contains the central display window, whereas original outputs may contain the full padded domain. Do not compare differently shaped arrays or assume identical datum or row orientation. The comparison utility rejects mismatched dimensions; establish the correct alignment from the original output format first.

```bat
py -3 tools\compare_dem.py original_aligned.asc python_30.asc
```

Exact equality and error statistics are reported separately. This procedure does not establish equivalence until the original executable has been run and its outputs compared.
