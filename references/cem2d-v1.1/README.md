# Upstream reference — CEM2D v1.1

## Provenance

- **Model:** Coastline Evolution Model 2D (CEM2D), version 1.1 (as named by the uploaded file).
- **Supplied by:** thesis researcher, as `CEM2D_v1-1_CODE.txt`.
- **Archived source:** [CEM2D_v1-1_CODE.cs](CEM2D_v1-1_CODE.cs).
- **Language / interface:** C#, `System.Windows.Forms` GUI, namespace `CEM1`, class `Form1`.
- **Copyright notice in the source:** © 2019 Chloe Leach.
- **License stated in the source:** GNU General Public License version 3; [license text](LICENSE-GPL-3.0.txt).
- **Reference acknowledgement in the source:** earlier Coastline Evolution Model work by Ashton et al. (2001), Ashton and Murray (2006), and Valvo et al. (2006).

### Integrity of the uploaded code

The C# reference is the original uploaded **text**, preserved without modifying model statements or comments and with original CRLF line endings.

- UTF-8 size: **1,071,537 bytes**
- Lines: **24,560**
- SHA-256 (uploaded source): `08d5beb471776d2e69ff6113c0b3f6f0d32ecd6c3bb07d4a5ce383c98e1183b0`

It was supplied as a single code text file, **not** as a full Visual Studio solution.

## External QuickStart application (on the researcher's PC)

The user-reported local QuickStart folder contains:

- `CEM2D.exe`, `CEM2D.exe.manifest`, `CEM2D.pdb`
- `ICSharpCode.SharpZipLib.dll`, `Microsoft.VisualBasic.PowerPacks.dll`, `Zedgraph.dll`
- `INPUT_FILES/`, `OUTPUT_FILES/`, and `READ_ME.txt`

These application files were **not uploaded to this repository**. Their compatibility and licensing have not been independently verified. The code also references a `Smallwisdom.Windows.Forms.ZoomPanImageBox` control; building from the source alone may require additional project files, controls and references.

**Do not assume this reference C# file can be compiled or launched as-is.** Future desktop software will be designed only after the research methodology and desired user interface are approved.

## Modification policy

Keep this original source file unchanged. If BaCEM later uses modified CEM2D source, put changes in `src/`, identify modifications, and follow the source's GPL v3 license obligations. Independently implemented code must not be represented as CEM2D's original software.
