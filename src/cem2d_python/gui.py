"""Coastline-first interface for already implemented CEM2D Python features."""
import math
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from . import model, io, visualization as viz


class CEM2DApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.pack(fill="both", expand=True)
        self.state = self.header = self.dem = None
        self.initial = None
        self.initial_coast = []
        self.image = self.plot = None
        self.running = False
        self.target_iteration = None
        self._tick_after_id = None
        self.water_config = self.last_mode = None
        self.palette = (-1.0, 1.0)
        self.dem_path = tk.StringVar()
        self.profile = tk.StringVar(value="Original executable")
        self.wave_mode = tk.StringVar(value="Manual")
        self.height = tk.StringVar(value="0.9")
        self.period = tk.StringVar(value="7.3")
        self.angle = tk.StringVar(value="45")
        self.steps = tk.StringVar(value="100")
        self.asym = tk.StringVar(value="0.5")
        self.high_fraction = tk.StringVar(value="0.5")
        self.wave_file = tk.StringVar()
        self.do_tides = tk.BooleanVar(value=False)
        self.low_tide = tk.StringVar(value="0")
        self.tidal_range = tk.StringVar(value="0")
        self.do_slr = tk.BooleanVar(value=False)
        self.slr = tk.StringVar(value="2")
        self.slr_years = tk.StringVar(value="100")
        self.step_slr = tk.BooleanVar(value=False)
        self.show_initial = tk.BooleanVar(value=True)
        self.show_current = tk.BooleanVar(value=True)
        self.focus = tk.BooleanVar(value=True)
        self.show_colorbar = tk.BooleanVar(value=True)
        self.status = tk.StringVar(value="Ready | load a complete 100 m ASCII DEM.")
        self.water_status = tk.StringVar(value="")
        self.cursor = tk.StringVar(value="")
        style = ttk.Style(master)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TNotebook.Tab", padding=(15, 7))
        self._controls()
        self.canvas = tk.Canvas(self, height=475, bg="#fbfcfe",
                                highlightbackground="#cdd8e4", highlightthickness=1)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._queue_draw)
        self.canvas.bind("<Motion>", self._hover)
        self.canvas.bind("<Leave>", lambda e: self.cursor.set(""))
        foot = ttk.Frame(self)
        foot.pack(fill="x", pady=7)
        ttk.Label(foot, textvariable=self.status).pack(side="left")
        ttk.Label(foot, textvariable=self.cursor).pack(side="right")
        ttk.Label(foot, textvariable=self.water_status).pack(side="right", padx=16)

    def _controls(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="x", pady=(0, 7))
        d, w, t, v = [ttk.Frame(nb, padding=10) for _ in range(4)]
        for tab, name in ((d, "DEM & Run"), (w, "Wave Climate"),
                          (t, "Water Level"), (v, "Visualization")):
            nb.add(tab, text=name)
        d.columnconfigure(1, weight=1)
        ttk.Label(d, text="DEM file").grid(row=0, column=0, sticky="w")
        ttk.Entry(d, textvariable=self.dem_path).grid(
            row=0, column=1, columnspan=4, sticky="ew", padx=(6, 8))
        ttk.Button(d, text="Browse…", command=self.browse).grid(row=0, column=5)
        ttk.Label(d, text="Numerical reference").grid(row=1, column=0, sticky="w", pady=8)
        ttk.Combobox(d, textvariable=self.profile, state="readonly",
                     values=("Original executable", "Archived source"),
                     width=23).grid(row=1, column=1, sticky="w")
        ttk.Label(d, text="Additional updates").grid(row=1, column=2, padx=9)
        ttk.Entry(d, textvariable=self.steps, width=9).grid(row=1, column=3)
        for i, (name, action) in enumerate(
            (("Load DEM", self.load), ("Run", self.run),
             ("Pause", self.pause), ("Save DEM", self.save))):
            ttk.Button(d, text=name, command=action).grid(
                row=2, column=i, sticky="ew", padx=(0, 8), pady=6)
        ttk.Label(w, text="Existing wave mode").grid(row=0, column=0, sticky="w")
        ttk.Combobox(w, textvariable=self.wave_mode, state="readonly",
                     values=("Manual", "Stochastic", "Wave file"),
                     width=20).grid(row=0, column=1, sticky="w")
        for i, (label, variable) in enumerate((
            ("Height (m)", self.height), ("Period (s)", self.period),
            ("Angle (degrees)", self.angle), ("Asymmetry [0–1]", self.asym),
            ("High-angle fraction [0–1]", self.high_fraction))):
            ttk.Label(w, text=label).grid(row=1, column=i, sticky="w", pady=(8, 2))
            ttk.Entry(w, textvariable=variable, width=13).grid(
                row=2, column=i, sticky="w", padx=(0, 10))
        ttk.Label(w, text="Wave file (angle, period, height records)").grid(
            row=3, column=0, columnspan=4, sticky="w", pady=(10, 1))
        ttk.Entry(w, textvariable=self.wave_file, width=75).grid(
            row=4, column=0, columnspan=4, sticky="ew", padx=(0, 8))
        ttk.Button(w, text="Browse…", command=self.browse_wave).grid(
            row=4, column=4, sticky="w")
        ttk.Checkbutton(t, text="Tides", variable=self.do_tides).grid(
            row=0, column=0, sticky="w")
        ttk.Checkbutton(t, text="Sea-level rise", variable=self.do_slr).grid(
            row=0, column=2, sticky="w")
        for col, (label, var) in enumerate(
            (("Minimum tide (m)", self.low_tide), ("Tidal range (m)", self.tidal_range),
             ("SLR increment (m)", self.slr), ("Over years", self.slr_years))):
            ttk.Label(t, text=label).grid(row=1, column=col, sticky="w", pady=(6, 1))
            ttk.Entry(t, textvariable=var, width=16).grid(
                row=2, column=col, sticky="w", padx=(0, 14))
        ttk.Checkbutton(t, text="Yearly stepped SLR", variable=self.step_slr).grid(
            row=3, column=2, sticky="w", pady=9)
        for i, (label, var) in enumerate((
            ("Show initial coastline (red)", self.show_initial),
            ("Show current waterline (purple)", self.show_current),
            ("Focus on coastline", self.focus),
            ("Show two elevation colorbars", self.show_colorbar))):
            ttk.Checkbutton(v, text=label, variable=var, command=self.draw).grid(
                row=i // 2, column=i % 2, sticky="w", padx=16, pady=5)
        ttk.Label(v, text=("Sea = blue, land = sand/brown; classification is at z = 0 m, "
                           "not at the wave height or instantaneous water level.")).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Label(v, text=("Four corner latitudes/longitudes are left blank unless "
                           "a valid same-name .prj and pyproj are available.")).grid(
            row=3, column=0, columnspan=2, sticky="w")

    def browse(self):
        path = filedialog.askopenfilename(filetypes=[
            ("ASCII DEM", "*.asc *.txt *.dat"), ("All files", "*")])
        if path:
            self.dem_path.set(path)

    def browse_wave(self):
        path = filedialog.askopenfilename(filetypes=[
            ("Wave records", "*.dat *.txt *.csv"), ("All files", "*")])
        if path:
            self.wave_file.set(path)

    def _version(self):
        return "executable" if self.profile.get() == "Original executable" else "archive"

    @staticmethod
    def _number(name, text, positive=False):
        value = float(text)
        if not math.isfinite(value) or (positive and value <= 0):
            raise ValueError(f"{name} must be finite" +
                             (" and positive" if positive else ""))
        return value

    def _count(self):
        steps = int(self.steps.get())
        if steps < 1:
            raise ValueError("Updates must be a positive integer")
        return steps

    def _water(self):
        tide, slr = self.do_tides.get(), self.do_slr.get()
        low = self._number("Minimum tide", self.low_tide.get()) if tide else 0.0
        rng = self._number("Tidal range", self.tidal_range.get()) if tide else 0.0
        if rng < 0:
            raise ValueError("Tidal range cannot be negative")
        amount = self._number("SLR increment", self.slr.get()) if slr else 0.0
        years = int(self.slr_years.get()) if slr else 1
        if years < 1:
            raise ValueError("SLR years must be positive")
        return tide, low, rng, slr, amount, years, bool(self.step_slr.get()) if slr else False

    def _apply(self, s, steps):
        mode = self.wave_mode.get()
        if mode == "Manual":
            s.WaveIn = 3
            s.manual_height = self._number("Height", self.height.get(), True)
            s.manual_period = self._number("Period", self.period.get(), True)
            s.manual_angle = self._number("Angle", self.angle.get())
        elif mode == "Stochastic":
            s.WaveIn = 0
            s.OffShoreWvHt = self._number("Height", self.height.get(), True)
            s.Period = self._number("Period", self.period.get(), True)
            s.Asym = self._number("Asymmetry", self.asym.get())
            high = self._number("High-angle fraction", self.high_fraction.get())
            if not 0 <= s.Asym <= 1 or not 0 <= high <= 1:
                raise ValueError("Stochastic fractions must lie in [0, 1]")
            s.Highness = 1.0 - high
        elif mode == "Wave file":
            s.WaveIn = 2
            s.wave_filename = self.wave_file.get().strip()
            if not s.wave_filename or not Path(s.wave_filename).is_file():
                raise ValueError("Select an existing recorded wave file")
        else:
            raise ValueError("Unsupported wave mode")
        s.StopAfter = s.counter + steps - 1
        tide, low, rng, slr, amount, years, stepped = self._water()
        s.DoTides, s.DoSLR = int(tide), int(slr)
        if tide or slr:
            model.configure_water_levels(s, low_tide=low, high_water_height=rng,
                                         slr=amount, slr_years=years, step_slr=stepped)
        return self._water()

    def _initialize(self, steps=None):
        s = model.create_state(len(self.dem), len(self.dem[0]),
                               reference_version=self._version())
        settings = self._apply(s, steps) if steps is not None else None
        model.load_dem(s, self.dem)
        self.state = s
        self.water_config = settings
        self.last_mode = self.wave_mode.get() if steps is not None else None
        self.initial = viz.elevation_matrix(s)
        self.initial_coast = viz.contour_segments(self.initial)
        self.palette = viz.range_for_elevations(self.initial)

    def load(self):
        self.pause()
        try:
            if not self.dem_path.get().strip():
                raise ValueError("Select an input DEM")
            dem, head = io.read_dem(self.dem_path.get())
            if float(head["cellsize"]) != 100:
                raise ValueError("The verified reference model requires 100 m cells")
            self.dem, self.header = dem, head
            self._initialize()
            self.target_iteration = None
            self.status.set(f"Loaded | {len(dem)} × {len(dem[0])} cells | iteration 0")
            self.draw()
        except (ValueError, OSError, KeyError, IndexError) as exc:
            messagebox.showerror("DEM load failed", str(exc))

    def run(self):
        if self.running:
            return
        if self.state is None:
            self.load()
            if self.state is None:
                return
        try:
            count = self._count()
            s = self.state
            if s.reference_version != self._version():
                raise ValueError("Reload DEM after changing the reference version")
            if s.counter == 0:
                self._initialize(count)
                s = self.state
            else:
                if self._water() != self.water_config:
                    raise ValueError("Reload DEM before changing tide/SLR")
                if self.wave_mode.get() != self.last_mode:
                    raise ValueError("Reload DEM before changing wave-input mode")
                if s.DoSLR and self.step_slr.get():
                    raise ValueError("Reload DEM with a longer run for stepped SLR")
                if s.WaveIn == 3:
                    s.manual_height = self._number("Height", self.height.get(), True)
                    s.manual_period = self._number("Period", self.period.get(), True)
                    s.manual_angle = self._number("Angle", self.angle.get())
                s.StopAfter = s.counter + count - 1
            self.target_iteration = s.counter + count
            self.running = True
            self.status.set(f"Running | {s.counter}/{self.target_iteration} updates")
            self._tick_after_id = self.after(1, self.tick)
        except (ValueError, OSError, IndexError) as exc:
            messagebox.showerror("Invalid settings", str(exc))

    def tick(self):
        self._tick_after_id = None
        if not self.running or self.state is None:
            return
        s = self.state
        old = s.counter
        try:
            draw = (model.rand_zero_to_one_executable if s.reference_version == "executable"
                    else model.rand_zero_to_one)
            proceed = model.advance_wave_cycle(s, draw=draw)
            if s.counter == old or not proceed and s.counter < self.target_iteration:
                self.running = False
                self.status.set(f"Stopped early | {s.counter} updates")
            elif s.counter >= self.target_iteration:
                self.running = False
                self.status.set(f"Completed | {s.counter} updates")
            else:
                self.status.set(f"Running | {s.counter}/{self.target_iteration} updates")
                self._tick_after_id = self.after(1, self.tick)
            self.water_status.set(f"Water level {s.WaterLevel:.3f} m")
            if not self.running or s.counter % max(1, self._count() // 80) == 0:
                self.draw()
        except (ValueError, OSError, IndexError, OverflowError) as exc:
            self.running = False
            self.status.set(f"Error at update {s.counter}")
            messagebox.showerror("Simulation stopped", str(exc))

    def pause(self):
        if self._tick_after_id is not None:
            self.after_cancel(self._tick_after_id)
            self._tick_after_id = None
        if self.running and self.state is not None:
            self.status.set(f"Paused | {self.state.counter} updates")
        self.running = False

    def _queue_draw(self, event=None):
        pending = getattr(self, "_draw_id", None)
        if pending is not None:
            self.after_cancel(pending)
        self._draw_id = self.after(70, self.draw)

    @staticmethod
    def _step(span, count=6):
        unit = 10 ** math.floor(math.log10(max(span / count, 1e-8)))
        for multiplier in (1, 2, 5, 10):
            if multiplier * unit >= span / count:
                return multiplier * unit
        return 10 * unit

    def _raster(self, x0, y0, w, h, z, ylow, yhigh):
        nx, nrows = len(z), yhigh - ylow
        try:
            from PIL import Image, ImageTk
            img = Image.new("RGB", (nx, nrows))
            px = img.load()
            for row, y in enumerate(range(yhigh - 1, ylow - 1, -1)):
                for x in range(nx):
                    color = viz.color_for_elevation(z[x][y], *self.palette)
                    px[x, row] = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            img = img.resize((w, h), Image.Resampling.NEAREST)
            self.image = ImageTk.PhotoImage(img)
            self.canvas.create_image(x0, y0, image=self.image, anchor="nw")
        except ImportError:
            for x in range(nx):
                for y in range(ylow, yhigh):
                    self.canvas.create_rectangle(
                        x0 + x * w / nx, y0 + (yhigh - y - 1) * h / nrows,
                        x0 + (x+1) * w / nx + 0.2, y0 + (yhigh-y) * h / nrows + 0.2,
                        outline="", fill=viz.color_for_elevation(z[x][y], *self.palette))

    def _coast(self, segments, color, x0, y0, w, h, nx, bottom, top):
        c = self.canvas
        for a, b in segments:
            ax, ay = a
            bx, by = b
            lower, upper = bottom - 0.5, top - 0.5
            if ay == by:
                if ay < lower or ay > upper:
                    continue
            else:
                first = max(0.0, min((lower - ay)/(by - ay), (upper - ay)/(by - ay)))
                last = min(1.0, max((lower - ay)/(by - ay), (upper - ay)/(by - ay)))
                if last < first:
                    continue
                xold, yold = ax, ay
                ax, ay = xold + first*(bx-xold), yold + first*(by-yold)
                bx, by = xold + last*(bx-xold), yold + last*(by-yold)
            coords = (x0+(ax+0.5)*w/nx, y0+(top-ay-0.5)*h/(top-bottom),
                      x0+(bx+0.5)*w/nx, y0+(top-by-0.5)*h/(top-bottom))
            c.create_line(*coords, fill="white", width=5)
            c.create_line(*coords, fill=color, width=2.8)

    def _axes(self, x0, y0, w, h, nx, bottom, top, cell):
        c = self.canvas
        c.create_rectangle(x0, y0, x0+w, y0+h, outline="#425267")
        xspan = nx * cell
        x = 0.0
        step = self._step(xspan)
        while x <= xspan + 1e-9:
            p = x0 + x/xspan * w
            c.create_line(p, y0+h, p, y0+h+5)
            c.create_text(p, y0+h+16, text=f"{x:,.0f}",
                          font=("Segoe UI", 9))
            x += step
        ymin, ymax = bottom*cell, top*cell
        ystep = self._step(ymax-ymin)
        y = math.ceil(ymin/ystep)*ystep
        while y <= ymax + 1e-9:
            p = y0 + (ymax-y)/(ymax-ymin)*h
            c.create_line(x0-5, p, x0, p)
            c.create_text(x0-10, p, text=f"{y:,.0f}",
                          anchor="e", font=("Segoe UI", 9))
            y += ystep
        c.create_text(x0+w/2, y0+h+49, text="Alongshore distance (m)",
                      font=("Segoe UI", 11, "bold"))
        c.create_text(x0-71, y0+h/2, text="Cross-shore distance (m)",
                      angle=90, font=("Segoe UI", 11, "bold"))

    def _colorbar(self, x0, y0, height):
        c = self.canvas
        low, high = self.palette
        n = max(45, (height-95)//2)
        c.create_text(x0, y0-26, text="Elevation (m)",
                      anchor="w", font=("Segoe UI", 10, "bold"))
        for title, begin, end, offset in (
            ("LAND  z ≥ 0", high, 0.0, 0),
            ("SEA  z < 0", -1e-9, low, n + 48)):
            y = y0 + offset
            c.create_text(x0, y-8, anchor="sw", text=title,
                          font=("Segoe UI", 9, "bold"))
            for i in range(n):
                v = begin + (end-begin)*i/max(1,n-1)
                c.create_rectangle(x0, y+i, x0+23, y+i+2, outline="",
                    fill=viz.color_for_elevation(v, low, high))
            c.create_rectangle(x0, y, x0+23, y+n, outline="#58677c")
            c.create_text(x0+30, y, text=f"{begin:.2f}", anchor="w")
            c.create_text(x0+30, y+n, text=f"{end:.2f}", anchor="w")

    def _corners(self, x0, y0, w, h, bottom, top):
        coords = viz.geographic_corners(self.dem_path.get(), self.header,
                                         bottom=bottom, top=top)
        for label, x, y, anchor in (
                ("NW", x0+5, y0+5, "nw"), ("NE", x0+w-5, y0+5, "ne"),
                ("SW", x0+5, y0+h-5, "sw"), ("SE", x0+w-5, y0+h-5, "se")):
            if label not in coords:
                continue
            txt = label + " " + viz.corner_text(*coords[label])
            token = self.canvas.create_text(x, y, text=txt, anchor=anchor,
                        fill="#22374b", font=("Segoe UI", 8, "bold"))
            bbox = self.canvas.bbox(token)
            if bbox:
                panel = self.canvas.create_rectangle(bbox[0]-2,bbox[1]-1,
                    bbox[2]+2,bbox[3]+1,fill="#fbfbff",outline="#cbd5df")
                self.canvas.tag_lower(panel, token)

    def draw(self):
        self._draw_id = None
        c = self.canvas
        c.delete("all")
        w,h = c.winfo_width(), c.winfo_height()
        if self.state is None:
            c.create_text(max(w/2, 260), max(h/2, 175),
                text="Load a 100 m DEM to visualize elevation and coastline change",
                fill="#4e637b", font=("Segoe UI", 12))
            return
        if w < 450 or h < 260:
            return
        s = self.state
        z = viz.elevation_matrix(s)
        current = viz.contour_segments(z, s.WaterLevel)
        bottom, top = viz.shoreline_window(s.ymax, self.initial_coast,
                                           current, focus=self.focus.get())
        bottom, top = int(bottom), int(top)
        x0,y0 = 95,58
        pw = w-x0-(150 if self.show_colorbar.get() else 23)
        ph = h-y0-92
        c.create_text(x0+pw/2, 27,
            text=f"Coastal DEM and shoreline | {s.counter} completed updates",
            fill="#233750", font=("Segoe UI", 14, "bold"))
        self._raster(x0,y0,pw,ph,z,bottom,top)
        if self.show_initial.get():
            self._coast(self.initial_coast, "#ed122e", x0,y0,pw,ph,s.xmax,bottom,top)
        if self.show_current.get():
            self._coast(current, "#6326bc", x0,y0,pw,ph,s.xmax,bottom,top)
        self._axes(x0,y0,pw,ph,s.xmax,bottom,top,s.CellWidth)
        self._corners(x0,y0,pw,ph,bottom,top)
        if self.show_colorbar.get():
            self._colorbar(x0+pw+22,y0,ph)
        cursor_x = x0
        for visible, color, label in (
            (self.show_initial.get(), "#ed122e", "Initial coastline (z=0)"),
            (self.show_current.get(), "#6326bc",
             f"Current waterline (level={s.WaterLevel:.3f} m)")):
            if visible:
                c.create_line(cursor_x,h-19,cursor_x+25,h-19,
                              fill=color,width=3)
                c.create_text(cursor_x+31,h-19,anchor="w",text=label,
                              font=("Segoe UI",9))
                cursor_x += 300
        self.plot = (x0,y0,pw,ph,bottom,top,z)

    def _hover(self,event):
        if self.plot is None or self.state is None:
            return
        x0,y0,w,h,bottom,top,z = self.plot
        if not (x0 <= event.x < x0+w and y0 <= event.y < y0+h):
            self.cursor.set("")
            return
        s=self.state
        x=min(s.xmax-1,int((event.x-x0)/w*s.xmax))
        y=min(s.ymax-1,max(0,int(top-(event.y-y0)/h*(top-bottom))))
        self.cursor.set("x={:.0f}m  y={:.0f}m  z={:.2f}m".format(
            (x+0.5)*s.CellWidth, (y+0.5)*s.CellWidth, z[x][y]))

    def save(self):
        if self.state is None:
            return
        path = filedialog.asksaveasfilename(
            initialfile=f"Python_after_{self.state.counter:04d}_updates.asc",
            defaultextension=".asc", filetypes=[("ASCII DEM","*.asc")])
        if path:
            try:
                io.write_dem(path, self.state, self.header)
                self.status.set(f"Saved CEM2D model-datum DEM after {self.state.counter} updates")
            except OSError as exc:
                messagebox.showerror("Save failed", str(exc))


def main():
    root=tk.Tk()
    root.title("CEM2D Python — Coastal Evolution")
    root.geometry("1210x835")
    root.minsize(840,560)
    CEM2DApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
