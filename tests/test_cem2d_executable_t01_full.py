"""Executable-backed 151-update / 16-checkpoint full DEM regression.

Expected hashes were calculated from the user's *original CEM2D.exe* T_01
DEM_File_0.dat ... DEM_File_150.dat, cropped from 106 padded columns
to the central 53 columns. The data are rounded to 1e-7 model units before
hashing, independently of Python's plain-text formatting. Every one of the
10,600 cells is included at each checkpoint (169,600 comparisons).

Scope: exact T_01 forcing / DEM only. This is not proof of all GUI features.
"""
import gzip
import hashlib
from pathlib import Path
import struct
import tempfile
import unittest

from test_cem2d_core import ROOT
from cem2d_python import io, model

EXPECTED_CSHARP = {
    0: "abe4c62c0161af76618fd6cf2a6bcda12dd5b145c383944734f9c16f468f76ac",
    10: "f6df0a2da735eb6d3a113dea02985b09aafd534fbe03705d431d27faf9369b1e",
    20: "87aee6048ae1fc5f6685a6ee764055f8f5c8700867f4673b67c16112c0f70b5c",
    30: "73ece4e1c6c6a2b911702c7cb9706086c6e49f7846120ea036b2726bf789d958",
    40: "5988535985830a9c5a18a1bd881f956fc7dd3ebae549dd3fc0ad3160b730d8f7",
    50: "1e4087163505bb2e0fad27e9f7cc2d473510cfae1c30cd9b61c68730266c08f3",
    60: "1413cb77d29c064f5b19c3f98ed524a5e1761fb93b7b8472048331711edfae38",
    70: "6ab2e5a40eafd82378263e786e6bc4a709a257f579418381d086d476c52984cc",
    80: "7b9e0d665bafe23d6925f60c2104a188ef1e02099d8603f1650fa86980f94b2e",
    90: "30ebe4169a00d6e2edcf699e54f9d72fafc2a68ff54b6381f7ac4e479b47ea8b",
    100: "18deef223ecb360b307405635d0bb2d1890ec837e97aadde709cf25ded0a27a9",
    110: "370b1e8e909d43a195001c776b8ce1abe30a3e63a0dddf7ceb2eced2c1f8b2e6",
    120: "3e3e038f7442d4fa9e367777bb33b52d6471132dc5d2d2918c6f21867a8764f0",
    130: "259a5fd65c13b0f47641a312407bc2e44038cccc0890c9e15b0415f80be5228b",
    140: "cf2eae4f75467024ec64c133dd52a962f405cee29e3bbb79a48b432041081dc6",
    150: "cbf0f66ace85cf80651d39a37d536b25eff2d6037a6a113ea1caa9a51e11d480",
}

def _hash_center_dem(state):
    hasher = hashlib.sha256()
    for y in range(state.ymax - 1, -1, -1):
        for x in range(state.xDisplayStart, state.xDisplayEnd):
            v = state.TElevationDomain[x][y]
            hasher.update(struct.pack("<q", round(v * 10_000_000)))
    return hasher.hexdigest()


class FullExecutableT01RegressionTests(unittest.TestCase):
    def test_all_16_csharp_dem_checkpoints_after_151_updates(self):
        original = ROOT / "data/cem2d-quickstart/DEM_Example.txt.gz"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "DEM_Example.txt"
            with gzip.open(original, "rb") as source:
                path.write_bytes(source.read())
            dem, _ = io.read_dem(path)
        self.assertEqual((len(dem), len(dem[0])), (53, 200))
        state = model.create_state(53, 200, reference_version="executable")
        state.WaveIn = 3
        state.manual_height = 0.9
        state.manual_period = 7.3
        state.manual_angle = 45.0
        state.DoSLR = 1
        state.StopAfter = 150
        model.configure_water_levels(state, slr=2.0, slr_years=100, step_slr=False)
        model.load_dem(state, dem)
        # In T_01 the reported morphology is unaffected by the order of the
        # transport sweep. Fixing the draw removes unknown clock dependence.
        # This test will FAIL if changing ordering starts affecting outputs.
        for label in range(151):
            start = state.counter
            model.advance_wave_cycle(state, draw=lambda: 0.75)
            self.assertEqual(state.counter, start + 1)
            if label in EXPECTED_CSHARP:
                with self.subTest(csharp_dem_label=label, completed_updates=label+1):
                    self.assertEqual(_hash_center_dem(state),
                                     EXPECTED_CSHARP[label])
        self.assertEqual(state.counter, 151)


if __name__ == "__main__":
    unittest.main()
