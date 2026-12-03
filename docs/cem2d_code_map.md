# CEM2D v1.1 — code navigation map

**Reference:** [historical unaltered CEM2D source](https://github.com/Iqbal12101030/THESIS/blob/05fb63b831ec866c2a664b343f71daf99bc551b5/references/cem2d-v1.1/CEM2D_v1-1_CODE.cs); study the active [Python model](../src/cem2d_python/model.py). Locations below are approximate starting lines in the supplied 24,560-line file. This is a **navigation guide**, not an independently verified derivation of model equations.

| Subject | Methods and initial source lines |
| --- | --- |
| Windows application entry | `Main` (~621), GUI setup `InitializeComponent` (~752) |
| Input setup | `initialise` (~2949), `load_DEM` (~3413) |
| Main evolution cycle | `CEMmain` (~3833), `PeriodicBoundaryCopy` (~4318) |
| Wave forcing | `FindWaveAngle` (~4891), `RealWaveIn` (~5000), `ReadWaveIn` (~5047) |
| Tide / shoreline detection | `FindTideBeach` (~5118), `FindBeachCells` (~8497) |
| Rock / erosion | `FindRockCells` (~9946), `RockCalculations` (~11098) |
| Local shoreline angles | `DetermineAngles` (~13040) |
| Sediment transport | `DetermineSedTransport` (~13131), `SedTrans` (~13244), `TransportSedimentSweep` (~13839) |
| Shoreline adjustment | `AdjustShore` (~18238) |
| Sediment sinks and sources | `DoSink` (~21055), `DoSource` (~21100) |
| Wave-shadow tests | `ShadowSweep` (~21159), `ShadowSweep_domain` (~21325) |
| Overwash | `CheckOverwashSweep` (~21502), `DoOverwash` (~21775) |
| Output | `SaveLineToFile` (~22107), `WaveOutFile` (~22280), `MetaFile` (~22299), `ResultsData` (~22324) |

## Historical program organization

The supplied source places GUI, control inputs, wave/tide forcing, coastline geometry, sediment-transport decisions, land/rock processes, overwash, and file-output routines in the same `Form1` class. Some code depends on Windows Forms or external controls, so the model engine cannot yet be assumed independent of the GUI.

## Research checklist

1. Trace initialization and each timestep in `CEMmain`.
2. Identify the exact formulas and assumptions **used by the code**, rather than assuming textbook equations were implemented unchanged.
3. Follow wave forcing, shadowing, angle calculation, and sediment flux decisions.
4. Trace sediment transfer and cell/shoreline updating with mass/volume bookkeeping.
5. Document boundary conditions, tides, SLR, erosion, sources/sinks and overwash.
6. Identify required input-file formats and output products.
7. Compare the implementation with the CEM2D publication; record discrepancies and limitations.
8. Only then propose the BaCEM mathematical model and decide which elements to retain.

**Caution:** Finding a method with a coastal-process name does not establish physical accuracy or suitability for Bangladesh. No equations have been adopted for BaCEM yet.
