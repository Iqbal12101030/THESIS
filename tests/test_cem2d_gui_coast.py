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
# The benchmark has seabed at the top and land at the bottom.
seabed_box = app.canvas.bbox("legend-seabed")
land_box = app.canvas.bbox("legend-land")
assert seabed_box is not None and land_box is not None
assert seabed_box[1] < land_box[1], (seabed_box, land_box)
assert app.progress_label.get() == "Not started"
assert app.master.winfo_width() >= 980
assert app.map_interval.get() == "5"
assert app._count() == 100
assert app._map_interval() == 5
assert app.master.winfo_width() >= 980
# Checkboxes must show genuine checkmarks rather than platform X indicators.
def descendants(root_widget):
    for child in root_widget.winfo_children():
        yield child
        yield from descendants(child)
toggles = [widget for widget in descendants(app) if isinstance(widget, tk.Checkbutton)]
assert len(toggles) >= 7
assert all(int(widget.cget("indicatoron")) == 0 for widget in toggles)
assert sum(widget.cget("text").startswith("✓") for widget in toggles) >= 3
assert any(widget.cget("text").startswith("○") for widget in toggles)
# The renderer must also reverse the legend order for an inverted coast.
app.canvas.delete("all")
reversed_terrain = [[-3.0 if y < 6 else 2.0 for y in range(12)]
                    for _ in range(12)]
app._colorbar(50, 15, 320, reversed_terrain, 0, 12)
seabed_box = app.canvas.bbox("legend-seabed")
land_box = app.canvas.bbox("legend-land")
assert seabed_box[1] > land_box[1], (seabed_box, land_box)
app.draw()

# Test the compact size where the previous stacked layout failed.
root.geometry('980x580')
root.update()
app.draw()
assert app.plot is not None, "Map disappeared at the compact window size"
assert app.plot[2] >= 150 and app.plot[3] >= 150, app.plot
assert not visualization.geographic_corners(app.dem_path.get(), app.header)
app.steps.set("3")
app.map_interval.set("0")
try:
    app._map_interval()
    raise AssertionError("Zero-day map interval was accepted")
except ValueError:
    pass
app.map_interval.set("1")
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
assert app._frame["counter"] == 3
assert app.progress_label.get() == "Day 3 of 3", app.progress_label.get()
assert "day 3" in app.status.get().lower(), app.status.get()
assert app.state.DoSLR == 1
# A second run continues from the current simulated day.
app.steps.set("2")
root.update()
app.run()
until = time.monotonic() + 15
while app.running and time.monotonic() < until:
    root.update()
assert app.state.counter == 5, app.state.counter
assert app.progress_label.get() == "Day 5 of 5", app.progress_label.get()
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
# Colors must fit the terrain shown, not the example's 2000 m boundary row.
assert 100 < app.palette[1] <= 140, app.palette
app.focus.set(True)
app.draw()
assert 10 < app.palette[1] <= 25, app.palette
root.destroy()
'''
            process = subprocess.run(
                [display, "-a", sys.executable, "-c", script,
                 str(input_dem), str(saved_dem)],
                cwd=ROOT, text=True, capture_output=True, timeout=40)
            self.assertEqual(process.returncode, 0, process.stderr)


    def test_live_worker_keeps_tk_responsive_and_pause_finishes_a_step(self):
        display = shutil.which("xvfb-run")
        if display is None or importlib.util.find_spec("tkinter") is None:
            self.skipTest("Tk or Xvfb unavailable")
        with tempfile.TemporaryDirectory() as td:
            input_dem = Path(td) / "live.asc"
            sample_dem(input_dem)
            script = r'''
import sys, time, tkinter as tk
from src.cem2d_python import gui
gui.messagebox.showerror = lambda title, msg: (_ for _ in ()).throw(
    AssertionError(title + ": " + str(msg)))
root = tk.Tk()
root.geometry("1200x760")
app = gui.CEM2DApp(root)
root.update()
app.dem_path.set(sys.argv[1])
app.load()
root.update()
assert app._frame["counter"] == 0
from unittest.mock import patch
with patch.dict(sys.modules, {"PIL": None}):
    app.draw()
    assert isinstance(app.image, tk.PhotoImage), type(app.image)
