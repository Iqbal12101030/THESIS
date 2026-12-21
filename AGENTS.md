# BCEM — Development and scientific integrity

BCEM is research software. Preserve the numerical baseline and make changes on reviewed branches.

- **Research decisions:** governing equations, physical assumptions, numerical schemes, calibration and validation require approval by the thesis researcher.
- **Software changes:** interface, visualization, import/export, packaging and tests may be refined without altering scientific calculations.
- **Protection:** do not silently change the original numerical equations, wave forcing, random-number behavior, model timestep, or data conventions.
- **Verification:** add focused regression tests, run the full numerical and graphical suite, and document limitations before merging.
- **Provenance:** retain original author notices, GPL-3.0 licensing, historical benchmarks and source records.

The upstream reference engine is not yet a newly validated coastal model. Do not confuse visualization improvements with scientific validation.
