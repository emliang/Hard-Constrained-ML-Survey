// Recorded benchmark states only. No training or sampling runs in the browser.
(() => {
  "use strict";
  const { frames } = document.currentScript.dataset;
  const n = 800, particleCount = n * 6, lastStep = 35;
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  // Before the final selection SMC has six candidates per returned sample.
  const population = (key, k) => key === "smc" && k < lastStep ? particleCount : n;
  const stride = (key) => population(key, 0);
  async function unpack(encoded) {
    const b = Uint8Array.from(atob(encoded), (v) => v.charCodeAt(0));
    const stream = new Blob([b]).stream().pipeThrough(new DecompressionStream("deflate"));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }
  async function loadRun([key, r]) {
    const [data, ok] = await Promise.all([unpack(r.xy), unpack(r.ok)]);
    const length = stride(key) * lastStep + n;
    if (data.length !== length * 2 || ok.length !== length / 8 || r.endpoint.length !== n) {
      throw Error("Unexpected sample count");
    }
    // Delta-coded 8-bit display positions; the bit mask, not rounded coordinates, determines feasibility.
    const jump = 2 * stride(key);
    for (let i = jump; i < data.length; i++) data[i] += data[i - jump];
    r.xy = data;
    r.ok = ok;
  }

  function initPlayer(root, scene) {
    const gen = root.dataset.task === "generation";
    const names = JSON.parse(root.dataset.methods);
    const limit = Number(root.dataset.limit);
    const $ = (s) => root.querySelector(s);
    const range = $(".scrub"), play = $(".play"), pick = $(".sample");
    const compare = $(".compare"), fit = $(".fit");
    const end = Number(range.max);
    const styles = getComputedStyle(root);
    const color = (token) => styles.getPropertyValue("--" + token).trim();
    const paint = {
      ink: color("ink"),
      sub: color("muted"),
      bg: color("paper"),
      region: "#e6f2ed",
      rim: "#326c61",
      excluded: "#f8f7f4",
      hatch: "#a6ada7",
      pass: "#176961",
      fail: "#aa422b",
      contour: "#5f547d",
      lines: ["#4a5e63", "#906411", color("link"), "#76508b", "#146d68", "#ae4936"],
    };
    let sample = 0, timing = false, frame = gen ? end : 0;
    let running = false, handle, panels = [], series = [], direct = [];
    const item = () => scene.items[sample];
    function prepare(canvas) {
      const w = canvas.getBoundingClientRect().width;
      if (w < 1) return null;
      const size = Math.round(w * Math.min(3, window.devicePixelRatio || 1));
      if (canvas.width !== size || canvas.height !== size) {
        canvas.width = size;
        canvas.height = size;
      }
      const c = canvas.getContext("2d");
      c.setTransform(size / w, 0, 0, size / w, 0, 0);
      c.clearRect(0, 0, w, w);
      c.lineCap = "round";
      c.lineJoin = "round";
      return { c, w };
    }
    function line(c, a, b) {
      c.beginPath();
      c.moveTo(...a);
      c.lineTo(...b);
      c.stroke();
    }
    function face(c, x, y, r, type, color, border) {
      c.beginPath();
      if (type === 0) c.arc(x, y, r, 0, Math.PI * 2);
      else if (type === 1) {
        c.moveTo(x, y - r * 1.22);
        c.lineTo(x + r * 1.22, y);
        c.lineTo(x, y + r * 1.22);
        c.lineTo(x - r * 1.22, y);
        c.closePath();
      } else if (type === 3) {
        c.moveTo(x, y - r * 1.2);
        c.lineTo(x + r * 1.1, y + r * .95);
        c.lineTo(x - r * 1.1, y + r * .95);
        c.closePath();
      } else if (type === 4 || type === 5 || type === 7) {
        const n = type === 4 ? 6 : type === 5 ? 3 : 10;
        for (let j = 0; j < n; j++) {
          const theta = j * Math.PI * 2 / n + (type === 7 ? -Math.PI / 2 : type === 5 ? Math.PI / 2 : 0);
          const radius = r * (type === 7 ? (j % 2 ? .5 : 1.18) : 1.15);
          c.lineTo(x + radius * Math.cos(theta), y + radius * Math.sin(theta));
        }
        c.closePath();
      } else c.rect(x - r * .88, y - r * .88, 1.76 * r, 1.76 * r);
      c.fillStyle = color;
      c.fill();
      if (border) {
        c.strokeStyle = border;
        c.lineWidth = 1.6;
        c.stroke();
      }
    }
    function domain(c, x0, y0, scale, small) {
      c.save();
      c.translate(x0, y0);
      // The feasible region covers the interior of the hatched parent ellipse.
      c.save();
      c.beginPath();
      if (!scene.outline) c.arc(0, 0, scale, 0, Math.PI * 2);
      else c.ellipse(0, 0, 1.8 * scale, 1.05 * scale, -Math.PI / 6, 0, Math.PI * 2);
      c.fillStyle = paint.excluded;
      c.fill();
      c.strokeStyle = paint.hatch;
      c.lineWidth = small ? .65 : .9;
      c.stroke();
      c.clip();
      const edge = 2 * scale;
      c.globalAlpha = small ? .55 : .48;
      for (let x = -2 * edge; x <= 2 * edge; x += small ? 6 : 9) line(c, [x - edge, edge], [x + edge, -edge]);
      c.restore();
      c.beginPath();
      if (!scene.outline) {
        c.arc(0, 0, 2 * scale, 0, Math.PI * 2);
        c.moveTo(scale, 0);
        c.arc(0, 0, scale, 0, Math.PI * 2);
      } else {
        scene.outline.forEach(([x, y], i) =>
          i ? c.lineTo(x * scale, -y * scale) : c.moveTo(x * scale, -y * scale)
        );
        c.closePath();
      }
      c.fillStyle = paint.region;
      c.fill("evenodd");
      c.strokeStyle = paint.rim;
      c.lineWidth = small ? 1 : 1.35;
      c.stroke();
      c.restore();
    }
    function setup(canvas, extent) {
      const view = prepare(canvas);
      if (!view) return;
      const { w, c } = view, center = w / 2, scale = (center - 8) / extent;
      const pt = ([x, y]) => [center + scale * x, center - scale * y];
      domain(c, center, center, scale, true);
      return { c, w, scale, pt };
    }
    function coordinatePlot() {
      const view = prepare($(".field"));
      if (!view) return;
      const { w, c } = view;
      const scale = (w - 50) / (2 * limit);
      const pt = ([x, y]) => [w / 2 + scale * x, w / 2 - scale * y];
      const [ox, oy] = pt([0, 0]);
      domain(c, ox, oy, scale, false);
      c.font = "0.78rem " + getComputedStyle(root).fontFamily;
      c.textBaseline = "middle";
      for (let a = -4; a <= 4; a++) {
        const [x, y] = pt([a, a]), label = String(a).replace("-", "−");
        c.lineWidth = 1;
        c.strokeStyle = paint.ink;
        c.fillStyle = paint.sub;
        if (x >= 27 && x <= w - 27) {
          c.globalAlpha = a === 0 ? .17 : .065;
          line(c, [x, 23], [x, w - 24]);
          c.globalAlpha = 1;
          c.textAlign = "center";
          c.fillText(label, x, w - 11);
        }
        if (y >= 27 && y <= w - 27) {
          c.globalAlpha = a === 0 ? .17 : .065;
          line(c, [25, y], [w - 22, y]);
          c.globalAlpha = 1;
          c.textAlign = "right";
          c.fillText(label, 21, y);
        }
      }
      c.textAlign = "center";
      c.fillStyle = paint.ink;
      c.fillText("y₁", w - 9, oy);
      c.fillText("y₂", ox, 10);
      return { w, c, pt };
    }
    function element(type, cls, txt) {
      const el = document.createElement(type);
      if (cls) el.className = cls;
      if (txt !== undefined) el.textContent = txt;
      return el;
    }
    function precision(v) {
      return v === 0 ? "0" : v < .001 ? v.toExponential(2).replace("e-", "e−") : v.toFixed(4);
    }

    function prediction() {
      const p = item(), paths = p.paths, raw = p.direct.raw;
      const hasRepairs = Object.keys(paths).length > 0;
      $(".start-label").hidden = !hasRepairs;
      $(".trace-head").hidden = $(".resplot").hidden = !hasRepairs;
      const coords = (p) => p.slice(0, 2).map((x) => x.toFixed(3)).join(", ");
      $(".target-text").textContent = "Raw MLP output: (" + coords(raw) + ")";
      $(".target").textContent = "Target: (" + coords(p.target) + ")";
      $(".overlap").textContent = hasRepairs && !scene.outline
        ? "On the annulus, both repairs follow the same ray."
        : "";
      const table = $("tbody");
      table.replaceChildren();
      const base = element("tr"), baseCell = element("td"), key = element("span", "key");
      key.append(hasRepairs ? element("span", "raw-cross", "✕") : element("i", "marker raw-dot"), names.raw);
      baseCell.append(key);
      base.append(
        baseCell,
        element("td", "", raw[2].toFixed(4)),
        element("td", raw[3] > 1e-6 ? "error-state" : "", precision(raw[3])),
      );
      table.append(base);
      function methodRow(name, index, kind) {
        const row = element("tr"), cell = element("td"), label = element("label", "key");
        const mark = element("i", "marker m" + index);
        mark.style.backgroundColor = paint.lines[index];
        const check = element("input");
        check.type = "checkbox";
        check.checked = true;
        check.addEventListener("change", () => {
          row.classList.toggle("off", !check.checked);
          draw();
        });
        const caption = element("span", "nm", name);
        if (kind) caption.append(element("span", "micro", kind));
        label.append(check, mark, caption);
        cell.append(label);
        const err = element("td"), residual = element("td");
        row.append(cell, err, residual);
        table.append(row);
        return { name, index, check, err, residual };
      }
      const markers = {penalty: 0, dual: 5, gauge: 4, projection: 1, radial: 3, descent: 2};
      direct = Object.keys(names).filter(key => key !== "raw" && p.direct[key]).map(key => {
        const row = methodRow(names[key], markers[key]), point = p.direct[key];
        row.err.textContent = point[2].toFixed(4);
        row.residual.textContent = precision(point[3]);
        row.residual.classList.toggle("error-state", point[3] > 1e-6);
        return { ...row, point };
      });
      if (hasRepairs) {
        const group = element("tr"), header = element("th", "separator", "Corrections of the raw MLP output");
        header.colSpan = 3;
        group.append(header);
        table.append(group);
      }
      series = Object.keys(names).filter(key => paths[key]).map(key => ({
        ...methodRow(names[key], markers[key], paths[key].length === 2 ? "One step" : "12 updates"),
        path: paths[key],
      }));
    }
    function residualPlot() {
      const canvas = $(".resplot"), w = canvas.clientWidth, h = canvas.clientHeight;
      if (!w || !h) return;
      const ratio = Math.min(3, devicePixelRatio || 1);
      if (canvas.width !== Math.round(w * ratio) || canvas.height !== Math.round(h * ratio)) {
        canvas.width = Math.round(w * ratio);
        canvas.height = Math.round(h * ratio);
      }
      const c = canvas.getContext("2d");
      c.setTransform(ratio, 0, 0, ratio, 0, 0);
      c.clearRect(0, 0, w, h);
      const x = (k) => 47 + (w - 60) * k / 12;
      const y = (r) => 12 + (h - 38) * (1 - Math.log10(Math.max(1e-10, r))) / 11;
      c.font = "0.78rem " + getComputedStyle(root).fontFamily;
      c.textBaseline = "middle";
      c.textAlign = "right";
      c.fillStyle = paint.sub;
      for (const [v, txt] of [[1, "1"], [1e-3, "10⁻³"], [1e-6, "10⁻⁶"], [1e-10, "≤10⁻¹⁰"]]) {
        c.save();
        c.strokeStyle = v === 1e-6 ? paint.rim : paint.ink;
        if (v === 1e-6) c.setLineDash([4, 4]);
        else c.globalAlpha = .12;
        line(c, [x(0), y(v)], [x(12), y(v)]);
        c.restore();
        c.fillText(txt, 42, y(v));
      }
      c.textAlign = "center";
      for (const k of [0, 1, 3, 6, 9, 12]) c.fillText(String(k), x(k), h - 10);
      const raw = item().direct.raw, origin = [x(0), y(raw[3])];
      for (const r of series) {
        if (!r.check.checked || frame === 0) continue;
        const last = Math.min(frame, r.path.length - 1), once = r.path.length === 2;
        const color = paint.lines[r.index];
        c.save();
        c.strokeStyle = color;
        c.lineWidth = once ? 1.6 : 2;
        if (once) c.setLineDash([4, 3]);
        for (let k = 1; k <= last; k++) {
          line(c, [x(k - 1), y(r.path[k - 1][3])], [x(k), y(r.path[k][3])]);
        }
        c.restore();
        for (let k = 1; k <= last; k++) {
          face(
            c,
            x(k),
            y(r.path[k][3]),
            once ? (r.index === 1 ? 6 : 3.3) : (k === last ? 4.3 : 2.3),
            r.index,
            color,
            paint.bg,
          );
        }
      }
      face(c, ...origin, 3.6, 0, paint.fail);
    }
    function plotPrediction() {
      const chart = coordinatePlot();
      if (!chart) return;
      const { c, pt } = chart, start = pt(item().direct.raw), target = pt(item().target);
      const tips = [];
      for (const r of series) {
        const { path, index } = r, k = Math.min(frame, path.length - 1), now = path[k];
        r.err.textContent = frame ? now[2].toFixed(4) : "–";
        r.residual.textContent = frame ? precision(now[3]) : "–";
        r.residual.classList.toggle("error-state", frame > 0 && now[3] > 1e-6);
        if (!r.check.checked || !k) continue;
        const once = path.length === 2, ink = paint.lines[index];
        c.save();
        c.strokeStyle = ink;
        if (once) c.setLineDash([6, 4]);
        c.lineWidth = once ? 4.5 : 2;
        for (let j = 1; j <= k; j++) line(c, pt(path[j - 1]), pt(path[j]));
        c.restore();
        if (!once) { for (let j = 1; j < k; j++) face(c, ...pt(path[j]), 2.8, 0, ink, paint.bg); }
        tips.push({ p: pt(now), ink, index, once });
      }
      // These are separately trained outputs, not steps starting at the raw MLP prediction.
      const fixed = direct.filter((r) => r.check.checked).map((r) => ({ index: r.index, p: pt(r.point) }));
      for (const [i, { index, p }] of fixed.entries()) {
        const overlap = fixed.slice(i + 1).some((q) => Math.hypot(p[0] - q.p[0], p[1] - q.p[1]) < 7);
        face(c, ...p, overlap ? 8.5 : 5.5, index, paint.lines[index], paint.bg);
      }
      for (const { p, ink, index, once } of tips) {
        const nearTarget = Math.hypot(p[0] - target[0], p[1] - target[1]) < 8;
        face(c, ...p, (once ? 7.2 : 4.8) + (nearTarget ? 3 : 0), index, ink, paint.bg);
      }
      face(c, ...target, 6.4, 7, paint.ink, paint.bg);
      if (series.length) {
        const [sx, sy] = start;
        c.save();
        c.strokeStyle = paint.fail;
        c.lineWidth = 3;
        line(c, [sx - 5, sy - 5], [sx + 5, sy + 5]);
        line(c, [sx - 5, sy + 5], [sx + 5, sy - 5]);
        c.restore();
        residualPlot();
      } else face(c, ...start, 5.6, 0, paint.bg, paint.ink);
      $(".field").setAttribute(
        "aria-label",
        "Test input " + item().id + (series.length ? ", update " + frame : "") + ". " +
          [...direct, ...series].filter((r) => r.check.checked).map((r) =>
            r.name + " residual " + r.residual.textContent
          ).join("; "),
      );
    }

    const starts = {
      raw: "Gaussian prior",
      pen: "Gaussian prior",
      guided: "Gaussian prior",
      each: "Gaussian prior",
      smc: "6 candidates per sample",
      reflected: "Uniform annulus prior",
      gauge: "Latent Gaussian · Decoded states",
    };
    const periods = { final: 35, periodic: 5, each: 1 };

    function generation() {
      const keys = Object.keys(names).filter(key => timing ? key in periods : !["final", "periodic"].includes(key));
      const grid = $(".cloud-grid");
      grid.replaceChildren();
      panels = keys.map((key) => {
        const title = names[key];
        const el = element("section"), subtitle = element("div", "subtitle");
        const canvas = element("canvas", "cloud");
        canvas.setAttribute("role", "img");
        const score = element("div", "score"), count = element("span"), w = element("span");
        const cut = element("div", "cut");
        w.textContent = "Final sliced W₂ " + scene.runs[key].w.toFixed(4);
        w.setAttribute(
          "title",
          "Sliced Wasserstein-2 distance of the 800 final samples to the target sample set.",
        );
        score.append(count, w);
        el.append(element("h4", "", title), subtitle, canvas, score, cut);
        grid.append(el);
        return { key, title, canvas, subtitle, count, cut };
      });
    }
    const num = (v) => v.toLocaleString("en-US");
    function cloud(panel) {
      const { key, canvas, title } = panel;
      const run = scene.runs[key], k = frame, extent = fit.checked ? 3.8 : limit;
      const plot = setup(canvas, extent);
      if (!plot) return;
      const { c, w, scale, pt } = plot, half = w / 2;
      const { xy, ok } = run;
      const count = population(key, k), step = stride(key), start = k * step;
      // Use the same float64 coordinates as the static panels, including the last trail segment.
      const coord = (j, axis) => k === lastStep && j >= start
        ? run.endpoint[j - start][axis]
        : xy[j * 2 + axis] / 255 * 7.6 - 3.8;
      const X = (j) => half + coord(j, 0) * scale;
      const Y = (j) => half - coord(j, 1) * scale;
      const feasible = (j) => Boolean(ok[j >> 3] & (1 << (j & 7)));
      const r = Math.max(.86, w / 146) * (count > n ? .72 : 1), arm = r * 1.28;
      c.save();
      c.beginPath();
      c.rect(8, 8, w - 16, w - 16);
      c.clip();
      // End the trail at resampling/selection instead of inventing a lineage across particle slots.
      const recent = key === "smc" ? k % 7 : k;
      const density = count > n ? .36 : 1;
      if (!motion.matches) {
        c.lineWidth = Math.max(.7, r * .72);
        for (let age = 1; age <= Math.min(4, recent); age++) {
          c.globalAlpha = density * (5 - age) * .068;
          c.strokeStyle = paint.sub;
          const first = start - (age - 1) * step;
          c.beginPath();
          for (let j = first; j < first + count; j += count > n ? 11 : 2) {
            c.moveTo(X(j - step), Y(j - step));
            c.lineTo(X(j), Y(j));
          }
          c.stroke();
        }
      }
      let outside = 0;
      for (const pass of [true, false]) {
        c.fillStyle = paint.pass;
        c.strokeStyle = paint.fail;
        c.lineWidth = Math.max(.82, r * .77);
        c.globalAlpha = (pass ? .53 : .68) * density;
        for (let j = start; j < start + count; j++) {
          if (feasible(j) !== pass) continue;
          const x = X(j), y = Y(j);
          if (x < 8 || y < 8 || x > w - 8 || y > w - 8) {
            outside++;
            continue;
          }
          c.beginPath();
          if (pass) {
            c.arc(x, y, r, 0, Math.PI * 2);
            c.fill();
          } else {
            c.moveTo(x - arm, y - arm);
            c.lineTo(x + arm, y + arm);
            c.moveTo(x - arm, y + arm);
            c.lineTo(x + arm, y - arm);
            c.stroke();
          }
        }
      }
      // Keep the same target contour legible even where the particles are dense.
      c.setLineDash([3, 3]);
      for (const curve of scene.contours) {
        c.beginPath();
        curve.forEach((point, j) => j ? c.lineTo(...pt(point)) : c.moveTo(...pt(point)));
        c.closePath();
        c.globalAlpha = .74;
        c.strokeStyle = paint.bg;
        c.lineWidth = w < 200 ? 2.2 : 2.9;
        c.stroke();
        c.globalAlpha = .93;
        c.strokeStyle = paint.contour;
        c.lineWidth = w < 200 ? 1.1 : 1.5;
        c.stroke();
      }
      c.restore();
      panel.count.textContent = num(run.n[k]) + " / " + num(count) + " feasible";
      panel.cut.textContent = outside ? num(outside) + (outside === 1 ? " point" : " points") + " outside frame" : "";
      if (timing) {
        const calls = Math.floor(k / periods[key]);
        panel.subtitle.textContent = calls + " projection" + (calls === 1 ? "" : "s");
      } else {
        panel.subtitle.textContent = key === "smc"
          ? (k === 35
            ? "One sample selected per group"
            : k && k % 7 === 0
            ? "Resampling · 6 per group"
            : starts[key])
          : starts[key];
      }
      canvas.setAttribute(
        "aria-label",
        title + ", sampling step " + k + ", " + panel.count.textContent + "; " + panel.cut.textContent,
      );
    }

    function draw() {
      range.value = String(frame);
      const position = (gen ? "Step " : "Update ") + frame + " / " + end;
      $(".step").textContent = position;
      range.setAttribute("aria-valuetext", position);
      if (gen) panels.forEach(cloud);
      else plotPrediction();
    }
    function pause() {
      cancelAnimationFrame(handle);
      running = false;
      play.textContent = frame === end ? "Replay" : "Play";
    }
    function render() {
      if (!gen) frame = 0;
      pause();
      if (gen) generation();
      else {
        pick.replaceChildren(...scene.items.map((p, i) => new Option("Test input #" + p.id, i)));
        pick.value = String(sample);
        prediction();
        $(".transport").hidden = !series.length;
      }
      draw();
    }
    play.addEventListener("click", () => {
      if (running) {
        pause();
        return;
      }
      if (frame === end) frame = 0;
      const begin = frame, then = performance.now(), duration = gen ? 214 : 470;
      running = true;
      play.textContent = "Pause";
      draw();
      function advance(now) {
        const step = begin + Math.floor(Math.max(0, now - then - 250) / duration);
        if (step !== frame) {
          frame = Math.min(end, step);
          draw();
        }
        if (frame === end) pause();
        else handle = requestAnimationFrame(advance);
      }
      handle = requestAnimationFrame(advance);
    });
    range.addEventListener("input", () => {
      frame = Number(range.value);
      pause();
      draw();
    });
    if (gen) {
      compare.addEventListener("change", () => {
        timing = compare.value === "1";
        render();
      });
      fit.addEventListener("change", draw);
      compare.value = "0";
      fit.checked = false;
    } else {
      pick.addEventListener("change", () => {
        sample = Number(pick.value);
        render();
      });
    }
    root.hidden = false;
    render();
    new ResizeObserver(draw).observe(root);
    document.fonts.ready.then(draw);
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) pause();
    });
  }

  async function load() {
    const response = await fetch(frames);
    if (!response.ok) throw new Error("Unable to load benchmark frames: " + response.status);
    const scenes = await response.json();
    for (const root of document.querySelectorAll(".bench-player")) {
      try {
        const scene = scenes[root.dataset.domain];
        if (root.dataset.task === "generation") {
          await Promise.all(Object.entries(scene.runs).map(loadRun));
        }
        initPlayer(root, scene);
      } catch (error) {
        // The static benchmark panels remain usable if playback is unsupported.
        root.hidden = true;
        console.error(error);
      }
    }
  }
  // Inserting a player above a bookmarked result can shift the browser's initial
  // scroll target. Restore it once, unless the reader has already moved on.
  const bookmark = document.getElementById(location.hash.slice(1));
  const navigation = new AbortController();
  if (bookmark) {
    for (const type of ["wheel", "pointerdown", "keydown", "touchstart"]) {
      window.addEventListener(type, () => navigation.abort(), { signal: navigation.signal, passive: true });
    }
  }
  load().then(async () => {
    if (!bookmark) return;
    await document.fonts.ready;
    await new Promise(requestAnimationFrame);
    if (!navigation.signal.aborted && bookmark.closest(".bench-content") && location.hash === "#" + bookmark.id) {
      bookmark.scrollIntoView({ behavior: "instant" });
    }
  }).catch((error) => console.error(error)).finally(() => navigation.abort());
})();
