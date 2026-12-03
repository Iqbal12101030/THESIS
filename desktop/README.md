# Desktop reference interface

The [Python Tkinter interface](../src/cem2d_python/gui.py) is a basic replacement for studying and running the active CEM2D numerical engine, not an exact reproduction of the Windows Forms UI or a final BaCEM application.

From the repository root, with Python and Tkinter installed:

```sh
python -m src.cem2d_python.gui
```

Load a complete 100 m ESRI ASCII DEM, specify manual wave height, period, angle and number of steps, run/pause, inspect the wet/dry map, and save the final model-datum DEM. No installer or executable has been built. The previous Windows reference is retained in Git history; the Python GUI does not require it. See the [verification guide](../src/cem2d_python/README.md) for the test results and limits.
