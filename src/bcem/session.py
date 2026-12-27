"""Simulation control behind the BCEM window. No drawing and no model physics."""
import array
import base64
import copy
import math
import queue
import sys
import threading
from pathlib import Path

from . import io, model, visualization as viz
from .state import prepare

FRAME_SECONDS = 0.12

DEFAULTS = {
    "dem_path": "", "profile": "executable",
    "days": "100", "map_interval": "5",
    "wave_mode": "manual", "height": "0.9", "period": "7.3", "angle": "45",
    "asymmetry": "0.5", "high_fraction": "0.5", "wave_file": "",
    "height_type": "significant", "sand_density": "", "water_density": "",
    "porosity": "", "k_significant": "", "k_rms": "",
    "tides": False, "low_tide": "0", "tidal_range": "0",
    "slr": False, "slr_amount": "2", "slr_years": "100", "slr_steps": False,
}

# Used when a sand transport box is empty (Shore Protection Manual, 1984)
CERC = {"sand_density": "2650", "water_density": "1025", "porosity": "0.4",
        "k_significant": "0.39", "k_rms": "0.77"}


def _number(name, text, positive=False):
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"{name} must be a number") from None
    if not math.isfinite(value) or (positive and value <= 0):
        raise ValueError(f"{name} must be finite" +
                         (" and positive" if positive else ""))
    return value


def _whole(name, text):
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise ValueError(f"{name} must be a whole number of at least 1")
    return value


