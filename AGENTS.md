# Research responsibilities and model-editing rules

This repository is organized for the researcher's study and scientific modification of CEM2D as a reference for BaCEM.

## Researcher (thesis author)

- Physical mechanisms and process selection.
- Governing equations and mathematical assumptions.
- Numerical methodology and model structure.
- Bangladesh-specific physical modifications and parameter decisions.

The primary working and study file is `src/cem2d_python/model.py`. Its numbered groups contain the active scientific foundation. Study optional and historical processes only if relevant to the research.

## Assistant (software implementation support)

- Software integration and data handling.
- Simulation execution.
- Desktop/GUI development.
- Visualization, reporting and numerical experiments.
- Debugging, testing and reproducibility checks.

Do not change scientific equations, physical assumptions or numerical schemes without the researcher's explicit approval. Distinguish verified baseline CEM2D behavior from any proposed BaCEM change. For code edits: think before coding, favor simplicity, make surgical changes and define measurable verification checks. Preserve numerical behavior during structural refactoring. Report limitations and failed checks rather than silently changing the physics. Keep implementation details outside the primary study file where possible.

These instructions record the agreed division of work for future repository work; they do not imply any autonomous or background work.
