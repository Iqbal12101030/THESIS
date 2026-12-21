"""Coastline-first interface for already implemented CEM2D Python features."""
import math
import queue
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from . import model, io, visualization as viz, gui_layout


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
        self._frame = None
        self._worker = None
        self._events = queue.Queue(maxsize=3)
        self._stop_requested = threading.Event()
        self._poll_id = None
        self._tick_after_id = None
        self.water_config = self.last_mode = None
        self.palette = (-1.0, 1.0)
        self.dem_path = tk.StringVar()
        self.profile = tk.StringVar(value="Original executable")
        self.wave_mode = tk.StringVar(value="Manual")
        self.height = tk.StringVar(value="0.9")
        self.period = tk.StringVar(value="7.3")
        self.angle = tk.StringVar(value="45")
        self.steps = tk.StringVar(value="100")  # simulated days (daily model)
        self.map_interval = tk.StringVar(value="5")  # display only, never physics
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
        style.configure("Coastal.Vertical.TScrollbar",
                        background="#7093ad", troughcolor="#e7eff5",
                        bordercolor="#e7eff5", lightcolor="#7093ad",
                        darkcolor="#7093ad", arrowcolor="#ffffff",
                        relief="flat", width=16)
        style.map("Coastal.Vertical.TScrollbar",
                  background=[("active", "#3b7697"), ("pressed", "#245b7b")],
                  arrowcolor=[("active", "#ffffff")])
        self._controls()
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
        gui_layout.build(self)

    def _update_progress(self):
        """Update UI progress without touching the numerical state."""
        if self.state is None or self.target_iteration is None:
            self.progress["value"] = 0
            self.progress_label.set("Not started")
            return
        n = self._frame["counter"] if self._frame else 0
        total = max(1, self.target_iteration)
        self.progress["value"] = min(100, 100.0 * n / total)
        self.progress_label.set(f"Day {n:,} of {total:,}")

    def browse(self):
        path = filedialog.askopenfilename(filetypes=[
            ("ASCII DEM", "*.asc *.txt *.dat *.gz"), ("All files", "*")])
        if path:
            self.dem_path.set(path)

    def load_example(self):
        """Load the reference DEM bundled with this repository."""
        source = (Path(__file__).resolve().parents[2] / "data" /
                  "cem2d-quickstart" / "DEM_Example.txt.gz")
        if not source.is_file():
            messagebox.showerror("Example unavailable", "Bundled example DEM was not found.")
            return
        self.dem_path.set(str(source))
        self.load()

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
        """CEM2D uses one numerical update per simulated day."""
        days = int(self.steps.get())
        if days < 1:
            raise ValueError("Simulation duration must be a positive number of days")
        return days

    def _map_interval(self):
        """Display-only cadence, measured in completed model days."""
        days = int(self.map_interval.get())
        if days < 1:
            raise ValueError("Map update interval must be at least one day")
        return days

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
        self._frame = self._capture_frame(s)
        self.initial = self._frame["elevation"]
        self.initial_coast = viz.sea_connected_waterline(self.initial, 0.0)
        self.palette = viz.range_for_elevations(self.initial)

    @staticmethod
    def _capture_frame(state):
        """Copy completed model data; the UI never draws mutable worker arrays."""
        elevation = viz.elevation_matrix(state)
        level = float(state.WaterLevel)
        return {
            "elevation": elevation,
            "counter": state.counter,
            "water_level": level,
            "waterline": viz.sea_connected_waterline(
                elevation, level + max(0.0, float(state.WDThreshold))),
        }

    def _busy(self, busy):
        for name in ("run_button", "load_button", "save_button",
                     "browse_button", "example_button"):
            control = getattr(self, name, None)
            if control is not None:
                control.state(["disabled"] if busy else ["!disabled"])

    def load(self):
        if self.running or (self._worker is not None and self._worker.is_alive()):
            self.status.set("Pause the simulation before loading another DEM")
            return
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
            self._update_progress()
            self.status.set(f"Loaded | {len(dem)} × {len(dem[0])} cells | day 0")
            self.view_state.set("READY  ·  DAY 0")
            self.draw()
        except (ValueError, OSError, KeyError, IndexError) as exc:
            messagebox.showerror("DEM load failed", str(exc))

    def run(self):
        """Start model calculations in a worker, keeping Tk on the UI thread."""
        if self.running or (self._worker is not None and self._worker.is_alive()):
            return
        if self.state is None:
            self.load()
            if self.state is None:
                return
        try:
            count = self._count()
            display_every = self._map_interval()
            s = self.state
            if s.reference_version != self._version():
                raise ValueError("Reload DEM after changing the reference version")
            if s.counter == 0:
                # Retain the original initialization order and model defaults.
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
            start_day = s.counter
            self.target_iteration = start_day + count
            # Bound preview memory independently of the run duration.
            # A typical small grid can retain hundreds of frames; large
            # grids retain fewer to avoid exhausting desktop RAM.
            cells = max(1, s.xmax * s.ymax)
            max_frames = max(4, min(192, 48_000_000 // (cells * 32)))
            self._events = queue.Queue(maxsize=max_frames)
            self._stop_requested = threading.Event()
            self.running = True
            self._busy(True)
            self.status.set(
                f"Running | day {s.counter}/{self.target_iteration} | live map")
            self.view_state.set(f"LIVE  ·  DAY {s.counter:,}")
            self._update_progress()
            self._worker = threading.Thread(
                target=self._simulate,
                args=(s, self.target_iteration, display_every, start_day),
                name="ICEM-reference-model", daemon=True)
            self._worker.start()
            self._poll_id = self.after(120, self._poll_simulation)
        except (ValueError, OSError, IndexError) as exc:
            self.running = False
            self._busy(False)
            messagebox.showerror("Invalid settings", str(exc))

    def _publish(self, event):
        """Nonblocking preview queue; never wait for Tk while advancing physics."""
        while True:
            try:
                self._events.put_nowait(event)
                return
            except queue.Full:
                try:
                    self._events.get_nowait()
                except queue.Empty:
                    pass

    def _simulate(self, state, target, display_every, start_day):
        """Only this worker mutates the model; it never calls Tkinter."""
        try:
            reason = "completed"
            while state.counter < target:
                if self._stop_requested.is_set():
                    reason = "paused"
                    break
                before = state.counter
                draw = (model.rand_zero_to_one_executable
                        if state.reference_version == "executable"
                        else model.rand_zero_to_one)
                proceed = model.advance_wave_cycle(state, draw=draw)
                if state.counter == before:
                    reason = "stopped early"
                    break
                if not proceed and state.counter < target:
                    reason = "stopped early"
                    break
                # Record each requested day without slowing the scientific
                # worker or changing clock-dependent stochastic forcing.
                # The UI plays these true model states at a readable speed.
                if (state.counter < target
                        and (state.counter - start_day) % display_every == 0):
                    self._publish(("frame", self._capture_frame(state)))
                if not proceed:
                    break
            self._publish(("done", reason, self._capture_frame(state)))
        except Exception as exc:
            self._publish(("error", str(exc)))

    def _poll_simulation(self):
        """Present one actual numerical snapshot per GUI tick, in time order."""
        self._poll_id = None
        try:
            event = self._events.get_nowait()
        except queue.Empty:
            event = None

        if event is not None:
            event_type = event[0]
            if event_type in ("frame", "done"):
                latest = event[1] if event_type == "frame" else event[2]
                self._frame = latest
                self._update_progress()
                self.water_status.set(
                    f"Water level {latest['water_level']:.3f} m")
                self.view_state.set(f"DAY {latest['counter']:,}  ·  ANIMATING")
                self.draw()
                if event_type == "frame":
                    if self._stop_requested.is_set():
                        self.status.set("Finishing the current day...")
                        self.view_state.set("PAUSING")
                    else:
                        self.status.set(
                            f"Displaying day {latest['counter']}/{self.target_iteration}")

            if event_type in ("done", "error"):
                self.running = False
                self._busy(False)
                if event_type == "error":
                    self.status.set("Simulation stopped with an error")
                    self.view_state.set("STOPPED")
                    messagebox.showerror("Simulation stopped", event[1])
                else:
                    reason = event[1]
                    progress = self._frame["counter"] if self._frame else 0
                    if reason == "completed":
                        self.status.set(f"Completed | day {progress}")
                        self.view_state.set(f"COMPLETE  ·  DAY {progress:,}")
                    elif reason == "paused":
                        self.status.set(f"Paused | day {progress}")
                        self.view_state.set(f"PAUSED  ·  DAY {progress:,}")
                    else:
                        self.status.set(f"Stopped early | day {progress}")
                        self.view_state.set(f"STOPPED  ·  DAY {progress:,}")

        if self.running:
            # At most eight redraws per second; the numerical worker is never
            # deliberately slowed for visualization.
            self._poll_id = self.after(120, self._poll_simulation)

    def pause(self):
        """Request a safe stop after the current complete model step."""
        if self.running:
            self._stop_requested.set()
            self.status.set("Pausing after the current model step...")
            self.view_state.set("PAUSING")
            # Discard obsolete previews on explicit Pause; retain the latest
            # final event if the worker has already completed.
            last_terminal = None
            while True:
                try:
                    pending = self._events.get_nowait()
                except queue.Empty:
                    break
                if pending[0] in ("done", "error"):
                    last_terminal = pending
            if last_terminal is not None:
                self._events.put_nowait(last_terminal)
        elif self.state is not None:
            count = self._frame["counter"] if self._frame else self.state.counter
            self.status.set(f"Paused | day {count}")

    def close(self):
        self._stop_requested.set()
        if self._poll_id is not None:
            self.after_cancel(self._poll_id)
        self.master.destroy()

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
            # Built-in Tk PPM renderer: one canvas item, not thousands of
            # rectangles. This stays responsive without optional Pillow.
            source_x = [min(nx - 1, int(x * nx / w)) for x in range(w)]
            cached_rows = {}
            pixels = bytearray()
            for screen_y in range(h):
                src_y = yhigh - 1 - min(nrows - 1,
                                       int(screen_y * nrows / h))
                if src_y not in cached_rows:
                    colors = [
                        bytes.fromhex(
                            viz.color_for_elevation(z[x][src_y], *self.palette)[1:])
                        for x in range(nx)
                    ]
                    cached_rows[src_y] = b"".join(
                        colors[x] for x in source_x)
                pixels.extend(cached_rows[src_y])
            ppm = f"P6\n{w} {h}\n255\n".encode("ascii") + pixels
            self.image = tk.PhotoImage(data=ppm, format="PPM")
            self.canvas.create_image(x0, y0, image=self.image, anchor="nw")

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
            # A single thin stroke avoids the misleading broad white halo
            # produced by the former double-stroked contour segments.
            c.create_line(*coords, fill=color, width=2.4,
                          capstyle=tk.ROUND, joinstyle=tk.ROUND)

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

    def _colorbar(self, x0, y0, height, elevation, bottom, top):
        """Place the bathymetry and land scales beside their actual map regions.

        Classify cells using the fixed DEM datum, independently of wave height
        and instantaneous water level. The category appearing higher on the
        map gets the higher legend; reversed coastal orientations are handled.
        """
        c = self.canvas
        low, high = self.palette
        seabed_sum = land_sum = 0.0
        seabed_count = land_count = 0
        for column in elevation:
            for y in range(bottom, top):
                if column[y] < 0:
                    seabed_sum += y
                    seabed_count += 1
                else:
                    land_sum += y
                    land_count += 1
        regions = []
        if seabed_count:
            regions.append(("seabed", seabed_sum / seabed_count))
        if land_count:
            regions.append(("land", land_sum / land_count))
        # Larger grid-row indices appear at the top of this south-up DEM view.
        regions.sort(key=lambda item: -item[1])
        n = min(150, max(48, int((height - 80) / 2)))
        for index, (kind, _) in enumerate(regions):
            if len(regions) == 1:
                y = y0 + (height - n) / 2
            elif index == 0:
                y = y0 + 26
            else:
                y = y0 + height - n - 11
            if kind == "seabed":
                title = "Seabed elevation (m)"
                start, end = (low, 0.0) if index == 0 else (0.0, low)
            else:
                title = "Land elevation (m)"
                start, end = (high, 0.0) if index == 0 else (0.0, high)
            tag = "legend-" + kind
            c.create_text(x0, y - 9, text=title, anchor="sw",
                          fill="#29445b", font=("Segoe UI", 9, "bold"),
                          tags=(tag,))
            for pixel in range(n):
                fraction = pixel / max(1, n - 1)
                value = start + (end - start) * fraction
                # z=0 is land in the renderer; keep the seabed swatch blue.
                if kind == "seabed":
                    value = min(-1e-12, value)
                else:
                    value = max(0.0, value)
                c.create_rectangle(x0, y + pixel, x0 + 16, y + pixel + 2,
                                   outline="",
                                   fill=viz.color_for_elevation(value, low, high),
                                   tags=(tag,))
            c.create_rectangle(x0, y, x0 + 16, y + n, outline="#71869b",
                               tags=(tag,))
            c.create_text(x0 + 23, y + 1, text=f"{start:,.1f}",
                          anchor="w", fill="#3a5165",
                          font=("Segoe UI", 9), tags=(tag,))
            c.create_text(x0 + 23, y + n - 1, text=f"{end:,.1f}",
                          anchor="w", fill="#3a5165",
                          font=("Segoe UI", 9), tags=(tag,))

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
                text="Load a 100 m ASCII DEM to view the coast",
                fill="#4e637b", font=("Segoe UI", 12))
            return
        if w < 450 or h < 260:
            return
        s = self.state
        frame = self._frame
        z = frame["elevation"]
        current = frame["waterline"]
        level = frame["water_level"]
        bottom, top = viz.shoreline_window(s.ymax, self.initial_coast,
                                           current, focus=self.focus.get())
        bottom, top = int(bottom), int(top)
        x0,y0 = 95,58
        pw = w-x0-(195 if self.show_colorbar.get() else 23)
        ph = h-y0-92
        c.create_text(x0+pw/2, 27,
            text=f"Terrain elevation  |  Day {frame['counter']:,}",
            fill="#233750", font=("Segoe UI", 14, "bold"))
        self._raster(x0,y0,pw,ph,z,bottom,top)
        if self.show_initial.get():
            self._coast(self.initial_coast, "#ed122e", x0,y0,pw,ph,s.xmax,bottom,top)
        if self.show_current.get():
            self._coast(current, "#6326bc", x0,y0,pw,ph,s.xmax,bottom,top)
        self._axes(x0,y0,pw,ph,s.xmax,bottom,top,s.CellWidth)
        self._corners(x0,y0,pw,ph,bottom,top)
        if self.show_colorbar.get():
            self._colorbar(x0+pw+20,y0,ph,z,bottom,top)
        cursor_x = x0
        for visible, color, label in (
            (self.show_initial.get(), "#ed122e", "Initial shoreline (z=0 m)"),
            (self.show_current.get(), "#6326bc",
             f"Current shoreline (water level {level:.3f} m)")):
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
        if self.running or (self._worker is not None and self._worker.is_alive()):
            self.status.set("Pause the simulation before exporting the DEM")
            return
        path = filedialog.asksaveasfilename(
            initialfile=f"BCEM_day_{self.state.counter:04d}.asc",
            defaultextension=".asc", filetypes=[("ASCII DEM","*.asc")])
        if path:
            try:
                io.write_dem(path, self.state, self.header)
                self.status.set(f"Saved reference-model DEM after day {self.state.counter}")
            except OSError as exc:
                messagebox.showerror("Save failed", str(exc))


def main():
    root=tk.Tk()
    root.title("BCEM")
    root.geometry("1200x760")
    root.minsize(980,580)
    app = CEM2DApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


if __name__ == "__main__":
    main()
