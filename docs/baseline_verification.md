# Baseline verification on Windows

Install Python 3.12, extract the repository ZIP and run `Run_Tests.bat`.

For the **B_01 benchmark**, follow [the verified C#-checkpoint alignment procedure](b01_verification.md) instead of comparing an original `DEM_File_30.dat` directly to a 30-iteration Python GUI export.

The original executable labels a completed morphology update **before** incrementing its C# counter. Consequently, its counter-30 output is recorded after **31** completed updates, not 30. The full 106-column periodic C# grid must also be cropped to its 53-column central computational window before numerical comparison.

Use `tools/run_reference_checkpoints.py` to generate Python snapshots at equivalent computational stages, and `tools/compare_dem.py --crop-reference-center` for dimensional alignment and error metrics.

The original stochastic random sequence was not recorded. Equal wave parameters and aligned counters are necessary but do not guarantee exact numerical equality. This verification workflow does **not** modify CEM2D's physical or numerical equations.