class Session:
    """One loaded DEM and its simulation. Listeners read snapshots only."""

    def __init__(self):
        self.lock = threading.RLock()
        self.changed = threading.Condition(self.lock)
        self.version = 0
        self.settings = dict(DEFAULTS)
        self.state = self.header = self.dem = self.terrain = None
        self.quick = False
        self.frame = None
        self.frame_id = 0
        self.running = False
        self.target = None
        self.phase, self.message = "empty", "Load a DEM to start"
        self.error = None
        self.error_id = 0
        self._water_config = self._transport_config = self._last_mode = None
        self._events = queue.Queue(maxsize=3)
        self._stop = threading.Event()
        self._worker = None

    # Settings

    def update(self, values):
        for key, default in DEFAULTS.items():
            if key in values:
                value = values[key]
                self.settings[key] = (bool(value) if isinstance(default, bool)
                                      else str(value).strip())

    def _water(self):
        g = self.settings
        tide, slr = g["tides"], g["slr"]
        low = _number("Minimum tide", g["low_tide"]) if tide else 0.0
        rng = _number("Tidal range", g["tidal_range"]) if tide else 0.0
        if rng < 0:
            raise ValueError("Tidal range cannot be negative")
        amount = _number("Sea-level rise", g["slr_amount"]) if slr else 0.0
        years = _whole("Sea-level rise years", g["slr_years"]) if slr else 1
        return tide, low, rng, slr, amount, years, g["slr_steps"] if slr else False

    def _transport(self):
        g = {**self.settings, **{name: self.settings[name] or value
                                 for name, value in CERC.items()}}
        kind = g["height_type"]
        if kind not in ("komar", "significant", "rms"):
            raise ValueError("Unsupported wave height type")
        if kind == "komar":  # the Komar formula has fixed values
            return (kind,)
        sand = _number("Sand density", g["sand_density"], True)
        water = _number("Water density", g["water_density"], True)
        porosity = _number("Porosity", g["porosity"])
        if sand <= water:
            raise ValueError("Sand density must be greater than water density")
        if not 0 <= porosity < 1:
            raise ValueError("Porosity must be at least 0 and less than 1")
        k = _number("K", g["k_" + kind], True)
        return kind, sand, water, porosity, k

    def _apply(self, s, days):
        g = self.settings
        mode = g["wave_mode"]
        if mode == "manual":
            s.WaveIn = 3
            self._manual_wave(s)
        elif mode == "stochastic":
            s.WaveIn = 0
            s.OffShoreWvHt = _number("Height", g["height"], True)
            s.Period = _number("Period", g["period"], True)
            s.Asym = _number("Asymmetry", g["asymmetry"])
            high = _number("High-angle fraction", g["high_fraction"])
            if not 0 <= s.Asym <= 1 or not 0 <= high <= 1:
                raise ValueError("Asymmetry and high-angle must lie between 0 and 1")
            s.Highness = 1.0 - high
        elif mode == "file":
            s.WaveIn = 2
            s.wave_filename = g["wave_file"]
            if not s.wave_filename or not Path(s.wave_filename).is_file():
                raise ValueError("Select an existing recorded wave file")
        else:
            raise ValueError("Unsupported wave mode")
        s.StopAfter = s.counter + days - 1
        transport = self._transport()
        s.HeightType = transport[0]
        if len(transport) > 1:
            s.SandDensity, s.WaterDensity, s.Porosity, k = transport[1:]
            if s.HeightType == "significant":
                s.KSignificant = k
            else:
                s.KRms = k
        water = tide, low, rng, slr, amount, years, stepped = self._water()
        s.DoTides, s.DoSLR = int(tide), int(slr)
        if tide or slr:
            model.configure_water_levels(s, low_tide=low, high_water_height=rng,
                                         slr=amount, slr_years=years, step_slr=stepped)
        return water

    def _manual_wave(self, s):
        g = self.settings
        s.manual_height = _number("Height", g["height"], True)
        s.manual_period = _number("Period", g["period"], True)
        s.manual_angle = _number("Angle", g["angle"])

    # DEM

    def load(self, values):
        with self.lock:
            self.update(values)
            if self._active():
                raise ValueError("Pause the simulation before loading another DEM")
            path = self.settings["dem_path"]
            if not path:
                raise ValueError("Select an input DEM")
            try:
                dem, header = io.read_dem(path)
            except KeyError as exc:
                raise ValueError(f"The DEM header has no {exc.args[0]} line") from None
            if float(header["cellsize"]) != 100:
                raise ValueError("The verified reference model requires 100 m cells")
            old = self.dem, self.header, self.terrain
            self.dem, self.header = dem, header
            try:
                self._initialize()
            except Exception:
                self.dem, self.header, self.terrain = old
                raise
            self.target = None
            self._show("ready", f"DEM loaded, {len(dem)} × {len(dem[0])} cells" +
                       ("" if self.quick else ". NumPy is not installed, so runs are slower"))

    def _initialize(self, days=None):
        s = model.create_state(len(self.dem), len(self.dem[0]),
                               reference_version=self.settings["profile"])
        self.quick = prepare(s)
        water = self._apply(s, days) if days is not None else None
        model.load_dem(s, self.dem)
        initial = viz.elevation_matrix(s)
        coast = viz.shoreline_curves(initial, viz.LAND_MIN)
        first, last = map(int, viz.shoreline_window(s.xmax, s.ymax, coast))
        # Limits come from the initial DEM, so colors stay comparable in time.
        self.terrain = {
            "nx": s.xmax, "ny": s.ymax, "cell": s.CellWidth, "coast": coast,
            "limits": {"focus": viz.range_for_elevations(initial, first, last),
                       "full": viz.range_for_elevations(initial)},
            "corners": {}, "path": self.settings["dem_path"],
        }
        self.state = s
        self._water_config = water
        self._transport_config = self._transport() if days is not None else None
        self._last_mode = self.settings["wave_mode"] if days is not None else None
        frame = self._capture(s)
        if days is None:
            frame["wave"] = None  # the wave settings are read when a run starts
        self._present(frame)

    @staticmethod
    def _capture(state):
        """Copy completed model data; the window never reads worker arrays."""
        elevation = viz.elevation_matrix(state)
        level = float(state.WaterLevel)
        dry = level + max(0.0, float(state.WDThreshold))
        return {
            "elevation": elevation,
            "counter": state.counter,
            "water_level": level,
            "wave": Session._wave(state),
            "shoreline": viz.shoreline_curves(elevation, dry),
            "land": viz.land_outlines([[z < dry for z in column]
                                       for column in elevation]),
        }

    @staticmethod
    def _wave(state):
        """Offshore wave (angle in degrees, period, height) of the latest day.

        Before the first day only a manual wave is known. It is read from a copy,
        so the model state is not touched.
        """
        if state.counter == 0:
            if state.WaveIn != 3:
                return None
            state = copy.copy(state)
            state.WaveAngle = model.find_wave_angle(state)
        return {"angle": math.degrees(state.WaveAngle),
                "period": float(state.Period), "height": float(state.OffShoreWvHt)}

    def _present(self, frame):
        self.frame = frame
        self.frame_id += 1

    def save(self, path):
        with self.lock:
            self.require_saveable()
            io.write_dem(path, self.state, self.header)
            self._show(self.phase, f"Saved DEM after day {self.state.counter}")

    def require_saveable(self):
        if self.state is None:
            raise ValueError("Load a DEM first")
        if self._active():
            raise ValueError("Pause the simulation before saving the DEM")

    # Simulation

    def _active(self):
        return self.running or (self._worker is not None and self._worker.is_alive())

    def run(self, values):
        """Start model calculations in a worker thread."""
        with self.lock:
            if self._active():
                return
            self.update(values)
            if self.state is None:
                self.load({})
            days = _whole("Simulate for", self.settings["days"])
            every = _whole("Update map every", self.settings["map_interval"])
            s = self.state
            if s.reference_version != self.settings["profile"]:
                raise ValueError("Reload DEM after changing the numerical reference")
            if s.counter == 0:
                self._initialize(days)
                s = self.state
            else:
                if self._water() != self._water_config:
                    raise ValueError("Reload DEM before changing tides or sea-level rise")
                if self._transport() != self._transport_config:
                    raise ValueError("Reload DEM before changing the sand transport settings")
                if self.settings["wave_mode"] != self._last_mode:
                    raise ValueError("Reload DEM before changing the wave type")
                if s.DoSLR and self.settings["slr_steps"]:
                    raise ValueError(
                        "Reload DEM with a longer run for stepped sea-level rise")
                if s.WaveIn == 3:
                    self._manual_wave(s)
                s.StopAfter = s.counter + days - 1
            start = s.counter
            self.target = start + days
            cells = max(1, s.xmax * s.ymax)
            self._events = queue.Queue(maxsize=max(4, min(192, 48_000_000 // (cells * 32))))
            self._stop = threading.Event()
            self.running = True
            self._show("running", f"Running to day {self.target}")
            self._worker = threading.Thread(
                target=self._simulate, args=(s, self.target, every, start),
                name="BCEM-model", daemon=True)
            self._worker.start()
            threading.Thread(target=self._play, name="BCEM-map", daemon=True).start()

    def _publish(self, event):
        """Nonblocking preview queue; the model never waits for the map."""
        while True:
            try:
                self._events.put_nowait(event)
                return
            except queue.Full:
                try:
                    self._events.get_nowait()
                except queue.Empty:
                    pass

    def _simulate(self, state, target, every, start):
        """Only this worker changes the model while a simulation runs."""
        try:
            draw = (model.rand_zero_to_one_executable
                    if state.reference_version == "executable"
                    else model.rand_zero_to_one)
            reason = "complete"
            while state.counter < target:
                if self._stop.is_set():
                    reason = "paused"
                    break
                before = state.counter
                proceed = model.advance_wave_cycle(state, draw=draw)
                if state.counter == before or (not proceed and state.counter < target):
                    reason = "stopped"
                    break
                if state.counter < target and (state.counter - start) % every == 0:
                    self._publish(("frame", self._capture(state)))
            self._publish((reason, self._capture(state)))
        except Exception as exc:
            self._publish(("error", str(exc) or type(exc).__name__))

    def _play(self):
        """Show one actual model snapshot per tick, in time order."""
        while True:
            threading.Event().wait(FRAME_SECONDS)
            with self.lock:
                try:
                    kind, data = self._events.get_nowait()
                except queue.Empty:
                    continue
                if kind == "frame":
                    self._present(data)
                    if self._stop.is_set():
                        self._show("pausing", "Finishing the current day")
                    else:
                        self._show("running", f"Displaying day {data['counter']} "
                                              f"of {self.target}")
                    continue
                self.running = False
                if kind == "error":
                    self.report("Simulation stopped", data)
                    self._show("stopped", "Simulation stopped with an error")
                    return
                self._present(data)
                self._show(kind, {"complete": "Completed", "paused": "Paused",
                                  "stopped": "Stopped early"}[kind] +
                           f" at day {data['counter']}")
                return

    def pause(self):
        """Request a safe stop after the current complete model step."""
        with self.lock:
            if not self.running:
                return
            self._stop.set()
            self._show("pausing", "Pausing after the current model step")
            last = None
            while True:
                try:
                    pending = self._events.get_nowait()
                except queue.Empty:
                    break
                if pending[0] != "frame":
                    last = pending
            if last is not None:
                self._events.put_nowait(last)

    def close(self):
        self._stop.set()

    # Snapshots for the window

    def _show(self, phase, message):
        with self.changed:
            self.phase, self.message = phase, message
            self.version += 1
            self.changed.notify_all()

    def report(self, title, text):
        self.error_id += 1
        self.error = {"id": self.error_id, "title": title, "text": text}

    def _corners(self, bottom, top):
        """Geographic corner labels, available only for a DEM with a .prj file."""
        known = self.terrain["corners"]
        if (bottom, top) not in known:
            known[bottom, top] = {
                name: viz.corner_text(*place) for name, place in
                viz.geographic_corners(self.terrain["path"], self.header,
                                       bottom=bottom, top=top).items()}
        return known[bottom, top]

    def snapshot(self, seen_frame=None):
        """JSON-ready status, with map data only when the frame is new."""
        with self.lock:
            day = self.frame["counter"] if self.frame else 0
            data = {"phase": self.phase, "message": self.message, "day": day,
                    "target": self.target, "running": self.running,
                    "error": self.error, "frame_id": self.frame_id}
            if self.frame is None or seen_frame == self.frame_id:
                return data
            t, f = self.terrain, self.frame
            focus = tuple(map(int, viz.shoreline_window(
                t["nx"], t["ny"], t["coast"], f["shoreline"])))
            values = array.array("d", (z for column in f["elevation"] for z in column))
            if sys.byteorder == "big":
                values.byteswap()
            data["map"] = {
                "nx": t["nx"], "ny": t["ny"], "cell": t["cell"],
                "initial": t["coast"], "current": f["shoreline"],
                "land": f["land"],
                "wave": f["wave"],
                "level": f["water_level"], "limits": t["limits"],
                "rows": {"focus": focus, "full": (0, t["ny"])},
                "corners": {"focus": self._corners(*focus),
                            "full": self._corners(0, t["ny"])},
                "z": base64.b64encode(values.tobytes()).decode("ascii"),
            }
            return data
