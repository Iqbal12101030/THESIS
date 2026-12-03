# CEM2D working copy — start here

Study and edit [CEM2D.Model.cs](CEM2D.Model.cs) first. This is a reorganized C# working copy of the archived CEM2D v1.1 source, not a Python implementation or a validated BaCEM model. No equations, parameter values, method bodies or field initializers were changed in this split.

| File | Contents |
| --- | --- |
| CEM2D.Model.cs | Initialization, timestep loop, shoreline geometry, wave transformation, sediment transport, volume and slope adjustment, water-level effects, optional coastal processes and numerical helpers |
| Form1.State.cs | Original shared fields, arrays and parameters, including UI fields; original declaration order preserved |
| Form1.cs | Application entry, GUI setup, controls, plotting, timer and event handlers; original coordinate helper class |
| Form1.IO.cs | DEM loading, file output and result reporting |
| CEM2D.Legacy.cs | Older tidal-neighbor, diffusion and shoreline-adjustment variants; retained without deletion (no direct calls found in the original text) |

All five C# files belong to the same partial Form1 class in namespace CEM1 (the coordinate helper remains a separate class). The model still accesses Windows Forms, shared state, input files and output routines. This is a structural separation, not an independent/headless numerical engine. Compile only the working-copy files together, not the archived monolithic source. Build files, original runtime assets and dependencies are not included, so compilation and numerical equivalence have not been tested.

## Scientific study order

Begin with the timestep in CEMmain, then trace the methods it actually calls. Inactive and commented-out routines are not necessarily part of the active algorithm.

| Method | Line in CEM2D.Model.cs at initial split |
| --- | ---: |
| `initialise` | 39 |
| `CEMmain` | 507 |
| `PeriodicBoundaryCopy` | 989 |
| `InitConds` | 1113 |
| `FindWaveAngle` | 1562 |
| `FindTideBeach` | 1789 |
| `FindBeachCells` | 3536 |
| `DetermineAngles` | 7654 |
| `DetermineSedTransport` | 7746 |
| `SedTrans` | 7859 |
| `FlowInCell` | 7995 |
| `FixFlow` | 8069 |
| `FindAverageShoreface` | 10524 |
| `TransportSedimentSweep` | 8457 |
| `AdjustShore` | 8498 |
| `VolumeRecal` | 7436 |
| `OopsImLandsliding` | 6836 |
| `DepthElevation` | 7609 |
| `ShadowSweep` | 11344 |
| `DoSink` | 11240 |
| `DoSource` | 11286 |
| `CheckOverwashSweep` | 11687 |

## Original line ranges

Every original line inside Form1 is retained once across the working files. Headers and partial-class wrappers were added; the separate point class is retained in Form1.cs. The following ranges refer to the archived file, not current working-copy line numbers.

- CEM2D.Model.cs: 2949–3412, 3832–5912, 7545–11796, 12222–13883, 18240–20979, 21053–22078
- CEM2D.Legacy.cs: 5913–7544, 11797–12221, 13884–18239
- Form1.State.cs: 41–612
- Form1.IO.cs: 3413–3643, 3787–3831, 22079–22733
- Form1.cs: 613–2948, 3644–3786, 20980–21052, 22734–24448

## Provenance and license

Original CEM2D © 2019 Chloe Leach, GNU GPL v3. See the [unchanged original source](../../references/cem2d-v1.1/CEM2D_v1-1_CODE.cs), [attribution](../../references/cem2d-v1.1/README.md), and [GPL v3 license](../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt). The C# working copy is derived from GPL-covered code. The approved proposal specifies an independent Python model; this working copy supports investigation and does not resolve the final implementation-language decision.
