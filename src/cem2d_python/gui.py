"""BCEM desktop window: a local page shown in its own app window."""
import json
import os
import queue
import secrets
import shutil
import subprocess
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from . import visualization as viz
from .session import Session

UI = Path(__file__).resolve().parent / "ui"
PAGES = {"/": ("index.html", "text/html; charset=utf-8"),
         "/app.css": ("app.css", "text/css; charset=utf-8"),
         "/app.js": ("app.js", "text/javascript; charset=utf-8")}
EXAMPLES = Path(__file__).resolve().parents[2] / "data" / "cem2d-quickstart"
CLOSE_SECONDS = 3.0


def file_dialog(kind, day=0, current=""):
    """Native file window. Must run on the main thread."""
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    root.update()
    folder = Path(current).parent if current else EXAMPLES
    options = {"parent": root}
    if folder.is_dir():
        options["initialdir"] = str(folder)
    try:
        if kind == "save":
            path = filedialog.asksaveasfilename(
                title="Save DEM", initialfile=f"BCEM_day_{day:04d}.asc",
                defaultextension=".asc", filetypes=[("ASCII DEM", "*.asc")], **options)
        elif kind == "wave":
            path = filedialog.askopenfilename(
                title="Wave file", filetypes=[
                    ("Wave records", "*.dat *.txt *.csv"), ("All files", "*")], **options)
        else:
            path = filedialog.askopenfilename(
                title="Elevation grid", filetypes=[
                    ("ASCII DEM", "*.asc *.txt *.dat *.gz"), ("All files", "*")], **options)
    finally:
        root.destroy()
    return str(path or "")


class App:
    """Serves the page on this computer only and answers its buttons."""

    def __init__(self, dialog=file_dialog):
        self.session = Session()
        self.dialog = dialog
        self.key = secrets.token_urlsafe(24)
        self.closed = threading.Event()
        self._jobs = queue.Queue()
        self._dialog_lock = threading.Lock()
        self._viewers = 0
        self._last_seen = None
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.server.daemon_threads = True
        self.host = f"127.0.0.1:{self.server.server_address[1]}"
        self.url = f"http://{self.host}/?key={self.key}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def ask(self, *args):
        """Open a file window from the main thread and wait for the answer."""
        if not self._dialog_lock.acquire(blocking=False):
            return ""
        try:
            answer = queue.Queue()
            self._jobs.put((args, answer))
            result = answer.get()
        finally:
            self._dialog_lock.release()
        if isinstance(result, Exception):
            raise ValueError("The file window could not be opened. "
                             "Install Python with Tkinter.")
        return result

    def command(self, name, values):
        session = self.session
        if name == "browse":
            return {"path": self.ask("dem", 0, values.get("dem_path", ""))}
        if name == "browse-wave":
            return {"path": self.ask("wave", 0, values.get("wave_file", ""))}
        if name == "load":
            session.load(values)
        elif name == "run":
            session.run(values)
        elif name == "pause":
            session.pause()
        elif name == "save":
            session.require_saveable()
            path = self.ask("save", session.state.counter)
            if path:
                session.save(path)
        else:
            raise KeyError(name)
        return {}

    def watching(self, change):
        with self.session.lock:
            self._viewers += change
            self._last_seen = time.monotonic()

    def _left(self):
        """True once the window has been closed, but not during a page reload."""
        with self.session.lock:
            return (self._last_seen is not None and self._viewers == 0
                    and time.monotonic() - self._last_seen > CLOSE_SECONDS)

    def serve(self):
        """Main thread: run file windows until the BCEM window is closed."""
        try:
            while not self._left():
                try:
                    args, answer = self._jobs.get(timeout=0.25)
                except queue.Empty:
                    continue
                try:
                    answer.put(self.dialog(*args))
                except Exception as exc:
                    answer.put(exc)
        except KeyboardInterrupt:
            pass
        finally:
            self.close()

    def close(self):
        self.closed.set()
        self.session.close()
        self.server.shutdown()
        self.server.server_close()

    def _handler(self):
        app = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, status, body, kind="application/json"):
                self.send_response(status)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def _json(self, status, data):
                self._send(status, json.dumps(data).encode("utf-8"))

            def _allowed(self, key):
                return (self.headers.get("Host") == app.host
                        and secrets.compare_digest(key.encode(), app.key.encode()))

            def do_GET(self):
                parts = urlsplit(self.path)
                if self.headers.get("Host") != app.host:
                    return self._json(403, {})
                if parts.path in PAGES:
                    name, kind = PAGES[parts.path]
                    return self._send(200, (UI / name).read_bytes(), kind)
                key = parse_qs(parts.query).get("key", [""])[0]
                if not self._allowed(key):
                    return self._json(403, {})
                if parts.path == "/config":
                    return self._json(200, {
                        "settings": app.session.settings, "sea": viz.SEA_STOPS,
                        "land": viz.LAND_STOPS, "land_min": viz.LAND_MIN})
                if parts.path == "/events":
                    return self._events()
                self._json(404, {})

            def _events(self):
                session = app.session
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                app.watching(1)
                version = frame = None
                try:
                    self.wfile.write(b"retry: 500\n\n")
                    while not app.closed.is_set():
                        with session.changed:
                            if version == session.version:
                                session.changed.wait(1.0)
                            fresh = version != session.version
                            if fresh:
                                version = session.version
                                data = session.snapshot(frame)
                                frame = data["frame_id"]
                        if fresh:
                            text = "data: " + json.dumps(data) + "\n\n"
                        else:
                            text = ": open\n\n"
                        self.wfile.write(text.encode("utf-8"))
                        self.wfile.flush()
                except OSError:
                    pass
                finally:
                    app.watching(-1)

            def do_POST(self):
                if not self._allowed(self.headers.get("X-BCEM-Key", "")):
                    return self._json(403, {})
                try:
                    size = int(self.headers.get("Content-Length", 0))
                    values = json.loads(self.rfile.read(size) or b"{}")
                    self._json(200, app.command(self.path.strip("/"), values))
                except KeyError:
                    self._json(404, {"error": "Unknown command"})
                except (ValueError, OSError, IndexError) as exc:
                    self._json(400, {"error": str(exc)})

        return Handler


def _browser():
    """Microsoft Edge is part of Windows; Chrome and Chromium also work."""
    if os.name == "nt":
        roots = [os.environ.get(name) for name in
                 ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
        for tail in ("Microsoft/Edge/Application/msedge.exe",
                     "Google/Chrome/Application/chrome.exe"):
            for root in filter(None, roots):
                if (Path(root) / tail).is_file():
                    return str(Path(root) / tail)
        return None
    return next(filter(None, map(shutil.which, (
        "microsoft-edge", "google-chrome", "chromium", "chromium-browser"))), None)


def open_window(url):
    """Show the page without browser tabs or address bar."""
    program = _browser()
    if program is not None:
        base = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
        try:
            subprocess.Popen(
                [program, f"--app={url}", f"--user-data-dir={Path(base) / 'BCEM' / 'window'}",
                 "--no-first-run", "--no-default-browser-check", "--disable-sync",
                 "--start-maximized"],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL)
            return
        except OSError:
            pass
    if not webbrowser.open(url):
        print(f"Open this address in a browser: {url}")


def main():
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # sharp file windows
        except (AttributeError, OSError):
            pass
    app = App()
    open_window(app.url)
    print("BCEM is running. Close the BCEM window to stop it.")
    app.serve()


if __name__ == "__main__":
    main()
