"use strict";
const $ = id => document.getElementById(id);
const key = new URLSearchParams(location.search).get("key") || "";
const FONT = '"Segoe UI", system-ui, sans-serif';
const PHASES = {
  empty: "Ready", ready: "Ready", running: "Running", pausing: "Pausing",
  paused: "Paused", complete: "Complete", stopped: "Stopped",
};
const FRAME = 9;   // map frame width, px
let config, status, map, plot, waiting = false, lastError = 0;

/* Settings */

const fields = () => Object.keys(config.settings).filter(name => name !== "wave_mode");
const waveMode = () => document.querySelector("[name=wave_mode]:checked").value;

function readSettings() {
  const values = { wave_mode: waveMode() };
  for (const name of fields()) {
    values[name] = $(name).type === "checkbox" ? $(name).checked : $(name).value;
  }
  return values;
}

function showSettings() {
  const mode = waveMode();
  $("wave-values").hidden = mode === "file";
  $("wave-record").hidden = mode !== "file";
  $("wave-values").classList.toggle("three", mode === "manual");
  document.querySelectorAll("[data-mode]").forEach(e => { e.hidden = e.dataset.mode !== mode; });
  document.querySelectorAll("[data-if]").forEach(e => { e.hidden = !$(e.dataset.if).checked; });
}

/* Sand transport window */

const TRANSPORT = ["height_type", "sand_density", "water_density", "porosity", "k_significant", "k_rms"];
const NOTES = {
  komar: "Enter Hrms as the wave height. Komar (1998), Eq. 9.6b, with its fixed values.",
  significant: "Enter Hs as the wave height. Shore Protection Manual (1984), Eq. 4-44. Empty boxes use the values shown in grey.",
  rms: "Enter Hrms as the wave height. Shore Protection Manual (1984), Eq. 4-40. Empty boxes use the values shown in grey.",
};
let kept;

function showTransport() {
  const type = $("height_type").value;
  $("transport-note").textContent = NOTES[type];
  for (const name of TRANSPORT.slice(1)) $(name).disabled = type === "komar";
  document.querySelectorAll("[data-height]").forEach(e => { e.hidden = e.dataset.height !== type; });
}

function openTransport() {
  kept = TRANSPORT.map(name => $(name).value);
  showTransport();
  $("transport").returnValue = "";
  $("transport").showModal();
}

function closeTransport() {
  if ($("transport").returnValue !== "ok") TRANSPORT.forEach((name, i) => { $(name).value = kept[i]; });
}

/* Commands */

function problem(title, text) {
  $("problem").querySelector("h2").textContent = title;
  $("problem").querySelector("p").textContent = text;
  if (!$("problem").open) $("problem").showModal();
}

const TITLES = {
  load: "DEM load failed", run: "Check the settings", save: "Save failed",
  browse: "Browse failed", "browse-wave": "Browse failed", pause: "Pause failed",
};

async function command(name) {
  waiting = name !== "pause";
  showButtons();
  try {
    const reply = await fetch("/" + name, {
      method: "POST", headers: { "X-BCEM-Key": key }, body: JSON.stringify(readSettings()),
    });
    const data = await reply.json();
    if (!reply.ok) problem(TITLES[name], data.error || "Unexpected error");
    else if (data.path) {
      const field = $(name === "browse" ? "dem_path" : "wave_file");
      field.value = field.title = data.path;
      field.scrollLeft = field.scrollWidth;   // show the file name, not the folders
    }
  } catch {
    problem("BCEM is not running", "Close this window and open BCEM again.");
  } finally {
    waiting = false;
    showButtons();
  }
}

function showButtons() {
  const running = Boolean(status && status.running);
  document.querySelectorAll("[data-command]").forEach(button => {
    const name = button.dataset.command;
    button.disabled = name === "pause" ? !running || status.phase === "pausing"
      : running || waiting || (name === "save" && !map);
  });
}

/* Status */

function showStatus() {
  const { phase, day, target } = status;
  $("phase").textContent = PHASES[phase];
  $("phase").dataset.phase = phase;
  $("day").textContent = map ? `Day ${day.toLocaleString("en")}` : "";
  if (map && target) {
    const small = document.createElement("small");
    small.textContent = ` of ${target.toLocaleString("en")}`;
    $("day").append(small);
  }
  const percent = target ? Math.min(100, 100 * day / target) : 0;
  $("progress").value = percent;
  $("progress-text").textContent = target
    ? `Day ${day.toLocaleString("en")} of ${target.toLocaleString("en")}` : "Not started";
  $("percent").textContent = target ? `${Math.floor(percent)}%` : "";
  $("message").textContent = status.message;
  $("level").textContent = map ? `Water level ${map.level.toFixed(3)} m` : "";
  showButtons();
  if (status.error && status.error.id > lastError) {
    lastError = status.error.id;
    problem(status.error.title, status.error.text);
  }
}

function receive(data) {
  status = data;
  if (data.map) {
    map = data.map;
    const bytes = Uint8Array.from(atob(map.z), c => c.charCodeAt(0));
    map.z = new Float64Array(bytes.buffer);
    draw();
  }
  showStatus();
}

