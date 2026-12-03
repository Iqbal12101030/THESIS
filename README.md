# BaCEM — Bangladesh Coastal Evolution Model

**Research software under development; not yet calibrated or validated for a real coast.**

BaCEM is a proposed Python framework for investigating shoreline evolution in Bangladesh. The first milestone implements an **idealized conservative one-line shoreline model** to verify numerical conservation, boundary handling, and reproducibility. It is **not CEM2D**, is not yet a 2D coastal evolution model, and makes no prediction of Bangladesh shoreline change.

## Quick start

Requires Python 3.10+ and NumPy.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m bacem --days 365 --output outputs/idealized_shoreline.csv
```

The example uses a synthetic Gaussian shoreline perturbation, not Bangladesh observations. It writes a CSV with alongshore distance, initial shoreline, and modeled shoreline.

## Model equations (baseline only)

Shoreline continuity: `∂y/∂t = -(1/D)∂Q/∂x` with a prescribed, uncalibrated transport closure `Q = K sin(2[θ − atan(∂y/∂x)])`.

- `x`: alongshore distance (m); `y`: shoreline position, positive seaward (m).
- `D`: constant active profile height (m).
- `Q`: assumed alongshore sediment transport (m³/s), positive toward increasing x.
- `K`: user-prescribed transport scale (m³/s); `θ`: prescribed wave-angle proxy.
- Zero sediment flux at both lateral boundaries creates a closed transport domain.

The numerical core conserves the discrete sediment volume in the absence of sources or sinks. This is a **software check**, not physical validation. Consult [model assumptions](docs/model_assumptions.md) before interpreting the output.

## Layout

- `src/bacem/` — model package and command-line interface
- `tests/` — conservative numerical regression tests
- `docs/` — physical assumptions and thesis development roadmap
- `data/` — data management rules; no observational data included
- `outputs/` — generated experiments, ignored by Git

## Research trajectory

1. Verify the conservative numerical core on idealized experiments (**current**).
2. Establish governing processes, transport laws, boundary conditions, and appropriate model dimensionality.
3. Add documented, permission-checked Bangladesh field observations and preprocessing.
4. Calibrate and independently validate against different shoreline periods.
5. Benchmark, quantify uncertainty, and create reproducible figures and results.

See [research roadmap](docs/roadmap.md). Avoid presenting the current baseline as a field-validated coastal prediction.

No third-party datasets, institutional credentials, or restricted surveys are stored here. Thesis title, author details, and reuse license remain to be finalized.
