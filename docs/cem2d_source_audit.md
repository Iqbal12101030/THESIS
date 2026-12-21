# CEM2D v1.1 C# → Python source audit (21 December 2026)

## Scope of source comparison

Reference: original C# program `references/cem2d-v1.1/CEM2D_v1-1_CODE.cs` at [historical commit 05fb63b](https://github.com/Iqbal12101030/THESIS/blob/05fb63b831ec866c2a664b343f71daf99bc551b5/references/cem2d-v1.1/CEM2D_v1-1_CODE.cs). Active Python model: `src/cem2d_python/model.py`, `grid.py`, `engine.py`, `io.py` and `state.py`.

| C# path | Python status |
|---|---|
| CEMmain / FindWaveAngle / SedTrans / DetermineSedTransport | Active numerical port, scientific equations unchanged in this audit |
| FindBeachCells / FindNextCell / PeriodicBoundaryCopy | Active grid/geometry port |
| FlowInCell / FixFlow / TransportSedimentSweep / VolumeRecal | Active transport and sediment-volume port |
| OopsImLandsliding / DepthElevation | Active morphology port |
| RealWaveIn | Active Python parser; newly validates complete finite wave triples |
| Tidal and sea-level forcing | Present in `model.configure_water_levels`; now available from command-line flags |
| Unimodal asymmetric wave selection | Present in `find_wave_angle`; now available from command line |
| ReadWaveIn (binned-wave input) | The **original C# method is commented out**. Python now gives a clear error if cumulative bins have not been initialized; no fabricated binned input reader |
| AgeCells, InitConds, ErodeTheBeach, FixBeach (legacy versions) | Original C# bodies are commented out or inactive. Python compatibility no-ops **must not** be represented as functional numerical processes |
| Rock erosion / overwash | Optional/legacy Python modules exist; not enabled in the normal CEMmain baseline or the simple desktop GUI |
| Original Windows Forms interface | The Python Tkinter GUI is a reduced reference interface, **not** a full UI port |

### B_01 interpretation

The original C# saves `DEM_File_K.dat` after `K+1` completed numerical updates. Python's central-grid outputs must be aligned accordingly, and 106-column C# padded output must be cropped to the central 53 columns.

At the **first aligned checkpoint**, B_01 had maximum absolute C#–Python elevation difference approximately **0.002708** in internal model elevation units. A separate test using the real QuickStart DEM showed that reversing only the random order in `TransportSedimentSweep` changes the first Python result by less than **1e-8**. Therefore **sweep direction alone cannot explain the observed first-checkpoint discrepancy**. This does not prove that later stochastic differences are absent.

The C# startup `metaFile.out` is not proof of manual waves actually used during the run: `MetaFile()` runs at startup while `FindWaveAngle()` reads manual controls during the simulation. Original `WaveOutFile()` writes **first angle in radians** and later entries as **negated degrees**. `tools/validate_csharp_waves.py` corrects that unit/sign inconsistency and checks the executed wave inputs.

### Reproducibility and parity

- Original C# `RandZeroToOne()` creates a new `System.Random()` for **every** random draw and returns `(Next(0,1000)+1)/1000`. The Python reference now uses the existing tested **legacy .NET Framework** random algorithm (`runtime.framework_draw`) and each call's signed `Environment.TickCount` seed on Windows (`GetTickCount`). On non-Windows hosts the tick source is an approximate monotonic-millisecond counter.
- Clock-seeded `Random()` is inherently stochastic; eliminating randomness altogether would **not** reproduce CEM2D. Recorded signed tick seeds can be replayed with `--csharp-ticks`; the historical B_01 run's seeds were not captured. The opt-in `--seed` option remains a **Python-only test mode**, not the normal source-faithful model.
- Controlled numerical tests on the archived C# source were performed earlier (see historical workflow links in `src/cem2d_python/README.md`). Source-equivalent random *algorithms* do not reconstruct unknown historical seed values, nor prove the 2018 executable is identical to the source snapshot.
- Exact executable-to-port equivalence remains **unverified**. Do not alter transport coefficients to force one empirical output match.
- BaCEM/Ding cross-shore physics are separate thesis development tasks, not automatically completed by the CEM2D reference port.

## Decompiled binary available (superseding the earlier provenance blocker)

