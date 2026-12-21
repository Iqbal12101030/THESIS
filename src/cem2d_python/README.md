# Numerical engine — developer notes

This directory contains the Python numerical reference engine and the BCEM desktop interface.

## Entry points

- Desktop: `python -m src.cem2d_python.gui`
- Headless: `python -m src.cem2d_python INPUT.asc --steps 100 --height 0.9 --period 7.3 --angle 45 --output final.asc`
- Validation: `python -m unittest discover -s tests -p 'test_cem2d*.py' -v`

## Architecture

| Module | Role |
| --- | --- |
| `model.py` | Original numerical algorithms and model state |
| `engine.py` | Run-loop orchestration |
| `grid.py`, `state.py` | Grid helpers and allocated numerical arrays |
| `io.py` | ASCII terrain and wave inputs/outputs |
| `gui.py`, `gui_layout.py` | Desktop controls and live visualization |
| `visualization.py` | Raster color mapping and shoreline contours |
| `runtime.py`, `reporting.py` | Random number compatibility and reports |
| `optional.py`, `legacy.py`, `legacy_adjustment.py` | Reference and historical operations |

Scientific calculations are intentionally isolated from the graphical display. The UI displays copies of completed numerical states and must never modify physical arrays to improve presentation. Original numerical behavior and stochastic compatibility are protected by tests.

## Scope and attribution

The Python reference derives from **CEM2D v1.1 © 2019 Chloe Leach**, released under **GNU GPL v3**. BCEM is its user-facing project identity, not a claim of independent authorship or validated new physics. Required licensing and provenance records remain at [references/cem2d-v1.1](../../references/cem2d-v1.1/README.md).

The verified benchmark provides limited numerical equivalence; independent field calibration, uncertainty quantification and validation for coastal applications remain research work. The reference DEM is 100 m ESRI ASCII, and the exported data retain the internal model datum.

Consult [numerical comparison records](../../docs/b01_verification.md) and [scientific source audit](../../docs/cem2d_source_audit.md) before changing the model.
