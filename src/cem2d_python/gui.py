"""Coastline-first interface for already implemented CEM2D Python features."""
import math
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from . import model, io, visualization as viz


class CEM2DApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=11)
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
        style.configure(".", font=("Segoe UI", 10), background="#f3f6fa",
                        foreground="#25394b")
        style.configure("TFrame", background="#f3f6fa")
        style.configure("TLabel", background="#f3f6fa", foreground="#25394b")
        style.configure("Hint.TLabel", foreground="#61768a", font=("Segoe UI", 9))
        style.configure("Field.TLabel", foreground="#294c65",
                        font=("Segoe UI", 9, "bold"))
        style.configure("Section.TLabel", foreground="#183e5a",
                        font=("Segoe UI", 11, "bold"))
        style.configure("TNotebook.Tab", padding=(16, 8))
        style.configure("TButton", padding=(10, 6))
        style.configure("Accent.TButton", background="#16698e", foreground="white",
                        padding=(13, 7))
        style.map("Accent.TButton", background=[("active", "#105071")])
        self._controls()
        self.canvas = tk.Canvas(self, height=475, bg="#ffffff",
                                highlightbackground="#cdd8e4", highlightthickness=1)
        ttk.Label(self, text="COASTAL MORPHOLOGY  /  LIVE ELEVATION MAP",
                  style="Section.TLabel").pack(anchor="w", pady=(5, 6))
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._queue_draw)
        self.canvas.bind("<Motion>", self._hover)
        self.canvas.bind("<Leave>", lambda e: self.cursor.set(""))
        foot = ttk.Frame(self)
        foot.pack(fill="x", pady=7)
        ttk.Label(foot, textvariable=self.status).pack(side="left")
        ttk.Label(foot, textvariable=self.cursor).pack(side="right")
        ttk.Label(foot, textvariable=self.water_status).pack(side="right", padx=16)
        self._update_progress()

    def _controls(self):
        """Unified simulation controls with a separate presentation tab."""
        masthead = tk.Frame(self, bg="#12283e", padx=18, pady=12)
        masthead.pack(fill="x")
        tk.Label(masthead, text="COASTAL RESEARCH  /  NUMERICAL MODELLING", bg="#12283e",
                 fg="#8cc5dc", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(masthead, text="CEM2D  Simulation Studio", bg="#12283e",
                 fg="white", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(masthead, text="Python reference implementation  |  Local desktop workspace",
                 bg="#12283e", fg="#c7d9e6", font=("Segoe UI", 10)).pack(anchor="w")
        shell = ttk.Frame(self)
        shell.pack(fill="x", pady=(10, 7))
        notebook = ttk.Notebook(shell)
        notebook.pack(fill="x")
        setup = ttk.Frame(notebook, padding=10)
        display = ttk.Frame(notebook, padding=12)
        notebook.add(setup, text="  Simulation setup  ")
        notebook.add(display, text="  Map preferences  ")
        for col in range(3):
            setup.columnconfigure(col, weight=1, uniform="panel")
        panels = []
        for col, heading in enumerate(("01  INPUT & RUN SETTINGS", "02  WAVE CONDITIONS",
                                       "03  WATER LEVEL")):
            panel = ttk.LabelFrame(setup, text=" " + heading + " ", padding=10)
            panel.grid(row=0, column=col, sticky="nsew", padx=(0, 8) if col < 2 else 0)
            for inner in (0, 1):
                panel.columnconfigure(inner, weight=1)
            panels.append(panel)
        d, w, t = panels

        def field(parent, row, col, label, variable):
            ttk.Label(parent, text=label, style="Field.TLabel").grid(
                row=row, column=col, sticky="w", padx=(0, 8), pady=(6, 2))
            ttk.Entry(parent, textvariable=variable).grid(
                row=row+1, column=col, sticky="ew", padx=(0, 8), pady=(0, 3))

        ttk.Label(d, text="Elevation grid  /  ESRI ASCII", style="Field.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w")
        ttk.Entry(d, textvariable=self.dem_path).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(3, 4))
        ttk.Button(d, text="Browse DEM...", command=self.browse).grid(
            row=2, column=0, sticky="w", pady=(2, 10))
        ttk.Label(d, text="Reference profile", style="Field.TLabel").grid(
            row=3, column=0, columnspan=2, sticky="w")
        ttk.Combobox(d, textvariable=self.profile, state="readonly",
                     values=("Original executable", "Archived source")).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(4, 5))
        field(d, 5, 0, "Additional updates", self.steps)
        ttk.Label(d, text="Reference grid resolution: 100 m", style="Hint.TLabel").grid(
            row=7, column=0, columnspan=2, sticky="w", pady=(8, 0))

        ttk.Label(w, text="Wave forcing input", style="Field.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w")
        ttk.Combobox(w, textvariable=self.wave_mode, state="readonly",
                     values=("Manual", "Stochastic", "Wave file")).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(3, 4))
        field(w, 2, 0, "Wave height (m)", self.height)
        field(w, 2, 1, "Wave period (s)", self.period)
        field(w, 4, 0, "Incident angle (deg)", self.angle)
        field(w, 4, 1, "Wave asymmetry [0-1]", self.asym)
        field(w, 6, 0, "High-angle fraction [0-1]", self.high_fraction)
        ttk.Label(w, text="Wave data file (angle, period, height)",
                  style="Field.TLabel").grid(row=8, column=0, columnspan=2,
                                              sticky="w", pady=(8, 0))
        ttk.Entry(w, textvariable=self.wave_file).grid(
            row=9, column=0, columnspan=2, sticky="ew", pady=(3, 4))
        ttk.Button(w, text="Browse wave file...", command=self.browse_wave).grid(
            row=10, column=0, sticky="w")

        ttk.Checkbutton(t, text="Enable tidal fluctuation", variable=self.do_tides).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(1, 5))
        field(t, 1, 0, "Minimum tide (m)", self.low_tide)
        field(t, 1, 1, "Tidal range (m)", self.tidal_range)
        ttk.Separator(t).grid(row=3, column=0, columnspan=2, sticky="ew", pady=10)
        ttk.Checkbutton(t, text="Enable sea-level rise", variable=self.do_slr).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(3, 5))
        field(t, 5, 0, "Rise increment (m)", self.slr)
        field(t, 5, 1, "Over years", self.slr_years)
        ttk.Checkbutton(t, text="Yearly stepped SLR", variable=self.step_slr).grid(
            row=7, column=0, columnspan=2, sticky="w", pady=(8, 1))
        ttk.Label(t, text="Disabled options do not affect a simulation.",
                  style="Hint.TLabel").grid(row=8, column=0, columnspan=2,
                                              sticky="w", pady=(8, 0))

        toolbar = ttk.Frame(shell, padding=(0, 10, 0, 0))
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="Load elevation grid", command=self.load).pack(
            side="left", padx=(0, 8))
        ttk.Button(toolbar, text="Run simulation", command=self.run,
                   style="Accent.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(toolbar, text="Pause", command=self.pause).pack(
            side="left", padx=(0, 8))
        ttk.Button(toolbar, text="Export model DEM...", command=self.save).pack(side="left")
        self.progress = ttk.Progressbar(toolbar, length=170, maximum=100)
        self.progress.pack(side="right", padx=(10, 0))
        self.progress_label = tk.StringVar(value="Not started")
        ttk.Label(toolbar, textvariable=self.progress_label,
                  style="Hint.TLabel").pack(side="right")

        ttk.Label(display, text="Coastline overlays", style="Section.TLabel").pack(
            anchor="w", pady=(0, 5))
        for label, variable in (
            ("Initial coastline (red)", self.show_initial),
            ("Current waterline (violet)", self.show_current),
            ("Focus display on coastline", self.focus),
            ("Separate land and seabed elevation legends", self.show_colorbar)):
            ttk.Checkbutton(display, text=label, variable=variable,
                            command=self.draw).pack(anchor="w", pady=3)
        ttk.Separator(display).pack(fill="x", pady=9)
        ttk.Label(display, text="Physical interpretation", style="Section.TLabel").pack(
            anchor="w", pady=(0, 5))
        ttk.Label(display, text=("Blue indicates terrain below the DEM datum; sand and "
            "earth tones indicate terrain at or above it. The present waterline is shown "
            "separately, never changing land colours. Geographic corner labels require "
            "valid projection metadata next to the DEM."), style="Hint.TLabel",
            wraplength=950, justify="left").pack(anchor="w")

    def _update_progress(self):
        """Update UI progress without touching the numerical state."""
        if self.state is None or self.target_iteration is None:
            self.progress["value"] = 0
            self.progress_label.set("Not started")
            return
        n = self.state.counter
        total = max(1, self.target_iteration)
        self.progress["value"] = min(100, 100.0 * n / total)
        self.progress_label.set(f"{n:,} / {total:,} updates")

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
            self._update_progress()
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
                text="No elevation grid loaded\\nSelect an ESRI ASCII DEM above to begin",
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
            text=f"Coastal elevation and shoreline  |  {s.counter:,} completed updates",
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
    root.title("CEM2D Simulation Studio | Coastal Evolution")
    root.geometry("1450x920")
    root.minsize(1060,700)
    CEM2DApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
