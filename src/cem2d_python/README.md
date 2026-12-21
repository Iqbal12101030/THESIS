# CEM2D Python reference port

**Active workspace is Python-only.** This is a GPL v3 derivative reference implementation, not the independent BaCEM model proposed in the thesis. Original CEM2D v1.1 © 2019 Chloe Leach. [License](../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt) and [provenance](../../references/cem2d-v1.1/README.md).

**Study [model.py](model.py) first.** The six numbered groups cover the scientific decisions and equations. Software and grid plumbing are now separated into grid.py (shoreline/rock search and grid helpers), state.py (array allocation), engine.py (run control), io.py (file reading/writing), reporting.py (reports) and gui.py (Tkinter). The model's actual numerical order is in `advance_morphology()`; the wrapper `advance_wave_cycle()` delegates runtime scheduling. Optional and historical science stays in optional.py, legacy.py and legacy_adjustment.py; these are not required for studying the active baseline. See [research responsibilities](../../AGENTS.md).

## Run from repository root

```sh
python -m unittest discover -s tests -p 'test_cem2d*.py' -v
python -m src.cem2d_python.gui
```

For command-line runs:

```sh
python -m src.cem2d_python path/to/dem.asc --steps 10 --height 0.6 --period 8 --angle 15 --output final.asc
```

The original 100 m uploaded benchmark DEM is available as [DEM_Example.txt.gz](../../data/cem2d-quickstart/DEM_Example.txt.gz). The regression suite checks its uncompressed checksum and runs 30 numerical timesteps on the padded domain. No C# compiler or .NET SDK is required. Tkinter and a virtual display are optional for the GUI smoke test.

## Decompiled Windows executable compatibility (T_01)

The actual original Windows executable was exported with ILSpy and compared against the older 2019 C# source. **They have different numerical constants**: compiled-executable wave-breaking factor `0.5` instead of `0.4`, landslide interval 50 rather than 10, and a different `System.Random.Next` range. Run the executable-matching profile with `--executable-reference`; the older `archive` profile remains the default for backward-compatible numerical tests.

```bat
py -3 -m src.cem2d_python "E:\THESIS\CEM2D_C#\INPUT_FILES\DEM_Example.txt" --steps 151 --executable-reference --height 0.9 --period 7.3 --angle 45 --slr 2 --slr-years 100 --output "E:\THESIS\Verification\Python_T01_executable.asc"
```

The original C# binary's first aligned checkpoint has now been tested against 45 measured shoreline cells: the executable profile achieved **2.67e-11 RMSE**, versus **0.0023885** with the archived source. This is strong one-step numerical evidence, not proof of long-run stochastic or GUI equivalence. See [executable audit](../../docs/cem2d_executable_revision_audit.md).

## Additional CLI forcing and source audit

The headless command supports `--wave-file` (observed wave triples), `--stochastic` with `--asym` and `--high-angle-fraction`, optional tides/sea-level rise, `--wave-log`, and optional recorded C# `--csharp-ticks` replay. **By default**, random values come from the original C# algorithm: a fresh legacy .NET `Random()` per call, clock-seeded using Windows `GetTickCount`. On non-Windows systems the clock source is only an approximation. The optional `--seed` flag is a **Python-only test mode**, not a faithful emulation of a historical C# run. To reconstruct the exact original stochastic sequence, the original per-draw tick seeds must be available. Invalid DEMs and incomplete/non-finite recorded wave files now fail explicitly before being simulated. The archived C# `ReadWaveIn()` binned-wave loader is itself commented out and has not been fabricated in Python.

See the [source-code audit](../../docs/cem2d_source_audit.md) and [first-checkpoint sweep diagnostic](../../tools/probe_sweep_order.py). The desktop GUI remains manual-wave only; the remaining original GUI functionality is not fully ported.

## Verification history

The complete earlier C#–Python differential harnesses, original sources, and detailed verification documentation remain in [historical commit 05fb63b](https://github.com/Iqbal12101030/THESIS/tree/05fb63b831ec866c2a664b343f71daf99bc551b5). They are removed from main so Python study and development do not depend on C#.

- [24-test regression and differential run](https://github.com/Iqbal12101030/THESIS/actions/runs/47072955097): 1,626 numerical cases, 2,919,749 scalar comparisons, 10,104 reporting tokens and 1,007 seeded random comparisons.
- [Author DEM benchmark](https://github.com/Iqbal12101030/THESIS/actions/runs/47072955117): initialization, 1, 10 and 30 steps, 2,757,276 scalar comparisons, 1e-12 relative/absolute tolerance.
- [Long benchmark run](https://github.com/Iqbal12101030/THESIS/actions/runs/47073303931): separate 3,651-timestep comparison; consult its status and logs.

The Python equations and original numerical sequence are unchanged by the structural reorganization. See the one-time exact regression check in `tools/verify_model_reorganization.py`. Historical equivalence results apply to the tested domain. Exact reproduction of the uploaded executable's historical outputs, original random forcing and complete Windows GUI has not been established. No Bangladesh-specific physics or field validation has been performed. The output DEM uses CEM2D's internal model datum.
