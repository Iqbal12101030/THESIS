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
  if (status.running && !moving) {
    clock = performance.now();
    moving = requestAnimationFrame(moveWaves);
  }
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

/* Smooth outline of the land. Each curve bends around the middles of the model
   cell sides between land and water. */
function outline(curves, x, y) {
  const path = new Path2D();
  for (const points of curves) {
    const middle = i => {
      const a = points[i], b = points[(i + 1) % points.length];
      return [x((a[0] + b[0]) / 2), y((a[1] + b[1]) / 2)];
    };
    path.moveTo(...middle(points.length - 1));
    points.forEach((point, i) => path.quadraticCurveTo(x(point[0]), y(point[1]), ...middle(i)));
    path.closePath();
  }
  return path;
}

/* Heights of one side of the shoreline, water or land. A cell of the other side
   takes the height nearest the water level among its neighbors on this side. */
function heights(sea, bottom, top) {
  const { nx, ny, z } = map, side = new Float64Array(nx * (top - bottom));
  for (let x = 0; x < nx; x++) {
    for (let y = bottom; y < top; y++) {
      let value = z[x * ny + y];
      if (wet(value) !== sea) {
        let best = Infinity;
        for (let i = Math.max(0, x - 1); i <= Math.min(nx - 1, x + 1); i++) {
          for (let j = Math.max(0, y - 1); j <= Math.min(ny - 1, y + 1); j++) {
            const near = z[i * ny + j];
            if (wet(near) === sea && Math.abs(near - map.level) < best) {
              best = Math.abs(near - map.level);
              value = near;
            }
          }
        }
      }
      side[(y - bottom) * nx + x] = value;
    }
  }
  return side;
}

/* Colors interpolated between the cell centers, for display only. */
function terrain(view, sea) {
  const [bottom, top] = view.rows, rows = top - bottom, nx = map.nx;
  const side = heights(sea, bottom, top);
  const detail = Math.max(1, Math.min(8, Math.floor(1600 / Math.max(nx, rows))));
  const end = sea ? view.limits[0] : view.limits[1], span = end - map.level;
  const shades = Array.from({ length: 256 }, (_, i) => blend(sea ? config.sea : config.land, i / 255));
  const image = document.createElement("canvas");
  image.width = nx * detail;
  image.height = rows * detail;
  const c = image.getContext("2d"), pixels = c.createImageData(image.width, image.height);
  const between = (i, count) => {
    const at = Math.max(0, Math.min(count - 1, (i + 0.5) / detail - 0.5)), low = Math.floor(at);
    return [low, Math.min(count - 1, low + 1), at - low];
  };
  const across = Array.from({ length: image.width }, (_, i) => between(i, nx));
  for (let j = 0, at = 0; j < image.height; j++) {
    const [y0, y1, v] = between(image.height - 1 - j, rows);
    for (const [x0, x1, u] of across) {
      const z = (1 - v) * ((1 - u) * side[y0 * nx + x0] + u * side[y0 * nx + x1])
        + v * ((1 - u) * side[y1 * nx + x0] + u * side[y1 * nx + x1]);
      const fraction = span ? Math.max(0, Math.min(1, (z - map.level) / span)) : 0;
      const [red, green, blue] = shades[Math.round(255 * fraction)];
      pixels.data[at++] = red;
      pixels.data[at++] = green;
      pixels.data[at++] = blue;
      pixels.data[at++] = 255;
    }
  }
  c.putImageData(pixels, 0, 0);
  return image;
}