/* Map */

function blend(stops, fraction) {
  const f = Math.max(0, Math.min(1, fraction));
  for (let i = 1; i < stops.length; i++) {
    const [x0, a] = stops[i - 1], [x1, b] = stops[i];
    if (f <= x1) return a.map((v, k) => Math.round(v + (f - x0) / (x1 - x0) * (b[k] - v)));
  }
  return stops[stops.length - 1][1];
}

/* Blue for cells under water, tan to brown for dry land, split where the model
   splits them: at the current water level plus the wet/dry limit. */
const wet = z => z < map.level + config.land_min;

function color(z, [low, high], sea = wet(z)) {
  const end = sea ? low : high;
  return blend(sea ? config.sea : config.land, end === map.level ? 0 : (z - map.level) / (end - map.level));
}

function canvas(id) {
  const element = $(id), box = element.getBoundingClientRect(), ratio = devicePixelRatio || 1;
  element.width = Math.round(box.width * ratio);
  element.height = Math.round(box.height * ratio);
  const c = element.getContext("2d");
  c.scale(ratio, ratio);
  return [c, box.width, box.height];
}

function step(span, count) {
  const unit = 10 ** Math.floor(Math.log10(span / count));
  return [1, 2, 5, 10].map(m => m * unit).find(v => v >= span / count * 0.999);
}

function terrain(view) {
  const image = document.createElement("canvas");
  const [bottom, top] = view.rows, rows = top - bottom;
  image.width = map.nx;
  image.height = rows;
  const c = image.getContext("2d"), pixels = c.createImageData(map.nx, rows);
  view.min = Infinity;
  view.max = -Infinity;
  for (let x = 0; x < map.nx; x++) {
    for (let y = bottom; y < top; y++) {
      const z = map.z[x * map.ny + y];
      view.min = Math.min(view.min, z);
      view.max = Math.max(view.max, z);
      pixels.data.set([...color(z, view.limits), 255], 4 * ((top - 1 - y) * map.nx + x));
    }
  }
  c.putImageData(pixels, 0, 0);
  return image;
}

function shoreline(c, segments, ink, p) {
  c.beginPath();
  for (const [a, b] of segments) {
    c.moveTo(p.x0 + (a[0] + 0.5) * p.w / map.nx, p.y0 + (p.top - a[1] - 0.5) * p.h / p.rows);
    c.lineTo(p.x0 + (b[0] + 0.5) * p.w / map.nx, p.y0 + (p.top - b[1] - 0.5) * p.h / p.rows);
  }
  c.lineCap = "round";
  for (const [style, width] of [["#fffd", 5.6], [ink, 3]]) {
    c.strokeStyle = style;
    c.lineWidth = width;
    c.stroke();
  }
}

function axes(c, p) {
  const km = map.cell / 1000, right = map.nx * km, low = p.bottom * km, high = p.top * km;
  const decimals = s => Math.max(0, -Math.floor(Math.log10(s) + 1e-9));
  c.fillStyle = "#1b2b36";
  c.font = `13px ${FONT}`;
  c.textAlign = "center";
  c.textBaseline = "top";
  const dx = step(right, Math.min(10, p.w / 110)), dy = step(high - low, Math.min(10, p.h / 55));
  for (let i = 0; i * dx <= right + 1e-9; i++) {
    const x = p.x0 + i * dx / right * p.w;
    c.fillRect(x - 0.5, p.y0 + p.h + FRAME, 1, 5);
    c.fillText((i * dx).toFixed(decimals(dx)), x, p.y0 + p.h + FRAME + 7);
  }
  c.textAlign = "right";
  c.textBaseline = "middle";
  let widest = 0;
  for (let i = Math.ceil(low / dy - 1e-9); i * dy <= high + 1e-9; i++) {
    const y = p.y0 + (high - i * dy) / (high - low) * p.h, text = (i * dy).toFixed(decimals(dy));
    c.fillRect(p.x0 - FRAME - 5, y - 0.5, 5, 1);
    c.fillText(text, p.x0 - FRAME - 8, y);
    widest = Math.max(widest, c.measureText(text).width);
  }
  c.font = `600 13px ${FONT}`;
  c.textAlign = "center";
  c.fillText("Alongshore distance (km)", p.x0 + p.w / 2, p.y0 + p.h + FRAME + 34);
  c.save();
  c.translate(13, p.y0 + p.h / 2);
  c.rotate(-Math.PI / 2);
  c.fillText("Cross-shore distance (km)", 0, 0);
  c.restore();
}

function corners(c, p, labels) {
  c.font = `600 11px ${FONT}`;
  c.textAlign = "left";
  c.textBaseline = "middle";
  for (const [name, place] of Object.entries(labels)) {
    const text = `${name} ${place}`, width = c.measureText(text).width + 10;
    const x = name[1] === "W" ? p.x0 + 6 : p.x0 + p.w - width - 6;
    const y = name[0] === "N" ? p.y0 + 6 : p.y0 + p.h - 24;
    c.fillStyle = "#fffe";
    c.fillRect(x, y, width, 18);
    c.fillStyle = "#1b2b36";
    c.fillText(text, x + 5, y + 9.5);
  }
}

