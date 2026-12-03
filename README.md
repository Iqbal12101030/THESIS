# THESIS — BaCEM research workspace

**Working project:** Bangladesh Coastal Evolution Model (BaCEM)  
**Discipline:** Civil Engineering, Rajshahi University of Engineering & Technology (RUET), Bangladesh  
**Status:** CEM2D source review and research planning. **No BaCEM equations or implementation have been finalized.**

## Foundation

The uploaded **CEM2D v1.1** C# source is preserved, unmodified, as an upstream research reference:

- [Original CEM2D source](references/cem2d-v1.1/CEM2D_v1-1_CODE.cs)
- [Source provenance and copyright](references/cem2d-v1.1/README.md)
- [CEM2D code map](docs/cem2d_code_map.md)
- [Open decisions](docs/methodology_decisions.md)

The reference source uses **C# / Windows Forms**, and combines model operations and GUI logic in a large `Form1` class. It is **not** a ready-to-build BaCEM project. The original QuickStart executable, third-party DLLs, input files, and Visual Studio project files have **not** been uploaded here.

## Repository layout

```text
THESIS/
├── references/cem2d-v1.1/  original source and its GPL v3 license
├── docs/                   thesis planning, source code map, decisions
├── src/                    reserved for future BaCEM source (empty)
├── desktop/                reserved for future Windows application
├── data/                   dataset source and provenance notes
├── literature/             research paper notes
└── writing/                thesis draft materials
```

## Workflow rules

1. **Study first:** document CEM2D's equations, physical assumptions, numerical routines, inputs, outputs, and limitations.
2. **Decide later:** finalize BaCEM's governing equations, algorithm, programming language, and evaluation strategy before editing or writing any model code.
3. **Preserve upstream:** do not modify `references/cem2d-v1.1/CEM2D_v1-1_CODE.cs`; create a clearly separated working implementation under `src/` only after explicit approval.
4. **Desktop later:** no installer, executable, or new user interface will be built until requested.
5. **Reproducible research:** cite sources, document datasets, and never commit restricted data or secrets.

### Attribution and licensing

The original CEM2D source identifies **© 2019 Chloe Leach** and **GNU GPL version 3**. See the [upstream license text](references/cem2d-v1.1/LICENSE-GPL-3.0.txt). Modified/derived copies of that code must retain applicable GPL notices and obligations. The working thesis methods and any new code remain undecided.

**No numerical simulation, model validation, or desktop application has been carried out in this repository.**
