"""Actual Tk GUI forcing/heatmap smoke test on a virtual X server.

Runs a small genuine CEM2D DEM through the desktop controls. Unlike pure
source checks this catches notebook, canvas, forcing and event-loop failures.
"""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_cem2d_core import ROOT
from test_cem2d_supporting import sample_dem


class CoastalDesktopSmokeTests(unittest.TestCase):
    def test_original_executable_gui_with_water_and_overlay_toggles(self):
        display = shutil.which("xvfb-run")
        if display is None or importlib.util.find_spec("tkinter") is None:
            self.skipTest("Tk or Xvfb unavailable")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            input_dem = root / "test.asc"
            saved_dem = root / "result.asc"
            sample_dem(input_dem)
            script = r'''
import sys, time, tkinter as tk
from src.cem2d_python import gui, visualization
from src.cem2d_python import io
gui.messagebox.showerror = lambda title, msg: (_ for _ in ()).throw(
    AssertionError(title + ": " + str(msg)))
gui.filedialog.asksaveasfilename = lambda **kwargs: sys.argv[2]
root = tk.Tk()
root.geometry('1200x760')
app = gui.CEM2DApp(root)
root.update()
app.dem_path.set(sys.argv[1])
app.load()
root.update()
assert app.state.counter == 0
assert app.state.reference_version == "executable"
assert app.initial_coast
# The map must be drawn, not merely present as a widget.
app.draw()
assert app.canvas.winfo_width() >= 500, app.canvas.winfo_width()
assert app.canvas.winfo_height() >= 260, app.canvas.winfo_height()
assert app.plot is not None, "DEM loaded but map was not drawn"
assert app.plot[2] >= 250 and app.plot[3] >= 200, app.plot
assert len(app.canvas.find_all()) > 20, "Map canvas contains no plotted content"
# Test the compact size where the previous stacked layout failed.
root.geometry('980x580')
root.update()
app.draw()
assert app.plot is not None, "Map disappeared at the compact window size"
assert app.plot[2] >= 150 and app.plot[3] >= 150, app.plot
assert not visualization.geographic_corners(app.dem_path.get(), app.header)
app.steps.set("3")
app.height.set("0.9")
app.period.set("7.3")
app.angle.set("45")
app.do_slr.set(True)
app.slr.set("2")
app.slr_years.set("100")
app.run()
until = time.monotonic() + 15
while app.running and time.monotonic() < until:
    root.update()
assert app.state.counter == 3, app.state.counter
assert app.state.DoSLR == 1
app.show_initial.set(False)
app.focus.set(False)
app.draw()
root.update()
assert app.plot[4] == 0 and app.plot[5] == app.state.ymax
app.show_initial.set(True)
app.show_colorbar.set(False)
app.draw()
app.save()
z, head = io.read_dem(sys.argv[2])
assert len(z) == 12 and len(z[0]) == 12
# Verify the repository's actual compressed example opens from the GUI.
app.load_example()
root.update()
app.draw()
assert app.state is not None and len(app.dem) > 12
assert app.dem_path.get().endswith(".txt.gz")
assert app.plot is not None
root.destroy()
'''
            process = subprocess.run(
                [display, "-a", sys.executable, "-c", script,
                 str(input_dem), str(saved_dem)],
                cwd=ROOT, text=True, capture_output=True, timeout=40)
            self.assertEqual(process.returncode, 0, process.stderr)


if __name__ == "__main__":
    unittest.main()
