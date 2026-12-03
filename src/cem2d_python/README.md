# CEM2D Python reference port — stage 1 (experimental)

This is a derivative reference implementation, not the final independent BaCEM model. Original CEM2D v1.1 copyright 2019 Chloe Leach, GNU GPL v3. See the [license](../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt).

Study [model.py](model.py) alongside [original SedTrans](../../references/cem2d-v1.1/CEM2D_v1-1_CODE.cs#L13245-L13379) and [Raise](../../references/cem2d-v1.1/CEM2D_v1-1_CODE.cs#L22024-L22038). The original C# source and working C# files are unchanged.

Scope: the positive-base numerical portion of Raise and SedTrans (wave refraction/shoaling, breaking and integrated transport magnitude). The original constants, single-precision gravity, operation order, strict breaking/shadow tests and array updates are preserved. The Python port explicitly rejects invalid/nonpositive inputs instead of invoking GUI-dependent PauseRun. This intentional difference is outside the initial comparison domain. No shoreline evolution, transport direction, tide, sediment redistribution or complete simulation is implemented.

Verification status (2026-12-03): all eight tests passed in [GitHub Actions run 47063772276](https://github.com/Iqbal12101030/THESIS/actions/runs/47063772276) at commit `819c30fb8a6a26751db48c00d7fc8dffb72a8d03`. The automated parity harness compiled exact original methods and constants with a fail-fast PauseRun stub and compared 1,189 cases / 7,134 output values using relative and absolute tolerances of 1e-12. The C# build had zero warnings and errors. Seven Python tests also passed locally, including a separately evaluated 60-digit formula benchmark. The local C# test was skipped due to the unavailable .NET SDK; the hosted run supplied the direct comparison. This is not whole-model verification, nor proof for every possible input.

Run from repository root:
```sh
python -m unittest discover -s tests -p test_cem2d_wave_transport.py -v
```
For mandatory direct comparison, install .NET 8 SDK and set REQUIRE_CSHARP=1 in the shell before running. See the GitHub Actions workflow for the same gate. Standard-library Python only.

No changes to physical equations for Bangladesh have been made.

## Stage 2 — scientific core conversion (verified in tested domain)

The expanded model retains C# field names for a simple mutable state object; rectangular grids use `grid[x][y]`. New routines cover shoreline tracing (tidal and non-tidal, including optional rock boundary), orientation, shadowing, transport selection, flow limitation, adjustment, wet/dry classification, volume/elevation updates, slope redistribution, shoreface distance, periodic boundaries, optional sources and array reset. The repetitive neighbour-selection branches are transcribed directly from the original source. Original quirks are deliberately preserved, including the three-neighbour redistribution loops and sweep order.

All 11 tests passed in [Actions run 47065522582](https://github.com/Iqbal12101030/THESIS/actions/runs/47065522582) at commit `144b0f4b20f08ac0adddc621153dda48db895f83`: 218 new cases and 598,410 scalar comparisons, plus the original 1,189 cases / 7,134 values. The isolated C# core build had zero errors and 111 warnings (unused/unassigned fields, unreachable or redundant code). The first run failed because the periodic-boundary test fixture had invalid padding dimensions; only the fixture was corrected. The stage-2 differential test builds the exact original routines in an isolated C# harness. It compares state arrays and scalars with the Python results using relative and absolute tolerances of 1e-12. The stage-1 tests remain mandatory. Numerical portions of AdjustShore and VolumeRecal are ported; diagnostic text output is not yet ported. The valid-domain comparison does not establish parity for out-of-range grid indices, invalid inputs, or every possible initial state.

At the end of stage 2, initialization, main loop, wave scheduling and supporting software were pending; stages 3 and 4 address the active numerical sequence and selected supporting functions. See the current scope below. No BaCEM-specific physics changes have been made.

Run all tests: `python -m unittest discover -s tests -p 'test_cem2d*.py' -v`.

## Stage 3 — headless initialization and numerical timestep (verified in tested domain)

The port now includes explicit state allocation, numerical DEM initialization, the original water-level array formulas, all four wave-selection modes, cyclic file-based wave input, sweep scheduling, the optional sink algorithm, and the numerical portion of the CEMmain timestep. The original C# program remains archived and unchanged.

A minimal CLI accepts a prepared 100 m ESRI ASCII DEM and manual wave input. Run from repository root:
```sh
python -m src.cem2d_python path/to/dem.asc --steps 10 --height 0.6 --period 8 --angle 15 --output final.asc
```
The final grid is in CEM2D's internal model datum, not a geographic vertical datum. No Bangladesh dataset or parameters have been selected. This CLI is not a replica of the original Windows GUI.

Verification: [Actions run 47066665682](https://github.com/Iqbal12101030/THESIS/actions/runs/47066665682) at commit `98d5d38012f9afe907b041c46c21fb51b5e3a199` passed all 14 test groups, including 19 initialization/timestep cases and 183,955 scalar comparisons. All prior stage-1 and stage-2 parity checks also passed. The differential simulation harness extracts original load_DEM, CEMmain, forcing and sweep routines. GUI/reporting methods are stubbed, original numerical methods are not changed, and random draws are injected identically. Python's default RNG has the same discrete distribution but does not reproduce the original .NET random sequence. The original hardcoded DEM filename is replaced by an explicit grid argument. Original runtime-specific diagnostic files, GUI events, restart/exit behaviour and inactive/legacy routines remain outside the verified numerical port.

## Stage 4 — supporting software (verified in tested domain)

- `reporting.py`: original report calculations and output files, with original hard-coded perturbation assumptions, wet/dry accumulation and mixed-angle units preserved. These known quirks are not suitable for a Bangladesh-specific evaluation without review.
- `gui.py`: simple replacement Tkinter interface for loading an ASCII DEM, manual wave conditions, running/pausing the numerical engine, showing a wet/dry map and saving the final DEM. Run `python -m src.cem2d_python.gui` from the repository root. This is not a reproduction of the entire Windows Forms UI.
- The optional `report` callback on `advance_wave_cycle` follows original report timing. Pass `reporting.original_reporter` for original numeric output files. The original image-rendering callback is not implemented by this reporter.
- Full Windows Forms behaviour, inactive rock-weathering/overwash and legacy experimental algorithms, restart control and some diagnostic output remain unported. The original C# source and the organized C# copy remain available.

Verification: [Actions run 47067824959](https://github.com/Iqbal12101030/THESIS/actions/runs/47067824959), commit `adf0aafe3ea1027957a87605d8ac7c5f23049b2e`: all 17 tests passed. Two original C# reporting runs matched 10,104 output tokens; CLI and actual Tkinter GUI smoke tests passed. The first run exposed a batch DEM snapshot filename mismatch, which was corrected without changing any physics. Combined numerical parity: 1,426 cases, 789,499 scalar comparisons, tolerance 1e-12 (relative and absolute). The original full Windows application was not compiled or executed. This is synthetic numerical verification, not field validation.

## Stage 5 — optional and historical algorithms (verified in tested domain)

`optional.py` contains the archived rock-weathering and overwash algorithms, explicitly not enabled by the baseline timestep. `legacy.py` contains the two older tidal-neighbour searches and the older diffusion routine. Original numerical conventions are preserved; GUI error paths raise explicit exceptions. Three large historical AdjustShore variants were pending at the end of stage 5; see stage 6. The full original GUI and runtime-specific settings/restart behaviour also remain unported.

Author data: the official CEM2D paper identifies dataset DOI 10.5281/zenodo.5242895 and source DOI 10.5281/zenodo.3341888. Run `python tools/fetch_author_data.py /path/to/downloads` to retrieve the record metadata and checksum-verify files up to 25 MiB; larger files are listed for explicit selection. The public data download and published experiment reproduction are separate from synthetic C# parity tests. No train/test split is appropriate for deterministic code conversion; calibration and independent validation are separate scientific tasks.

Stage 5 verification: [Actions run 47069230091](https://github.com/Iqbal12101030/THESIS/actions/runs/47069230091) passed all 19 tests, adding 86 optional/legacy cases and 257,914 scalar comparisons. The original data acquisition attempt [47069230405](https://github.com/Iqbal12101030/THESIS/actions/runs/47069230405) timed out; no author dataset results were obtained.

## Stage 6 — remaining historical shoreline adjustment (verified in tested domain)

`legacy_adjustment.py` transcribes the three remaining historical variants. The oldest routine's forward goto labels are preserved with local exception-based jumps, and the loops and conditional order are unchanged. These routines are not invoked by the active model; tests are against their exact archived C# methods, with no change to the source. The historical diagnostics and runtime remain distinct from the primary model.

Stage 6 verification: [Actions run 47070009493](https://github.com/Iqbal12101030/THESIS/actions/runs/47070009493) passed all 21 tests, including 114 historical adjustment cases and 1,872,336 scalar comparisons. Two deliberately invalid edge cases reproduce original C# index exceptions with equivalent Python exceptions; valid cases match numerical state. Combined parity: 1,626 cases, 2,919,749 scalar comparisons and 10,104 reporting tokens. No C# files changed. This does not establish equivalence of the complete Windows executable, runtime UI, or every possible input.

## Author benchmark data status

Official data DOI: https://doi.org/10.5281/zenodo.5242895. Source: https://doi.org/10.5281/zenodo.3341888. QuickStart: https://sourceforge.net/projects/coastline-evolution-model-2d/files/. The source-record download attempt timed out; the SourceForge download also failed from the execution environment. The separate dataset request is now an independent CI job, so source-record failure does not prevent it. Run `python tools/fetch_author_data.py /path/to/downloads 5242895` on a network with Zenodo access. Files above 25 MiB require explicit manual acquisition. No actual author data have been obtained or used yet. For author-data verification, retain their DEM, forcing and parameter files, published outputs and provenance; run identical forcing and numerical settings without fitting any port coefficients, and compare cellwise elevation, volumes, shoreline positions and reported metrics. Calibration/independent validation for BaCEM is a separate scientific task, not machine-learning training of the CEM2D translation.

## Stage 7 — uploaded benchmark and remaining runtime compatibility

The uploaded DEM_Example.txt (MD5 a40ff9bc80990109457dd23b89369409) is a 53 x 200 ESRI ASCII grid with 100 m cells; the uploaded DEM_File_0.dat and DEM_File_3650.dat contain 106 x 200 cells including periodic padding. The uploaded metaFile.out reports height 0.5 m, period 12 s, Asym 0.75, Highness 0.8 (internal threshold 0.2), duration 1, zero rotation. It does not record the random draws, wave mode, or tides/SLR flags. The old original Windows executable is not assumed to be compiled from the exact archived C# text.

The author archive inspection was successful in [run 47070519769](https://github.com/Iqbal12101030/THESIS/actions/runs/47070519769); the 624,720,154-byte ZIP matched the published MD5. The new benchmark checks the exact DEM checksum and compares the isolated archived C# simulation with Python using a common explicitly generated stochastic forcing sequence, assuming UA mode and no tides or SLR. These assumptions are for differential verification, not a claim to replay the uploaded outputs. A 3651-step run can be selected manually; shorter runs do not establish 3651-step equivalence.

`runtime.py` reproduces the original .NET Framework first seeded random draw; `SeedReplay` accepts one recorded seed per original Random constructor invocation. The original constructor is parameterless, so the original sequence cannot be reconstructed from the seed field or metaFile.out. The default Python random distribution is unchanged.

`compat.py` preserves empty/zero-return historical methods, the original HSV calculation, legacy DEM.out writer and XML configuration format. These are support functions rather than changes to scientific equations. The complete original Windows UI (menus/dialogs/graphics/restart), byte-exact diagnostics and original executable run remain outside the exact verified scope. The replacement Python GUI and original C# archive are retained.

### Stage 7 verified results

- [Regression run 47072955097](https://github.com/Iqbal12101030/THESIS/actions/runs/47072955097) at commit `5923cc8c0175cf80b7d0257c8f229df405cda604`: all 24 tests passed, including 1,007 exact seeded .NET random comparisons.
- [Author DEM run 47072955117](https://github.com/Iqbal12101030/THESIS/actions/runs/47072955117) at the same commit: checksum-verified uploaded input; initialization and 1-, 10-, and 30-timestep checkpoints, totaling 2,757,276 matching scalar comparisons (relative and absolute tolerance 1e-12). Model datum 1,750 m. Shared deterministic random draws are generated for this test; they are not recovered from the original historical run.
- A 3651-timestep differential test is configured on branch `author-dem-long-run`; its status must be checked separately. It cannot establish an exact replay of the uploaded binary's outputs without the original forcing and build.
- Static inspection of uploaded CEM2D.exe revealed older DEM input and output names different from the archived source. The executable was not run locally. No full Windows-application parity or historical output reproduction is claimed.
- The supplied `DEM_File_0.dat` differs from a separately calculated initialized grid at 63 cells (RMSE 0.001980326 m); the source writes the counter-zero DEM after the first numerical update, so the two states should not be treated as identical. No parameters were fitted to these outputs.

Offline rerun with the repository's losslessly compressed original input (requires .NET 8 SDK):
```sh
python tools/run_author_benchmark.py data/cem2d-quickstart/DEM_Example.txt.gz --steps 30
```
Use `--steps 3651` for the longer comparison.