assert app.plot is not None
original_step = gui.model.advance_wave_cycle
def simulated_heavy_step(*args, **kwargs):
    time.sleep(0.12)
    return original_step(*args, **kwargs)
gui.model.advance_wave_cycle = simulated_heavy_step
app.steps.set("10")
app.map_interval.set("2")
app.run()
assert app.running
assert app.run_button.instate(["disabled"])
assert app.save_button.instate(["disabled"])
heartbeat = []
root.after(40, lambda: heartbeat.append(app._frame["counter"]))
saw_intermediate_map = False
limit = time.monotonic() + 10.0
while app.running and time.monotonic() < limit:
    root.update()
    if 0 < app._frame["counter"] < 10:
        saw_intermediate_map = True
        assert app.plot is not None
        assert app.plot[6] is app._frame["elevation"]
        assert app._frame["counter"] % 2 == 0, app._frame["counter"]
        assert app.progress_label.get().startswith("Day ")
        app.pause()
        break
    time.sleep(0.01)
assert heartbeat == [0], heartbeat
assert saw_intermediate_map, "No live map frame appeared before completion"
limit = time.monotonic() + 10.0
while app.running and time.monotonic() < limit:
    root.update()
    time.sleep(0.01)
assert not app.running, "Pausing failed to stop worker"
assert app.state.counter == app._frame["counter"]
assert 0 < app.state.counter < 10, app.state.counter
assert app.run_button.instate(["!disabled"])
assert app.save_button.instate(["!disabled"])
root.destroy()
'''
            process = subprocess.run(
                [display, "-a", sys.executable, "-c", script, str(input_dem)],
                cwd=ROOT, text=True, capture_output=True, timeout=40)
            self.assertEqual(process.returncode, 0, process.stderr)


    def test_fast_run_animates_every_requested_map_day(self):
        """A fast calculation must not jump from the first to the final map."""
        display = shutil.which("xvfb-run")
        if display is None or importlib.util.find_spec("tkinter") is None:
            self.skipTest("Tk or Xvfb unavailable")
        with tempfile.TemporaryDirectory() as td:
            sample = Path(td) / "coast.asc"
            sample_dem(sample)
            script = r'''
import sys, time, tkinter as tk
from src.cem2d_python import gui
gui.messagebox.showerror = lambda title, msg: (_ for _ in ()).throw(
    AssertionError(title + ": " + str(msg)))
root = tk.Tk()
root.geometry("1200x760")
app = gui.CEM2DApp(root)
root.update()
assert app.view_state.get() == "READY"
def all_children(widget):
    for item in widget.winfo_children():
        yield item
        yield from all_children(item)
labels = [w.cget("text") for w in all_children(app)
          if isinstance(w, (tk.Label,))]
assert "BCEM" in labels, labels
assert all("CEM2D" not in text for text in labels), labels
assert "SIMULATION" in labels
app.dem_path.set(sys.argv[1])
app.load()
root.update()
app.steps.set("12")
app.map_interval.set("3")
shown = []
started = time.monotonic()
app.run()
limit = started + 9.0
while app.running and time.monotonic() < limit:
    root.update()
    day = app._frame["counter"]
    if not shown or shown[-1] != day:
        shown.append(day)
    time.sleep(0.005)
root.update()
assert not app.running, "Live animation stalled"
for day in (3, 6, 9, 12):
    assert day in shown, ("A requested intermediate map was skipped", shown)
assert shown.index(3) < shown.index(6) < shown.index(9) < shown.index(12), shown
assert time.monotonic() - started >= 0.35, "Animation still skips intermediate frames"
assert app._frame["counter"] == app.state.counter == 12
assert app.view_state.get().startswith("COMPLETE"), app.view_state.get()
assert app.plot[6] is app._frame["elevation"]
root.destroy()
'''
            process = subprocess.run(
                [display, "-a", sys.executable, "-c", script, str(sample)],
                cwd=ROOT, text=True, capture_output=True, timeout=30)
            self.assertEqual(process.returncode, 0, process.stderr)


if __name__ == "__main__":
    unittest.main()
