# BaCEM research roadmap

## Phase 0 — Numerical baseline (current)

- [x] Initialize Python package and tests.
- [x] Implement conservative closed-boundary one-line shoreline update.
- [x] Check sediment-volume balance, smoothing and basic numerical stability.
- [ ] Implement grid/time-step convergence studies and analytical benchmarks.
- [ ] Add controlled open-boundary flux and external sediment-budget tests.

## Phase 1 — Physical formulation

- [ ] Identify research questions and scientifically appropriate Bangladesh study site.
- [ ] Specify waves, currents, tides, sediment and shoreline geometry.
- [ ] Decide whether the research calls for a true 2D cellular coastal evolution model, or an explicitly one-line formulation.
- [ ] Replace the assumed closure with documented physics and appropriate calibration data.
- [ ] Verify numerical stability, units and boundary assumptions.

## Phase 2 — Bangladesh data

- [ ] Source shoreline positions, sediment properties, forcing and terrain/bathymetry with verified provenance.
- [ ] Document coordinate systems, datums, measurement uncertainties and access rights.
- [ ] Implement transparent geospatial preprocessing; retain raw datasets outside Git.

## Phase 3 — Calibration and independent validation

- [ ] Define separate calibration and validation observation intervals.
- [ ] Quantify shoreline error, sediment budget closure and sensitivity.
- [ ] Evaluate uncertainty in forcing, geometry and parameter choices.

## Phase 4 — Comparison and reporting

- [ ] Benchmark against reproducible literature cases.
- [ ] Compare with external numerical models only when their physics and variables are compatible.
- [ ] Publish reproducible figures, configurations and limitations in thesis outputs.

**Scientific boundary:** passing numerical code tests does not establish a validated Bangladesh coastal model.
