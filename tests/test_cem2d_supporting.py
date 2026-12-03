"""Python-only regression checks for CEM2D supporting."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_cem2d_core import ROOT, m
from cem2d_python import io, reporting

def sample_dem(path):
    nx=ny=12
    rows=[[2.0 if y<=4 else -(y-4)*0.5 for x in range(nx)] for y in range(ny-1,-1,-1)]
    path.write_text("ncols 12\nnrows 12\nxllcorner 0\nyllcorner 0\ncellsize 100\nNODATA_value -9999\n"+
                    "\n".join(" ".join(map(str,row)) for row in rows)+"\n")


def make_report_state(dem, batch):
    s=m.create_state(12,12,init_beach=5)
    s.autorestart=batch
    m.load_dem(s,dem)
    s.TotalBeachCells=8
    s.X[:8]=list(range(2,10))
    s.Y[:8]=[4]*8
    s.WaveAngle=0.3
    s.Asym,s.Highness=0.7,0.4
    s.SaveFrequency,s.SaveDEM=1,1
    return s


class SupportingTests(unittest.TestCase):
    def test_reporting_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            sample_dem(p/"in.asc")
            dem,_=io.read_dem(p/"in.asc")
            for batch in (0,1):
                s=make_report_state(dem,batch)
                root=p/f"run{batch}"
                for counter in range(3):
                    s.counter=counter
                    reporting.results_data(s,root)
                    reporting.wave_out_file(s,root)
                    reporting.sand_output(s,root)
                    reporting.meta_file(s,root)
                    reporting.dem_snapshot(s,root)
                folder=root/"Run_1" if batch else root
                self.assertEqual(len((folder/"wavedata.out").read_text().splitlines()),3)
                self.assertTrue((folder/"Results/Volume.out").is_file())
                prefix="1_" if batch else ""
                grid,_=io.read_dem(folder/f"TElevationDomain_File_{prefix}2.dat")
                self.assertEqual((len(grid),len(grid[0])),(24,12))
                self.assertEqual(grid,s.TElevationDomain)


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

    def test_gui_smoke(self):
        xvfb=shutil.which("xvfb-run")
        if xvfb is None or importlib.util.find_spec("tkinter") is None:
            self.skipTest("Tkinter or virtual display unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"in.asc"
            sample_dem(path)
            code='''import tkinter as tk
import sys,time
from src.cem2d_python import gui
def fail(title,message): raise RuntimeError(message)
gui.messagebox.showerror=fail
root=tk.Tk()
app=gui.CEM2DApp(root)
app.dem_path.set(sys.argv[1])
app.load()
app.steps.set("2")
app.height.set("0.6")
app.angle.set("15")
app.run()
until=time.monotonic()+15
while app.running and time.monotonic()<until: root.update()
assert app.state.counter==2, app.state.counter
root.destroy()
'''
            result=subprocess.run([xvfb,"-a",sys.executable,"-c",code,str(path)],
                cwd=ROOT,capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr)


if __name__=="__main__":
    unittest.main()
