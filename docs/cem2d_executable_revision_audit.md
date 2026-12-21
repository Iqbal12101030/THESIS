# Recovered original Windows executable: initial source-equivalence audit

Reference artifact: user-exported ILSpy C# project in `New folder (2).zip` (SHA-256 `54a27e90c245c7085b3a1dc258ee439e5d0a4e99389f5352cf8ebe57c4475cc0`), assembly `CEM2D`, version `1.0.0.0`, .NET Framework 4.0, embedded copyright 2017 Chloe Morris. The archive contains `CEM1/Form1.cs` (12,498 lines after decompilation), the ILSpy project, and supporting files. Its reconstructed `Form1.cs` has SHA-256 `5e2577891b62247c4923123057fc1263bba667821dc5c1eb0ecab1a8b9fcc25a`. The original user's Windows executable and the earlier 2019 C# text must **not** be conflated.

The 2019 source archive is `references/cem2d-v1.1/CEM2D_v1-1_CODE.cs`, originally 24,561 lines including inactive, commented sections. These are two distinct C# revisions.

## Confirmed differences (active numerical code)

| Routine/field | 2019 archived source | ILSpy-exported executable |
|---|---|---|
| `SedTrans` | `KBreak = 0.4` | `KBreak = 0.5` |
| `OopsImLandsliding` | `counter % 10 == 0` | `counter % 50 == 0` |
| `RandZeroToOne` | `(new Random().Next(0, 1000) + 1) / 1000` | `new Random().Next(0, 101) / 100` |
| `CEMmain` DEM filename | `TElevationDomain_File_K.dat` (non-autorestart) | `DEM_File_K.dat` |
| `CEMmain` optional output | Extra `TElevationCS*` output | Only `DEM_File_K.dat` in normal mode |
| `CEMmain` and `AdjustShore` | Extra reporting/debug calls | Absent or pared down |
| `Wavedata` field | `'y'` | `'n'` |
| startup `Period`, `OffShoreWvHt` | `8.0 s`, `1.7 m` | `12.0 s`, `0.5 m` |
| GUI manual-wave text defaults | Do not infer from source | `45 deg`, `7.3 s`, `0.9 m` |

The executable's default `Wavedata = 'n'` **explains why the user's original T_01 run did not produce a wave log**; the absence is expected and was not a missing user file. The startup `metaFile.out` with 0.5 m and 12 s reports field defaults, **not** the manual-wave GUI forcing (0.9 m, 7.3 s, 45 degrees).

### Execution semantics

The executable writes `DEM_File_K.dat` **after completing morphological update K+1**, because it saves before incrementing `counter`. It uses the same 2x-padded periodic domain as the source. Manual waves are constant but `TransportSedimentSweep` still draws one stochastic direction per run cycle; `CEMmain` also discards one new-Random draw each wave cycle. The original historical clock-seed stream is unavailable: output mismatch alone cannot establish a mathematical porting error.

## Compatibility code

Run the decompiled-executable profile with `--executable-reference`; without it, the older archived-source behavior remains the default to preserve its existing numerical regression baseline.

```bat
py -3 -m src.cem2d_python "E:\THESIS\CEM2D_C#\INPUT_FILES\DEM_Example.txt" --steps 151 --executable-reference --height 0.9 --period 7.3 --angle 45 --slr 2 --slr-years 100 --output "E:\THESIS\Verification\Python_T01_executable_reference.asc"
```

Continuous one-run checkpoints:

```bat
py -3 tools\run_reference_checkpoints.py "E:\THESIS\CEM2D_C#\INPUT_FILES\DEM_Example.txt" --output-dir "E:\THESIS\Verification\T01_executable_checkpoints" --height 0.9 --period 7.3 --angle 45 --slr 2 --slr-years 100 --executable-reference --counters 0,10,20,30,40,50,60,70,80,90,100,110,120,130,140,150
```

## Status and remaining requirements

This is a **partial version-specific numerical adaptation**, **not** certification of full code, GUI, or output parity. The remaining work includes complete routine-by-routine numerical and UI audit, original binary file output compatibility, controlled C#-Python shared random-seed tests, and repeated full-domain DEM comparisons. The legacy Windows program's historical clock seeds cannot be reconstructed merely from past DEM outputs. Do not tune parameters to match a single stochastic simulation.
