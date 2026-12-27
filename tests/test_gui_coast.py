"""BCEM window tests: real simulations through the same requests the page sends."""
import base64
import json
import math
from pathlib import Path
import struct
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request

from test_core import ROOT
from test_supporting import sample_dem
from bcem import gui, io, model, session, visualization

EXAMPLE = ROOT / "data" / "example" / "DEM_Example.txt.gz"


def wait_for(condition, seconds=15):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        if condition():
            return True
        time.sleep(0.005)
    return False


class SessionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.dem = self.folder / "test.asc"
        sample_dem(self.dem)
        self.session = session.Session()
        self.addCleanup(self.session.close)

    def finish(self):
        self.assertTrue(wait_for(lambda: not self.session.running), "Run stalled")
        self.session._worker.join(5)

    def test_defaults_match_the_reference_setup(self):
        g = session.DEFAULTS
        self.assertEqual((g["profile"], g["days"], g["map_interval"]),
                         ("executable", "100", "5"))
        self.assertEqual((g["wave_mode"], g["height"], g["period"], g["angle"]),
                         ("manual", "0.9", "7.3", "45"))
        self.assertFalse(g["tides"] or g["slr"] or g["slr_steps"])

    def test_run_continue_and_save_with_sea_level_rise(self):
        s = self.session
        s.load({"dem_path": str(self.dem)})
        self.assertEqual((s.phase, s.state.counter), ("ready", 0))
        self.assertEqual(s.state.reference_version, "executable")
        s.run({"days": "3", "map_interval": "1", "slr": True})
        self.finish()
        self.assertEqual((s.state.counter, s.frame["counter"]), (3, 3))
        self.assertEqual((s.phase, s.message), ("complete", "Completed at day 3"))
        self.assertEqual(s.state.DoSLR, 1)
        # A second run continues from the current simulated day.
        s.run({"days": "2"})
        self.finish()
        self.assertEqual((s.state.counter, s.target), (5, 5))
        saved = self.folder / "result.asc"
        s.save(saved)
        dem, _ = io.read_dem(saved)
        self.assertEqual((len(dem), len(dem[0])), (12, 12))
        # Settings fixed at day 0 need a reload.
        for change in ({"slr": False}, {"slr": True, "wave_mode": "stochastic"},
                       {"wave_mode": "manual", "profile": "archive"}):
            with self.assertRaisesRegex(ValueError, "Reload DEM"):
                s.run(change)
        self.assertEqual(s.state.counter, 5)

    def test_window_run_equals_direct_model_run(self):
        # The window starts on the CERC formula; the Komar formula is a choice.
        dem, _ = io.read_dem(EXAMPLE)
        s = self.session
        for chosen, height_type in (({}, "significant"),
                                    ({"height_type": "komar"}, "komar")):
            with self.subTest(height_type=height_type):
                s.load({"dem_path": str(EXAMPLE), **chosen})
                s.run({"days": "20"})
                self.finish()
                direct = model.create_state(len(dem), len(dem[0]), reference_version="executable")
                direct.WaveIn, direct.StopAfter = 3, 19
                direct.manual_height, direct.manual_period, direct.manual_angle = 0.9, 7.3, 45.0
                direct.HeightType = height_type
                model.load_dem(direct, dem)
                while direct.counter < 20:
                    model.advance_wave_cycle(direct, draw=model.rand_zero_to_one_executable)
                self.assertEqual(s.frame["elevation"], visualization.elevation_matrix(direct))

    def test_empty_transport_boxes_use_the_cerc_values(self):
        s = self.session
        self.assertEqual(s._transport(), ("significant", 2650.0, 1025.0, 0.4, 0.39))
        s.update({"height_type": "rms"})
        self.assertEqual(s._transport(), ("rms", 2650.0, 1025.0, 0.4, 0.77))
        s.update({"sand_density": "2600", "k_rms": "0.5"})
        self.assertEqual(s._transport(), ("rms", 2600.0, 1025.0, 0.4, 0.5))
        s.update({"sand_density": " ", "k_rms": ""})
        self.assertEqual(s._transport(), ("rms", 2650.0, 1025.0, 0.4, 0.77))
        s.update({"porosity": "0"})
        self.assertEqual(s._transport()[3], 0.0)

    def test_transport_settings_reach_the_model(self):
        s = self.session
        s.load({"dem_path": str(self.dem)})
        chosen = {"height_type": "rms", "sand_density": "2600",
                  "water_density": "1010", "porosity": "0.35", "k_rms": "0.5"}
        s.run({"days": "2", **chosen})
        self.finish()
        self.assertEqual((s.state.HeightType, s.state.SandDensity,
                          s.state.WaterDensity, s.state.Porosity, s.state.KRms),
                         ("rms", 2600.0, 1010.0, 0.35, 0.5))
        direct = model.create_state(12, 12, reference_version="executable")
        direct.WaveIn, direct.StopAfter = 3, 1
        direct.manual_height, direct.manual_period, direct.manual_angle = 0.9, 7.3, 45.0
        direct.HeightType, direct.SandDensity = "rms", 2600.0
        direct.WaterDensity, direct.Porosity, direct.KRms = 1010.0, 0.35, 0.5
        model.load_dem(direct, s.dem)
        while direct.counter < 2:
            model.advance_wave_cycle(direct, draw=model.rand_zero_to_one_executable)
        self.assertEqual(s.frame["elevation"], visualization.elevation_matrix(direct))
        with self.assertRaisesRegex(ValueError, "Reload DEM"):
            s.run({"k_rms": "0.6"})
        s.run({"k_rms": "0.5"})
        self.finish()
        self.assertEqual(s.state.counter, 4)

    def test_every_requested_map_day_is_shown_in_order(self):
        s = self.session
        s.load({"dem_path": str(self.dem)})
        shown = []
        present = s._present
        s._present = lambda frame: (shown.append((frame["counter"], time.monotonic())),
                                    present(frame))
        s.run({"days": "12", "map_interval": "3"})
        self.finish()
        self.assertEqual([day for day, _ in shown], [0, 3, 6, 9, 12])
        self.assertGreater(shown[-1][1] - shown[0][1], 0.35, "Frames were not animated")

    def test_map_waves_are_the_model_waves(self):
        s = self.session
        for profile in ("archive", "executable"):
            s.load({"dem_path": str(self.dem), "profile": profile})
            self.assertIsNone(s.snapshot()["map"]["wave"])
        s.run({"days": "1", "height": "1.2", "period": "9", "angle": "-30"})
        first = s.frame["wave"]
        self.finish()
        for wave in (first, s.snapshot()["map"]["wave"]):
            self.assertAlmostEqual(wave["angle"], -30)
            self.assertEqual((wave["period"], wave["height"]), (9, 1.2))
        s.load({"wave_mode": "stochastic"})
        s.run({"days": "2"})
        self.finish()
        self.assertEqual(s.frame["wave"]["angle"], math.degrees(s.state.WaveAngle))

    def test_pause_finishes_the_current_day(self):
        s = self.session
        s.load({"dem_path": str(self.dem)})
        advance = model.advance_wave_cycle

        def slow(*args, **kwargs):
            time.sleep(0.12)
            return advance(*args, **kwargs)
        with patch.object(session.model, "advance_wave_cycle", slow):
            s.run({"days": "30", "map_interval": "2"})
            with self.assertRaisesRegex(ValueError, "Pause"):
                s.load({"dem_path": str(self.dem)})
            with self.assertRaisesRegex(ValueError, "Pause"):
                s.save(self.folder / "no.asc")
            self.assertTrue(wait_for(lambda: s.frame["counter"] > 0))
            self.assertEqual(s.frame["counter"] % 2, 0)
            self.assertTrue(s.running)
            s.pause()
            self.finish()
        self.assertEqual(s.phase, "paused")
        self.assertEqual(s.state.counter, s.frame["counter"])
        self.assertTrue(0 < s.state.counter < 30)

    def test_invalid_settings_are_refused(self):
        s = self.session
        with self.assertRaisesRegex(ValueError, "Select an input DEM"):
            s.run({})
        s.load({"dem_path": str(self.dem)})
        for wrong in ({"map_interval": "0"}, {"map_interval": "5", "days": "x"},
                      {"days": "5", "height": "-1"}, {"height": "nan"},
                      {"height": "0.9", "wave_mode": "file"},
                      {"wave_mode": "stochastic", "asymmetry": "2"},
                      {"wave_mode": "manual", "tides": True, "tidal_range": "-1"},
                      {"tides": False, "height_type": "significant", "sand_density": "1000"},
                      {"sand_density": "2650", "porosity": "1"},
                      {"porosity": "0.4", "water_density": "x"},
                      {"water_density": "1025", "k_significant": "0"},
                      {"k_significant": "0.39", "height_type": "mean"}):
            with self.assertRaises(ValueError, msg=wrong):
                s.run(wrong)
            self.assertFalse(s.running)
        self.assertEqual(s.state.counter, 0)

    def test_failed_load_keeps_the_open_dem(self):
        s = self.session
        s.load({"dem_path": str(self.dem)})
        other = self.folder / "cells.asc"
        other.write_text(self.dem.read_text().replace("cellsize 100", "cellsize 50"))
        with self.assertRaisesRegex(ValueError, "100 m"):
            s.load({"dem_path": str(other)})
        self.assertEqual((len(s.dem), s.phase), (12, "ready"))

    def test_color_limits_fit_the_displayed_example_terrain(self):
        s = self.session
        s.load({"dem_path": str(EXAMPLE)})
        limits = s.terrain["limits"]
        # The example has a 2000 m boundary row.
        self.assertTrue(100 < limits["full"][1] <= 140, limits)
        self.assertTrue(10 < limits["focus"][1] <= 25, limits)


class WindowTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dem = Path(folder.name) / "test.asc"
        self.saved = Path(folder.name) / "saved.asc"
        sample_dem(self.dem)
        self.dialogs = []

        def dialog(kind, day=0, current=""):
            self.dialogs.append((kind, day, threading.current_thread().name))
            return str(self.saved if kind == "save" else self.dem)
        self.app = gui.App(dialog)
        self.main = threading.Thread(target=self.app.serve, name="main-loop")
        self.main.start()
        self.addCleanup(self.stop)

    def stop(self):
        with self.app.session.lock:
            self.app._viewers, self.app._last_seen = 0, -100.0
        self.main.join(5)

    def get(self, path, host=None):
        request = urllib.request.Request(f"http://{self.app.host}{path}")
        if host:
            request.add_header("Host", host)
        return urllib.request.urlopen(request, timeout=10)

    def post(self, name, values=None, key=None):
        request = urllib.request.Request(
            f"http://{self.app.host}/{name}", json.dumps(values or {}).encode(),
            {"X-BCEM-Key": self.app.key if key is None else key})
        with urllib.request.urlopen(request, timeout=10) as reply:
            return json.load(reply)

    def test_buttons_and_live_map_stream(self):
        self.assertIn(b"<h1>BCEM</h1>", self.get("/").read())
        for name in ("app.css", "app.js"):
            self.assertEqual(self.get("/" + name).status, 200)
        path = self.post("browse")["path"]
        self.assertEqual(path, str(self.dem))
        events = self.get(f"/events?key={self.app.key}")

        def following():
            while True:
                line = events.readline()
                if line.startswith(b"data: "):
                    return json.loads(line[6:])
        self.assertEqual(following()["phase"], "empty")
        self.post("load", {"dem_path": path})
        first = following()
        self.assertEqual((first["phase"], first["day"]), ("ready", 0))
        area = first["map"]
        values = struct.unpack("<144d", base64.b64decode(area["z"]))
        self.assertEqual([list(values[i:i + 12]) for i in range(0, 144, 12)],
                         self.app.session.frame["elevation"])
        self.post("run", {"days": "4", "map_interval": "2"})
        days = []
        while not days or status["phase"] != "complete":
            status = following()
            if "map" in status:
                days.append(status["day"])
        self.assertEqual(days, [0, 2, 4])
        self.post("save")
        self.assertEqual(len(io.read_dem(self.saved)[0]), 12)
        self.assertEqual(self.dialogs, [("dem", 0, "main-loop"), ("save", 4, "main-loop")])
        events.close()

    def test_errors_reach_the_page(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.post("save")
        self.assertEqual(caught.exception.code, 400)
        self.assertEqual(json.load(caught.exception)["error"], "Load a DEM first")

    def test_only_the_bcem_window_can_use_the_model(self):
        for attempt in (lambda: self.post("load", key="wrong"),
                        lambda: self.get("/config?key=wrong"),
                        lambda: self.get("/", host="example.com")):
            with self.assertRaises(urllib.error.HTTPError) as caught:
                attempt()
            self.assertEqual(caught.exception.code, 403)

    def test_closing_the_window_stops_bcem(self):
        with patch.object(gui, "CLOSE_SECONDS", 0.3):
            events = self.get(f"/events?key={self.app.key}")
            events.readline()
            self.assertTrue(self.main.is_alive())
            events.close()
            self.main.join(8)
        self.assertFalse(self.main.is_alive())


if __name__ == "__main__":
    unittest.main()