function shoreline(c, path, ink) {
  c.lineJoin = "round";
  for (const [style, width] of [["#fffd", 5.6], [ink, 3]]) {
    c.strokeStyle = style;
    c.lineWidth = width;
    c.stroke(path);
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
  [view.min, view.max] = [Infinity, -Infinity];
  map.z.forEach((z, i) => {
    const y = i % map.ny;
    if (y < view.rows[0] || y >= view.rows[1]) return;
    view.min = Math.min(view.min, z);
    view.max = Math.max(view.max, z);
  });
  $("scale").hidden = !$("show-scale").checked;
  if ($("show-scale").checked) scale(view);

  const [c, width, height] = canvas("map");
  const [bottom, top] = view.rows;
  const p = plot = { x0: 67, y0: 11, w: width - 98, h: height - 66, bottom, top, rows: top - bottom };
  const [lines] = canvas("lines");
  if (p.w < 100 || p.h < 80) { plot = null; drawWaves(); return; }
  c.fillStyle = "#0f2a3d";
  c.fillRect(p.x0 - FRAME, p.y0 - FRAME, p.w + 2 * FRAME, p.h + 2 * FRAME);
  c.save();
  c.beginPath();
  c.rect(p.x0, p.y0, p.w, p.h);
  c.clip();
  c.drawImage(terrain(view, true), p.x0, p.y0, p.w, p.h);
  const place = curves => outline(curves, x => p.x0 + x * p.w / map.nx, y => p.y0 + (top - y) * p.h / p.rows);
  c.save();
  c.clip(place(map.land), "evenodd");
  c.drawImage(terrain(view, false), p.x0, p.y0, p.w, p.h);
  c.restore();
  c.restore();
  axes(c, p);

  const current = place(map.current);
  p.sea = new Path2D(current);   // everything outside the land that borders the sea
  p.sea.rect(p.x0 - 2 * p.w, p.y0 - 2 * p.h, 5 * p.w, 5 * p.h);
  seas.clear();
  drawWaves();

  lines.beginPath();
  lines.rect(p.x0, p.y0, p.w, p.h);
  lines.clip();
  if ($("show-initial").checked) shoreline(lines, place(map.initial), "#ed122e");
  if ($("show-current").checked) shoreline(lines, current, "#6326bc");
  corners(lines, p, map.corners[name]);
}

/* Waves: a natural-looking sea, for display only, not a wave calculation.
   Soft swell offshore and broken white foam near the shore. The swell travels
   along the wave angle, a longer period gives more space between the waves, and
   a higher wave gives stronger swell and a wider foam zone. */

const SPACE = 6;        // px between waves per second of period
const PACE = 3;         // a wave reaches the place of the next one in period / PACE seconds
const TURN = 140;       // distance from the shore where the waves start to turn to it, px
const HOLD = 1500, FADE = 400;   // shortest time one wave stays, and its fade, ms
const FRAME_MS = 30;    // shortest time between two drawings of the sea
let moving = 0, clock = 0, cycles = 0, wave = null, last = null, since = -HOLD;
let seas = new Map();

const sameWave = (a, b) => a === b || Boolean(a && b)
  && a.angle === b.angle && a.period === b.period && a.height === b.height;
const visible = w => Boolean(w) && w.height > 0.001 && Math.abs(w.angle) <= 90;

function moveWaves(now) {
  moving = status.running ? requestAnimationFrame(moveWaves) : 0;
  if (moving && now - clock < FRAME_MS) return;
  if (wave) cycles += PACE * Math.min(100, now - clock) / 1000 / wave.period;
  clock = now;
  drawWaves();
}

function drawWaves() {
  const now = performance.now(), p = plot;
  if (!sameWave(wave, map.wave) && (!status.running || !wave || now - since >= HOLD)) {
    last = status.running ? wave : null;
    wave = map.wave;
    since = now;
  }
  $("wave").textContent = visible(wave)
    ? `Waves ${wave.height.toFixed(2)} m, ${wave.period.toFixed(1)} s, ${Math.round(wave.angle) || 0}°` : "";
  const [c] = canvas("waves");
  if (!p) return;
  c.beginPath();
  c.rect(p.x0, p.y0, p.w, p.h);
  c.clip();
  c.clip(p.sea, "evenodd");
  const fade = last && status.running ? Math.min(1, (now - since) / FADE) : 1;
  if (fade === 1) last = null;
  for (const [w, strength] of [[last, 1 - fade], [wave, fade]]) {
    if (!visible(w)) continue;
    if (!seas.has(w)) seas.set(w, prepareSea(p, w));
    c.globalAlpha = strength;
    c.drawImage(paintSea(seas.get(w)), p.x0, p.y0, p.w, p.h);
  }
  for (const w of seas.keys()) if (w !== wave && w !== last) seas.delete(w);
}

/* Smooth random texture, 256 x 256, repeating, 0 to 1 */
const NOISE = (() => {
  let seed = 7;
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const sum = new Float32Array(65536);
  for (const [cells, weight] of [[16, 0.4], [32, 0.3], [64, 0.2], [128, 0.1]]) {
    const grid = Float32Array.from({ length: cells * cells }, random), size = 256 / cells;
    const smooth = f => f * f * (3 - 2 * f);
    for (let y = 0; y < 256; y++) {
      const j = Math.floor(y / size), v = smooth(y / size - j), below = (j + 1) % cells;
      for (let x = 0; x < 256; x++) {
        const i = Math.floor(x / size), u = smooth(x / size - i), right = (i + 1) % cells;
        sum[y * 256 + x] += weight * ((1 - v) * ((1 - u) * grid[j * cells + i] + u * grid[j * cells + right])
          + v * ((1 - u) * grid[below * cells + i] + u * grid[below * cells + right]));
      }
    }
  }
  return sum.map(v => Math.max(0, Math.min(1, (v - 0.5) * 2 + 0.5)));
})();
const noise = (x, y) => NOISE[((y & 255) << 8) | (x & 255)];
function softNoise(x, y) {
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j;
  return (1 - v) * ((1 - u) * noise(i, j) + u * noise(i + 1, j))
    + v * ((1 - u) * noise(i, j + 1) + u * noise(i + 1, j + 1));
}
const WAVE = Float32Array.from({ length: 1024 }, (_, i) => Math.cos(i / 512 * Math.PI));

/* Distance from the shore in px, on a grid of 4 px */
function shoreDistance(p) {
  const width = Math.ceil(p.w / 4) + 1, height = Math.ceil(p.h / 4) + 1;
  const mask = document.createElement("canvas");
  mask.width = width;
  mask.height = height;
  const c = mask.getContext("2d");
  c.scale(0.25, 0.25);
  c.translate(-p.x0, -p.y0);
  c.fill(p.sea, "evenodd");
  const pixels = c.getImageData(0, 0, width, height).data;
  let distance = new Float32Array(width * height);
  for (let i = 0; i < distance.length; i++) distance[i] = pixels[4 * i + 3] > 127 ? 1e4 : 0;
  const pass = (from, to, by) => {
    for (let i = from; i !== to; i += by) {
      const x = i % width, y = (i - x) / width;
      for (const [dx, dy, far] of [[-by, 0, 4], [0, -by, 4], [-by, -by, 5.66], [by, -by, 5.66]]) {
        if (x + dx >= 0 && x + dx < width && y + dy >= 0 && y + dy < height) {
          distance[i] = Math.min(distance[i], distance[i + dx + dy * width] + far);
        }
      }
    }
  };
  pass(0, distance.length, 1);
  pass(distance.length - 1, -1, -1);
  for (let round = 0; round < 6; round++) {   // round off the corners
    const from = distance;
    distance = from.map((v, i) => {
      const x = i % width, y = (i - x) / width;
      return (2 * v + from[x ? i - 1 : i] + from[x < width - 1 ? i + 1 : i]
        + from[y ? i - width : i] + from[y < height - 1 ? i + width : i]) / 6;
    });
  }
  return (x, y) => {
    const i = Math.floor(x / 4), j = Math.floor(y / 4), u = x / 4 - i, v = y / 4 - j, at = j * width + i;
    return (1 - v) * ((1 - u) * distance[at] + u * distance[at + 1])
      + v * ((1 - u) * distance[at + width] + u * distance[at + width + 1]);
  };
}

/* Everything that stays the same while one wave moves over one map */
function prepareSea(p, w) {
  const detail = Math.min(1, Math.sqrt(380000 / (p.w * p.h)));
  const width = Math.round(p.w * detail), height = Math.round(p.h * detail);
  const image = document.createElement("canvas");
  image.width = width;
  image.height = height;
  const c = image.getContext("2d"), pixels = c.createImageData(width, height);
  const far = shoreDistance(p), gap = Math.max(10, SPACE * w.period);
  // Three wave trains of slightly different angle and spacing, as in a real sea
  const trains = [[0, 1], [0.23, 0.78], [-0.2, 1.3]].map(([turn, size]) => {
    const angle = w.angle * Math.PI / 180 + turn;
    return [Math.sin(angle) / gap / size, Math.cos(angle) / gap / size];
  });
  const cos = Math.cos(w.angle * Math.PI / 180), sin = Math.sin(w.angle * Math.PI / 180);
  const surf = Math.min(120, 24 + 30 * w.height);
  const spots = new Float32Array(8 * width * height);
  const [[a0, b0], [a1, b1], [a2, b2]] = trains;
  let end = 0;
  for (let j = 0; j < height; j++) {
    for (let i = 0; i < width; i++) {
      const x = i / detail, y = j / detail, d = far(x, y);
      if (d <= 0.5) continue;
      const bend = d < TURN ? 1.3 * (TURN - d) ** 2 / (2 * TURN) / gap : 0;
      const uneven = 0.4 * (softNoise(x * 0.22, y * 0.22) - 0.5) + bend;   // no ruler-straight waves
      spots[end++] = j * width + i;
      spots[end++] = x;
      spots[end++] = y;
      spots[end++] = d;
      spots[end++] = x * cos - y * sin;
      spots[end++] = a0 * x + b0 * y + uneven;
      spots[end++] = a1 * x + b1 * y + uneven;
      spots[end++] = a2 * x + b2 * y + uneven;
    }
  }
  return { image, c, pixels, spots: spots.subarray(0, end), surf, gap,
    swell: Math.min(1, 0.35 + 0.4 * w.height) };
}

function paintSea({ image, c, pixels, spots, surf, gap, swell }) {
  const data = pixels.data, now = cycles, drift = now * gap;
  for (let s = 0; s < spots.length; s += 8) {
    const x = spots[s + 1], y = spots[s + 2], d = spots[s + 3], along = spots[s + 4];
    const turn = spots[s + 5] - now;
    const level = 0.55 * WAVE[(turn * 1024) & 1023]
      + 0.3 * WAVE[((spots[s + 6] - now * 1.13) * 1024) & 1023]
      + 0.3 * WAVE[((spots[s + 7] - now * 0.88) * 1024) & 1023];
    let white = level > 0 ? 0.34 * swell * level * level : 0;
    const dark = level < 0 ? -0.3 * swell * level : 0;
    if (d < surf) {
      const crest = Math.ceil(turn), behind = crest - turn;   // 0 at the front, 1 at the next wave
      const inside = Math.min(1, 1.6 * (1 - d / surf));
      const breaks = Math.max(0, Math.min(1, 3 * (softNoise(along * 0.3 + crest * 71, crest * 53) - 0.55 + 0.4 * inside)));
      const lace = noise(x * 2.1, y * 2.1 - drift * 0.6);
      const foam = behind < 0.16 ? 1 : Math.max(0, (lace - 0.35 - 0.5 * behind) * 2.4);
      white = Math.max(white, 0.95 * inside * breaks * foam);
    }
    const total = white + (1 - white) * dark, share = total ? white / total : 0, o = 4 * spots[s];
    data[o] = 8 + 247 * share;
    data[o + 1] = 34 + 221 * share;
    data[o + 2] = 74 + 181 * share;
    data[o + 3] = 255 * total;
  }
  c.putImageData(pixels, 0, 0);
  return image;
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
