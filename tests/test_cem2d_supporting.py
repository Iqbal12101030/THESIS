"""test cem2d supporting"""
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from test_cem2d_core import ROOT
from cem2d_python import io, session

def sample_dem(path):
    nx=ny=12
    rows=[[2.0 if y<=4 else -(y-4)*0.5 for x in range(nx)] for y in range(ny-1,-1,-1)]
    path.write_text("ncols 12\nnrows 12\nxllcorner 0\nyllcorner 0\ncellsize 100\nNODATA_value -9999\n"+
                    "\n".join(" ".join(map(str,row)) for row in rows)+"\n")


class SupportingTests(unittest.TestCase):
    def test_cli_and_dem(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            sample_dem(p/"in.asc")
            dem,header=io.read_dem(p/"in.asc")
            self.assertEqual(dem[0][0],2)
            self.assertEqual(dem[0][11],-3.5)
            result=subprocess.run([sys.executable,"-m","src.cem2d_python",str(p/"in.asc"),
                "--steps","3","--height","0.6","--period","8","--angle","15","--output",str(p/"out.asc")],
                cwd=ROOT,capture_output=True,text=True,timeout=45)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn("Completed 3 numerical iterations",result.stdout)
            output,header=io.read_dem(p/"out.asc")
            self.assertEqual((len(output),len(output[0])),(12,12))

    def test_session_smoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"in.asc"
            sample_dem(path)
            control=session.Session()
            control.load({"dem_path":str(path)})
            control.run({"days":"2","height":"0.6","angle":"15"})
            until=time.monotonic()+15
            while control.running and time.monotonic()<until: time.sleep(0.02)
            self.assertEqual(control.state.counter,2)
            self.assertIsNone(control.error)


if __name__=="__main__":
    unittest.main()
