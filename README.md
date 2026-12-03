# THESIS — BaCEM research workspace

**Working project:** Bangladesh Coastal Evolution Model (BaCEM)  
**Discipline:** Civil Engineering, Rajshahi University of Engineering & Technology (RUET), Bangladesh  
**Status:** Verified Python reference port of the active CEM2D numerical engine; numerical reporting, CLI and a basic replacement GUI verified on synthetic cases. **No BaCEM-specific equations have been finalized.**

## Foundation

The uploaded **CEM2D v1.1** C# source is preserved, unmodified, as an upstream research reference:

- [Original CEM2D source](references/cem2d-v1.1/CEM2D_v1-1_CODE.cs)
- [Source provenance and copyright](references/cem2d-v1.1/README.md)
- [CEM2D code map](docs/cem2d_code_map.md)
- [Open decisions](docs/methodology_decisions.md)

The reference source uses **C# / Windows Forms**, and combines model operations and GUI logic in a large `Form1` class. It is **not** a ready-to-build BaCEM project. The original QuickStart executable, third-party DLLs, input files, and Visual Studio project files have **not** been uploaded here.

## Study the scientific model

Start with [Python model.py](src/cem2d_python/model.py) and its [verification guide](src/cem2d_python/README.md). For comparison, see [CEM2D.Model.cs](src/cem2d-working/CEM2D.Model.cs). The original C# methods have been separated into a scientific model file, shared state, interface, I/O and older algorithms using partial classes. See the [working-copy guide](src/cem2d-working/README.md). The archived source remains unchanged. The Python port is tested against isolated original C# routines, not yet the complete Windows application. No BaCEM-specific physics has been implemented or validated.

## Repository layout

```text
THESIS/
├── references/cem2d-v1.1/  original source and its GPL v3 license
├── docs/                   thesis planning, source code map, decisions
├── src/cem2d_python/       verified Python reference port (model.py, io.py, reporting.py, gui.py)
├── src/cem2d-working/      preserved reorganized C# working copy
├── tests/                  C#–Python differential tests
├── desktop/                Python GUI instructions; future BaCEM application
├── data/                   dataset source and provenance notes
├── literature/             research paper notes
└── writing/                thesis draft materials
```

## Workflow rules

1. **Study first:** document CEM2D's equations, physical assumptions, numerical routines, inputs, outputs, and limitations.
2. **Decide later:** finalize BaCEM's governing equations, algorithm, programming language, and evaluation strategy before editing or writing any model code.
3. **Preserve upstream:** do not modify `references/cem2d-v1.1/CEM2D_v1-1_CODE.cs`; use the separated CEM2D working copy under `src/cem2d-working/` for study; change scientific methods only after explicit approval.
4. **Keep software separate:** use the reference Python GUI only for study; the final BaCEM application and installer are not yet designed.
5. **Reproducible research:** cite sources, document datasets, and never commit restricted data or secrets.

### Attribution and licensing

The original CEM2D source identifies **© 2019 Chloe Leach** and **GNU GPL version 3**. See the [upstream license text](references/cem2d-v1.1/LICENSE-GPL-3.0.txt). Modified/derived copies of that code must retain applicable GPL notices and obligations. The working thesis methods and any new code remain undecided.

Synthetic numerical comparison experiments have been carried out; Bangladesh field validation has not. The Python reference port is derivative GPL-covered code and is distinct from the independent BaCEM model proposed in the thesis.