function draw() {
  if (!map) return;
  $("empty").hidden = true;
  const name = $("focus").checked ? "focus" : "full";
  const [low, high] = map.limits[name];
  const view = { rows: map.rows[name], limits: [Math.min(low, map.level), Math.max(high, map.level)] };
  const image = terrain(view);
  $("scale").hidden = !$("show-scale").checked;
  if ($("show-scale").checked) scale(view);

  const [c, width, height] = canvas("map");
  const [bottom, top] = view.rows;
  const p = plot = { x0: 67, y0: 11, w: width - 98, h: height - 66, bottom, top, rows: top - bottom };
  if (p.w < 100 || p.h < 80) { plot = null; return; }
  c.fillStyle = "#0f2a3d";
  c.fillRect(p.x0 - FRAME, p.y0 - FRAME, p.w + 2 * FRAME, p.h + 2 * FRAME);
  c.save();
  c.beginPath();
  c.rect(p.x0, p.y0, p.w, p.h);
  c.clip();
  c.imageSmoothingEnabled = false;
  c.drawImage(image, p.x0, p.y0, p.w, p.h);
  if ($("show-initial").checked) shoreline(c, map.initial, "#ed122e", p);
  if ($("show-current").checked) shoreline(c, map.current, "#6326bc", p);
  corners(c, p, map.corners[name]);
  c.restore();
  axes(c, p);
}

function scale({ limits, min, max }) {
  const [c, width] = canvas("scale");
  const [low, high] = limits, left = 22, right = width - 22, y = 20, h = 14;
  const parts = [];
  if (wet(min)) parts.push(["Seabed (m)", low, map.level]);
  if (!wet(max)) parts.push(["Land (m)", map.level, high]);
  const size = (right - left) / parts.length;
  const number = v => {
    const mark = v === low && min < v ? "≤ " : v === high && max > v ? "≥ " : "";
    const text = Math.abs(v).toLocaleString("en", { maximumFractionDigits: 1 });
    return mark + (v < 0 && text !== "0" ? "−" : "") + text;
  };
  c.font = `12px ${FONT}`;
  c.textAlign = "center";
  c.textBaseline = "middle";
  parts.forEach(([title, from, to], i) => {
    const x = left + i * size, sea = title[0] === "S";
    for (let k = 0; k < size; k++) {
      const z = from + (to - from) * k / size;
      c.fillStyle = `rgb(${color(z, limits, sea)})`;
      c.fillRect(x + k, y, Math.min(1.5, size - k), h);
    }
    c.fillStyle = "#51626e";
    c.fillText(title, x + size / 2, 10);
    c.fillStyle = "#1b2b36";
    const ticks = i ? [0.5, 1] : [0, 0.5, 1];
    for (const f of ticks) {
      c.fillRect(x + f * size - 0.5, y + h, 1, 4);
      c.fillText(number(from + (to - from) * f), x + f * size, y + h + 12);
    }
  });
}

function hover(event) {
  $("cursor").textContent = "";
  if (!plot) return;
  const x = Math.floor((event.offsetX - plot.x0) / plot.w * map.nx);
  const y = Math.ceil(plot.top - (event.offsetY - plot.y0) / plot.h * plot.rows) - 1;
  if (x < 0 || x >= map.nx || y < plot.bottom || y >= plot.top) return;
  const km = i => ((i + 0.5) * map.cell / 1000).toFixed(2);
  $("cursor").textContent = `Cursor  x ${km(x)} km   y ${km(y)} km   z ${map.z[x * map.ny + y].toFixed(2)} m`;
}

/* Start */

async function start() {
  config = await (await fetch(`/config?key=${encodeURIComponent(key)}`)).json();
  for (const name of fields()) {
    if ($(name).type === "checkbox") $(name).checked = config.settings[name];
    else $(name).value = config.settings[name];
  }
  document.querySelector(`[name=wave_mode][value=${config.settings.wave_mode}]`).checked = true;
  showSettings();
  $("settings").addEventListener("change", showSettings);
  $("settings").addEventListener("submit", event => event.preventDefault());
  document.querySelectorAll("[data-command]").forEach(button =>
    button.addEventListener("click", () => command(button.dataset.command)));
  $("open-transport").addEventListener("click", openTransport);
  $("height_type").addEventListener("change", showTransport);
  $("cancel-transport").addEventListener("click", () => $("transport").close());
  $("transport").addEventListener("close", closeTransport);
  $("layers").addEventListener("change", draw);
  $("map").addEventListener("mousemove", hover);
  $("map").addEventListener("mouseleave", () => { $("cursor").textContent = ""; });
  new ResizeObserver(draw).observe($("map-area"));
  addEventListener("resize", draw);
  const events = new EventSource(`/events?key=${encodeURIComponent(key)}`);
  events.onmessage = event => receive(JSON.parse(event.data));
  events.onerror = () => { $("message").textContent = "BCEM is not running"; };
}
start();
