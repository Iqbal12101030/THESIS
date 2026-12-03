"""Regression run on the checksum-verified uploaded DEM; Python only."""
import gzip
import hashlib
import math
from pathlib import Path
import random
import tempfile
import unittest

from test_cem2d_core import ROOT, m
from cem2d_python import io


class AuthorGridTests(unittest.TestCase):
    def test_author_grid_30_steps(self):
        raw=gzip.decompress((ROOT/"data/cem2d-quickstart/DEM_Example.txt.gz").read_bytes())
        self.assertEqual(hashlib.md5(raw).hexdigest(),"a40ff9bc80990109457dd23b89369409")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"dem.asc"
            p.write_bytes(raw)
            dem,_=io.read_dem(p)
        self.assertEqual((len(dem),len(dem[0])),(53,200))
        s=m.create_state(53,200)
        s.WaveIn=0
        s.OffShoreWvHt,s.Period,s.Asym,s.Highness=0.5,12.0,0.75,0.2
        s.StopAfter=31
        m.load_dem(s,dem)
        self.assertEqual(s.maxDomainDepth,1750.0)
        rng=random.Random(20261203)
        def draw(): return rng.randrange(1,1001)/1000.0
        for _ in range(30):
            self.assertTrue(m.advance_wave_cycle(s,draw))
        self.assertEqual(s.counter,30)
        self.assertTrue(all(math.isfinite(v) for col in s.TElevationDomain for v in col))
