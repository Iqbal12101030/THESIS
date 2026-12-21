# Bangladesh Coastal Evolution Model (BaCEM)

Undergraduate thesis research in Civil Engineering, Rajshahi University of Engineering & Technology (RUET).

The current work focuses on studying and verifying a Python port of CEM2D v1.1 as a reference for coastal evolution modelling. BaCEM itself is at the planning stage.

The current desktop application is branded **Iqbal Coastal Evolution Model (ICEM)**. Its run duration and map-refresh interval are specified in simulated days (one CEM2D reference step per day). This is a UI/project identity, not a claim that the original GPL-licensed numerical equations were invented or replaced.

## Repository structure

| Directory | Contents |
| --- | --- |
| [src/cem2d_python](src/cem2d_python/) | CEM2D numerical model and supporting software |
| [tests](tests/) | Numerical and software regression tests |
| [data](data/) | Model input and benchmark data |
| [tools](tools/) | Data acquisition and verification scripts |
| [docs](docs/) | Research scope, methodology and model structure |
| [references](references/) | Original model provenance and license |
| [literature](literature/) | Literature review workspace |
| [desktop](desktop/) | Desktop interface instructions |
| [writing](writing/) | Thesis writing workspace |

## Model files

| File | Purpose |
| --- | --- |
| [model.py](src/cem2d_python/model.py) | Scientific model and morphology update |
| [grid.py](src/cem2d_python/grid.py) | Grid and shoreline cell operations |
| [state.py](src/cem2d_python/state.py) | Model array allocation |
| [engine.py](src/cem2d_python/engine.py) | Simulation control |
| [runtime.py](src/cem2d_python/runtime.py) | Runtime scheduling |
| [io.py](src/cem2d_python/io.py) | Input and output |
| [reporting.py](src/cem2d_python/reporting.py) | Model reports |
| [gui.py](src/cem2d_python/gui.py) | Tkinter desktop interface |
| [optional.py](src/cem2d_python/optional.py) | Optional model processes |
| [legacy.py](src/cem2d_python/legacy.py) | Historical model routines |
| [legacy_adjustment.py](src/cem2d_python/legacy_adjustment.py) | Historical adjustment routines |
| [compat.py](src/cem2d_python/compat.py) | Compatibility support |
| [__main__.py](src/cem2d_python/__main__.py) | Command-line entry point |

## Running the reference model

From the repository root, using Python 3.12:

```sh
python -m unittest discover -s tests -p 'test_cem2d*.py' -v
python -m src.cem2d_python.gui
```

The desktop interface requires Tkinter. See the [model guide](src/cem2d_python/README.md) for command-line usage, benchmark data and verification history.

## B_01 executable verification

See the [B_01 checkpoint verification guide](docs/b01_verification.md) for counter-aligned Python output (1, 11, 21, 31 completed updates), padded-domain cropping, reproducibility limits, and the corrected desktop status indicators. Run `Run_Tests.bat` after updating your local checkout.

## Original random-number behavior

The Python baseline now ports the original C# `RandZeroToOne()` behavior using the legacy .NET `Random` algorithm and Windows tick-based seeding. The optional `--seed` is **only** for Python reproducibility tests; `--csharp-ticks` can replay a recorded original .NET seed sequence. Stochastic sampling is part of original CEM2D, not an added simulation assumption. Exact playback of an older executable run still requires its original random-seed trace.

## C# scientific source audit

The active CEM2D reference calculation has been compared with the archived original C# source. [Audit and B_01 diagnosis](docs/cem2d_source_audit.md) documents the original's unfinished legacy routines, explicitly supported Python forcing modes, and why the remaining first-checkpoint mismatch cannot be attributed to random sweep direction alone. The numerical sediment-transport equations are unchanged.

## Desktop visualization and ArcGIS Pro 3.4 integration

The [Python GUI](src/cem2d_python/gui.py) now provides a coastline-focused elevation map with separate blue bathymetry and brown land gradients, meaningful metre axes, red initial coastline overlay, current purple waterline and configurable zoom. It exposes **existing** wave, tide and SLR paths without adding unimplemented numerical options. Four lat/lon corner labels remain blank if authoritative projection data are unavailable. See the [desktop guide](desktop/README.md).

The [ArcGIS Pro integration guide](docs/arcgis_thesis_integration.md) documents terrain/land-cover/OSM/hydrology inventory, required vertical datum and bathymetry checks, the 100 m model grid, observational validation, and Ding's **future** independently versioned research extension. A read-only [ArcGIS inventory QA helper](tools/arcgis_inventory_qa.py) can inspect local GIS metadata using ArcPy.

## Research status

See the [thesis overview](docs/thesis_overview.md) and [methodology decisions](docs/methodology_decisions.md). The original Windows executable's T_01 case has 16 fully matching C#–Python checkpoints over 151 updates (169,600 model-cell comparisons). **This is verified case-specific numerical equivalence, not a claim of universal original Windows GUI equivalence or observed Bangladesh coastal accuracy.** Bangladesh-specific physics, measured bathymetry and field validation have not yet been established.

## Source and license

The CEM2D reference port derives from CEM2D v1.1, copyright 2019 Chloe Leach, under GPL v3. See [source provenance](references/cem2d-v1.1/README.md) and [license](references/cem2d-v1.1/LICENSE-GPL-3.0.txt).