The user has now provided the **ILSpy decompilation of their original CEM2D.exe**. Its compiled numerical methods differ materially from the 2019 source. The version-specific implementation, source checks, original C# first-checkpoint fixture and remaining limitations are documented in [the executable audit](cem2d_executable_revision_audit.md). The historical discussion below describes the evidence available **before** that decompiled source was obtained.

## Binary/source provenance limitation

The user's 2018 QuickStart Windows executable has SHA-256 `572c8c3257d3d6058bdc43bd81c092b014f51eb9f02a9f6be9c6ff3468c6d52e` and its ClickOnce manifest requests CLR `4.0.30319.0`. The archived C# source in Git history is a separate provenance item and has not been demonstrated to be the **exact** source snapshot used to compile that binary. Executable strings include both `DEM_File_` and `TElevationDomain_File_` path prefixes, whereas the archived source's visible saving routine uses `TElevationDomain_File_`. The literal `DEM_File_` output name appears in the executable's embedded strings but **does not occur anywhere** in the 24,560-line uploaded 2019 C# source. The 2018 Windows binary must therefore **not** be assumed to originate from the provided source snapshot. For perfect binary equivalence, reconstruct or obtain the compiled source revision, then test that exact revision rather than altering transport equations to fit one stochastic run.

## Source-audit tests

From the downloaded repository root:

```bat
py -3 -m unittest discover -s tests -p "test_cem2d*.py" -v
```

First update: compare both possible stochastic sweep orders with the original executable's output:

```bat
py -3 tools\probe_sweep_order.py "E:\THESIS\CEM2D_C#\INPUT_FILES\DEM_Example.txt" "E:\THESIS\CEM2D_C#\OUTPUT_FILES\DEM_File_0.dat" --height 0.6 --period 8 --angle 15
```

Confirm actual executed wave forcing, if original `OUTPUT_FILES\wavedata.out` exists:

```bat
py -3 tools\validate_csharp_waves.py "E:\THESIS\CEM2D_C#\OUTPUT_FILES\wavedata.out" --height 0.6 --period 8 --angle 15
```

Example reproducible Python headless run with executed-wave log:

```bat
py -3 -m src.cem2d_python "E:\THESIS\CEM2D_C#\INPUT_FILES\DEM_Example.txt" --steps 31 --height 0.6 --period 8 --angle 15 --seed 20261221 --output "E:\THESIS\Verification\Python_after_31.asc" --wave-log "E:\THESIS\Verification\Python_wave_log.csv"
```

Recorded file forcing (three columns per record, angle in degrees):

```bat
py -3 -m src.cem2d_python "E:\THESIS\CEM2D_C#\INPUT_FILES\DEM_Example.txt" --steps 30 --wave-file "E:\THESIS\CEM2D_C#\INPUT_FILES\WaveClimate\waves.dat" --seed 123 --output file_wave_output.asc
```

Other CLI forcing controls: `--stochastic --asym 0.5 --high-angle-fraction 0.5`, `--low-tide -0.1 --tidal-range 0.2`, and `--slr 0.1 --slr-years 1 [--step-slr]`. These options use existing reference model methods; they do not imply field validation.

**Do not claim a complete independent Bangladesh model or reproduction of every original C# GUI and historical method.** This remains a CEM2D reference implementation.

## Continuous T_01 checkpoint verification (sea-level-rise enabled)

To compare the user's original `DEM_File_0.dat` through `DEM_File_150.dat` with the correct 1-through-151-update Python checkpoints, run one continuous Python simulation with **the original T_01 wave and SLR parameters**, without adding an invented seed:

```bat
py -3 tools\run_reference_checkpoints.py "E:\THESIS\CEM2D_C#\INPUT_FILES\DEM_Example.txt" --output-dir "E:\THESIS\Verification\Python_T_01_checkpoints" --height 0.9 --period 7.3 --angle 45 --slr 2 --slr-years 100 --counters 0,10,20,30,40,50,60,70,80,90,100,110,120,130,140,150 --wave-log "E:\THESIS\Verification\Python_T_01_waves_checkpoints.csv"
```

The checkpoint runner now accepts the same `--low-tide`, `--tidal-range`, `--slr`, `--slr-years` and `--step-slr` controls as the normal headless CLI. It writes a checkpoint manifest with forcing metadata and optional applied-wave CSV. The standalone GUI still does **not** offer the same forcing controls. Matching settings and timestep labels do **not** reconstruct the original C# random tick seeds or prove the executable and archived source are identical.
