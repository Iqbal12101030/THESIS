# CEM2D Python reference port — stage 1 (experimental)

This is a derivative reference implementation, not the final independent BaCEM model. Original CEM2D v1.1 copyright 2019 Chloe Leach, GNU GPL v3. See the [license](../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt).

Study [model.py](model.py) alongside [original SedTrans](../../references/cem2d-v1.1/CEM2D_v1-1_CODE.cs#L13245-L13379) and [Raise](../../references/cem2d-v1.1/CEM2D_v1-1_CODE.cs#L22024-L22038). The original C# source and working C# files are unchanged.

Scope: the positive-base numerical portion of Raise and SedTrans (wave refraction/shoaling, breaking and integrated transport magnitude). The original constants, single-precision gravity, operation order, strict breaking/shadow tests and array updates are preserved. The Python port explicitly rejects invalid/nonpositive inputs instead of invoking GUI-dependent PauseRun. This intentional difference is outside the initial comparison domain. No shoreline evolution, transport direction, tide, sediment redistribution or complete simulation is implemented.

Verification status at creation: seven Python tests passed locally, including a separately evaluated 60-digit formula benchmark; the C# parity test was skipped because the local .NET SDK is unavailable. The automated parity harness compiles exact original methods and constants, with a fail-fast PauseRun stub, and compares 1,189 cases / 7,134 output values using relative and absolute tolerances of 1e-12. The C# execution must pass before claiming parity. This is not whole-model verification, nor proof for every possible input.

Run from repository root:
```sh
python -m unittest discover -s tests -p test_cem2d_wave_transport.py -v
```
For mandatory direct comparison, install .NET 8 SDK and set REQUIRE_CSHARP=1 in the shell before running. See the GitHub Actions workflow for the same gate. Standard-library Python only.

No changes to physical equations for Bangladesh have been made.
