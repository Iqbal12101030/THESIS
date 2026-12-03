# THESIS — BaCEM research workspace

**Working project:** Bangladesh Coastal Evolution Model (BaCEM)  
**Discipline:** Civil Engineering, Rajshahi University of Engineering & Technology (RUET), Bangladesh  
**Status:** Verified Python reference port of the active CEM2D numerical engine; numerical reporting, CLI and a basic replacement GUI verified on synthetic cases. **No BaCEM-specific equations have been finalized.**

## Foundation

The working reference is a Python port of CEM2D v1.1, © 2019 Chloe Leach, GPL v3. Original source and comparison harnesses are retained in [historical commit 05fb63b](https://github.com/Iqbal12101030/THESIS/tree/05fb63b831ec866c2a664b343f71daf99bc551b5), not in the active branch.

- [Source provenance and copyright](references/cem2d-v1.1/README.md)
- [CEM2D code map](docs/cem2d_code_map.md)
- [Open decisions](docs/methodology_decisions.md)

## Study the scientific model

Start with [Python model.py](src/cem2d_python/model.py) and its [verification guide](src/cem2d_python/README.md). No C# or .NET SDK is needed for the active Python workspace. No BaCEM-specific physics has been implemented or validated.

## Repository layout

```text
THESIS/
├── references/cem2d-v1.1/  source attribution and GPL v3 license
├── docs/                   thesis planning, source code map, decisions
├── src/cem2d_python/       verified Python reference port (model.py, io.py, reporting.py, gui.py)
├── tests/                  Python regression tests
├── desktop/                Python GUI instructions; future BaCEM application
├── data/                   dataset source and provenance notes
├── literature/             research paper notes
└── writing/                thesis draft materials
```

## Workflow rules

1. **Study first:** document CEM2D's equations, physical assumptions, numerical routines, inputs, outputs, and limitations.
2. **Decide later:** finalize BaCEM's governing equations, algorithm, programming language, and evaluation strategy before editing or writing any model code.
3. **Preserve upstream provenance:** retain the license and history; change scientific methods only after explicit approval.
4. **Keep software separate:** use the reference Python GUI only for study; the final BaCEM application and installer are not yet designed.
5. **Reproducible research:** cite sources, document datasets, and never commit restricted data or secrets.

### Attribution and licensing

The original CEM2D source identifies **© 2019 Chloe Leach** and **GNU GPL version 3**. See the [upstream license text](references/cem2d-v1.1/LICENSE-GPL-3.0.txt). Modified/derived copies of that code must retain applicable GPL notices and obligations. The working thesis methods and any new code remain undecided.

Synthetic numerical comparison experiments have been carried out; Bangladesh field validation has not. The Python reference port is derivative GPL-covered code and is distinct from the independent BaCEM model proposed in the thesis.
